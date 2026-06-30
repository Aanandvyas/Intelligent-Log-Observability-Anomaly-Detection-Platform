FROM python:3.11-slim

WORKDIR /app

# Install only the slim service-specific dependencies
# (avoids downloading sentence-transformers/PyTorch which causes pip timeout)
COPY ingestion/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir --timeout 120 -r requirements.txt

# Copy source
COPY shared/ ./shared/
COPY generator/ ./generator/
COPY ingestion/ ./ingestion/

# Entry point: generator stdout → ingestion stdin (pipe in entrypoint)
COPY ingestion/entrypoint.sh ./entrypoint.sh
RUN chmod +x ./entrypoint.sh

CMD ["./entrypoint.sh"]
