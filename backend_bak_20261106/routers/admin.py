from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.admin import Admin
from models.user import User
from models.order import Order
from models.station import Station
from models.fault import FaultTicket
from models.rule_config import RuleConfig
from pydantic import BaseModel

router = APIRouter()


class AdminLoginReq(BaseModel):
    username: str
    password: str


# 管理员登录
@router.post("/login")
def admin_login(req: AdminLoginReq, db: Session = Depends(get_db)):
    admin = db.query(Admin).filter(
        Admin.username == req.username,
        Admin.password == req.password
    ).first()
    if not admin:
        raise HTTPException(400, "账号或密码错误")
    return {"code": 200, "msg": "登录成功", "role": "admin"}


# 用户管理列表
@router.get("/user/list")
def admin_user_list(keyword: str = None, db: Session = Depends(get_db)):
    query = db.query(User)
    if keyword:
        query = query.filter(User.phone.contains(keyword) | User.username.contains(keyword))
    users = query.all()
    return {"code": 200, "data": [{
        "id": u.id,
        "username": u.username,
        "phone": u.phone,
        "balance": float(u.balance),
        "carbonPoints": u.carbon_points,
        "registerTime": u.create_time.strftime("%Y-%m-%d %H:%M"),
        "status": u.status
    } for u in users]}


# 订单管理列表
@router.get("/order/list")
def admin_order_list(status: int = None, db: Session = Depends(get_db)):
    query = db.query(Order)
    if status is not None:
        query = query.filter(Order.status == status)
    orders = query.order_by(Order.create_time.desc()).all()
    status_map = {0: "待核销", 1: "充电中", 2: "已完成", 3: "已取消"}
    return {"code": 200, "data": [{
        "id": o.id,
        "orderNo": o.order_no,
        "stationName": o.station_name,
        "pileNo": o.pile_no,
        "prePayAmount": float(o.pre_pay_amount),
        "actualChargeFee": float(o.actual_charge_fee) if o.actual_charge_fee else 0,
        "status": o.status,
        "statusText": status_map[o.status],
        "createTime": o.create_time.strftime("%Y-%m-%d %H:%M")
    } for o in orders]}


# 工单处理
@router.put("/fault/handle/{ticket_id}")
def handle_fault(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(FaultTicket).filter(FaultTicket.id == ticket_id).first()
    ticket.status = 2
    db.commit()
    return {"code": 200, "msg": "工单已处理完成"}


# 规则配置读取
@router.get("/rule")
def get_rule(db: Session = Depends(get_db)):
    rule = db.query(RuleConfig).first()
    if not rule:
        rule = RuleConfig()
        db.add(rule)
        db.commit()
        db.refresh(rule)
    return {"code": 200, "data": {
        "arriveBuffer": rule.arrive_buffer,
        "arriveTimeout": rule.arrive_timeout,
        "leaveBuffer": rule.leave_buffer,
        "minChargeDuration": rule.min_charge_duration,
        "overtimeFee": float(rule.overtime_fee),
        "cancelPenalty": rule.cancel_penalty
    }}


# 规则配置保存
@router.put("/rule")
def save_rule(req: dict, db: Session = Depends(get_db)):
    rule = db.query(RuleConfig).first()
    if not rule:
        rule = RuleConfig()
        db.add(rule)

    for k, v in req.items():
        if hasattr(rule, k):
            setattr(rule, k, v)
    db.commit()
    return {"code": 200, "msg": "保存成功"}
