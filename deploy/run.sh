#!/bin/bash
set -e

if [ -z "$PROJECT_ID" ] || [ -z "$GOOGLE_API_KEY" ] || [ -z "$GITHUB_TOKEN" ]; then
  echo "Error: PROJECT_ID, GOOGLE_API_KEY, and GITHUB_TOKEN must be set"
  exit 1
fi

REGION="asia-south1"
REPO="gcr.io/$PROJECT_ID"

echo "=== Building & pushing MCP server ==="
docker build -f mcp_server/Dockerfile -t $REPO/repo-analyser-mcp:latest .
docker push $REPO/repo-analyser-mcp:latest

echo "=== Deploying MCP server ==="
gcloud run deploy repo-analyser-mcp \
  --image $REPO/repo-analyser-mcp:latest \
  --region $REGION \
  --platform managed \
  --allow-unauthenticated \
  --port 8001 \
  --set-env-vars "GOOGLE_API_KEY=$GOOGLE_API_KEY,GITHUB_TOKEN=$GITHUB_TOKEN" \
  --memory 1Gi \
  --cpu 1

MCP_URL=$(gcloud run services describe repo-analyser-mcp \
  --region $REGION --format "value(status.url)")
echo "MCP server live at: $MCP_URL"

echo "=== Building & pushing agent ==="
docker build -f agent/Dockerfile -t $REPO/repo-analyser-agent:latest .
docker push $REPO/repo-analyser-agent:latest

echo "=== Deploying agent ==="
gcloud run deploy repo-analyser-agent \
  --image $REPO/repo-analyser-agent:latest \
  --region $REGION \
  --platform managed \
  --allow-unauthenticated \
  --port 8000 \
  --set-env-vars "GOOGLE_API_KEY=$GOOGLE_API_KEY,MCP_SERVER_URL=${MCP_URL}/sse" \
  --memory 1Gi \
  --cpu 1

AGENT_URL=$(gcloud run services describe repo-analyser-agent \
  --region $REGION --format "value(status.url)")

echo ""
echo "=== DONE ==="
echo "Agent URL: $AGENT_URL"
echo "Test: curl -X POST $AGENT_URL/chat -H 'Content-Type: application/json' -d '{\"session_id\":\"test001\",\"message\":\"analyse https://github.com/tiangolo/fastapi\"}'"
