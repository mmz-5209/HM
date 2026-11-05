from sqlalchemy.orm import Session
from models.order import Order
from models.pile import Pile
from models.user import User
from models.rule_config import RuleConfig
from utils.password_util import generate_6pwd
from utils.payment import pay_money, refund_money
from datetime import datetime, timedelta

def create_order(user_id:int, pile_id:int, expect_arrive:datetime, expect_leave:datetime, db:Session):
    # 校验冲突
    conflict = db.query(Order).filter(
        Order.pile_id == pile_id,
        Order.status.in_(["pending","charging"]),
        Order.expect_arrive < expect_leave,
        Order.expect_leave > expect_arrive
    ).first()
    if conflict:
        return {"code":400,"msg":"该时段桩位已被预约"}
    pile = db.query(Pile).get(pile_id)
    dur_hour = (expect_leave - expect_arrive).total_seconds()/3600
    pre_pay = dur_hour * pile.price
    pwd = generate_6pwd()
    order = Order(
        user_id=user_id,
        pile_id=pile_id,
        pwd=pwd,
        expect_arrive=expect_arrive,
        expect_leave=expect_leave,
        pre_pay=pre_pay
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    pay_money(user_id, pre_pay)
    return {"code":200,"msg":"预约成功","data":{"order_id":order.id,"pwd":pwd,"pre_pay":pre_pay}}

def verify_order(pwd:str, db:Session):
    order = db.query(Order).filter(Order.pwd == pwd, Order.status == "pending").first()
    if not order:
        return {"code":400,"msg":"密码无效或订单不存在"}
    now = datetime.now()
    cfg = db.query(RuleConfig).first()
    if not cfg:
        cfg = RuleConfig()
    # 到达前15分钟才能核销
    earliest = order.expect_arrive - timedelta(minutes=cfg.arrive_buffer)
    if now < earliest:
        return {"code":400,"msg":"还未到可核销时间"}
    order.status = "charging"
    order.actual_arrive = now
    db.commit()
    return {"code":200,"msg":"核销成功，开始充电"}

def stop_order(order_id:int, db:Session):
    order = db.query(Order).get(order_id)
    if not order or order.status != "charging":
        return {"code":400,"msg":"订单状态异常"}
    now = datetime.now()
    pile = db.query(Pile).get(order.pile_id)
    real_hour = (now - order.actual_arrive).total_seconds() / 3600
    real_cost = real_hour * pile.price
    refund = order.pre_pay - real_cost
    if refund>0:
        refund_money(order.user_id, refund)
    order.real_cost = real_cost
    order.refund = refund
    order.refund_status = "ok"
    order.status = "done"
    order.actual_leave = now
    order.end_type = "user_stop"
    db.commit()
    return {"code":200,"msg":"充电结束，已退费","data":{"real_cost":real_cost,"refund":refund}}

def scan_timeout_order(db:Session):
    """定时任务：每分钟扫描超时订单"""
    now = datetime.now()
    cfg = db.query(RuleConfig).first()
    if not cfg:
        cfg = RuleConfig()
    # 1. 待核销订单：超过预计到达+10分钟自动取消
    pending_list = db.query(Order).filter(Order.status == "pending").all()
    for o in pending_list:
        deadline = o.expect_arrive + timedelta(minutes=cfg.arrive_timeout)
        if now > deadline:
            o.status = "cancel"
            o.end_type = "timeout_no_arrive"
            # 扣违约金
            fine = o.pre_pay * cfg.cancel_rate
            refund = o.pre_pay - fine
            if refund>0:
                refund_money(o.user_id, refund)
            o.refund = refund
            o.refund_status = "ok"
            db.commit()
    # 2.充电中订单：超过预计离开+10分钟，加收占位费
    charging_list = db.query(Order).filter(Order.status == "charging").all()
    for o in charging_list:
        deadline = o.expect_leave + timedelta(minutes=cfg.leave_buffer)
        if now>deadline:
            pile = db.query(Pile).get(o.pile_id)
            real_hour = (deadline - o.actual_arrive).total_seconds()/3600
            occupy_min = (now - deadline).total_seconds()/60
            real_cost = real_hour * pile.price + occupy_min * cfg.occupy_price
            refund = o.pre_pay - real_cost
            if refund>0:
                refund_money(o.user_id, refund)
            o.real_cost = real_cost
            o.refund = refund
            o.refund_status = "ok"
            o.status = "done"
            o.actual_leave = now
            o.end_type = "timeout_leave"
            db.commit()
