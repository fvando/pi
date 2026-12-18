# Daily stack management script — UTFPR Projeto Integrador
# (Alocação de Motoristas a Rotas Orientada por Risco)
#
# Sobe/para a stack completa deste projeto: API Gateway, os três serviços
# de backend (perception, allocation, explanation), e a infraestrutura de
# apoio (MLflow, Ollama, Seq, Dozzle, Open WebUI) e o frontend React.
param (
    [Parameter(Mandatory = $true)]
    [ValidateSet("up", "down")]
    [string]$Action
)

$ComposeFile = Join-Path $PSScriptRoot "docker-compose.yml"

function Wait-ForComposeService {
    param (
        [Parameter(Mandatory = $true)]
        [string]$ComposeFile,

        [Parameter(Mandatory = $true)]
        [string]$ServiceName,

        [ValidateSet("running", "healthy")]
        [string]$ExpectedState = "running",

        [int]$TimeoutSeconds = 120
    )

    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    Write-Host "Aguardando $ServiceName ficar $ExpectedState..." -ForegroundColor Yellow

    while ((Get-Date) -lt $deadline) {
        $containerId = docker compose -f $ComposeFile ps -q $ServiceName 2>$null
        if ($LASTEXITCODE -ne 0 -or -not $containerId) {
            Start-Sleep -Seconds 2
            continue
        }

        $status = docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' $containerId 2>$null
        if ($LASTEXITCODE -eq 0 -and $status) {
            $status = $status.Trim()
            if ($ExpectedState -eq "healthy" -and $status -eq "healthy") {
                Write-Host "OK: $ServiceName esta healthy." -ForegroundColor Green
                return
            }

            if ($ExpectedState -eq "running" -and $status -eq "running") {
                Write-Host "OK: $ServiceName esta running." -ForegroundColor Green
                return
            }
        }

        Start-Sleep -Seconds 2
    }

    throw "Timeout a aguardar $ServiceName ficar $ExpectedState."
}

function Start-Stack {
    Write-Host "Starting $ComposeFile..." -ForegroundColor Green
    docker compose -f $ComposeFile up -d --remove-orphans
}

function Stop-Stack {
    Write-Host "Stopping $ComposeFile..." -ForegroundColor Yellow
    docker compose -f $ComposeFile down --remove-orphans
}

# Serviços chave a confirmar depois do 'up' (os demais sobem juntos via
# depends_on no docker-compose.yml, sem healthcheck próprio).
$servicesToWait = @("api", "frontend", "mlflow", "ollama", "seq")

if ($Action -eq "up") {
    Start-Stack

    foreach ($service in $servicesToWait) {
        Wait-ForComposeService -ComposeFile $ComposeFile -ServiceName $service -ExpectedState "running" -TimeoutSeconds 120
    }

    Write-Host "Stack do projeto no ar." -ForegroundColor Green
    Write-Host "Frontend:   http://localhost:9080" -ForegroundColor Cyan
    Write-Host "API:        http://localhost:9088" -ForegroundColor Cyan
    Write-Host "MLflow:     http://localhost:9000" -ForegroundColor Cyan
    Write-Host "Seq:        http://localhost:9341" -ForegroundColor Cyan
    Write-Host "Open WebUI: http://localhost:9012" -ForegroundColor Cyan
    Write-Host "Dozzle:     http://localhost:9099" -ForegroundColor Cyan
}
else {
    Write-Host "Parando stack do projeto..." -ForegroundColor Cyan
    Stop-Stack
    Write-Host "Stack do projeto parada." -ForegroundColor Green
}
