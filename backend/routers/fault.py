from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from schemas.fault import FaultCreate
from services import fault_service
from utils.deps import current_user
from utils.response import fail

router = APIRouter(prefix="/fault", tags=["故障报修"])


@router.post("/submit", summary="提交故障报修")
def submit(req: FaultCreate, user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    if not user:
        return fail("请先登录", 401)
    return fault_service.submit(user, req, db)


@router.get("/list", summary="我的报修记录")
def list_fault(user: User | None = Depends(current_user), db: Session = Depends(get_db)):
    return fault_service.list_user(user, db)
