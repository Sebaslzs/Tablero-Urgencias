# Modo "un solo proceso": compila el tablero y lo sirve el propio backend, sin el
# servidor de desarrollo de Vite. Alternativa opcional a iniciar-api.ps1 +
# iniciar-tablero.ps1 (ver README.md, seccion "Un solo proceso"); no reemplaza esos
# dos scripts ni cambia como funcionan.
#
# Dejar esta ventana abierta: sirve el tablero completo en un solo puerto.
$ErrorActionPreference = 'Stop'

# 1) Compilar el frontend (frontend/dist)
Set-Location -Path (Join-Path $PSScriptRoot 'frontend')

if (Test-Path 'C:\Program Files\nodejs') {
    $env:Path = "C:\Program Files\nodejs;$env:Path"
}
$env:NODE_OPTIONS = '--use-system-ca'

if (-not (Test-Path 'node_modules')) {
    Write-Host 'Instalando dependencias del tablero...' -ForegroundColor Cyan
    npm install --no-fund --no-audit
    npm rebuild esbuild --foreground-scripts
}

Write-Host 'Compilando el tablero (frontend/dist)...' -ForegroundColor Cyan
npm run build

# 2) Arrancar el backend, que ahora sirve ese build directamente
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
    pip install --disable-pip-version-check -r requirements.txt --quiet
}

Write-Host ''
Write-Host 'Tablero y API juntos en http://localhost:8000 (documentacion en /docs)' -ForegroundColor Green
Write-Host 'Formulario del personal en http://localhost:8000/admin/login' -ForegroundColor Green
uvicorn app.main:app --host 0.0.0.0 --port 8000
