import json
import httpx
import asyncio
from pathlib import Path

async def main():
    examples_file = Path("examples/sample_requests.json")
    if not examples_file.exists():
        print(f"File not found: {examples_file}")
        return

    with open(examples_file, "r") as f:
        requests = json.load(f)

    url = "http://localhost:8000/api/process"
    
    async with httpx.AsyncClient(timeout=180.0) as client:
        for i, req in enumerate(requests, 1):
            message = req["message"]
            print(f"--- Test Case {i} ---")
            print(f"Message: {message}")
            print(f"Expected Intent: {req['expected_intent']} | Expected Priority: {req['expected_priority']}")
            
            try:
                response = await client.post(url, json={"message": message})
                response.raise_for_status()
                data = response.json()
                
                trace = data["trace"]
                intent = trace["intent"]["intent"] if trace.get("intent") else "N/A"
                priority = trace["priority"]["level"] if trace.get("priority") else "N/A"
                action = trace["routing"]["action"] if trace.get("routing") else "N/A"
                final_res = data["final_response"]
                
                print(f"Detected Intent: {intent}")
                print(f"Assigned Priority: {priority}")
                print(f"Routing Action: {action}")
                print(f"Final Response: {final_res}\n")
            except Exception as e:
                print(f"Error processing request: {e}\n")

if __name__ == "__main__":
    asyncio.run(main())
