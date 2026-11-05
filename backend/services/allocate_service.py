# 桩位智能分配算法
from sqlalchemy.orm import Session
from models.pile import Pile
from models.order import Order
from datetime import datetime

def allocate_pile(station_id:int, port_type:str, start:datetime, end:datetime, db:Session):
    # 查出该站点适配的空闲桩
    piles = db.query(Pile).filter(Pile.station_id == station_id, Pile.pile_type == port_type).all()
    for p in piles:
        # 校验时间冲突
        conflict = db.query(Order).filter(
            Order.pile_id == p.id,
            Order.status.in_(["pending","charging"]),
            Order.expect_arrive < end,
            Order.expect_leave > start
        ).first()
        if not conflict:
            return p
    return None
