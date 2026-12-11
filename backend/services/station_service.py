from sqlalchemy.orm import Session
from models.station import Station
from models.pile import Pile
from utils.response import ok, fail
from services.serial import serialize_station, serialize_pile
from services import pile_service


def list_stations(keyword: str | None, db: Session):
    """站点列表：前端首页/站点页直接用 totalPiles、freePiles、price、type"""
    q = db.query(Station)
    if keyword:
        q = q.filter(Station.name.like(f"%{keyword}%"))
    stations = q.order_by(Station.id.asc()).all()
    pile_service.sync_pile_statuses(db)
    reserved_ids = pile_service.reserved_pile_ids(db)
    data = []
    for s in stations:
        piles = db.query(Pile).filter(Pile.station_id == s.id).all()
        data.append(serialize_station(s, piles, reserved_ids))
    return ok(data)


def station_detail(station_id: int, db: Session):
    s = db.query(Station).filter(Station.id == station_id).first()
    if not s:
        return fail("充电站不存在")
    pile_service.sync_pile_statuses(db, station_id)
    reserved_ids = pile_service.reserved_pile_ids(db, station_id)
    piles = db.query(Pile).filter(Pile.station_id == s.id).all()
    data = serialize_station(s, piles, reserved_ids)
    data["piles"] = [serialize_pile(p) for p in piles]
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
    pile_service.sync_pile_statuses(db, station_id)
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
    if status == 0 and pile_service.active_order_of_pile(pile_id, db):
        return fail("该桩位已被预约或正在充电，暂不能手动置为空闲")
    p.status = status
    db.commit()
    return ok({"status": p.status}, "桩位状态已更新")
