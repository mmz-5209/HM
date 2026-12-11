from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.order import Order
from models.station import Station
from models.pile import Pile
from datetime import datetime, date, timedelta
from services import pile_service

# 路由统一挂在 /stats 前缀下，前端请求 /stats/dashboard 等
router = APIRouter(prefix="/stats", tags=["数据统计"])


def _kwh_of(order, pile):
    """按完成订单金额 ÷ 桩单价折算电量(kWh)；单价缺失则按金额/1.2 估算"""
    price = (pile.price if pile and pile.price else 1.2)
    if not price:
        price = 1.2
    return round((order.real_cost or 0) / price, 1)


@router.get("/dashboard")
def dashboard_stats(db: Session = Depends(get_db)):
    today = date.today()
    today_start = datetime.combine(today, datetime.min.time())

    # 场站统计
    total_station = db.query(Station).count()
    running_station = db.query(Station).filter(Station.status == 1).count()
    stop_station = total_station - running_station

    # 充电桩统计（桩型在 pile.pile_type 上，不在站点表）
    total_pile = db.query(Pile).count()
    fast_pile = db.query(Pile).filter(Pile.pile_type == "快充").count()
    slow_pile = total_pile - fast_pile

    # 枪状态：0空闲 1充电中 2故障 3离线 4已预约
    pile_service.sync_pile_statuses(db)
    free_pile = db.query(Pile).filter(Pile.status == 0).count()
    charging_pile = db.query(Pile).filter(Pile.status == 1).count()
    fault_pile = db.query(Pile).filter(Pile.status == 2).count()
    reserved_pile = db.query(Pile).filter(Pile.status == 4).count()

    # 今日运营
    today_orders = db.query(Order).filter(Order.create_time >= today_start).all()
    done_today = [o for o in today_orders if o.status == "done"]
    today_income = round(sum(float(o.real_cost or 0) for o in done_today), 2)
    today_kwh = round(
        sum(_kwh_of(o, db.query(Pile).filter(Pile.id == o.pile_id).first()) for o in done_today), 1
    )

    return {
        "code": 200,
        "data": {
            "station": {"total": total_station, "running": running_station, "stop": stop_station},
            "pile": {"total": total_pile, "fast": fast_pile, "slow": slow_pile},
            "gunStatus": {
                "free": free_pile, "charging": charging_pile,
                "fault": fault_pile, "reserved": reserved_pile,
            },
            "today": {"order": len(today_orders), "kwh": today_kwh, "income": today_income},
        },
    }


@router.get("/trend-7day")
def trend_7day(db: Session = Depends(get_db)):
    days, order_data, kwh_data, income_data = [], [], [], []

    for i in range(6, -1, -1):
        day = date.today() - timedelta(days=i)
        day_str = day.strftime("%m-%d")
        day_start = datetime.combine(day, datetime.min.time())
        day_end = datetime.combine(day, datetime.max.time())

        day_orders = db.query(Order).filter(
            Order.create_time >= day_start,
            Order.create_time <= day_end,
        ).all()
        done = [o for o in day_orders if o.status == "done"]
        day_kwh = round(
            sum(_kwh_of(o, db.query(Pile).filter(Pile.id == o.pile_id).first()) for o in done), 1
        )
        day_income = round(sum(float(o.real_cost or 0) for o in done), 2)

        days.append(day_str)
        order_data.append(len(day_orders))
        kwh_data.append(day_kwh)
        income_data.append(day_income)

    return {
        "code": 200,
        "data": {"days": days, "order": order_data, "kwh": kwh_data, "income": income_data},
    }


@router.get("/pile-rate")
def pile_rate(db: Session = Depends(get_db)):
    fast = db.query(Pile).filter(Pile.pile_type == "快充").count()
    slow = db.query(Pile).count() - fast
    return {
        "code": 200,
        "data": [
            {"name": "直流快充", "value": fast},
            {"name": "交流慢充", "value": slow},
        ],
    }
