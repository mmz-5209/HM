from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.pile import Pile

router = APIRouter(prefix="/pile", tags=["充电桩模块"])

@router.get("/list/{station_id}")
def pile_list(station_id:int, db:Session=Depends(get_db)):
    res = db.query(Pile).filter(Pile.station_id == station_id).all()
    return {"code":200,"data":res}
