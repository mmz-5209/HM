from pydantic import BaseModel
from datetime import datetime


class UserLogin(BaseModel):
    """短信验证码登录"""
    phone: str
    code: str


class AccountLogin(BaseModel):
    """账号密码登录"""
    username: str
    password: str


class RegisterReq(BaseModel):
    username: str
    phone: str
    password: str
    code: str | None = None


class UserUpdate(BaseModel):
    nickname: str | None = None
    phone: str | None = None
    carBrand: str | None = None
    plateNumber: str | None = None


class PasswordChangeReq(BaseModel):
    oldPassword: str
    newPassword: str


class PhoneChangeReq(BaseModel):
    phone: str
    code: str


class RechargeReq(BaseModel):
    amount: float
    payType: str = "微信支付"


class VehicleCreate(BaseModel):
    plate: str
    carModel: str | None = None
    portType: str = "快充"
    isDefault: bool | None = False


class UserInfo(BaseModel):
    id: int
    phone: str
    nickname: str | None = None
    balance: float

    class Config:
        orm_mode = True
