from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.order import Order
from models.pile import Pile
from models.station import Station
from models.user import User
from datetime import datetime
import random

router = APIRouter()


class CreateOrderReq(BaseModel):
    station_id: int
    phone: str
    duration_hours: float = 1.0
    expect_arrive_time: str = None


# 创建预约
@router.post("/create")
def create_order(req: CreateOrderReq, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.phone == req.phone).first()
    station = db.query(Station).filter(Station.id == req.station_id).first()

    # 找空闲桩
    free_pile = db.query(Pile).filter(
        Pile.station_id == req.station_id,
        Pile.status == 0
    ).first()
    if not free_pile:
        raise HTTPException(400, "该站点暂无空闲桩位")

    # 计算预付金额
    pre_pay = round(station.price * req.duration_hours * 6, 2)  # 按功率6kW估算
    if user.balance < pre_pay:
        raise HTTPException(400, "余额不足，请先充值")

    # 扣预支付
    user.balance -= pre_pay

    # 生成订单
    order_no = f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(100, 999)}"
    password = str(random.randint(100000, 999999))

    order = Order(
        order_no=order_no,
        user_id=user.id,
        station_id=req.station_id,
        station_name=station.name,
        pile_id=free_pile.id,
        pile_no=free_pile.pile_no,
        password=password,
        expect_arrive_time=req.expect_arrive_time or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        duration_hours=req.duration_hours,
        pre_pay_amount=pre_pay,
        status=0  # 0待核销 1充电中 2已完成 3已取消
    )
    free_pile.status = 1  # 置为使用中

    db.add(order)
    db.commit()
    db.refresh(order)

    return {
        "code": 200,
        "msg": "预约成功",
        "data": {
            "orderId": order.id,
            "orderNo": order.order_no,
            "stationName": station.name,
            "pileNo": free_pile.pile_no,
            "password": password,
            "prePay": pre_pay
        }
    }


# 用户订单列表
@router.get("/list")
def get_order_list(phone: str, status: int = None, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.phone == phone).first()
    query = db.query(Order).filter(Order.user_id == user.id)
    if status is not None:
        query = query.filter(Order.status == status)

    orders = query.order_by(Order.create_time.desc()).all()
    status_map = {0: "待核销", 1: "充电中", 2: "已完成", 3: "已取消"}

    return {
        "code": 200,
        "data": [{
            "id": o.id,
            "orderNo": o.order_no,
            "stationName": o.station_name,
            "pileNo": o.pile_no,
            "password": o.password,
            "expectArriveTime": o.expect_arrive_time,
            "prePayAmount": float(o.pre_pay_amount),
            "actualChargeFee": float(o.actual_charge_fee) if o.actual_charge_fee else 0,
            "refundAmount": float(o.refund_amount) if o.refund_amount else 0,
            "status": o.status,
            "statusText": status_map[o.status]
        } for o in orders]
    }


# 核销订单
@router.post("/verify/{order_id}")
def verify_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if order.status != 0:
        raise HTTPException(400, "订单状态异常")
    order.status = 1
    order.start_time = datetime.now()
    db.commit()
    return {"code": 200, "msg": "核销成功，开始充电"}


# 结束充电
@router.post("/finish/{order_id}")
def finish_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    user = db.query(User).filter(User.id == order.user_id).first()
    pile = db.query(Pile).filter(Pile.id == order.pile_id).first()

    if order.status != 1:
        raise HTTPException(400, "订单未在充电中")

    # 模拟实际时长30分钟
    actual_minutes = 30
    station = db.query(Station).filter(Station.id == order.station_id).first()
    actual_fee = round(station.price * 6 * (actual_minutes / 60), 2)

    # 退款
    refund = round(order.pre_pay_amount - actual_fee, 2)
    user.balance += refund
    user.carbon_points += 10  # 加积分

    order.actual_charge_fee = actual_fee
    order.refund_amount = refund
    order.end_time = datetime.now()
    order.status = 2
    pile.status = 0  # 桩复位

    db.commit()
    return {"code": 200, "msg": "充电结束", "data": {"actualFee": actual_fee, "refund": refund}}


# 取消订单
@router.post("/cancel/{order_id}")
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if order.status not in [0, 1]:
        raise HTTPException(400, "该状态无法取消")

    user = db.query(User).filter(User.id == order.user_id).first()
    pile = db.query(Pile).filter(Pile.id == order.pile_id).first()

    # 全额退款
    user.balance += order.pre_pay_amount
    order.refund_amount = order.pre_pay_amount
    order.status = 3
    pile.status = 0

    db.commit()
    return {"code": 200, "msg": "取消成功，已全额退款"}
