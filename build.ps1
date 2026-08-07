# Gera o executavel standalone (Windows) do SPX Monitoramento.
# Uso: abra um terminal PowerShell nesta pasta e rode:  .\build.ps1

$ErrorActionPreference = "Stop"

Write-Host "Instalando dependencias de build..." -ForegroundColor Cyan
pip install -r requirements.txt -r requirements-build.txt

Write-Host "Limpando builds anteriores..." -ForegroundColor Cyan
Remove-Item -Recurse -Force ".\build" -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force ".\dist" -ErrorAction SilentlyContinue

Write-Host "Gerando executavel com PyInstaller..." -ForegroundColor Cyan
pyinstaller build.spec --noconfirm

Write-Host ""
Write-Host "Pronto! Executavel gerado em: dist\SPX_Monitoramento.exe" -ForegroundColor Green
