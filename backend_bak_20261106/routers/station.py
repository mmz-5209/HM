from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.station import Station
from models.pile import Pile

router = APIRouter()


# 站点列表
@router.get("/list")
def get_station_list(type: str = None, sort: str = "free", db: Session = Depends(get_db)):
    query = db.query(Station)
    if type:
        query = query.filter(Station.type == type)

    stations = query.all()
    result = []
    for s in stations:
        free_piles = db.query(Pile).filter(
            Pile.station_id == s.id,
            Pile.status == 0  # 0空闲 1使用中 2故障
        ).count()
        result.append({
            "id": s.id,
            "name": s.name,
            "address": s.address,
            "type": s.type,
            "price": float(s.price),
            "totalPiles": s.total_piles,
            "freePiles": free_piles,
            "distance": round(0.5 + s.id * 0.8, 1)
        })

    # 排序
    if sort == "price":
        result.sort(key=lambda x: x["price"])
    elif sort == "free":
        result.sort(key=lambda x: x["freePiles"], reverse=True)

    return {"code": 200, "data": result}


# 站点详情
@router.get("/{station_id}")
def get_station_detail(station_id: int, db: Session = Depends(get_db)):
    station = db.query(Station).filter(Station.id == station_id).first()
    piles = db.query(Pile).filter(Pile.station_id == station_id).all()
    return {
        "code": 200,
        "data": {
            "station": {
                "id": station.id,
                "name": station.name,
                "address": station.address,
                "type": station.type,
                "price": float(station.price),
                "power": station.power
            },
            "piles": [{"id": p.id, "pileNo": p.pile_no, "status": p.status} for p in piles]
        }
    }
