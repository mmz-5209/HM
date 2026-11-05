from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from schemas.user import UserLogin
from services import user_service

router = APIRouter(prefix="/user", tags=["用户模块"])

@router.post("/login")
def login(req: UserLogin, db: Session = Depends(get_db)):
    return user_service.login(req, db)
