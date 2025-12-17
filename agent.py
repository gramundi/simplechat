# agent.py
import os
from fastapi import FastAPI
from pydantic import BaseModel
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()
app = FastAPI()

# Configuration from Env
AGENT_NAME = os.getenv("AGENT_NAME", "GenericAgent")
SYSTEM_PROMPT = os.getenv("SYSTEM_PROMPT", "You are a helpful assistant.")

client = AzureOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version="2024-02-01",
)

class AgentRequest(BaseModel):
    message: str

@app.post("/process")
async def process(request: AgentRequest):
    completion = client.chat.completions.create(
        model=os.getenv("AZURE_OPENAI_MODEL_DEPLOYMENT_NAME"),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": request.message}
        ]
    )
    return {"agent": AGENT_NAME, "response": completion.choices[0].message.content}