@echo off
REM ============================================================================
REM  FORMAT - IONITY PARTITION MASTER  (launcher)
REM  (c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2
REM  Policy 986 AED  |  format.ionity.co.za
REM  USE AT YOUR OWN RISK. WIPING AND FORMATTING ERASE DATA.
REM ============================================================================
setlocal
if exist "%~dp0dist\Format.exe" (
  "%~dp0dist\Format.exe" %*
  goto :eof
)
if exist "%~dp0Format.exe" (
  "%~dp0Format.exe" %*
  goto :eof
)
if exist "%~dp0PartitionMaster.ps1" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0PartitionMaster.ps1" %*
  goto :eof
)
echo PartitionMaster engine not found next to this launcher.
endlocal
