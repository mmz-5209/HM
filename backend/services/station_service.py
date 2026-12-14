from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from models.station import Station
from models.pile import Pile
from models.order import Order
from utils.response import ok, fail
from services.serial import serialize_station, serialize_pile


def _parse_dt(v):
    if not v:
        return None
    try:
        return datetime.fromisoformat(str(v).replace(" ", "T"))
    except Exception:
        return None


def _conflict_pile_ids(db, station_id, start, end):
    """返回与 [start, end) 时段重叠的进行中订单占用桩 id 集合"""
    if not start or not end:
        return set()
    ids = set()
    rows = db.query(Order).filter(Order.status.in_(["pending", "charging"])).all()
    for o in rows:
        if not o.expect_arrive or not o.expect_leave:
            continue
        if o.expect_arrive < end and o.expect_leave > start:
            pile = db.query(Pile).filter(Pile.id == o.pile_id).first()
            if pile and pile.station_id == station_id:
                ids.add(o.pile_id)
    return ids


def _hw_status(pile):
    """硬件状态：历史遗留的 4（已预约）归一为空闲，占用由订单时段表达"""
    return 0 if pile.status == 4 else pile.status


def list_stations(keyword: str | None, db: Session):
    """站点列表（概览，不按具体时段）：按硬件状态统计"""
    q = db.query(Station)
    if keyword:
        q = q.filter(Station.name.like(f"%{keyword}%"))
    stations = q.order_by(Station.id.asc()).all()
    data = []
    for s in stations:
        piles = db.query(Pile).filter(Pile.station_id == s.id).all()
        hw_map = {p.id: _hw_status(p) for p in piles}
        data.append(serialize_station(s, piles, active_status=hw_map))
    return ok(data)


def station_detail(station_id: int, db: Session, expect_arrive: str | None = None, duration_hours: float = 1):
    s = db.query(Station).filter(Station.id == station_id).first()
    if not s:
        return fail("充电站不存在")
    piles = db.query(Pile).filter(Pile.station_id == s.id).all()

    # 解析所选预约时段；传了时段才做时段冲突判断，否则按硬件状态展示
    start = _parse_dt(expect_arrive)
    end = start + timedelta(hours=float(duration_hours or 1)) if start else None
    conflict = _conflict_pile_ids(db, s.id, start, end)

    active = {}
    for p in piles:
        hw = _hw_status(p)
        if hw in (1, 2, 3):
            active[p.id] = hw  # 充电中/故障/离线，硬件不可用
        elif p.id in conflict:
            active[p.id] = 4   # 该时段与他人订单冲突
        else:
            active[p.id] = 0  # 该时段空闲可约
    data = serialize_station(s, piles, active_status=active)
    data["piles"] = [serialize_pile(p, status=active.get(p.id, p.status)) for p in piles]
    return ok(data)


def create_station(payload, db: Session):
    if not payload.name or not payload.address:
        return fail("站点名称和地址不能为空")
    s = Station(
        name=payload.name,
        address=payload.address,
        lng=payload.lng,
        lat=payload.lat,
        open_time=payload.openTime or "00:00-24:00",
        status=1,
    )
    db.add(s)
    db.commit()
    db.refresh(s)

    # 批量创建桩位（设备编号用站点ID做前缀，保证全局唯一）
    created = 0
    fast_n = payload.fastCount or 0
    slow_n = payload.slowCount or 0
    for i in range(fast_n):
        p = Pile(
            station_id=s.id,
            device_no=f"S{s.id}F{i+1:02d}",
            pile_type="快充",
            power=payload.fastPower or 60.0,
            price=payload.fastPrice or 1.2,
            status=0,
        )
        db.add(p)
        created += 1
    for i in range(slow_n):
        p = Pile(
            station_id=s.id,
            device_no=f"S{s.id}S{i+1:02d}",
            pile_type="慢充",
            power=payload.slowPower or 7.0,
            price=payload.slowPrice or 1.0,
            status=0,
        )
        db.add(p)
        created += 1
    db.commit()
    return ok({"id": s.id, "piles": created}, "站点创建成功")


def update_station(station_id: int, payload, db: Session):
    s = db.query(Station).filter(Station.id == station_id).first()
    if not s:
        return fail("充电站不存在")
    s.name = payload.name
    s.address = payload.address
    s.lng = payload.lng
    s.lat = payload.lat
    if payload.openTime:
        s.open_time = payload.openTime
    db.commit()
    return ok(None, "站点已更新")


def toggle_station(station_id: int, status: int, db: Session):
    s = db.query(Station).filter(Station.id == station_id).first()
    if not s:
        return fail("充电站不存在")
    s.status = 1 if status == 1 else 0
    db.commit()
    return ok({"status": s.status}, "状态已更新")


def delete_station(station_id: int, db: Session):
    s = db.query(Station).filter(Station.id == station_id).first()
    if not s:
        return fail("充电站不存在")
    # 先删该站点下所有桩位
    db.query(Pile).filter(Pile.station_id == station_id).delete()
    db.delete(s)
    db.commit()
    return ok(None, "站点已删除")


def list_piles(station_id: int | None, db: Session):
    q = db.query(Pile)
    if station_id:
        q = q.filter(Pile.station_id == station_id)
    rows = q.order_by(Pile.id.asc()).all()
    items = []
    for p in rows:
        item = serialize_pile(p)
        station = db.query(Station).filter(Station.id == p.station_id).first()
        item["stationName"] = station.name if station else ""
        items.append(item)
    return ok(items)


def create_pile(payload, db: Session):
    if not payload.deviceNo:
        return fail("桩位编号不能为空")
    if db.query(Pile).filter(Pile.device_no == payload.deviceNo).first():
        return fail("桩位编号已存在")
    p = Pile(
        station_id=payload.stationId,
        device_no=payload.deviceNo,
        pile_type=payload.pileType,
        power=payload.power,
        price=payload.price,
        status=0,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return ok({"id": p.id}, "桩位添加成功")


def toggle_pile(pile_id: int, status: int, db: Session):
    p = db.query(Pile).filter(Pile.id == pile_id).first()
    if not p:
        return fail("桩位不存在")
    p.status = status
    db.commit()
    return ok({"status": p.status}, "桩位状态已更新")
