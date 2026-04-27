#!/bin/bash
# Build and run the API in a local Docker container.

set -e

echo "Building app image..."
docker build -t ml-inference-api:local -f Dockerfile .

echo "Cleaning up any existing test container..."
docker stop api-test-container 2>/dev/null || true
docker rm api-test-container 2>/dev/null || true

TEST_PORT=8080
if docker ps --format "table {{.Ports}}" | grep -q ":8080->"; then
    echo "Port 8080 already in use, falling back to 8081"
    TEST_PORT=8081
fi

echo "Starting container on port $TEST_PORT..."
docker run -d --name api-test-container \
    -p $TEST_PORT:80 \
    -v "$(pwd)/src/models:/app/models:ro" \
    ml-inference-api:local

sleep 5

if ! docker ps | grep -q "api-test-container"; then
    echo "Container failed to start. Logs:"
    docker logs api-test-container
    exit 1
fi

echo "Container is up. Swagger UI: http://localhost:$TEST_PORT/"
