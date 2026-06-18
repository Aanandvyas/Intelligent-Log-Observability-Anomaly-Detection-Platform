FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY shared/ ./shared/
COPY generator/ ./generator/
COPY ingestion/ ./ingestion/

# Entry point: generator stdout → ingestion stdin (pipe in entrypoint)
COPY ingestion/entrypoint.sh ./entrypoint.sh
RUN chmod +x ./entrypoint.sh

CMD ["./entrypoint.sh"]
