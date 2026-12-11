"""管理端统计：数据看板、财务流水、规则配置、系统设置"""
from datetime import datetime, date, timedelta
from sqlalchemy import func
from sqlalchemy.orm import Session

from models.user import User
from models.pile import Pile
from models.order import Order
from models.fault import FaultTicket
from models.recharge import RechargeRecord
from models.rule_config import RuleConfig
from models.system_config import SystemConfig
from models.station import Station

from utils.response import ok, fail
from services.serial import serialize_order, serialize_fault, fmt_dt


def _sum_income(rows):
    return round(sum([o.real_cost or 0 for o in rows]), 2)


def dashboard(db: Session):
    today = date.today()
    user_count = db.query(func.count(User.id)).scalar() or 0
    # 在线桩位：排除离线(3)
    online_pile = db.query(func.count(Pile.id)).filter(Pile.status != 3).scalar() or 0
    total_pile = db.query(func.count(Pile.id)).scalar() or 0

    today_orders = db.query(Order).filter(func.date(Order.create_time) == today).all()
    done_today = [o for o in today_orders if o.status == "done"]
    today_income = _sum_income(done_today)

    # 近 7 日趋势，前端后续接 ECharts 折线图直接可用
    trend = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        rows = db.query(Order).filter(func.date(Order.create_time) == d).all()
        trend.append({
            "date": d.strftime("%m-%d"),
            "orders": len(rows),
            "income": _sum_income([o for o in rows if o.status == "done"]),
        })

    # 最新订单（前端表格列：orderNo / stationName / userPhone / amount / status）
    recent = []
    for o in db.query(Order).order_by(Order.create_time.desc()).limit(5).all():
        pile = db.query(Pile).filter(Pile.id == o.pile_id).first()
        station = db.query(Station).filter(Station.id == pile.station_id).first() if pile else None
        user = db.query(User).filter(User.id == o.user_id).first()
        item = serialize_order(o, pile, station, user)
        item["userPhone"] = user.phone if user else ""
        recent.append(item)

    # 待处理工单
    pending = []
    for t in db.query(FaultTicket).filter(FaultTicket.status.in_(["pending", "processing"])) \
            .order_by(FaultTicket.create_time.desc()).limit(5).all():
        user = db.query(User).filter(User.id == t.user_id).first()
        pile = db.query(Pile).filter(Pile.id == t.pile_id).first() if t.pile_id else None
        station = db.query(Station).filter(Station.id == pile.station_id).first() if pile else None
        pending.append(serialize_fault(t, user, pile, station))

    return ok({
        "userCount": user_count,
        "onlinePile": online_pile,
        "totalPile": total_pile,
        "onlineRate": round(online_pile / total_pile * 100) if total_pile else 0,
        "todayOrder": len(today_orders),
        "todayIncome": today_income,
        "trend": trend,
        "recentOrders": recent,
        "pendingFaults": pending,
    })


def finance_overview(db: Session):
    today = date.today()
    all_done = db.query(Order).filter(Order.status == "done").all()
    total_income = _sum_income(all_done)

    month_start = date(today.year, today.month, 1)
    month_done = [o for o in all_done if o.create_time and o.create_time.date() >= month_start]
    month_income = _sum_income(month_done)

    recharges = db.query(RechargeRecord).filter(RechargeRecord.status == "ok").all()
    total_recharge = round(sum([r.amount or 0 for r in recharges]), 2)
    today_recharge = [r for r in recharges if r.create_time and r.create_time.date() == today]

    # 充电订单流水
    order_flow = []
    for o in db.query(Order).order_by(Order.create_time.desc()).limit(20).all():
        pile = db.query(Pile).filter(Pile.id == o.pile_id).first()
        station = db.query(Station).filter(Station.id == pile.station_id).first() if pile else None
        user = db.query(User).filter(User.id == o.user_id).first()
        item = serialize_order(o, pile, station, user)
        item["userPhone"] = user.phone if user else ""
        item["payStatus"] = "已支付" if o.status in ("pending", "charging", "done") else "已退款"
        order_flow.append(item)

    # 用户充值流水
    recharge_flow = []
    for r in db.query(RechargeRecord).order_by(RechargeRecord.create_time.desc()).limit(20).all():
        user = db.query(User).filter(User.id == r.user_id).first()
        recharge_flow.append({
            "id": r.id,
            "flowNo": f"CZ{r.create_time:%Y%m%d}{r.id:03d}" if r.create_time else f"CZ{r.id:03d}",
            "userPhone": user.phone if user else "",
            "amount": round(r.amount or 0, 2),
            "payType": r.pay_type,
            "time": fmt_dt(r.create_time),
            "status": r.status,
        })

    return ok({
        "totalIncome": total_income,
        "monthIncome": month_income,
        "totalRecharge": total_recharge,
        "todayRechargeCount": len(today_recharge),
        "todayRechargeAmount": round(sum([r.amount or 0 for r in today_recharge]), 2),
        "orderFlow": order_flow,
        "rechargeFlow": recharge_flow,
    })


# ==================== 规则配置 ====================
def _rule_dict(cfg: RuleConfig):
    return {
        "arriveBuffer": cfg.arrive_buffer,
        "arriveTimeout": cfg.arrive_timeout,
        "leaveBuffer": cfg.leave_buffer,
        "minChargeDuration": cfg.min_charge_duration,
        "overtimeFee": cfg.occupy_price,
        "refundEnable": bool(cfg.refund_enable),
        "cancelPenalty": int(round((cfg.cancel_rate or 0) * 100)),
    }


def get_rule(db: Session):
    cfg = db.query(RuleConfig).first()
    if not cfg:
        cfg = RuleConfig()
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    return ok(_rule_dict(cfg))


def update_rule(payload: dict, db: Session):
    cfg = db.query(RuleConfig).first()
    if not cfg:
        cfg = RuleConfig()
        db.add(cfg)
        db.commit()
        db.refresh(cfg)

    mapping = {
        "arriveBuffer": ("arrive_buffer", int),
        "arriveTimeout": ("arrive_timeout", int),
        "leaveBuffer": ("leave_buffer", int),
        "minChargeDuration": ("min_charge_duration", int),
        "overtimeFee": ("occupy_price", float),
    }
    for key, (attr, caster) in mapping.items():
        if key in payload and payload[key] is not None:
            setattr(cfg, attr, caster(payload[key]))
    if "cancelPenalty" in payload and payload["cancelPenalty"] is not None:
        cfg.cancel_rate = round(float(payload["cancelPenalty"]) / 100, 4)
    if "refundEnable" in payload:
        cfg.refund_enable = 1 if payload["refundEnable"] else 0
    db.commit()
    return ok(_rule_dict(cfg), "规则保存成功，实时生效")


# ==================== 系统设置 ====================
DEFAULT_SETTINGS = {
    "systemName": "共享充电桩预约调度系统",
    "servicePhone": "400-123-4567",
    "defaultPrice": "1.2",
    "timeoutMinute": "30",
    "enableRegister": "1",
    "orderNotice": "1",
    "faultNotice": "1",
    "balanceNotice": "1",
}


def _settings_dict(db: Session):
    rows = db.query(SystemConfig).all()
    stored = {r.key: r.value for r in rows}
    data = dict(DEFAULT_SETTINGS)
    data.update(stored)
    # 布尔开关统一转成 true/false，前端 el-switch 直接用
    for k in ("enableRegister", "orderNotice", "faultNotice", "balanceNotice"):
        data[k] = str(data.get(k, "1")) in ("1", "true", "True")
    data["defaultPrice"] = float(data.get("defaultPrice", 1.2))
    data["timeoutMinute"] = int(data.get("timeoutMinute", 30))
    return data


def get_settings(db: Session):
    return ok(_settings_dict(db))


def update_settings(payload: dict, db: Session):
    for key, value in payload.items():
        if key not in DEFAULT_SETTINGS:
            continue
        if isinstance(value, bool):
            value = "1" if value else "0"
        row = db.query(SystemConfig).filter(SystemConfig.key == key).first()
        if row:
            row.value = str(value)
        else:
            db.add(SystemConfig(key=key, value=str(value)))
    db.commit()
    return ok(_settings_dict(db), "设置已保存")
