@echo off
color 0a
:: Ensure the script executes from the folder it lives in
cd /d "%~dp0"

:: Step 1: Check if the venv directory exists
if not exist "%~dp0venv\" (
    echo [INFO] Virtual environment 'venv' not found. Creating it now...
    python -m venv venv
    
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment. Please check if Python is installed and added to PATH.
        pause
        exit /b
    )
    echo [INFO] Virtual environment created successfully.
    
    :: Step 2: Activate and install dependencies if venv is freshly created
    echo [INFO] Activating virtual environment to install requirements...
    call "%~dp0venv\Scripts\activate.bat"
    
    if exist "%~dp0requirements.txt" (
        echo [INFO] Found requirements.txt. Installing dependencies...
        pip install -r "%~dp0requirements.txt"
    ) else (
        echo [WARNING] requirements.txt not found. Skipping pip install.
    )
) else (
    echo [INFO] Existing 'venv' found. Skipping creation.
    
    :: Activate the existing environment
    echo [INFO] Activating virtual environment...
    call "%~dp0venv\Scripts\activate.bat"
)

:: Step 3: Run your Python script inside the activated venv
echo [INFO] Running gmailreader.py...
python "%~dp0gmailreader.py"

:: Keep the window open regardless of success or failure
echo.
echo [INFO] Execution finished. Press any key to close this window.
pause
