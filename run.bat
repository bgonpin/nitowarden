@echo off
REM Configuration
set ENV_NAME=nitowarden
set PYTHON_VERSION=3.11
set REQUIREMENTS_FILE=requirements.txt

echo --- Nitowarden Launcher (Windows) ---

REM Check if conda is installed
where conda >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: 'conda' not found. Please ensure Anaconda or Miniconda is installed and in your PATH.
    pause
    exit /b 1
)

REM Initialize conda for batch
call conda activate base >nul 2>nul

REM Check if environment exists
conda env list | findstr /B /C:"%ENV_NAME%" >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    echo Environment '%ENV_NAME%' found.
) else (
    echo Environment '%ENV_NAME%' not found. Creating it...
    call conda create -n %ENV_NAME% python=%PYTHON_VERSION% -y
    
    echo Installing dependencies from %REQUIREMENTS_FILE%...
    call conda activate %ENV_NAME%
    
    REM Check if pip is installed
    where pip >nul 2>nul
    if %ERRORLEVEL% NEQ 0 (
        call conda install pip -y
    )
    
    pip install -r %REQUIREMENTS_FILE%
    
    echo Setup complete.
)

REM Activate environment and run
echo Activating environment and starting application...
call conda activate %ENV_NAME%
python main.py

REM Keep window open if there's an error
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Application exited with error code %ERRORLEVEL%
    pause
)
