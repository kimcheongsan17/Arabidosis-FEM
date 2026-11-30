@echo off
setlocal
cd /d "%~dp0"
for %%D in ("%CD%") do set "CASE_NAME=%%~nxD"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUNBUFFERED=1"
if not exist "_TEMP" mkdir "_TEMP"
set "TEMP=%CD%\_TEMP"
set "TMP=%TEMP%"
for /f %%I in ('powershell.exe -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set "RUNSTAMP=%%I"
set "MASTER_LOG=V58_MASTER_CONSOLE_%RUNSTAMP%.log"
title ELASTIC_ELEMENT_HISTORY_%CASE_NAME%_%RUNSTAMP%
if not exist Job-3.inp exit /b 2
if not exist V58_CONFIG.json exit /b 2
echo %CASE_NAME% FRESH FULL CYCLE - ELASTIC MAIN / PEEQ DIAGNOSTIC - NU0.49
echo Initial E: CW15.48 CUT61.50 MPa. Softened linear E: CW5.5728 CUT27.675 MPa.
echo Element history in diagnostic only; each AZ switches independently at 50 percent above PEEQ 0.01.
echo Main geometry and stress remain elastic. Accepted remesh history sets the remaining diagnostic yield margin.
echo Authority: %~dp0Job-3.inp
echo Strict lambda ceiling: passive exceptions and Pbase reductions disabled.
echo Rejected trials restore the last verified accepted state before a smaller retry.
echo Existing BC and connectors retained. OXH uses fixed X and relative Y; no OXH Y ground.
echo Full output: %~dp0%MASTER_LOG%
call abaqus python V58_REMESH.py guard
if errorlevel 1 echo Console quick-edit guard unavailable; continuing the analysis.
powershell.exe -NoProfile -Command "& $env:ComSpec /d /c 'abaqus python V58_MAIN.py master 2>&1' | Tee-Object -FilePath '%MASTER_LOG%'; exit $LASTEXITCODE"
set "RC=%ERRORLEVEL%"
echo Finished or stopped: %RC%
echo Results remain in this case folder.
endlocal & exit /b %RC%
