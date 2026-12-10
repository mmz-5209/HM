"""客服会话：AI 规则应答 + 转人工 + 管理端对话"""
from datetime import datetime
from sqlalchemy.orm import Session
from models.chat import ChatSession, ChatMessage
from models.user import User
from services.serial import fmt_dt
from services import notice_service
from services import user_notice_service
from services import llm_service
from utils.response import ok, fail


# 关键词 -> 自动答复（顺序优先，命中即返回）
AI_RULES = [
    (["开始", "怎么用", "如何使用", "使用说明", "登录", "注册", "你好", "在吗",
      "新手", "第一步", "上手"],
     "欢迎使用！您可以先在「充电站列表」或地图里挑选站点与空闲桩位，选好到店时间和时长下单预约；到店后在「预约与记录」里核销即可开始充电，有问题随时问我。"),
    (["余额", "充值", "钱包", "账户金额", "充钱", "缴费"],
     "在「充值记录」页面选择充值金额即可为账户余额充值；订单费用优先从余额扣除，结束后按实际充电时长结算。"),
    (["价格", "费用", "多少钱", "收费", "单价", "计费", "押金"],
     "充电费用按桩功率 × 使用时长 × 站点单价计算，下单时预约页会显示预支付金额；结束后按实际时长结算，多退少补。"),
    (["预约", "怎么订", "怎么约", "订桩", "订车", "时间段"],
     "在地图或充电站列表选择站点与空闲桩位，选好到店时间和时长即可下单，预约密码在订单详情里查看。"),
    (["怎么充", "开始充", "怎么启动", "枪", "扫码", "启动", "核销", "桩位密码"],
     "到店后在「预约与记录」里输入桩位密码核销即可开始充电；充电结束点「结束充电」完成结算。"),
    (["故障", "坏了", "用不了", "损坏", "报修", "投诉"],
     "如遇桩位故障，可在「故障报修」页填写问题描述并上传照片，我们会尽快安排工作人员处理。"),
    (["退款", "退费", "退钱", "取消订单", "撤单"],
     "取消未开始的预约，预支付费用会原路退回账户余额；已开始充电的订单按实际充电时长结算。"),
    (["积分", "碳积分", "能量", "绿色"],
     "每完成一笔充电订单可获得 10 碳积分，可在个人中心查看累计积分。"),
    (["站点", "哪里", "位置", "地址", "营业", "开门"],
     "可在「充电桩地图」或充电站列表查看各站点地址、空闲桩位与单价。"),
]
AI_FALLBACK = "您好，我是智能客服小充，暂时没太理解您的问题。您可以换个说法描述（如价格、预约、充电、故障、退款、积分），或输入「转人工」由人工客服为您处理。"
AI_WELCOME = "您好，我是智能客服小充，请问有什么可以帮您？输入「转人工」可接入人工客服。"

STATUS_TEXT = {"ai": "智能客服", "human": "人工客服", "closed": "已结束"}

# 列长度上限，写入前截断兜底，避免超长触发 MySQL 1406 报错
MSG_LIMIT = 2000


def _clip(text: str, n: int = MSG_LIMIT) -> str:
    text = text or ""
    return text if len(text) <= n else text[:n]


def _ai_reply(content: str) -> str:
    text = (content or "").lower()
    for keys, answer in AI_RULES:
        if any(k in text for k in keys):
            return answer
    return AI_FALLBACK


def _build_history(session_id: int, db: Session, max_rounds: int = 6) -> list[dict]:
    """把本会话历史整理成大模型上下文：只取用户提问与 AI 回复，保留最近 N 轮"""
    history = []
    for m in _messages_of(session_id, db):
        if m.sender == "user":
            history.append({"role": "user", "content": m.content})
        elif m.sender == "ai":
            history.append({"role": "assistant", "content": m.content})
    return history[-max_rounds * 2:]


def _ai_reply_smart(session: ChatSession, content: str, db: Session) -> str:
    """应答策略（演示优先可控）：
    1. 先匹配本地规则话术——演示高频问题答案与系统实现严格一致，且秒回，不依赖模型网络；
    2. 规则未命中时调大模型自然应答；
    3. 模型未配置、失败或返回为空，回退兜底话术。
    """
    rule = _ai_reply(content)
    if rule != AI_FALLBACK:
        return rule

    if llm_service.llm_enabled():
        try:
            history = _build_history(session.id, db)
            history.append({"role": "user", "content": content})
            answer = llm_service.chat(history)
            if answer and answer.strip():
                return answer
            print("[llm] 大模型返回为空，回退兜底话术", flush=True)
        except Exception as e:
            print(f"[llm] 大模型应答失败，回退兜底话术: {e}", flush=True)
    return AI_FALLBACK


def _serialize_msg(m: ChatMessage):
    return {
        "id": m.id,
        "sessionId": m.session_id,
        "sender": m.sender,
        "content": m.content,
        "createTime": fmt_dt(m.create_time),
    }


def _get_or_create_session(user: User, db: Session, reopen: bool = False) -> ChatSession:
    session = db.query(ChatSession) \
        .filter(ChatSession.user_id == user.id) \
        .order_by(ChatSession.id.desc()).first()
    # reopen=False：打开面板时回顾最近一次会话（含已结束的历史与评价）；
    # reopen=True：用户主动发消息/转人工，若最近一次已结束则归档旧会话、另开新会话，
    # 旧会话连同本次评分留在历史记录里，不会把上一次的评价挂到新对话上。
    if session and (session.status != "closed" or not reopen):
        return session
    session = ChatSession(user_id=user.id, status="ai", last_msg=AI_WELCOME)
    db.add(session)
    db.commit()
    db.refresh(session)
    welcome = ChatMessage(session_id=session.id, sender="ai", content=AI_WELCOME)
    db.add(welcome)
    db.commit()
    return session


def _session_payload(session: ChatSession, messages):
    return {
        "sessionId": session.id,
        "status": session.status,
        "statusText": STATUS_TEXT.get(session.status, "智能客服"),
        "rating": session.rating,
        "ratingComment": session.rating_comment,
        "messages": [_serialize_msg(m) for m in messages],
    }


# ==================== 用户端 ====================

def get_session(user: User, db: Session):
    if not user:
        return fail("请先登录", 401)
    session = _get_or_create_session(user, db)
    messages = db.query(ChatMessage) \
        .filter(ChatMessage.session_id == session.id) \
        .order_by(ChatMessage.id.asc()).all()
    # 拉取后清掉用户侧未读
    session.unread_user = 0
    db.commit()
    return ok(_session_payload(session, messages))


def user_unread(user: User, db: Session):
    """只读当前用户未读人工回复数，不清零（用于入口红点）"""
    if not user:
        return fail("请先登录", 401)
    session = db.query(ChatSession) \
        .filter(ChatSession.user_id == user.id) \
        .order_by(ChatSession.id.desc()).first()
    return ok({"unread": (session.unread_user or 0) if session else 0})


def user_send(user: User, content: str, db: Session):
    if not user:
        return fail("请先登录", 401)
    content = (content or "").strip()
    if not content:
        return fail("请输入消息内容")
    session = _get_or_create_session(user, db, reopen=True)

    user_msg = ChatMessage(session_id=session.id, sender="user", content=_clip(content))
    db.add(user_msg)
    session.last_msg = _clip(content)
    session.last_time = datetime.now()

    if session.status == "human":
        # 人工接待中：消息交给管理员，累加管理员未读并生成通知
        session.unread_admin = (session.unread_admin or 0) + 1
        db.commit()
        notice_service.create(
            db, "chat", "用户咨询",
            f"{user.phone}：{content[:30]}", ref_id=session.id,
        )
    else:
        # 机器人接待：优先大模型自然应答，未配置 Key、失败或返回为空时回退规则话术；
        # 全程兜底，即使出现意外也返回固定话术，不向前端抛 500
        try:
            answer = _ai_reply_smart(session, content, db)
        except Exception as e:
            print(f"[chat] 应答异常，使用兜底话术: {e}", flush=True)
            answer = AI_FALLBACK
        if not (answer or "").strip():
            answer = AI_FALLBACK
        ai_msg = ChatMessage(session_id=session.id, sender="ai", content=_clip(answer))
        db.add(ai_msg)
        session.last_msg = _clip(answer)
        db.commit()

    messages = db.query(ChatMessage) \
        .filter(ChatMessage.session_id == session.id) \
        .order_by(ChatMessage.id.asc()).all()
    return ok(_session_payload(session, messages))


def switch_human(user: User, db: Session):
    if not user:
        return fail("请先登录", 401)
    session = _get_or_create_session(user, db, reopen=True)
    if session.status != "human":
        session.status = "human"
        session.unread_admin = (session.unread_admin or 0) + 1
        tip = ChatMessage(session_id=session.id, sender="ai",
                          content="正在为您转接人工客服，请稍候片刻…")
        db.add(tip)
        session.last_msg = "申请转接人工客服"
        db.commit()
        notice_service.create(
            db, "chat", "转接人工",
            f"{user.phone} 申请接入人工客服", ref_id=session.id,
        )
    messages = db.query(ChatMessage) \
        .filter(ChatMessage.session_id == session.id) \
        .order_by(ChatMessage.id.asc()).all()
    return ok(_session_payload(session, messages))


def user_close(user: User, db: Session):
    """用户结束本次会话"""
    if not user:
        return fail("请先登录", 401)
    session = _get_or_create_session(user, db)
    if session.status == "closed":
        return ok(_session_payload(session, _messages_of(session.id, db)))
    session.status = "closed"
    tip = ChatMessage(session_id=session.id, sender="ai",
                      content="会话已结束，感谢您的咨询，如有其他问题可重新发起。")
    db.add(tip)
    session.last_msg = "会话已结束"
    session.last_time = datetime.now()
    db.commit()
    return ok(_session_payload(session, _messages_of(session.id, db)))


def user_rate(user: User, score: int, comment: str, db: Session):
    """用户对本次已结束会话提交评分；不评价可不调用本接口"""
    if not user:
        return fail("请先登录", 401)
    if score is None or not (1 <= int(score) <= 5):
        return fail("评分需为 1-5 星")
    session = db.query(ChatSession) \
        .filter(ChatSession.user_id == user.id) \
        .order_by(ChatSession.id.desc()).first()
    if not session:
        return fail("暂无会话可评价")
    if session.status != "closed":
        return fail("会话进行中，结束后再评价")
    session.rating = int(score)
    session.rating_comment = (comment or "").strip()[:255]
    db.commit()
    return ok(_session_payload(session, _messages_of(session.id, db)))


def _messages_of(session_id: int, db: Session):
    return db.query(ChatMessage) \
        .filter(ChatMessage.session_id == session_id) \
        .order_by(ChatMessage.id.asc()).all()

def admin_sessions(db: Session):
    rows = db.query(ChatSession).order_by(ChatSession.last_time.desc()).all()
    items = []
    for s in rows:
        user = db.query(User).filter(User.id == s.user_id).first()
        items.append({
            "id": s.id,
            "userId": s.user_id,
            "phone": user.phone if user else "",
            "nickname": user.nickname or user.username or "用户",
            "avatar": user.avatar if user else "",
            "status": s.status,
            "statusText": STATUS_TEXT.get(s.status, "智能客服"),
            "lastMsg": s.last_msg or "",
            "lastTime": fmt_dt(s.last_time),
            "unreadAdmin": s.unread_admin or 0,
            "unreadUser": s.unread_user or 0,
            "rating": s.rating,
            "ratingComment": s.rating_comment,
        })
    return ok({"list": items})


def admin_messages(session_id: int, db: Session):
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        return fail("会话不存在")
    messages = db.query(ChatMessage) \
        .filter(ChatMessage.session_id == session_id) \
        .order_by(ChatMessage.id.asc()).all()
    # 管理员打开会话即视为已读
    session.unread_admin = 0
    db.commit()
    return ok({"messages": [_serialize_msg(m) for m in messages]})


def admin_reply(session_id: int, content: str, db: Session):
    content = (content or "").strip()
    if not content:
        return fail("请输入回复内容")
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        return fail("会话不存在")
    if session.status == "closed":
        return fail("该会话已结束，无法继续回复")
    msg = ChatMessage(session_id=session.id, sender="admin", content=_clip(content))
    db.add(msg)
    session.last_msg = _clip(content)
    session.unread_admin = 0
    session.unread_user = (session.unread_user or 0) + 1
    db.commit()
    user_notice_service.create(db, session.user_id, "chat", "客服回复",
                               content[:30], ref_id=session.id, ref_type="session")
    messages = db.query(ChatMessage) \
        .filter(ChatMessage.session_id == session_id) \
        .order_by(ChatMessage.id.asc()).all()
    return ok({"messages": [_serialize_msg(m) for m in messages]})


def admin_close(session_id: int, db: Session):
    """管理员结束会话"""
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        return fail("会话不存在")
    if session.status != "closed":
        session.status = "closed"
        tip = ChatMessage(session_id=session.id, sender="ai",
                          content="人工客服已结束本次会话，感谢您的咨询。")
        db.add(tip)
        session.last_msg = "会话已结束"
        session.last_time = datetime.now()
        db.commit()
    return ok({"messages": _serialize_messages(_messages_of(session_id, db))})


def _serialize_messages(messages):
    return [_serialize_msg(m) for m in messages]
