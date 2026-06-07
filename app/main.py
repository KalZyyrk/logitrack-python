from contextlib import asynccontextmanager
from fastapi import FastAPI
import uvicorn
import asyncio
from app.server.grpc import TrackingService
from server.rest import router as rest_router, queue_manager
from server.websocket import router as ws_router
from server.soap import router as soap_router
from grpclib.server import Server as GRPCServer

@asynccontextmanager # type: ignore
async def lifespan(app: FastAPI):
  redis_url = "redis://127.0.0.1:6379"
  queue_manager.start_worker(redis_url)

  grpc_server = GRPCServer([TrackingService()])
  
  grpc_task = asyncio.create_task(grpc_server.start("127.0.0.1", 50051))
  print("📡 Serveur gRPC (Binaire grpclib) à l'écoute sur 127.0.0.1:50051")
  
  yield
  grpc_server.close()
  await grpc_task
  await queue_manager.queue.disconnect()

app = FastAPI(
  title="LogiTrack Hub (Python Engine)",
  description="Version asynchrone FastAPI du Hub LogiTrack",
  lifespan=lifespan
)

app.include_router(rest_router)
app.include_router(ws_router)
app.include_router(soap_router)

@app.get("/")
def read_root():
  return {"status": "LogiTrack Engine is running"}

if __name__ == "__main__":
  uvicorn.run("main:app", host="127.0.0.1", port=3000, reload=True)