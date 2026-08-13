@echo off
echo Starting AI Campus CCTV Dashboard in Demo Mode...
cd /d "C:\Users\2FIN\OneDrive\Desktop\Ai Camera for Campus\ai_cctv_system"
echo.
echo Opening browser at http://127.0.0.1:5000
timeout /t 2 /nobreak
start http://127.0.0.1:5000
echo.
echo Starting Python server... (this will run the CCTV app)
python web_app_debug.py
pause
