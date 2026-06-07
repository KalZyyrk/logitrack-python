import hashlib
import time
import httpx
import hmac
import asyncio
from typing import Any

class WebhookManager:
  def __init__(self, secret_key: str):
    self.secret_key = secret_key
    self.client = httpx.AsyncClient(timeout=4.0)

  def trigger_webhook(self, target_url: str, event_type: str, data: Any):
    asyncio.create_task(self._send_webhook(target_url, event_type, data))

  async def _send_webhook(self, target_url: str, event_type: str, data: Any):
    try:
      payload = {
        "event": event_type,
        "timestamp": int(time.time()),
        "data": data
      }     

      import json
      json_bytes= json.dumps(payload).encode("utf-8")

      signature = hmac.new(
        self.secret_key.encode("utf-8"),
        json_bytes,
        hashlib.sha256
      ).hexdigest()

      response = await self.client.post(
        target_url,
        headers={
          "Content-Type": "application/json",
          "X-LogiTrack-Signature": signature
        },
        content=json_bytes
      )
      print(f"📡 [Webhook Python] Événement '{event_type}' envoyé. Statut partenaire : {response.status_code}")
    
    except Exception as e:
      print(f"❌ [Webhook Python] Échec de l'envoi vers {target_url} : {e}")

    