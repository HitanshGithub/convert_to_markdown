@echo off
REM ---- MarkItDown Web UI launcher (Windows) ----
REM Double-click this file to start the server, then open http://localhost:8000

cd /d "%~dp0"

echo Starting MarkItDown Web UI on http://localhost:8000
echo Press Ctrl+C to stop.
echo.

python -m uvicorn app:app --host 127.0.0.1 --port 8000

pause
