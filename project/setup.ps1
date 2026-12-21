# Deploy script for the Risk-Oriented Driver-to-Route Allocation stack (Windows).
# Installs Docker Desktop if missing, builds and starts every service, and pulls
# the Ollama model used by the explanation service.

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

$OllamaModel = if ($env:OLLAMA_MODEL) { $env:OLLAMA_MODEL } else { "llama3.2" }

Write-Host "==> Checking for Docker..."
$dockerCmd = Get-Command docker -ErrorAction SilentlyContinue
if (-not $dockerCmd) {
    Write-Host "Docker not found. Installing Docker Desktop via winget..."
    try {
        winget install -e --id Docker.DockerDesktop --accept-source-agreements --accept-package-agreements
    } catch {
        Write-Error "Automatic installation failed. Please install Docker Desktop manually from https://www.docker.com/products/docker-desktop and re-run this script."
        exit 1
    }
    Write-Host "Docker Desktop installed. Please start it manually, wait for it to be ready, then re-run this script."
    exit 0
} else {
    Write-Host "Docker already installed: $(docker --version)"
}

try {
    docker compose version | Out-Null
} catch {
    Write-Error "'docker compose' (v2 plugin) is required but was not found."
    exit 1
}

Write-Host "==> Building and starting all services..."
docker compose up -d --build

Write-Host "==> Waiting for Ollama to be ready..."
$ready = $false
for ($i = 0; $i -lt 30; $i++) {
    try {
        docker exec ollama ollama list | Out-Null
        $ready = $true
        break
    } catch {
        Start-Sleep -Seconds 2
    }
}
if (-not $ready) {
    Write-Warning "Ollama did not become ready in time; attempting the model pull anyway."
}

Write-Host "==> Pulling Ollama model: $OllamaModel"
docker exec ollama ollama pull $OllamaModel

Write-Host ""
Write-Host "=================================================================="
Write-Host "Stack is up. Service URLs:"
Write-Host ""
Write-Host "  Frontend (dashboard):    http://localhost:9080"
Write-Host "  API:                     http://localhost:9088"
Write-Host "  MLflow UI:               http://localhost:9000"
Write-Host "  Seq (logs):              http://localhost:9341"
Write-Host "  Open WebUI (Ollama):     http://localhost:9012"
Write-Host "  Dozzle (container logs): http://localhost:9099"
Write-Host ""
Write-Host "To stop the stack:  docker compose down"
Write-Host "To view logs:       docker compose logs -f"
Write-Host "=================================================================="
