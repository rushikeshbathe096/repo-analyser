FROM python:3.12-slim

WORKDIR /app

COPY mcp_server/requirements.txt ./mcp_server/requirements.txt
RUN pip install --no-cache-dir -r ./mcp_server/requirements.txt

COPY mcp_server/ ./mcp_server/
COPY ingestion/  ./ingestion/
COPY flows/      ./flows/

ENV PYTHONPATH=/app

EXPOSE 8001

CMD ["python", "-m", "mcp_server.server"]
