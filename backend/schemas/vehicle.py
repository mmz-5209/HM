from pydantic import BaseModel


class VehicleCreate(BaseModel):
    plate: str
    car_model: str | None = None
    port_type: str = "快充"
    is_default: int = 0
