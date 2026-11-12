from fastapi import APIRouter, Depends, Body
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.vehicle import Vehicle
from schemas.user import UserLogin, AccountLogin, RegisterReq, UserUpdate, RechargeReq, VehicleCreate
from services import user_service
from utils.deps import current_user
from utils.response import ok, fail
from services.serial import serialize_user

router = APIRouter(prefix="/user", tags=["用户模块"])


@router.post("/send-code")
def send_code(payload: dict = Body(...), db: Session = Depends(get_db)):
    """发送短信验证码（模拟，固定 123456）"""
    return user_service.send_code(payload.get("phone", ""))


@router.post("/login", summary="手机号+验证码登录")
def login(req: UserLogin, db: Session = Depends(get_db)):
    return user_service.login_sms(req, db)


@router.post("/login-account", summary="用户名+密码登录")
def login_account(req: AccountLogin, db: Session = Depends(get_db)):
    return user_service.login_account(req, db)


@router.post("/register", summary="注册")
def register(req: RegisterReq, db: Session = Depends(get_db)):
    return user_service.register(req, db)


@router.get("/info", summary="当前用户信息")
def info(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return ok(serialize_user(user))


@router.put("/info", summary="更新资料")
def update_info(req: UserUpdate, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return user_service.update_info(user, req, db)


@router.post("/recharge", summary="账户充值")
def recharge(req: RechargeReq, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return user_service.recharge(user, req, db)


@router.get("/vehicles", summary="我的车辆")
def vehicles(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return user_service.list_vehicles(user, db)


@router.post("/vehicle", summary="添加车辆")
def add_vehicle(req: VehicleCreate, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return user_service.add_vehicle(user, req, db)


@router.delete("/vehicle/{vehicle_id}", summary="删除车辆")
def delete_vehicle(vehicle_id: int, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return user_service.delete_vehicle(user, vehicle_id, db)
