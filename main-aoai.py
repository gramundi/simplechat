import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from openai import AzureOpenAI  # Still use the official 'openai' library!
from dotenv import load_dotenv

load_dotenv()

# ----------------------------------------------------------------------
# 1. SETUP: Initialize FastAPI and Azure OpenAI Client
# ----------------------------------------------------------------------

# 1.1 Retrieve environment variables required for Azure OpenAI
# Use os.getenv() for safe retrieval.
AOAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AOAI_KEY = os.getenv("AZURE_OPENAI_API_KEY")
# The deployment name replaces the model name in the API call
AOAI_DEPLOYMENT_NAME = os.getenv("AZURE_OPENAI_MODEL_DEPLOYMENT_NAME")

# Create the FastAPI app instance
app = FastAPI()

# Mount the static directory to serve frontend files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize Azure OpenAI Client
try:
    if not all([AOAI_ENDPOINT, AOAI_KEY, AOAI_DEPLOYMENT_NAME]):
        raise ValueError("Missing one or more required Azure OpenAI environment variables.")

    client = AzureOpenAI(
        # 1. Pass the Azure Endpoint
        azure_endpoint=AOAI_ENDPOINT,
        # 2. Pass the API Key
        api_key=AOAI_KEY,
        # 3. Azure requires a specific API version for the path
        api_version="2024-02-01",  # Use a recent stable API version
    )

except Exception as e:
    print(f"ERROR: Could not initialize Azure OpenAI client. Check environment variables. Details: {e}")
    # Initialize a dummy client to allow the app to run (but chat will fail)
    client = None


# Define the data structure for the incoming request body
class ChatRequest(BaseModel):
    """Pydantic model for the incoming JSON data from the frontend."""
    user_message: str

# Define the data structure for the response body
class ChatResponse(BaseModel):
    """Pydantic model for the outgoing JSON data to the frontend."""
    ai_response: str
    model: str = AOAI_DEPLOYMENT_NAME or "Azure AOAI (Error)"


# ----------------------------------------------------------------------
# 2. ENDPOINTS: API Logic
# ----------------------------------------------------------------------

# Root endpoint to serve the main HTML file (NO CHANGE)
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serves the main chat application page (index.html)."""
    with open("static/index.html", "r") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content, status_code=200)

# Chat endpoint to process user messages
@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Handles the user's message, calls Azure OpenAI, and returns the AI response."""

    if not client:
        return ChatResponse(ai_response="The Azure OpenAI service client failed to initialize.", model="error")

    # Define the conversation context (System Prompt)
    system_prompt = "You are a friendly, helpful, and concise technical assistant designed to help users with Kubernetes and Python development."

    try:
        # NOTE: For Azure, the model parameter should be the DEPLOYMENT name
        # but because we configured the client with the deployment name in the base_url,
        # the model parameter in the call must be the internal model name (e.g., gpt-3.5-turbo).
        # However, the current best practice with the official OpenAI client >= v1.x is to 
        # let the client handle the deployment name via the base_url config.
        completion = client.chat.completions.create(
            # The model here refers to the actual model type, but the client maps it to the deployment
            model=AOAI_DEPLOYMENT_NAME, 
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": request.user_message}
            ],
            temperature=0.7,
            max_tokens=250
        )

        ai_response = completion.choices[0].message.content

        return ChatResponse(ai_response=ai_response)

    except Exception as e:
        print(f"Azure OpenAI API Error: {e}")
        return ChatResponse(ai_response="Sorry, the Azure OpenAI API returned an error.", model="error")