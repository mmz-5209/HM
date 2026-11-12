from pydantic import BaseModel


class FaultCreate(BaseModel):
    stationId: int | None = None
    pileId: int | None = None
    type: str = "设备故障"
    desc: str = ""
    imgUrl: str | None = None


class FaultHandle(BaseModel):
    ticketId: int
    status: str = "done"   # processing 接单 / done 完成
