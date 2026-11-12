from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.fault import FaultTicket
from datetime import datetime
import random

router = APIRouter()


class SubmitFaultReq(BaseModel):
    station_id: int
    pile_no: str
    fault_type: str
    description: str
    phone: str


# 用户提交报修
@router.post("/submit")
def submit_fault(req: SubmitFaultReq, db: Session = Depends(get_db)):
    ticket_no = f"GD{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(100, 999)}"
    ticket = FaultTicket(
        ticket_no=ticket_no,
        station_id=req.station_id,
        pile_no=req.pile_no,
        fault_type=req.fault_type,
        description=req.description,
        report_user=req.phone,
        status=0  # 0待处理 1处理中 2已完成
    )
    db.add(ticket)
    db.commit()
    return {"code": 200, "msg": "报修提交成功", "ticketNo": ticket_no}


# 用户报修列表
@router.get("/list")
def get_fault_list(phone: str, db: Session = Depends(get_db)):
    tickets = db.query(FaultTicket).filter(
        FaultTicket.report_user == phone
    ).order_by(FaultTicket.create_time.desc()).all()

    status_map = {0: "待处理", 1: "处理中", 2: "已完成"}
    type_map = {"device": "设备故障", "charge": "充电异常", "other": "其他问题"}

    return {
        "code": 200,
        "data": [{
            "id": t.id,
            "ticketNo": t.ticket_no,
            "stationName": f"站点{t.station_id}",
            "pileNo": t.pile_no,
            "type": type_map.get(t.fault_type, t.fault_type),
            "status": t.status,
            "statusText": status_map[t.status],
            "reportTime": t.create_time.strftime("%Y-%m-%d %H:%M")
        } for t in tickets]
    }
