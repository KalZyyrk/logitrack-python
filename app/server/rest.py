from fastapi import APIRouter, status
from pydantic import BaseModel
from state import app_state, Driver
from server.websocket import manager as ws_manager
from server.webhook import WebhookManager
from server.queue import QueueManager

router = APIRouter(prefix="/api/v1")

webhook_manager = WebhookManager(secret_key="super-secret-key-logitrack-python")

queue_manager = QueueManager(redis_url="redis://127.0.0.1:6379")


class LocationPayload(BaseModel):
  lat: float
  lng: float

@router.post("/drivers/{driver_id}/location", status_code=status.HTTP_200_OK)
async def update_location(driver_id: str, payload: LocationPayload):
  existing_driver = app_state.drivers.get(driver_id)
  name = existing_driver.name if existing_driver else "Chauffeur Anonyme"

  updated_driver = Driver(
    driver_id=driver_id,
    name=name,
    lat=payload.lat,
    lng=payload.lng
  )
  app_state.drivers[driver_id] = updated_driver


  await ws_manager.broadcast({
    "event": "LOCATION_UPDATED",
    "data": updated_driver.model_dump()
  })

  partner_url = "http://localhost:3001/webhook-receiver"
  webhook_manager.trigger_webhook(
    target_url=partner_url,
    event_type="driver.location_updated",
    data=updated_driver.model_dump()
  )

  await queue_manager.enqueue_location_job(
    driver_id=driver_id,
    lat=payload.lat,
    lng=payload.lng
  )

  return {
    "success": True,
    "message": "Location updated inside Python asyncio memory state"
  }