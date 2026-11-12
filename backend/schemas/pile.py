from pydantic import BaseModel


class PileCreate(BaseModel):
    stationId: int
    deviceNo: str
    pileType: str = "快充"
    power: float = 60.0
    price: float = 1.2


class PileStatus(BaseModel):
    pileId: int
    status: int


class PileOut(BaseModel):
    id: int
    station_id: int
    device_no: str
    pile_type: str
    power: float
    price: float
    status: int

    class Config:
        orm_mode = True
