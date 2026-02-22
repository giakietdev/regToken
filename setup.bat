@echo off
setlocal ENABLEDELAYEDEXPANSION
chcp 65001 >nul
set PYTHONUTF8=1

where py >nul 2>nul
if %ERRORLEVEL%==0 (
  set PY=py -3
) else (
  set PY=python
)

echo [*] Using Python: %PY%

if exist requirements.txt (
  echo [*] Installing requirements...
  %PY% -m pip install -r requirements.txt --no-warn-script-location
) else (
  echo [!] requirements.txt not found, installing core dependencies...
  %PY% -m pip install pystyle pyperclip pyautogui keyboard httpx beautifulsoup4 playwright giakiethoang --no-warn-script-location
)
if %ERRORLEVEL% NEQ 0 (
  echo [!] Failed to install Python dependencies.
  exit /b 1
)

echo [*] Installing Playwright browsers (this may take a while)...
%PY% -m playwright install
if %ERRORLEVEL% NEQ 0 (
  echo [!] Failed to install Playwright browsers.
  exit /b 1
)

echo [✓] Setup completed.
endlocal
exit /b 0
