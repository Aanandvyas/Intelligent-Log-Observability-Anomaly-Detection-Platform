FROM python:3.11-slim

WORKDIR /app

# Install only the slim service-specific dependencies
# (avoids downloading sentence-transformers/PyTorch which causes pip timeout)
COPY generator/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --timeout 120 -r requirements.txt

# Copy source
COPY shared/ ./shared/
COPY generator/ ./generator/

# Default: run generator pushing to Redis Stream
CMD ["python", "generator/run.py", "--output", "redis", \
     "--scenario", "normal", "--rate", "5"]
