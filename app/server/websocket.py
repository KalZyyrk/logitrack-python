from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List

router = APIRouter()

class ConnectionManager:
  def __init__(self):
    self.active_connections: List[WebSocket] = []

  async def connect(self, websocket: WebSocket):
    await websocket.accept()
    self.active_connections.append(websocket)
    print(f"🔌 [WS Python] Nouveau client connecté. Total : {len(self.active_connections)}") 

  def disconnect(self, websocket: WebSocket):
    self.active_connections.remove(websocket)
    print(f"🔌 [WS Python] Client déconnecté. Restant : {len(self.active_connections)}")

  async def broadcast(self, message: dict):
    for connection in self.active_connections:
      try:
        await connection.send_json(message)
      except Exception:
        pass
  
manager = ConnectionManager()

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
  await manager.connect(websocket)
  try:
    while True:
      await websocket.receive_text()
  except WebSocketDisconnect:
    manager.disconnect(websocket)