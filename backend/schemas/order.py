from pydantic import BaseModel
from datetime import datetime


class OrderCreate(BaseModel):
    """用户预约：按站点自动分配桩位"""
    stationId: int
    expectArrive: datetime
    durationHours: float = 1.0
    portType: str | None = None   # 快充/慢充，不填就按站点主桩型
    pileId: int | None = None     # 指定桩位时优先用


class OrderVerify(BaseModel):
    """核销：支持密码核销或订单ID核销"""
    password: str | None = None
    pwd: str | None = None
    orderId: int | None = None


class OrderIdReq(BaseModel):
    orderId: int


class OrderCreateOld(BaseModel):
    """兼容旧版接口字段"""
    pile_id: int
    expect_arrive: datetime
    expect_leave: datetime


class OrderVerifyOld(BaseModel):
    pwd: str


class OrderStopOld(BaseModel):
    order_id: int
