"""桩位智能分配：优先空闲、其次功率/价格更优的桩"""
from datetime import datetime
from sqlalchemy.orm import Session
from models.pile import Pile
from models.order import Order
from services import pile_service


def allocate_pile(station_id: int, port_type: str, start: datetime, end: datetime, db: Session):
    # 先按有效订单修正状态，避免过期预约一直占用桩位
    pile_service.sync_pile_statuses(db, station_id)
    piles = db.query(Pile).filter(
        Pile.station_id == station_id,
        Pile.pile_type == port_type,
    ).order_by(Pile.status.asc(), Pile.price.asc()).all()
    if not piles:
        # 桩型没匹配到就退化为该站点任意桩
        piles = db.query(Pile).filter(Pile.station_id == station_id) \
            .order_by(Pile.status.asc(), Pile.price.asc()).all()

    for p in piles:
        # 充电中(1)/故障(2)/离线(3)/已预约(4)桩不参与自动分配
        if p.status in (1, 2, 3, 4):
            continue
        # 时间冲突校验
        conflict = db.query(Order).filter(
            Order.pile_id == p.id,
            Order.status.in_(["pending", "charging"]),
            Order.expect_arrive < end,
            Order.expect_leave > start,
        ).first()
        if not conflict:
            return p
    return None
