from app.clients.intent_client import IntentClient
from app.core.schemas import IntentResult


async def run(message: str) -> IntentResult:
    """
    Node 1: Intent Detection
    Receives the customer message, calls the remote Intent Detection API on Colab B,
    and returns the predicted intent label.
    Falls back to 'unknown' if the remote service is unreachable.
    """
    client = IntentClient()
    intent = await client.classify(message)
    return IntentResult(intent=intent)
