from pydantic import BaseModel


class StationCreate(BaseModel):
    name: str
    address: str
    lng: float | None = None
    lat: float | None = None
    openTime: str | None = None
    # 新增站点时批量配置桩位（仅创建时用，编辑时忽略）
    fastCount: int | None = 0      # 快充桩数量
    slowCount: int | None = 0      # 慢充桩数量
    fastPower: float | None = 60.0  # 快充功率 kW
    slowPower: float | None = 7.0   # 慢充功率 kW
    fastPrice: float | None = 1.2   # 快充单价 元/度
    slowPrice: float | None = 1.0   # 慢充单价 元/度


class StationStatus(BaseModel):
    stationId: int
    status: int


class StationOut(BaseModel):
    id: int
    name: str
    address: str
    lng: float | None = None
    lat: float | None = None
    status: int

    class Config:
        orm_mode = True
