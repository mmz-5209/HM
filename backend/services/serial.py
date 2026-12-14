"""ORM -> 前端字典。字段名与 Vue 页面里用到的字段严格对齐，前端不用再改名。"""
from datetime import datetime

ORDER_STATUS_TO_INT = {"pending": 0, "charging": 1, "done": 2, "cancel": 3}
ORDER_STATUS_TEXT = {0: "待核销", 1: "充电中", 2: "已完成", 3: "已取消"}
PILE_STATUS_TEXT = {0: "空闲", 1: "充电中", 2: "故障", 3: "离线", 4: "已预约"}


def fmt_dt(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S") if dt else None


def order_no(order):
    """订单号：ORD + 下单日期 + 主键，稳定且便于核对"""
    if not order.create_time:
        return f"ORD{order.id:06d}"
    return f"ORD{order.create_time:%Y%m%d}{order.id:03d}"


def serialize_order(order, pile=None, station=None, user=None):
    status_int = ORDER_STATUS_TO_INT.get(order.status, 0)
    # 已完成按实际费用展示，其余按预支付展示
    amount = order.real_cost if status_int == 2 else order.pre_pay
    return {
        "id": order.id,
        "orderNo": order_no(order),
        "userId": order.user_id,
        "userPhone": user.phone if user else "",
        "userName": (user.nickname or user.username) if user else "",
        "stationId": station.id if station else None,
        "stationName": station.name if station else "",
        "pileId": order.pile_id,
        "pileNo": pile.device_no if pile else "",
        "pileType": pile.pile_type if pile else "",
        "password": order.pwd,
        "expectArriveTime": fmt_dt(order.expect_arrive),
        "expectLeaveTime": fmt_dt(order.expect_leave),
        "actualArriveTime": fmt_dt(order.actual_arrive),
        "actualLeaveTime": fmt_dt(order.actual_leave),
        "durationHours": round((order.expect_leave - order.expect_arrive).total_seconds() / 3600, 1)
        if order.expect_leave and order.expect_arrive else 0,
        "prePayAmount": round(order.pre_pay or 0, 2),
        "actualChargeFee": round(order.real_cost or 0, 2),
        "refundAmount": round(order.refund or 0, 2),
        "amount": round(amount or 0, 2),
        "status": status_int,
        "statusText": ORDER_STATUS_TEXT.get(status_int, "待核销"),
        "statusRaw": order.status,
        "endType": order.end_type,
        "createTime": fmt_dt(order.create_time),
    }


def serialize_station(station, piles=None, reserved_ids=None, active_status=None):
    """站点卡片：把桩位聚合成前端要的总数、空闲数、已预约数、桩型、单价"""
    piles = piles or []
    reserved_ids = reserved_ids or set()
    active_status = active_status or {}
    def _st(p):
        return active_status.get(p.id, p.status)
    total = len(piles)
    free = len([p for p in piles if _st(p) == 0 and p.id not in reserved_ids])
    reserved = len([p for p in piles if _st(p) == 4 or p.id in reserved_ids])
    # 站点主桩型：有快充就按快充展示
    types = [p.pile_type for p in piles if p.pile_type]
    main_type = "快充" if "快充" in types else (types[0] if types else "快充")
    price = round(sum([p.price or 0 for p in piles]) / total, 2) if total else 0.0
    power = round(sum([p.power or 0 for p in piles]) / total, 1) if total else 0.0
    return {
        "id": station.id,
        "name": station.name,
        "address": station.address,
        "lng": station.lng,
        "lat": station.lat,
        "openTime": station.open_time,
        "status": station.status,
        "type": main_type,
        "price": price,
        "power": power,
        "totalPiles": total,
        "freePiles": free,
        "reservedPiles": reserved,
        "freeRate": round(free / total * 100) if total else 0,
    }


def serialize_pile(pile, status=None):
    status = pile.status if status is None else status
    return {
        "id": pile.id,
        "stationId": pile.station_id,
        "deviceNo": pile.device_no,
        "pileType": pile.pile_type,
        "power": pile.power,
        "price": pile.price,
        "status": status,
        "statusText": PILE_STATUS_TEXT.get(status, "空闲"),
        "reservable": status == 0,
    }


def serialize_user(user):
    return {
        "id": user.id,
        "phone": user.phone,
        "username": user.username,
        "nickname": user.nickname,
        "avatar": user.avatar,
        "balance": round(user.balance or 0, 2),
        "carbonPoints": user.carbon_points or 0,
        "status": user.status,
        "createTime": fmt_dt(user.create_time),
    }


def serialize_fault(ticket, user=None, pile=None, station=None):
    """故障工单：前端展示站点名、桩位号、上报人手机号"""
    return {
        "id": ticket.id,
        "ticketNo": f"GD{ticket.create_time:%Y%m%d}{ticket.id:03d}" if ticket.create_time else f"GD{ticket.id:03d}",
        "stationName": station.name if station else "",
        "pileNo": pile.device_no if pile else "",
        "type": getattr(ticket, "type", None) or "设备故障",
        "desc": ticket.desc,
        "imgUrl": ticket.img_url,
        "reportUser": user.phone if user else "",
        "reportTime": fmt_dt(ticket.create_time),
        "status": ticket.status,
        "statusText": {"pending": "待处理", "processing": "处理中", "done": "已完成"}.get(ticket.status, "待处理"),
    }
