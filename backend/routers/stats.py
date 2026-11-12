from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models.pile import Pile
from models.order import Order
from services.predict_service import predict_station_load
from services.finance_service import dashboard
from utils.response import ok

router = APIRouter(prefix="/stats", tags=["统计与预测"])


@router.get("/predict", summary="站点负荷预测")
def load_predict(station_id: int, hour: int, db: Session = Depends(get_db)):
    return ok(predict_station_load(station_id, hour))


@router.get("/overview", summary="首页统计概览")
def overview(db: Session = Depends(get_db)):
    """用户端首页顶部四个数据卡片"""
    total_pile = db.query(func.count(Pile.id)).scalar() or 0
    free_pile = db.query(func.count(Pile.id)).filter(Pile.status == 0).scalar() or 0
    result = dashboard(db)
    data = result.get("data", {})
    data["freePile"] = free_pile
    data["totalPile"] = total_pile
    return ok(data)
