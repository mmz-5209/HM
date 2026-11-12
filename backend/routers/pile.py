from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from services import station_service

router = APIRouter(prefix="/pile", tags=["充电桩模块"])


@router.get("/list/{station_id}", summary="某站点的桩位列表")
def pile_list(station_id: int, db: Session = Depends(get_db)):
    return station_service.list_piles(station_id, db)
