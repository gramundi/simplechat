## create a virtual env 
Operating System,Command
macOS / Linux,python3 -m venv .venv
Windows,python -m venv .venv

## Activate a virtual environment 
Operating System,Command
macOS / Linux (Bash/Zsh),source .venv/bin/activate
Windows (Command Prompt),.venv\Scripts\activate.bat
Windows (PowerShell),.venv\Scripts\Activate.ps1# Command to run Uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000


# variable and use the correct Uvicorn command:

# Set Key: export OPENAI_API_KEY="<YOUR_API_KEY>" (or set / $env: on Windows)
Run Server: uvicorn main:app --reload --host 0.0.0.0 --port 8000


## Set up using Azure Open AI

## You will need to set three environment variables (instead of just OPENAI_API_KEY):

## AZURE_OPENAI_ENDPOINT: Your specific Azure OpenAI service URL (e.g., https://your-service-name.openai.azure.com/).
## AZURE_OPENAI_API_KEY: The key for your Azure OpenAI resource.
### AZURE_OPENAI_MODEL_DEPLOYMENT_NAME: The name you gave to the model when you deployed it in Azure (e.g., gpt-35-turbo-deploy).

# to test local set up 
# Command to run Uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000