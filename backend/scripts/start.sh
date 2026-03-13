#!/bin/bash

# build api image
docker build -t ai-knowledge-assistant:latest .

# start qdrant and api
docker-compose up -d qdrant
sleep 20

# ensure env vars are set
if [ -z "$GEMINI_API_KEY" ] || [ -z "$SECRET_KEY" ]; then
  echo "GEMINI_API_KEY and SECRET_KEY must be set in the environment"
  exit 1
fi

docker-compose up -d api
