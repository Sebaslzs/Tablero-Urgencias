# Arranca el tablero (frontend). Dejar esta ventana abierta.
$ErrorActionPreference = 'Stop'
Set-Location -Path (Join-Path $PSScriptRoot 'frontend')

if (Test-Path 'C:\Program Files\nodejs') {
    $env:Path = "C:\Program Files\nodejs;$env:Path"
}

# La red del hospital inspecciona TLS: sin esto npm falla con
# UNABLE_TO_VERIFY_LEAF_SIGNATURE, porque Node no consulta el almacen de Windows.
$env:NODE_OPTIONS = '--use-system-ca'

if (-not (Test-Path 'node_modules')) {
    Write-Host 'Instalando dependencias del tablero...' -ForegroundColor Cyan
    npm install --no-fund --no-audit
    # npm no ejecuta los scripts de instalacion por defecto y Vite no arranca sin
    # el binario de esbuild.
    npm rebuild esbuild --foreground-scripts
}

Write-Host 'Tablero publico en http://localhost:5173' -ForegroundColor Green
Write-Host 'Formulario del personal en http://localhost:5173/admin/registro' -ForegroundColor Green
npm run dev
