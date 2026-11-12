from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.favorite import Favorite
from models.station import Station
from models.pile import Pile
from utils.deps import current_user
from utils.response import ok, fail
from services.serial import serialize_station

router = APIRouter(prefix="/favorite", tags=["收藏"])


@router.get("/list", summary="我的收藏站点")
def list_favorite(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    rows = db.query(Favorite).filter(Favorite.user_id == user.id).all()
    data = []
    for f in rows:
        s = db.query(Station).filter(Station.id == f.station_id).first()
        if not s:
            continue
        piles = db.query(Pile).filter(Pile.station_id == s.id).all()
        data.append(serialize_station(s, piles))
    return ok(data)


@router.post("/{station_id}", summary="收藏站点")
def add_favorite(station_id: int, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    if not db.query(Station).filter(Station.id == station_id).first():
        return fail("站点不存在")
    exist = db.query(Favorite).filter(
        Favorite.user_id == user.id, Favorite.station_id == station_id
    ).first()
    if exist:
        return ok(None, "已收藏")
    db.add(Favorite(user_id=user.id, station_id=station_id))
    db.commit()
    return ok(None, "收藏成功")


@router.delete("/{station_id}", summary="取消收藏")
def remove_favorite(station_id: int, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    row = db.query(Favorite).filter(
        Favorite.user_id == user.id, Favorite.station_id == station_id
    ).first()
    if row:
        db.delete(row)
        db.commit()
    return ok(None, "已取消收藏")
