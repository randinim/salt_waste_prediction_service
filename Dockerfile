# Dockerfile for FastAPI production
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set work directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy project
COPY ./app ./app
COPY .env.example .env

# Expose port
EXPOSE 8000

# Start server with Gunicorn and Uvicorn worker
CMD ["gunicorn", "app.api.main:app", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000", "--workers", "4"]

