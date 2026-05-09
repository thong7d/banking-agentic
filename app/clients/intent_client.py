import httpx
from app.core.settings import get_settings

class IntentClient:
    def __init__(self):
        settings = get_settings()
        self.base_url = settings.INTENT_API_URL
        self.timeout = 30.0

    async def classify(self, message: str) -> str:
        payload = {"message": message}
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(f"{self.base_url}/predict", json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("intent", "unknown")
            except httpx.HTTPError:
                return "unknown"
