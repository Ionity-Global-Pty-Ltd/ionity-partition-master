@echo off
REM ============================================================================
REM  IONITY GLOBAL (PTY) LTD - PARTITION MASTER
REM  Author: Johan Wilhelm van Antwerp | Policy 986 AED | (c) 2018-2026 - TM2
REM  Brand: https://index.ionity.co.za
REM ============================================================================
setlocal
set "PM=%~dp0PartitionMaster.ps1"
where pwsh >nul 2>nul
if %errorlevel%==0 (
  pwsh -NoProfile -ExecutionPolicy Bypass -File "%PM%" %*
) else (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%PM%" %*
)
if not "%ERRORLEVEL%"=="0" pause
endlocal
