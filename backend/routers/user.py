import os
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, Body, UploadFile, File
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.vehicle import Vehicle
from schemas.user import UserLogin, AccountLogin, RegisterReq, UserUpdate, RechargeReq, VehicleCreate, PasswordChangeReq, PhoneChangeReq
from services import user_service
from services import user_notice_service
from services import point_service
from utils.deps import current_user
from utils.response import ok, fail
from services.serial import serialize_user

router = APIRouter(prefix="/user", tags=["用户模块"])

# 头像上传落地目录
AVATAR_DIR = Path(__file__).resolve().parent.parent / "uploads" / "avatar"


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


@router.put("/password", summary="修改密码")
def change_password(req: PasswordChangeReq, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return user_service.change_password(user, req, db)


@router.put("/phone", summary="更换手机号")
def change_phone(req: PhoneChangeReq, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return user_service.change_phone(user, req, db)


@router.post("/recharge", summary="账户充值")
def recharge(req: RechargeReq, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return user_service.recharge(user, req, db)


@router.get("/recharges", summary="我的充值记录")
def user_recharges(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return user_service.list_recharges(user, db)


@router.post("/avatar", summary="上传更换头像")
def upload_avatar(user: User | None = Depends(current_user), file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    ext = os.path.splitext(file.filename or "")[1].lower()
    content_type = (file.content_type or "").lower()
    allowed_ext = (".png", ".jpg", ".jpeg", ".gif", ".webp")
    allowed_type = ("image/png", "image/jpeg", "image/gif", "image/webp")
    if ext not in allowed_ext and content_type not in allowed_type:
        return fail("仅支持 png/jpg/jpeg/gif/webp 图片")
    content = file.file.read()
    if len(content) > 2 * 1024 * 1024:
        return fail("头像大小不能超过 2MB")
    # 文件名没有后缀时，按图片类型兜底推断扩展名
    if not ext:
        ext = {
            "image/png": ".png",
            "image/jpeg": ".jpg",
            "image/gif": ".gif",
            "image/webp": ".webp",
        }.get(content_type, ".png")
    AVATAR_DIR.mkdir(parents=True, exist_ok=True)
    fname = f"{uuid.uuid4().hex}{ext}"
    (AVATAR_DIR / fname).write_bytes(content)
    user.avatar = f"/uploads/avatar/{fname}"
    db.commit()
    db.refresh(user)
    return ok({"avatar": user.avatar}, "头像已更新")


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


# ==================== 用户站内通知 ====================
@router.get("/notices", summary="我的通知列表")
def user_notices(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return user_notice_service.list_for_user(user, db)


@router.get("/notices/unread", summary="通知未读数")
def user_notices_unread(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return user_notice_service.unread_count(user, db)


@router.post("/notices/read", summary="通知全部已读")
def user_notices_read(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return user_notice_service.mark_all_read(user, db)


@router.post("/notices/read/{notice_id}", summary="单条通知已读")
def user_notice_read_one(notice_id: int, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return user_notice_service.mark_read(user, notice_id, db)


# ==================== 碳积分兑换 ====================
@router.get("/points", summary="积分与兑换目录")
def user_points(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return point_service.get_points(user, db)


@router.post("/points/exchange", summary="兑换积分商品")
def user_points_exchange(payload: dict = Body(...), user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return point_service.exchange(user, payload.get("itemCode", ""), db)
