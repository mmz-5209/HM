from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from services import station_service

router = APIRouter(prefix="/station", tags=["站点模块"])


@router.get("/list", summary="站点列表（带桩位聚合）")
def list_station(keyword: str | None = None, db: Session = Depends(get_db)):
    return station_service.list_stations(keyword, db)


@router.get("/{station_id}", summary="站点详情（含桩位）")
def detail(station_id: int, expectArrive: str | None = None, durationHours: float = 1, db: Session = Depends(get_db)):
    return station_service.station_detail(station_id, db, expect_arrive=expectArrive, duration_hours=durationHours)
