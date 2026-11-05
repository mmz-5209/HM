from pydantic import BaseModel
class StationListQuery(BaseModel):
    lng: float | None = None
    lat: float | None = None

class StationOut(BaseModel):
    id:int
    name:str
    address:str
    lng:float
    lat:float
    status:int
    class Config:
        orm_mode=True
