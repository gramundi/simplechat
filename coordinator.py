# coordinator.py
import os
import httpx
from fastapi import FastAPI, Request
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse


# Mapping domains to their relevant keywords
DOMAIN_KEYWORDS = {
    "kubernetes": ["k8s", "container", "pod", "deployment", "cluster", "kubectl", "helm"],
    "python": ["pip", "list", "dict", "flask", "fastapi", "pandas", "script", "django"],
    "general": [] # Catch-all
}

def get_routing_key(user_message: str) -> str:
    message_lower = user_message.lower()
    
    # Iterate through the matrix to find a match
    for domain, keywords in DOMAIN_KEYWORDS.items():
        if any(word in message_lower for word in keywords):
            return domain
            
    return "general" # Default if no keywords match

app = FastAPI()

# --- 1. MOUNT STATIC FILES HERE ---
# This ensures the Coordinator can serve your CSS/JS
app.mount("/static", StaticFiles(directory="static"), name="static")


# Map keywords to internal container URLs (Docker Compose service names)
AGENT_MAP = {
    "kubernetes": "http://k8s-agent:8000/process",
    "python": "http://python-agent:8000/process",
    "default": "http://general-agent:8000/process"
}

class ChatRequest(BaseModel):
    user_message: str

@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    with open("static/index.html", "r") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content)

@app.post("/chat")
async def coordinator_chat(request: ChatRequest):
    # Use the matrix to find the right key
    target_key = get_routing_key(request.user_message)
    # Get the actual URL from the Agent Map
    target_url = AGENT_MAP[target_key]
    
    msg = request.user_message.lower()
    
    # 2. Call the specific Agent Container
    async with httpx.AsyncClient() as client:
      try:
        resp = await client.post(target_url, json={"message": request.user_message})
        resp.raise_for_status()
        data = resp.json()
        return {
            "ai_response": data["response"],
            "handled_by": data["agent"]
        }
      except Exception as e:
            return {"ai_response": f"Routing error: {str(e)}", "handled_by": "Coordinator"}       