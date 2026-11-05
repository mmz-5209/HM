from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.station import Station

router = APIRouter(prefix="/station", tags=["站点模块"])

@router.get("/list")
def list_station(db:Session=Depends(get_db)):
    data = db.query(Station).all()
    return {"code":200,"data":data}
