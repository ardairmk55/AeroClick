$ErrorActionPreference = "Stop"
pip install -r requirements-dev.txt
pyinstaller aeroclick.spec --noconfirm
Write-Host "Derlenen exe: dist\AeroClickUltra.exe"
