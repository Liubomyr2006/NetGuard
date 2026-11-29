$ErrorActionPreference = "Stop"

py -m PyInstaller `
    --clean `
    --noconfirm `
    --onefile `
    --windowed `
    --collect-all customtkinter `
    --name NetGuard `
    run_gui.py
    
if ($LASTEXITCODE -ne 0) {
    exit $LASTEXITCODE
}