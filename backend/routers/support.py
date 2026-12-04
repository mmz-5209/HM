from fastapi import APIRouter, Depends, Body
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from utils.deps import current_user
from utils.response import fail
from services import chat_service, notice_service

router = APIRouter(tags=["客服与通知"])


# ==================== 用户端客服 ====================
@router.get("/support/session", summary="获取/创建当前用户客服会话")
def support_session(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return chat_service.get_session(user, db)


@router.post("/support/message", summary="用户发送消息")
def support_message(payload: dict = Body(...), user: User | None = Depends(current_user),
                    db: Session = Depends(get_db)):
    return chat_service.user_send(user, payload.get("content", ""), db)


@router.post("/support/switch-human", summary="转接人工客服")
def support_switch_human(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return chat_service.switch_human(user, db)


@router.post("/support/close", summary="用户结束会话")
def support_close(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return chat_service.user_close(user, db)


@router.post("/support/rate", summary="用户提交评分")
def support_rate(payload: dict = Body(...), user: User | None = Depends(current_user),
                 db: Session = Depends(get_db)):
    return chat_service.user_rate(user, payload.get("score"), payload.get("comment", ""), db)


@router.get("/support/unread", summary="用户未读回复数")
def support_unread(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return chat_service.user_unread(user, db)


# ==================== 管理端通知 ====================
@router.get("/admin/notices", summary="通知列表")
def admin_notices(db: Session = Depends(get_db)):
    return notice_service.list_notices(db)


@router.get("/admin/notices/unread", summary="通知未读数")
def admin_notices_unread(db: Session = Depends(get_db)):
    return notice_service.unread_count(db)


@router.post("/admin/notices/read", summary="全部标记已读")
def admin_notices_read(db: Session = Depends(get_db)):
    return notice_service.mark_all_read(db)


@router.post("/admin/notices/read/{notice_id}", summary="单条标记已读")
def admin_notice_read_one(notice_id: int, db: Session = Depends(get_db)):
    return notice_service.mark_read(notice_id, db)


# ==================== 管理端客服 ====================
@router.get("/support/admin/sessions", summary="客服会话列表")
def admin_sessions(db: Session = Depends(get_db)):
    return chat_service.admin_sessions(db)


@router.get("/support/admin/session/{session_id}/messages", summary="会话消息")
def admin_session_messages(session_id: int, db: Session = Depends(get_db)):
    return chat_service.admin_messages(session_id, db)


@router.post("/support/admin/reply", summary="管理员回复")
def admin_reply(payload: dict = Body(...), db: Session = Depends(get_db)):
    return chat_service.admin_reply(payload.get("sessionId"), payload.get("content", ""), db)


@router.post("/support/admin/close/{session_id}", summary="管理员结束会话")
def admin_close(session_id: int, db: Session = Depends(get_db)):
    return chat_service.admin_close(session_id, db)
