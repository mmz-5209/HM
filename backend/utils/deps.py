"""登录态依赖：前端在请求头 Authorization 里放手机号（沿用现有 request 拦截器）"""
from fastapi import Header, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.user import User


def current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    """按请求头里的手机号取当前用户，取不到返回 None，由各接口自行判断"""
    phone = (authorization or "").strip()
    if not phone:
        return None
    return db.query(User).filter(User.phone == phone).first()
