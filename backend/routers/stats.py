from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from services.predict_service import predict_station_load

router = APIRouter(prefix="/stats", tags=["统计与预测"])

@router.get("/predict")
def load_predict(station_id:int, hour:int, db:Session=Depends(get_db)):
    return {"code":200,"data":predict_station_load(station_id, hour)}
