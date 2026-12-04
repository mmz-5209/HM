from sqlalchemy.orm import Session
import re
from models.user import User
from models.vehicle import Vehicle
from models.recharge import RechargeRecord
from schemas.user import UserLogin, AccountLogin, RegisterReq, UserUpdate, RechargeReq
from utils.password_util import hash_password, check_password
from utils.response import ok, fail
from services.serial import serialize_user, fmt_dt

# 课程项目统一测试验证码
TEST_CODE = "123456"


def send_code(phone: str):
    """模拟发送短信验证码"""
    if not phone or len(phone) != 11:
        return fail("请输入正确的手机号")
    return ok({"code": TEST_CODE}, "验证码已发送（测试码 123456）")


def login_sms(req: UserLogin, db: Session):
    """手机号 + 验证码登录，手机号不存在时自动注册"""
    if req.code != TEST_CODE:
        return fail("验证码错误")
    user = db.query(User).filter(User.phone == req.phone).first()
    if not user:
        user = User(phone=req.phone, nickname="充电用户", balance=0.0, carbon_points=0)
        db.add(user)
        db.commit()
        db.refresh(user)
    if user.status == 0:
        return fail("账号已被禁用，请联系管理员")
    return ok({"user": serialize_user(user), "phone": user.phone}, "登录成功")


def login_account(req: AccountLogin, db: Session):
    """用户名 + 密码登录"""
    user = db.query(User).filter(User.username == req.username).first()
    if not user or not check_password(req.password, user.password_hash):
        return fail("用户名或密码错误")
    if user.status == 0:
        return fail("账号已被禁用，请联系管理员")
    return ok({"user": serialize_user(user), "phone": user.phone}, "登录成功")


def register(req: RegisterReq, db: Session):
    """注册：用户名 + 手机号 + 密码"""
    if req.code and req.code != TEST_CODE:
        return fail("验证码错误")
    if db.query(User).filter(User.phone == req.phone).first():
        return fail("该手机号已被注册")
    if db.query(User).filter(User.username == req.username).first():
        return fail("该用户名已被占用")
    user = User(
        phone=req.phone,
        username=req.username,
        password_hash=hash_password(req.password),
        nickname=req.username,
        balance=0.0,
        carbon_points=0,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return ok(serialize_user(user), "注册成功，请登录")


def update_info(user: User, req: UserUpdate, db: Session):
    """更新资料：昵称、手机号，顺便把车辆信息写到 vehicles 表"""
    if req.phone and req.phone != user.phone:
        exist = db.query(User).filter(User.phone == req.phone).first()
        if exist and exist.id != user.id:
            return fail("该手机号已被其他账号使用")
        user.phone = req.phone
    if req.nickname:
        user.nickname = req.nickname

    # 车辆信息：有车牌就新增/更新，避免重复插入
    if req.plateNumber:
        vehicle = db.query(Vehicle).filter(Vehicle.user_id == user.id).first()
        if vehicle:
            vehicle.plate = req.plateNumber
            vehicle.car_model = req.carBrand or vehicle.car_model
        else:
            db.add(Vehicle(
                user_id=user.id,
                plate=req.plateNumber,
                car_model=req.carBrand or "",
                port_type="快充",
                is_default=1,
            ))
    db.commit()
    db.refresh(user)
    return ok(serialize_user(user), "资料已更新")


def change_password(user: User, req, db: Session):
    """修改/重置密码：校验原密码后设置新密码"""
    # 老用户若没设过密码（password_hash 为空），不校验原密码，直接设置
    if user.password_hash and not check_password(req.oldPassword, user.password_hash):
        return fail("原密码错误")
    if not req.newPassword or len(req.newPassword) < 6:
        return fail("新密码长度至少 6 位")
    user.password_hash = hash_password(req.newPassword)
    db.commit()
    return ok(None, "密码已重置")


def change_phone(user: User, req, db: Session):
    """更换绑定手机号：验证码校验 + 唯一性校验"""
    if not re.fullmatch(r"1[3-9]\d{9}", req.phone or ""):
        return fail("请输入正确的手机号")
    if req.code != TEST_CODE:
        return fail("验证码错误")
    if req.phone == user.phone:
        return fail("新手机号与当前手机号相同")
    exist = db.query(User).filter(User.phone == req.phone).first()
    if exist and exist.id != user.id:
        return fail("该手机号已被其他账号使用")
    user.phone = req.phone
    db.commit()
    db.refresh(user)
    return ok(serialize_user(user), "手机号已更换")


def recharge(user: User, req: RechargeReq, db: Session):
    """账户充值：加余额 + 记一条充值流水（管理端财务页要用）"""
    if req.amount is None or req.amount <= 0:
        return fail("充值金额必须大于 0")
    if req.amount > 10000:
        return fail("单次充值不能超过 10000 元")
    user.balance = round((user.balance or 0) + req.amount, 2)
    record = RechargeRecord(user_id=user.id, amount=req.amount, pay_type=req.payType, status="ok")
    db.add(record)
    db.commit()
    db.refresh(user)
    return ok({"balance": user.balance, "amount": req.amount}, "充值成功")


def list_recharges(user: User, db: Session):
    """当前用户的充值流水，按时间倒序，附余额与累计充值"""
    rows = db.query(RechargeRecord) \
        .filter(RechargeRecord.user_id == user.id) \
        .order_by(RechargeRecord.id.desc()).all()
    records = [{
        "id": r.id,
        "amount": round(r.amount or 0, 2),
        "payType": r.pay_type or "微信支付",
        "status": r.status or "ok",
        "createTime": fmt_dt(r.create_time),
    } for r in rows]
    total = round(sum((r.amount or 0) for r in rows if r.status == "ok"), 2)
    return ok({
        "balance": round(user.balance or 0, 2),
        "totalRecharge": total,
        "count": len(records),
        "records": records,
    })


def list_vehicles(user: User, db: Session):
    rows = db.query(Vehicle).filter(Vehicle.user_id == user.id).all()
    data = [{
        "id": v.id,
        "plate": v.plate,
        "carModel": v.car_model,
        "portType": v.port_type,
        "isDefault": v.is_default,
    } for v in rows]
    return ok(data)


def add_vehicle(user: User, payload, db: Session):
    if not payload.plate:
        return fail("请输入车牌号")
    v = Vehicle(user_id=user.id, plate=payload.plate, car_model=payload.carModel or "",
                port_type=payload.portType or "快充", is_default=1 if payload.isDefault else 0)
    db.add(v)
    db.commit()
    db.refresh(v)
    return ok({"id": v.id}, "添加成功")


def delete_vehicle(user: User, vehicle_id: int, db: Session):
    v = db.query(Vehicle).filter(Vehicle.id == vehicle_id, Vehicle.user_id == user.id).first()
    if not v:
        return fail("车辆不存在")
    db.delete(v)
    db.commit()
    return ok(None, "已删除")


def get_user_by_id(uid: int, db: Session):
    return db.query(User).filter(User.id == uid).first()
