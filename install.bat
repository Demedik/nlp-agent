@echo off
setlocal
set "SCRIPT_DIR=%~dp0"

where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    py -3 -I "%SCRIPT_DIR%install.py" %*
    exit /b %ERRORLEVEL%
)

where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    python -I "%SCRIPT_DIR%install.py" %*
    exit /b %ERRORLEVEL%
)

where python3 >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    python3 -I "%SCRIPT_DIR%install.py" %*
    exit /b %ERRORLEVEL%
)

echo Error: Python 3 is required to run install.bat 1>&2
exit /b 1
