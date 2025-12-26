@echo off
cd /d "%~dp0"

echo ========================================================
echo      Starting AI Career Fit and Roadmap Assistant...
echo ========================================================
echo.

REM Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not found! Please install Python and add it to PATH.
    pause
    exit /b
)

REM Create venv if not exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate venv
call venv\Scripts\activate

REM Install requirements
echo Installing dependencies...
pip install -r requirements.txt

REM Run app
echo Launching Streamlit...
streamlit run app.py

pause
