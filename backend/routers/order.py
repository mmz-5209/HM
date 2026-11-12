from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from schemas.order import OrderCreate, OrderVerify, OrderIdReq
from services import order_service
from utils.deps import current_user
from utils.response import fail

router = APIRouter(prefix="/order", tags=["订单预约"])


@router.post("/create", summary="创建预约")
def create(req: OrderCreate, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return order_service.create_order(user, req, db)


@router.get("/list", summary="我的订单")
def list_order(status: str | None = None, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return order_service.list_orders(user, status, db)


@router.get("/{order_id}", summary="订单详情")
def detail(order_id: int, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return order_service.detail(order_id, user, db)


@router.post("/verify", summary="密码/订单核销，开始充电")
def verify(req: OrderVerify, db: Session = Depends(get_db)):
    return order_service.verify(req.password or req.pwd, req.orderId, db)


@router.post("/stop", summary="结束充电并结算")
def stop(req: OrderIdReq, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return order_service.stop(req.orderId, user, db)


@router.post("/cancel", summary="取消预约")
def cancel(req: OrderIdReq, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return order_service.cancel(req.orderId, user, db)
