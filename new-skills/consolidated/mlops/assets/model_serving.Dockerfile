FROM python:3.11-slim

# Install dependencies (copy first for layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy model artifacts and source
COPY model/ /app/model/
COPY src/ /app/src/

WORKDIR /app

# Health check endpoint -- the readinessProbe in
# model-serving-deployment.yaml must match this path and port.
HEALTHCHECK CMD curl -f http://localhost:8080/health || exit 1

EXPOSE 8080
CMD ["uvicorn", "src.server:app", "--host", "0.0.0.0", "--port", "8080"]
