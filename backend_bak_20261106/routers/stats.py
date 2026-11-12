from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.order import Order
from models.pile import Pile
from datetime import datetime, date

router = APIRouter()


@router.get("/dashboard")
def dashboard_stats(db: Session = Depends(get_db)):
    today = date.today()

    user_count = db.query(User).count()
    online_piles = db.query(Pile).filter(Pile.status == 0).count()
    today_orders = db.query(Order).filter(
        Order.create_time >= datetime.combine(today, datetime.min.time())
    ).count()

    today_income = 0
    orders = db.query(Order).filter(
        Order.create_time >= datetime.combine(today, datetime.min.time()),
        Order.status == 2
    ).all()
    for o in orders:
        today_income += float(o.actual_charge_fee)

    return {
        "code": 200,
        "data": {
            "userCount": user_count,
            "onlinePile": online_piles,
            "todayOrder": today_orders,
            "todayIncome": round(today_income, 2)
        }
    }
