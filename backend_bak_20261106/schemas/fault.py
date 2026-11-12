from pydantic import BaseModel
class FaultCreate(BaseModel):
    pile_id:int
    desc:str
    img_url:str | None=None
