#!/usr/bin/env bash
# Deploy script for the Risk-Oriented Driver-to-Route Allocation stack (Linux/macOS).
# Installs Docker if missing, builds and starts every service, and pulls the
# Ollama model used by the explanation service.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

OLLAMA_MODEL="${OLLAMA_MODEL:-llama3.2}"

echo "==> Checking for Docker..."
if ! command -v docker &> /dev/null; then
    echo "Docker not found. Installing via the official convenience script..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm -f get-docker.sh
    echo "Docker installed. You may need to log out/in for group permissions to apply."
else
    echo "Docker already installed: $(docker --version)"
fi

if ! docker compose version &> /dev/null; then
    echo "ERROR: 'docker compose' (v2 plugin) is required but was not found." >&2
    exit 1
fi

echo "==> Building and starting all services..."
docker compose up -d --build

echo "==> Waiting for Ollama to be ready..."
for i in $(seq 1 30); do
    if docker exec ollama ollama list &> /dev/null; then
        break
    fi
    sleep 2
done

echo "==> Pulling Ollama model: ${OLLAMA_MODEL}"
docker exec ollama ollama pull "${OLLAMA_MODEL}"

cat <<EOF

==================================================================
Stack is up. Service URLs:

  Frontend (dashboard):   http://localhost:9080
  API:                    http://localhost:9088
  MLflow UI:              http://localhost:9000
  Seq (logs):             http://localhost:9341
  Open WebUI (Ollama):    http://localhost:9012
  Dozzle (container logs):http://localhost:9099

To stop the stack:  docker compose down
To view logs:       docker compose logs -f
==================================================================
EOF
