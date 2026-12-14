"""预约/核销/结束/取消 的核心业务。

状态约定（数据库存字符串，接口转成 0-3）：
pending 待核销 / charging 充电中 / done 已完成 / cancel 已取消
"""
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from models.order import Order
from models.pile import Pile
from models.station import Station
from models.user import User
from models.rule_config import RuleConfig
from utils.password_util import generate_6pwd
from utils.response import ok, fail
from services import notice_service
from services import user_notice_service
from services.serial import serialize_order, ORDER_STATUS_TO_INT
from services.allocate_service import allocate_pile


def _pile_and_station(order: Order, db: Session):
    pile = db.query(Pile).filter(Pile.id == order.pile_id).first()
    station = db.query(Station).filter(Station.id == pile.station_id).first() if pile else None
    return pile, station


def _order_user(order: Order, db: Session):
    return db.query(User).filter(User.id == order.user_id).first()


# 占位费最长计费时长（分钟）：超时挂桩最多按此时长收占位费，避免长期未离场滚出天价账单
OCCUPY_MAX_MINUTES = 120


def to_dict(order: Order, db: Session):
    pile, station = _pile_and_station(order, db)
    user = _order_user(order, db)
    return serialize_order(order, pile, station, user)


def _make_pwd(db: Session) -> str:
    """保证 6 位密码在库里唯一"""
    for _ in range(50):
        pwd = generate_6pwd()
        if not db.query(Order).filter(Order.pwd == pwd).first():
            return pwd
    return generate_6pwd()


def create_order(user: User, req, db: Session):
    """创建预约：按站点+时间段分配桩位，预支付 = 功率 × 时长 × 单价"""
    if not user:
        return fail("请先登录", 401)
    if user.balance is None:
        user.balance = 0.0

    station = db.query(Station).filter(Station.id == req.stationId).first()
    if not station:
        return fail("充电站不存在")
    if station.status != 1:
        return fail("该站点已下线")

    hours = float(req.durationHours or 1)
    if hours <= 0 or hours > 12:
        return fail("充电时长需在 0-12 小时之间")

    expect_arrive = req.expectArrive
    expect_leave = expect_arrive + timedelta(hours=hours)
    now = datetime.now()
    if expect_arrive < now - timedelta(minutes=5):
        return fail("预约时间不能早于当前时间")

    # 1) 指定桩位就用指定的，否则按桩型智能分配
    pile = None
    if req.pileId:
        pile = db.query(Pile).filter(Pile.id == req.pileId, Pile.station_id == station.id).first()
        # 硬件不可用（充电中/故障/离线）的桩不能作为指定桩
        if pile and pile.status in (1, 2, 3):
            pile = None
    if not pile:
        port_type = req.portType
        if not port_type:
            station_piles = db.query(Pile).filter(Pile.station_id == station.id).all()
            types = [p.pile_type for p in station_piles]
            port_type = "快充" if "快充" in types else (types[0] if types else "快充")
        pile = allocate_pile(station.id, port_type, expect_arrive, expect_leave, db)

    # 指定桩位再做一次时段冲突校验：与他人进行中订单重叠则回退智能分配
    if pile and req.pileId:
        conflict = db.query(Order).filter(
            Order.pile_id == pile.id,
            Order.status.in_(["pending", "charging"]),
            Order.expect_arrive < expect_leave,
            Order.expect_leave > expect_arrive,
        ).first()
        if conflict:
            pile = allocate_pile(station.id, pile.pile_type, expect_arrive, expect_leave, db)

    if not pile:
        return fail("该时段没有可用桩位，请换个时间或站点")

    pre_pay = round((pile.power or 60) * hours * (pile.price or 1.2), 2)
    if (user.balance or 0) < pre_pay:
        return fail(f"账户余额不足，需支付 ￥{pre_pay}，请先充值")

    # 2) 扣款并生成订单（桩位占用按订单时间段判断，不做全局锁定）
    user.balance = round(user.balance - pre_pay, 2)
    order = Order(
        user_id=user.id,
        pile_id=pile.id,
        pwd=_make_pwd(db),
        expect_arrive=expect_arrive,
        expect_leave=expect_leave,
        pre_pay=pre_pay,
        status="pending",
        refund_status="no",
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    notice_service.create(
        db, "order", "新预约订单",
        f"用户 {user.phone} 预约了 {station.name}，预支付 ￥{pre_pay}",
        ref_id=order.id,
    )
    return ok(to_dict(order, db), "预约成功，预约密码已发送")


def list_orders(user: User, status: str | None, db: Session):
    """用户订单列表；status 可传 all/pending/charging/done/cancel"""
    if not user:
        return fail("请先登录", 401)
    q = db.query(Order).filter(Order.user_id == user.id)
    if status and status not in ("all", "全部"):
        # 前端可能传数字 0/1/2/3，也可能传英文状态
        raw = {"0": "pending", "1": "charging", "2": "done", "3": "cancel"}.get(str(status), str(status))
        if raw in ("pending", "charging", "done", "cancel"):
            q = q.filter(Order.status == raw)
    rows = q.order_by(Order.create_time.desc()).all()
    return ok([to_dict(o, db) for o in rows])


def detail(order_id: int, user: User, db: Session):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        return fail("订单不存在")
    if user and order.user_id != user.id:
        return fail("无权查看该订单", 403)
    return ok(to_dict(order, db))


def verify(pwd: str | None, order_id: int | None, db: Session):
    """核销启动充电：到达前 arrive_buffer 分钟起可核销"""
    order = None
    if order_id:
        order = db.query(Order).filter(Order.id == order_id, Order.status == "pending").first()
    if not order and pwd:
        order = db.query(Order).filter(Order.pwd == pwd, Order.status == "pending").first()
    if not order:
        return fail("密码无效或订单不存在")

    cfg = db.query(RuleConfig).first() or RuleConfig()
    earliest = order.expect_arrive - timedelta(minutes=cfg.arrive_buffer or 0)
    if datetime.now() < earliest:
        return fail(f"还未到可核销时间（可提前 {cfg.arrive_buffer} 分钟入场）")

    order.status = "charging"
    order.actual_arrive = datetime.now()
    pile = db.query(Pile).filter(Pile.id == order.pile_id).first()
    if pile:
        pile.status = 1
    db.commit()
    user_notice_service.create(db, order.user_id, "charge", "核销成功",
                               "订单已核销，开始充电", ref_id=order.id, ref_type="order")
    return ok(to_dict(order, db), "核销成功，开始充电")


def stop(order_id: int, user: User, db: Session):
    """结束充电：按实际时长结算，余额退回"""
    if not user:
        return fail("请先登录", 401)
    order = db.query(Order).filter(Order.id == order_id, Order.user_id == user.id).first()
    if not order or order.status != "charging":
        return fail("订单状态异常，无法结束")

    now = datetime.now()
    pile = db.query(Pile).filter(Pile.id == order.pile_id).first()
    real_hours = (now - order.actual_arrive).total_seconds() / 3600
    real_cost = round((pile.power or 60) * real_hours * (pile.price or 1.2), 2)
    # 至少按最低计费时长收费
    cfg = db.query(RuleConfig).first() or RuleConfig()
    min_minutes = getattr(cfg, "min_charge_duration", 0) or 0
    if real_hours * 60 < min_minutes:
        real_cost = round((pile.power or 60) * (min_minutes / 60) * (pile.price or 1.2), 2)

    refund = round(order.pre_pay - real_cost, 2)
    if refund < 0:
        refund = 0
    user.balance = round((user.balance or 0) + refund, 2)
    # 碳积分：每完成一单给 10 分
    user.carbon_points = (user.carbon_points or 0) + 10

    order.real_cost = real_cost
    order.refund = refund
    order.refund_status = "ok"
    order.status = "done"
    order.actual_leave = now
    order.end_type = "user_stop"
    if pile:
        pile.status = 0
    db.commit()
    user_notice_service.create(db, order.user_id, "settle", "充电结束",
                               f"本次充电 ￥{real_cost}，退回余额 ￥{refund}",
                               ref_id=order.id, ref_type="order")
    return ok(to_dict(order, db), f"充电结束，已退费 ￥{refund}")


def cancel(order_id: int, user: User, db: Session):
    """用户取消预约：预支付全额退回"""
    if not user:
        return fail("请先登录", 401)
    order = db.query(Order).filter(Order.id == order_id, Order.user_id == user.id).first()
    if not order:
        return fail("订单不存在")
    if order.status != "pending":
        return fail("仅待核销订单可以取消")

    refund = round(order.pre_pay or 0, 2)
    user.balance = round((user.balance or 0) + refund, 2)
    order.refund = refund
    order.refund_status = "ok"
    order.status = "cancel"
    order.end_type = "user_cancel"
    pile = db.query(Pile).filter(Pile.id == order.pile_id).first()
    if pile:
        pile.status = 0
    db.commit()
    user_notice_service.create(db, order.user_id, "refund", "预约已取消",
                               f"订单已取消，￥{refund} 已退回余额",
                               ref_id=order.id, ref_type="order")
    return ok(to_dict(order, db), "已取消预约，费用原路退回")


# ==================== 管理端 ====================

def admin_list(order_no: str | None, status: str | None, page: int, size: int, db: Session):
    q = db.query(Order)
    if status not in (None, "", "all"):
        raw = {"0": "pending", "1": "charging", "2": "done", "3": "cancel"}.get(str(status), str(status))
        if raw in ("pending", "charging", "done", "cancel"):
            q = q.filter(Order.status == raw)
    rows = q.order_by(Order.create_time.desc()).all()
    items = [to_dict(o, db) for o in rows]
    if order_no:
        items = [i for i in items if order_no in i["orderNo"] or order_no == str(i["id"])]
    total = len(items)
    start = max((page - 1) * size, 0)
    return ok({"list": items[start:start + size], "total": total, "page": page, "size": size})


def admin_verify(order_id: int | None, pwd: str | None, db: Session):
    """人工核销：不做时间校验，后台直接放行"""
    order = None
    if order_id:
        order = db.query(Order).filter(Order.id == order_id).first()
    if not order and pwd:
        order = db.query(Order).filter(Order.pwd == pwd).first()
    if not order:
        return fail("订单不存在")
    if order.status != "pending":
        return fail("仅待核销订单可执行核销")
    order.status = "charging"
    order.actual_arrive = datetime.now()
    pile = db.query(Pile).filter(Pile.id == order.pile_id).first()
    if pile:
        pile.status = 1
    db.commit()
    return ok(to_dict(order, db), "核销成功")


def admin_cancel(order_id: int, db: Session):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        return fail("订单不存在")
    if order.status not in ("pending", "charging"):
        return fail("该订单状态不可取消")
    user = db.query(User).filter(User.id == order.user_id).first()
    refund = round((order.pre_pay or 0) - (order.real_cost or 0), 2)
    if refund > 0 and user:
        user.balance = round((user.balance or 0) + refund, 2)
        order.refund = refund
        order.refund_status = "ok"
    order.status = "cancel"
    order.end_type = "admin_cancel"
    pile = db.query(Pile).filter(Pile.id == order.pile_id).first()
    if pile:
        pile.status = 0
    db.commit()
    return ok(to_dict(order, db), "订单已取消并退款")


# ==================== 定时任务 ====================

def scan_timeout_order(db: Session):
    """每分钟扫描超时订单：待核销超时自动取消并扣违约金；充电中超时加收占位费"""
    now = datetime.now()
    cfg = db.query(RuleConfig).first()
    if not cfg:
        cfg = RuleConfig()

    # 1) 待核销订单：超过预计到达 + arrive_timeout 分钟自动取消
    for o in db.query(Order).filter(Order.status == "pending").all():
        deadline = o.expect_arrive + timedelta(minutes=cfg.arrive_timeout or 0)
        if now > deadline:
            user = db.query(User).filter(User.id == o.user_id).first()
            fine = round((o.pre_pay or 0) * (cfg.cancel_rate or 0), 2)
            refund = round((o.pre_pay or 0) - fine, 2)
            if refund > 0 and user:
                user.balance = round((user.balance or 0) + refund, 2)
            o.refund = max(refund, 0)
            o.refund_status = "ok"
            o.status = "cancel"
            o.end_type = "timeout_no_arrive"
            pile = db.query(Pile).filter(Pile.id == o.pile_id).first()
            if pile:
                pile.status = 0
            db.commit()

    # 2) 充电中订单：超过预计离开 + leave_buffer 分钟，按占位费结算
    for o in db.query(Order).filter(Order.status == "charging").all():
        deadline = o.expect_leave + timedelta(minutes=cfg.leave_buffer or 0)
        if now > deadline:
            pile = db.query(Pile).filter(Pile.id == o.pile_id).first()
            user = db.query(User).filter(User.id == o.user_id).first()
            real_hours = (deadline - o.actual_arrive).total_seconds() / 3600
            occupy_min = min((now - deadline).total_seconds() / 60, OCCUPY_MAX_MINUTES)
            real_cost = round((pile.power or 60) * real_hours * (pile.price or 1.2)
                              + occupy_min * (cfg.occupy_price or 0), 2)
            refund = round((o.pre_pay or 0) - real_cost, 2)
            if refund > 0 and user:
                user.balance = round((user.balance or 0) + refund, 2)
            # 完成一单同样给 10 碳积分
            if user:
                user.carbon_points = (user.carbon_points or 0) + 10
            o.real_cost = real_cost
            o.refund = max(refund, 0)
            o.refund_status = "ok"
            o.status = "done"
            o.actual_leave = now
            o.end_type = "timeout_leave"
            if pile:
                pile.status = 0
            db.commit()
