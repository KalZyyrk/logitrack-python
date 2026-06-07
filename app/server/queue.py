import asyncio
from saq import Queue, Worker

TASK_PROCESS_LOCATION = "process_location_job"

class QueueManager:
  def __init__(self, redis_url: str):
    self.queue = Queue.from_url(redis_url)

  async def enqueue_location_job(self, driver_id: str, lat: float, lng: float):
    await self.queue.enqueue(
      TASK_PROCESS_LOCATION,
      driver_id=driver_id,
      lat=lat,
      lng=lng
    )
    print("📦 Job empilé avec succès dans la MQ Python (Redis)")

  def start_worker(self, redis_url: str):
    worker = Worker(
      self.queue,
      functions=[handle_location_task], # type: ignore
    )

    asyncio.create_task(worker.start())
    print("📡 Worker MQ Python démarré et à l'écoute de Redis...")


  
async def handle_location_task(ctx: dict, driver_id: str, lat: float, lng: float):
    print(f"⚙️ [Worker MQ Python] Traitement lourd pour le chauffeur {driver_id} (Lat: {lat}, Lng: {lng})")
    await asyncio.sleep(0.5)