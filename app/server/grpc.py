from app.server.generated.tracking import DriverRequest, DriverResponse, TrackingServiceBase
from state import app_state
from grpclib.server import Server


class TrackingService(TrackingServiceBase):
  async def get_driver_status(self, driver_request: DriverRequest) -> DriverResponse:
        driver_id = driver_request.driver_id
        
        driver = app_state.drivers.get(driver_id)
        
        if not driver:
            from grpclib.exceptions import GRPCError
            from grpclib import Status
            raise GRPCError(Status.NOT_FOUND, f"Chauffeur '{driver_id}' introuvable dans le hub Python")
            
        return DriverResponse(
            driver_id=driver.driver_id,
            name=driver.name,
            last_status="AVAILABLE"
        )