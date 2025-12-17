import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from openai import OpenAI

# ----------------------------------------------------------------------
# 1. SETUP: Initialize FastAPI and OpenAI Client
# ----------------------------------------------------------------------

# Create the FastAPI app instance
app = FastAPI()

# Mount the static directory to serve frontend files
# The 'name="static"' is for internal reference
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize OpenAI Client (It automatically looks for the OPENAI_API_KEY environment variable)
try:
    client = OpenAI()
except Exception as e:
    # In a real app, you'd handle this more gracefully, but for dev, a print is fine
    print(f"Error initializing OpenAI client: {e}")
    print("Ensure the OPENAI_API_KEY environment variable is set.")
    # You might want to exit or set a flag here if the key is mandatory

# Define the data structure for the incoming request body
class ChatRequest(BaseModel):
    """Pydantic model for the incoming JSON data from the frontend."""
    user_message: str

# Define the data structure for the response body
class ChatResponse(BaseModel):
    """Pydantic model for the outgoing JSON data to the frontend."""
    ai_response: str
    model: str = "gpt-3.5-turbo" # Optionally include the model used

# ----------------------------------------------------------------------
# 2. ENDPOINTS: API Logic
# ----------------------------------------------------------------------

# Root endpoint to serve the main HTML file
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serves the main chat application page (index.html)."""
    # Simply read the index.html file and return it
    with open("static/index.html", "r") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content, status_code=200)

# Chat endpoint to process user messages
@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Handles the user's message, calls OpenAI, and returns the AI response."""
    
    # Define the conversation context (System Prompt)
    system_prompt = "You are a friendly, helpful, and concise technical assistant designed to help users with Kubernetes and Python development."
    
    try:
        # Call the OpenAI Chat Completions API
        completion = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": request.user_message}
            ],
            temperature=0.7, # Adjust creativity
            max_tokens=250   # Limit the response length
        )
        
        # Extract the AI's response text
        ai_response = completion.choices[0].message.content
        
        # Return the structured response
        return ChatResponse(ai_response=ai_response)

    except Exception as e:
        # Log the error for debugging
        print(f"OpenAI API Error: {e}")
        # Return a generic error message to the frontend
        return ChatResponse(ai_response="Sorry, I encountered an error while processing your request.", model="error")


# ----------------------------------------------------------------------
# 3. RUNNING (handled by Uvicorn/Gunicorn in the Dockerfile)
# ----------------------------------------------------------------------

# When running locally (outside of Docker), you would use:
# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)