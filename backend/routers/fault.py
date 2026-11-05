from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas.fault import FaultCreate
from models.fault import FaultTicket

router = APIRouter(prefix="/fault", tags=["故障报修"])

@router.post("/submit")
def submit_fault(req:FaultCreate, user_id:int, db:Session=Depends(get_db)):
    t = FaultTicket(user_id=user_id, pile_id=req.pile_id, desc=req.desc, img_url=req.img_url)
    db.add(t)
    db.commit()
    return {"code":200,"msg":"报修成功"}
