from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas.order import OrderCreate, OrderVerify, OrderStop
from services import order_service

router = APIRouter(prefix="/order", tags=["订单预约"])

@router.post("/create")
def create(req:OrderCreate, user_id:int, db:Session=Depends(get_db)):
    return order_service.create_order(user_id, req.pile_id, req.expect_arrive, req.expect_leave, db)

@router.post("/verify")
def verify(req:OrderVerify, db:Session=Depends(get_db)):
    return order_service.verify_order(req.pwd, db)

@router.post("/stop")
def stop(req:OrderStop, db:Session=Depends(get_db)):
    return order_service.stop_order(req.order_id, db)
