from fastapi import APIRouter, Depends, Body
from sqlalchemy.orm import Session

from database import get_db
from models.admin import Admin
from models.user import User
from schemas.admin import AdminLogin
from schemas.station import StationCreate, StationStatus
from schemas.pile import PileCreate, PileStatus
from utils.password_util import check_password
from utils.response import ok, fail
from services import order_service, station_service, fault_service, finance_service
from services.serial import serialize_user

router = APIRouter(prefix="/admin", tags=["管理员后台"])


# ==================== 登录 ====================
@router.post("/login", summary="管理员登录")
def admin_login(req: AdminLogin, db: Session = Depends(get_db)):
    adm = db.query(Admin).filter(Admin.username == req.username).first()
    if not adm or not check_password(req.password, adm.password_hash):
        return fail("账号或密码错误")
    if adm.status == 0:
        return fail("该管理员账号已停用")
    return ok({"token": f"admin-{adm.id}", "username": adm.username, "role": adm.role}, "登录成功")


# ==================== 数据看板 ====================
@router.get("/dashboard", summary="看板数据")
def dashboard(db: Session = Depends(get_db)):
    return finance_service.dashboard(db)


# ==================== 用户管理 ====================
@router.get("/users", summary="用户列表")
def users(phone: str | None = None, status: str | None = None, page: int = 1, size: int = 10,
          db: Session = Depends(get_db)):
    q = db.query(User)
    if phone:
        q = q.filter(User.phone.like(f"%{phone}%"))
    if status not in (None, "", "all"):
        q = q.filter(User.status == int(status))
    rows = q.order_by(User.id.desc()).all()
    items = []
    for u in rows:
        item = serialize_user(u)
        item["status"] = u.status
        item["statusText"] = "正常" if u.status == 1 else "禁用"
        items.append(item)
    total = len(items)
    start = max((page - 1) * size, 0)
    return ok({"list": items[start:start + size], "total": total})


@router.post("/user/status", summary="启用/禁用用户")
def user_status(payload: dict = Body(...), db: Session = Depends(get_db)):
    user_id = payload.get("userId")
    status = payload.get("status")
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        return fail("用户不存在")
    u.status = 1 if int(status) == 1 else 0
    db.commit()
    return ok({"status": u.status}, "操作成功")


@router.put("/user/{user_id}", summary="修改用户资料")
def update_user(user_id: int, payload: dict = Body(...), db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        return fail("用户不存在")
    if payload.get("nickname"):
        u.nickname = payload["nickname"]
    if payload.get("balance") is not None:
        u.balance = round(float(payload["balance"]), 2)
    db.commit()
    return ok(serialize_user(u), "用户资料已更新")


# ==================== 站点与桩位 ====================
@router.get("/stations", summary="站点列表")
def stations(keyword: str | None = None, db: Session = Depends(get_db)):
    return station_service.list_stations(keyword, db)


@router.post("/station", summary="新增站点")
def add_station(req: StationCreate, db: Session = Depends(get_db)):
    return station_service.create_station(req, db)


@router.put("/station/{station_id}", summary="编辑站点")
def edit_station(station_id: int, req: StationCreate, db: Session = Depends(get_db)):
    return station_service.update_station(station_id, req, db)


@router.post("/station/status", summary="站点上下线")
def station_status(req: StationStatus, db: Session = Depends(get_db)):
    return station_service.toggle_station(req.stationId, req.status, db)


@router.delete("/station/{station_id}", summary="删除站点")
def delete_station(station_id: int, db: Session = Depends(get_db)):
    return station_service.delete_station(station_id, db)


@router.get("/piles", summary="桩位列表")
def piles(stationId: int | None = None, db: Session = Depends(get_db)):
    return station_service.list_piles(stationId, db)


@router.post("/pile", summary="新增桩位")
def add_pile(req: PileCreate, db: Session = Depends(get_db)):
    return station_service.create_pile(req, db)


@router.post("/pile/status", summary="桩位状态变更")
def pile_status(req: PileStatus, db: Session = Depends(get_db)):
    return station_service.toggle_pile(req.pileId, req.status, db)


# ==================== 订单管理 ====================
@router.get("/orders", summary="订单列表")
def orders(orderNo: str | None = None, status: str | None = None,
           page: int = 1, size: int = 10, db: Session = Depends(get_db)):
    return order_service.admin_list(orderNo, status, page, size, db)


@router.post("/order/verify", summary="人工核销")
def verify(payload: dict = Body(...), db: Session = Depends(get_db)):
    return order_service.admin_verify(payload.get("orderId"), payload.get("password"), db)


@router.post("/order/cancel", summary="后台取消订单")
def cancel(payload: dict = Body(...), db: Session = Depends(get_db)):
    return order_service.admin_cancel(payload.get("orderId"), db)


# ==================== 故障工单 ====================
@router.get("/faults", summary="工单列表")
def faults(status: str | None = None, db: Session = Depends(get_db)):
    return fault_service.admin_list(status, db)


@router.post("/fault/handle", summary="处理工单")
def handle_fault(payload: dict = Body(...), db: Session = Depends(get_db)):
    return fault_service.admin_handle(payload.get("ticketId"), payload.get("status", "done"), db)


# ==================== 财务流水 ====================
@router.get("/finance", summary="财务概览与流水")
def finance(db: Session = Depends(get_db)):
    return finance_service.finance_overview(db)


# ==================== 规则与设置 ====================
@router.get("/rule", summary="读取规则配置")
def get_rule(db: Session = Depends(get_db)):
    return finance_service.get_rule(db)


@router.put("/rule", summary="保存规则配置")
def save_rule(payload: dict = Body(...), db: Session = Depends(get_db)):
    return finance_service.update_rule(payload, db)


@router.get("/setting", summary="读取系统设置")
def get_setting(db: Session = Depends(get_db)):
    return finance_service.get_settings(db)


@router.put("/setting", summary="保存系统设置")
def save_setting(payload: dict = Body(...), db: Session = Depends(get_db)):
    return finance_service.update_settings(payload, db)
