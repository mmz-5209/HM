from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from pydantic import BaseModel
import random

router = APIRouter()


# 请求模型
class SmsLoginReq(BaseModel):
    phone: str
    code: str


class AccountLoginReq(BaseModel):
    username: str
    password: str


class RegisterReq(BaseModel):
    username: str
    phone: str
    code: str
    password: str


class UpdateProfileReq(BaseModel):
    nickname: str = None
    car_brand: str = None
    plate_number: str = None


class RechargeReq(BaseModel):
    amount: float


# 短信登录
@router.post("/login")
def sms_login(req: SmsLoginReq, db: Session = Depends(get_db)):
    if req.code != "123456":
        raise HTTPException(400, "验证码错误")

    user = db.query(User).filter(User.phone == req.phone).first()
    if not user:
        # 自动注册
        user = User(
            phone=req.phone,
            username=f"用户{req.phone[-4:]}",
            balance=200.50,
            carbon_points=100
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    return {
        "code": 200,
        "msg": "登录成功",
        "data": {
            "user_id": user.id,
            "username": user.username,
            "phone": user.phone,
            "balance": user.balance,
            "carbon_points": user.carbon_points,
            "nickname": user.nickname or user.username
        }
    }


# 账号密码登录
@router.post("/login-by-account")
def account_login(req: AccountLoginReq, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        User.username == req.username,
        User.password == req.password
    ).first()
    if not user:
        raise HTTPException(400, "用户名或密码错误")

    return {
        "code": 200,
        "msg": "登录成功",
        "data": {
            "user_id": user.id,
            "username": user.username,
            "phone": user.phone,
            "balance": user.balance,
            "carbon_points": user.carbon_points
        }
    }


# 注册
@router.post("/register")
def register(req: RegisterReq, db: Session = Depends(get_db)):
    if req.code != "123456":
        raise HTTPException(400, "验证码错误")

    exist = db.query(User).filter(
        (User.phone == req.phone) | (User.username == req.username)
    ).first()
    if exist:
        raise HTTPException(400, "该手机号或用户名已注册")

    user = User(
        username=req.username,
        phone=req.phone,
        password=req.password,
        balance=0.0,
        carbon_points=0
    )
    db.add(user)
    db.commit()
    return {"code": 200, "msg": "注册成功"}


# 获取用户信息
@router.get("/info")
def get_user_info(phone: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        raise HTTPException(404, "用户不存在")
    return {
        "code": 200,
        "data": {
            "user_id": user.id,
            "username": user.username,
            "phone": user.phone,
            "balance": user.balance,
            "carbon_points": user.carbon_points,
            "nickname": user.nickname,
            "car_brand": user.car_brand,
            "plate_number": user.plate_number
        }
    }


# 修改资料
@router.put("/profile")
def update_profile(phone: str, req: UpdateProfileReq, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        raise HTTPException(404, "用户不存在")

    if req.nickname: user.nickname = req.nickname
    if req.car_brand: user.car_brand = req.car_brand
    if req.plate_number: user.plate_number = req.plate_number
    db.commit()
    return {"code": 200, "msg": "修改成功"}


# 充值
@router.post("/recharge")
def recharge(phone: str, req: RechargeReq, db: Session = Depends(get_db)):
    if req.amount <= 0:
        raise HTTPException(400, "充值金额必须大于0")
    user = db.query(User).filter(User.phone == phone).first()
    user.balance += req.amount
    db.commit()
    return {"code": 200, "msg": "充值成功", "data": {"balance": user.balance}}
