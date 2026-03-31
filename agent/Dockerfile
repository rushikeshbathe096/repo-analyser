FROM python:3.12-slim

WORKDIR /app

# Install dependencies (build context is project root)
COPY agent/requirements.txt ./agent/requirements.txt
RUN pip install --no-cache-dir -r ./agent/requirements.txt

# Copy all packages the agent depends on at runtime
COPY agent/      ./agent/
COPY ingestion/  ./ingestion/
COPY mcp_server/ ./mcp_server/
COPY flows/      ./flows/

# Set PYTHONPATH so all packages resolve without sys.path hacks
ENV PYTHONPATH=/app

EXPOSE 8000

CMD ["uvicorn", "agent.main:app", "--host", "0.0.0.0", "--port", "8000"]