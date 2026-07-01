# Use official Python runtime as a parent image
FROM python:3.12-slim AS backend

# Set the working directory in the container
WORKDIR /app

# Install system dependencies (e.g. ffmpeg for rendering)
RUN apt-get update && apt-get install -y \
    ffmpeg \
    make \
    && rm -rf /var/lib/apt/lists/*

# Copy the requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the core backend code
COPY src/ ./src/
COPY data/ ./data/
COPY dashboard/backend/ ./dashboard/backend/

# Expose port for FastAPI backend
EXPOSE 8000

# Command to run the application (Dashboard backend)
CMD ["uvicorn", "dashboard.backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
