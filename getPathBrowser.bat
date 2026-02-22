@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0"
openfiles >nul 2>&1
if %errorlevel% neq 0 (
    echo Requesting administrative privileges...
    powershell -Command "Start-Process '%~f0' -Verb RunAs" >nul 2>&1
    exit /b
)
echo Dang get path trinh duyet...

set "FIREFOX_PATH="
set "EDGE_PATH="
set "BRAVE_PATH="
set "COCCOC_PATH="
set "OPERA_PATH="

for /f "tokens=2,*" %%a in ('reg query "HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\firefox.exe" /v "" 2^>nul') do set "FIREFOX_PATH=%%b"
for /f "tokens=2,*" %%a in ('reg query "HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe" /v "" 2^>nul') do set "EDGE_PATH=%%b"
for /f "tokens=2,*" %%a in ('reg query "HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\brave.exe" /v "" 2^>nul') do set "BRAVE_PATH=%%b"
for /f "tokens=2,*" %%a in ('reg query "HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\browser.exe" /v "" 2^>nul') do set "COCCOC_PATH=%%b"
for /f "tokens=2,*" %%a in ('reg query "HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\opera.exe" /v "" 2^>nul') do set "OPERA_PATH=%%b"

if not defined OPERA_PATH (
    if exist "%LOCALAPPDATA%\Programs\Opera\opera.exe" (
        set "OPERA_PATH=%LOCALAPPDATA%\Programs\Opera\opera.exe"
    )
)

echo.
echo --- Found Paths ---
echo FireFox: !FIREFOX_PATH!
echo Edge: !EDGE_PATH!
echo Brave: !BRAVE_PATH!
echo CocCoc: !COCCOC_PATH!
echo Opera: !OPERA_PATH!
echo -------------------
echo.

echo.
echo Done. Copyright by Hoang Gia Kiet
pause

