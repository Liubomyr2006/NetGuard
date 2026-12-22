[CmdletBinding()]
param([switch]$SkipInstaller)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

python -m PyInstaller --clean --noconfirm --onedir --windowed --name NetGuard run_gui.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed' }
$exe = Join-Path $PSScriptRoot 'dist\NetGuard\NetGuard.exe'
$env:QT_QPA_PLATFORM = 'offscreen'
try {
    $test = Start-Process -FilePath $exe -ArgumentList '--smoke-test' -PassThru
    if (-not $test.WaitForExit(60000)) {
        $test.Kill()
        throw 'Application startup timed out'
    }
    if ($test.ExitCode -ne 0) { throw 'Packaged application failed the startup check' }
} finally {
    Remove-Item Env:\QT_QPA_PLATFORM -ErrorAction SilentlyContinue
}
Compress-Archive -Path 'dist\NetGuard' -DestinationPath 'dist\NetGuard-portable.zip' -Force
if ($SkipInstaller) { return }
$compiler = (Get-Command ISCC.exe -ErrorAction SilentlyContinue).Source
if (-not $compiler) {
    $compiler = Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'Inno Setup 6\ISCC.exe'
}
if (-not (Test-Path $compiler)) { throw 'Install Inno Setup 6 or pass -SkipInstaller' }
& $compiler 'installer.iss'
if ($LASTEXITCODE -ne 0) { throw 'Inno Setup failed' }
