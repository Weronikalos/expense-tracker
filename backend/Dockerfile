# Start from a small Python 3.12 image
FROM python:3.12-slim

# Set /app as the working folder inside the container
WORKDIR /app

# Copy requirements into Docker container into /app folder
COPY backend/requirements.txt .

# Install Python packages without keeping the pip cache
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend code into /app/backend
COPY backend/ ./backend/

# app uses port 8000 (informational only)
EXPOSE 8000

# Run uvicorn on 0.0.0.0:8000 so other containers and the host can reach the FastAPI app
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]