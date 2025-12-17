# STEP 1: Use a small, stable base image
# '-slim' versions are much smaller than the standard Python image.
FROM python:3.11-slim

# STEP 2: Set environment variable for Python output
# Forces stdout/stderr to be unbuffered, which is good for viewing logs in Docker/Kubernetes
ENV PYTHONUNBUFFERED 1

# STEP 3: Create the working directory for the application
WORKDIR /app

# STEP 4: Install dependencies first (better Docker caching)
# Copy only the requirements file
COPY requirements.txt .

# Install dependencies, ensuring they are not cached (no-cache-dir)
RUN pip install --no-cache-dir --upgrade -r requirements.txt

# STEP 5: Copy the rest of the application code
# This copies your main.py, simple HTML/JS files, etc.
COPY . /app

# STEP 6: Expose the port
# Uvicorn will listen on this port inside the container (default for FastAPI)
EXPOSE 80

# STEP 7: Define the command to run the application (the CMD instruction)
# We use the Gunicorn/Uvicorn pattern for a production-ready, multi-worker setup.
# This ensures parallelism on your K8s node's CPU cores.
# 'main:app' assumes your FastAPI instance is called 'app' in 'main.py'
CMD ["gunicorn", "main:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:80"]