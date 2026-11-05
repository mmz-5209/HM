from pydantic import BaseModel
from datetime import datetime
class OrderCreate(BaseModel):
    pile_id:int
    expect_arrive:datetime
    expect_leave:datetime

class OrderVerify(BaseModel):
    pwd:str

class OrderStop(BaseModel):
    order_id:int
