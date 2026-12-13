# Start from a small Python 3.12 base image
FROM python:3.12-slim

# Set /app as the working folder inside the container
WORKDIR /app

# Copy requirements into /app 
COPY frontend/requirements.txt .
# Update pip and install packages without keeping cache files in the image
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy frontend files into /app/frontend
COPY frontend/ ./frontend/

# Streamlit listens on port 8501 inside the container
EXPOSE 8501

# Start Streamlit on 0.0.0.0:8501 so it is reachable outside the container
CMD ["streamlit", "run", "frontend/app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.enableCORS=false", "--server.enableXsrfProtection=false"]