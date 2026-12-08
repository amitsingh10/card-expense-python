@echo off
echo ============================================================
echo Starting Expense Tracker Web Application...
echo ============================================================

REM Check if python is in PATH, otherwise fallback to Anaconda Python
where python >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    python app.py
) else (
    if exist "C:\Users\HP\anaconda3\python.exe" (
        "C:\Users\HP\anaconda3\python.exe" app.py
    ) else (
        echo Error: Python was not found in PATH or at C:\Users\HP\anaconda3\python.exe
        pause
    )
)
