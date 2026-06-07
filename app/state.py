from pydantic import BaseModel
from typing import Dict


class Driver(BaseModel):
  driver_id: str
  name: str
  lat: float
  lng: float

class HubState:
  def __init__(self):
    self.drivers: Dict[str, Driver] = {}
    
app_state = HubState()

app_state.drivers["driver-1"] = Driver(
  driver_id="driver-1",
  name="Alexandre",
  lat= 48.8566,
  lng=2.3522
)