"""桩位状态：空闲 / 充电中 / 故障 / 离线 / 已预约。

预约成功后桩位立即置为 4（已预约），所有用户都能在站点列表、桩位列表、
预约页看到同一状态；核销转 1（充电中），结束/取消/超时后释放为 0（空闲）。
"""
from datetime import datetime
from sqlalchemy.orm import Session

from models.pile import Pile
from models.order import Order

PILE_STATUS_FREE = 0
PILE_STATUS_CHARGING = 1
PILE_STATUS_FAULT = 2
PILE_STATUS_OFFLINE = 3
PILE_STATUS_RESERVED = 4

ACTIVE_ORDER_STATUS = ("pending", "charging")


def get_pile_by_id(pile_id: int, db: Session):
    return db.query(Pile).filter(Pile.id == pile_id).first()


def reserved_pile_ids(db: Session, station_id: int | None = None):
    """当前被有效预约锁定的桩位 ID 集合（待核销的订单视为占用）。"""
    q = db.query(Order.pile_id).filter(Order.status.in_(ACTIVE_ORDER_STATUS))
    if station_id:
        q = q.filter(Order.pile_id.in_(
            db.query(Pile.id).filter(Pile.station_id == station_id)
        ))
    return {row[0] for row in q.all() if row[0] is not None}


def active_order_of_pile(pile_id: int, db: Session, exclude_order_id: int | None = None):
    """查询仍在使用/锁定该桩位的订单。"""
    q = db.query(Order).filter(
        Order.pile_id == pile_id,
        Order.status.in_(ACTIVE_ORDER_STATUS),
    )
    if exclude_order_id:
        q = q.filter(Order.id != exclude_order_id)
    return q.order_by(Order.id.desc()).first()


def sync_pile_statuses(db: Session, station_id: int | None = None):
    """按有效订单对齐桩位状态，修复超时未扫描、遗留下来的脏状态。

    只在状态确实不一致时提交，避免每次列表查询都产生写操作。
    """
    q = db.query(Pile)
    if station_id:
        q = q.filter(Pile.station_id == station_id)
    piles = q.all()
    if not piles:
        return False

    reserved_ids = reserved_pile_ids(db, station_id)
    changed = False
    for pile in piles:
        active = active_order_of_pile(pile.id, db)
        if active and active.status == "charging" and pile.status in (
            PILE_STATUS_FREE, PILE_STATUS_RESERVED
        ):
            pile.status = PILE_STATUS_CHARGING
            changed = True
        elif active and active.status == "pending" and pile.status in (
            PILE_STATUS_FREE, PILE_STATUS_CHARGING
        ):
            pile.status = PILE_STATUS_RESERVED
            changed = True
        elif not active and pile.status in (PILE_STATUS_RESERVED, PILE_STATUS_CHARGING):
            # 故障/离线是人工设置的状态，不在这里覆盖；只有预约/充电占用才自动释放
            pile.status = PILE_STATUS_FREE
            changed = True
        elif pile.id in reserved_ids and pile.status == PILE_STATUS_FREE:
            pile.status = PILE_STATUS_RESERVED
            changed = True

    if changed:
        db.commit()
    return changed


def mark_reserved(pile_id: int, db: Session):
    """下单成功后锁定桩位。"""
    pile = get_pile_by_id(pile_id, db)
    if pile and pile.status == PILE_STATUS_FREE:
        pile.status = PILE_STATUS_RESERVED


def mark_charging(pile_id: int, db: Session):
    """核销后切换为充电中。"""
    pile = get_pile_by_id(pile_id, db)
    if pile:
        pile.status = PILE_STATUS_CHARGING


def release_pile(pile_id: int, db: Session, exclude_order_id: int | None = None):
    """订单结束/取消后释放桩位；仍有其他有效订单时保持占用。"""
    if active_order_of_pile(pile_id, db, exclude_order_id):
        return
    pile = get_pile_by_id(pile_id, db)
    if pile and pile.status in (
        PILE_STATUS_FREE, PILE_STATUS_CHARGING, PILE_STATUS_RESERVED
    ):
        pile.status = PILE_STATUS_FREE


def pile_available(pile, db: Session, start: datetime, end: datetime, exclude_order_id=None):
    """指定桩位是否可预约：状态可用且时段不与其他有效订单重叠。"""
    if not pile or pile.status in (
        PILE_STATUS_CHARGING, PILE_STATUS_FAULT, PILE_STATUS_OFFLINE, PILE_STATUS_RESERVED
    ):
        return False
    q = db.query(Order).filter(
        Order.pile_id == pile.id,
        Order.status.in_(ACTIVE_ORDER_STATUS),
        Order.expect_arrive < end,
        Order.expect_leave > start,
    )
    if exclude_order_id:
        q = q.filter(Order.id != exclude_order_id)
    return q.first() is None
