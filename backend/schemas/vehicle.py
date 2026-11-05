from pydantic import BaseModel
class VehicleCreate(BaseModel):
    plate: str
    car_model: str
    port_type: str
    is_default: int = 0
