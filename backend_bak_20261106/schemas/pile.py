from pydantic import BaseModel
class PileOut(BaseModel):
    id:int
    station_id:int
    device_no:str
    pile_type:str
    power:float
    price:float
    status:int
    class Config:
        orm_mode=True
