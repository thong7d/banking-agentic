from fastapi import FastAPI
from app.core.schemas import CustomerRequest, AgentResponse
from app.agent import orchestrator

app = FastAPI(title="Banking AI-Agent")

@app.post("/api/process", response_model=AgentResponse)
async def process_request(request: CustomerRequest):
    return await orchestrator.run(request)
