@echo off
if "%~1"=="" (
    echo Usage: emdash-fix.cmd ^<spec.yaml^>
    echo Tip: always pass an absolute path, e.g.: %~dp0emdash-fix.cmd C:\path\to\spec.yaml
    exit /b 1
)
if not exist "%~1" (
    echo ERROR: File not found: %~1
    echo Tip: use an absolute path. The script must be called as:
    echo   {PLUGIN_ROOT}\scripts\emdash-fix.cmd C:\absolute\path\to\spec.yaml
    exit /b 1
)
python "%~dp0emdash-fix.py" %1
