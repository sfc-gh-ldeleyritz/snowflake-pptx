@echo off
REM qa-export.cmd -- Export PPTX slides to JPEG images for visual QA
REM Usage: qa-export.cmd <output.pptx> [out-dir]
REM   out-dir defaults to temp\qa if not specified
setlocal

if "%~1"=="" (
    echo Usage: qa-export.cmd ^<output.pptx^> [out-dir]
    exit /b 1
)

set PPTX_PATH=%~1
set OUTDIR=%~2
if "%OUTDIR%"=="" set OUTDIR=temp\qa

set SCRIPT_DIR=%~dp0

if not exist "%OUTDIR%" mkdir "%OUTDIR%"

echo Exporting slides from %PPTX_PATH% to %OUTDIR%...
powershell -ExecutionPolicy Bypass -File "%SCRIPT_DIR%export-slides.ps1" -PptxPath "%PPTX_PATH%" -OutDir "%OUTDIR%"
if errorlevel 1 (
    echo [FAIL] Slide export failed.
    exit /b 1
)

echo [OK] Slides exported to %OUTDIR%\
exit /b 0
