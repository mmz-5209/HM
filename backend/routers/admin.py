from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas.admin import AdminLogin
from models.admin import Admin

router = APIRouter(prefix="/admin", tags=["管理员后台"])

@router.post("/login")
def admin_login(req:AdminLogin, db:Session=Depends(get_db)):
    adm = db.query(Admin).filter(Admin.username == req.username).first()
    if not adm or adm.password_hash != req.password:
        return {"code":400,"msg":"账号密码错误"}
    return {"code":200,"msg":"登录成功","role":adm.role}
