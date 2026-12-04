from sqlalchemy.orm import Session
from models.fault import FaultTicket
from models.pile import Pile
from models.station import Station
from models.user import User
from utils.response import ok, fail
from services.serial import serialize_fault
from services import notice_service


def submit(user: User, payload, db: Session):
    """用户提交故障报修"""
    if not user:
        return fail("请先登录", 401)
    if not payload.desc and not payload.pileId:
        return fail("请填写故障描述或选择桩位")
    pile_id = payload.pileId
    # 只给了站点时，取该站点第一个桩位作为报修对象
    if not pile_id and payload.stationId:
        pile = db.query(Pile).filter(Pile.station_id == payload.stationId).first()
        pile_id = pile.id if pile else None
    ticket = FaultTicket(
        user_id=user.id,
        pile_id=pile_id,
        type=payload.type,
        desc=payload.desc,
        img_url=payload.imgUrl,
        status="pending",
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    notice_service.create(
        db, "fault", "新故障工单",
        f"用户 {user.phone} 上报故障：{(ticket.desc or ticket.type)[:30]}",
        ref_id=ticket.id,
    )
    # 返回完整工单信息，前端要展示 ticketNo
    data = _decorate(ticket, db)
    return ok(data, "报修提交成功，我们会尽快处理")


def _decorate(ticket: FaultTicket, db: Session):
    user = db.query(User).filter(User.id == ticket.user_id).first()
    pile = db.query(Pile).filter(Pile.id == ticket.pile_id).first() if ticket.pile_id else None
    station = db.query(Station).filter(Station.id == pile.station_id).first() if pile else None
    return serialize_fault(ticket, user, pile, station)


def list_user(user: User, db: Session):
    if not user:
        return fail("请先登录", 401)
    rows = db.query(FaultTicket).filter(FaultTicket.user_id == user.id) \
        .order_by(FaultTicket.create_time.desc()).all()
    return ok([_decorate(t, db) for t in rows])


def admin_list(status: str | None, db: Session):
    q = db.query(FaultTicket)
    # 前端默认传 all，表示不过滤
    if status and status not in ("all", "ALL"):
        q = q.filter(FaultTicket.status == status)
    rows = q.order_by(FaultTicket.create_time.desc()).all()
    return ok([_decorate(t, db) for t in rows])


def admin_handle(ticket_id: int, status: str, db: Session):
    t = db.query(FaultTicket).filter(FaultTicket.id == ticket_id).first()
    if not t:
        return fail("工单不存在")
    if status not in ("pending", "processing", "done"):
        return fail("状态不合法")
    t.status = status
    # 工单完成时，桩位重新置为空闲（如果之前是故障状态）
    if status == "done" and t.pile_id:
        pile = db.query(Pile).filter(Pile.id == t.pile_id).first()
        if pile and pile.status == 2:
            pile.status = 0
    db.commit()
    return ok(_decorate(t, db), "工单状态已更新")
