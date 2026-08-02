# Arranca el API del tablero (backend). Dejar esta ventana abierta.
$ErrorActionPreference = 'Stop'
Set-Location -Path (Join-Path $PSScriptRoot 'backend')

$activar = Join-Path '.venv' 'Scripts\Activate.ps1'
if (-not (Test-Path $activar)) {
    Write-Host 'Creando entorno virtual e instalando dependencias...' -ForegroundColor Cyan
    python -m venv .venv
    & $activar
    pip install --disable-pip-version-check -r requirements.txt
    python -m app.seed
} else {
    & $activar
    # Por si requirements.txt sumo dependencias nuevas desde la ultima vez (pip no
    # reinstala lo que ya esta, asi que esto es rapido cuando no hay nada nuevo).
    pip install --disable-pip-version-check -r requirements.txt --quiet
}

Write-Host 'API disponible en http://localhost:8000 (documentacion en /docs)' -ForegroundColor Green
uvicorn app.main:app --host 0.0.0.0 --port 8000
