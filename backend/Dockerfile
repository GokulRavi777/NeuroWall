FROM python:3.11-slim

WORKDIR /app

# Install system dependencies with retry and error handling
RUN apt-get update --fix-missing || true && \
    apt-get install -y --no-install-recommends \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/* || true

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Copy ML module (if not using volume mount)
# The ML module will be mounted via docker-compose volume

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

