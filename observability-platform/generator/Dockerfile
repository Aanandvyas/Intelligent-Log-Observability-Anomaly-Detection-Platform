FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY shared/ ./shared/
COPY generator/ ./generator/

# Default: run generator pushing to Redis Stream
CMD ["python", "generator/run.py", "--output", "redis", \
     "--scenario", "normal", "--rate", "5"]
