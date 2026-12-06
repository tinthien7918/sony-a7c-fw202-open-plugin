@echo off
cd /d "%~dp0"
echo Starting A7C LUT Studio at http://127.0.0.1:8765 ...
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8765"
python -m http.server 8765 --bind 127.0.0.1
pause
