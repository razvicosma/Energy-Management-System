from pydantic import BaseModel
import datetime

class HourlyConsumptionDTO(BaseModel):
    timestamp: datetime.datetime
    hourly_value: float

    class Config:
        from_attributes = True
