@echo off
REM Quick test runner script for local development
REM Mimics what Jenkins will do

echo ========================================
echo FreeSpeech2Text - Test Runner
echo ========================================
echo.

REM Activate virtual environment
if not exist .venv (
    echo Error: Virtual environment not found!
    echo Please run: python -m venv .venv
    exit /b 1
)

call .venv\Scripts\activate.bat

REM Run tests with coverage
echo Running tests with coverage...
echo.

pytest tests/ ^
    --verbose ^
    --cov=src ^
    --cov-report=html ^
    --cov-report=term ^
    --junitxml=test-results.xml

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [X] Tests failed!
    exit /b 1
)

echo.
echo [OK] All tests passed!
echo.
echo Coverage report: htmlcov\index.html
echo Test results: test-results.xml

exit /b 0
