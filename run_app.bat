@echo off
echo ============================================================
echo Starting DocuMind AI (Backend + Frontend)
echo ============================================================

cd /d "%~dp0"

echo 1. Ensuring Database is initialized and seeded...
python scripts/seed_db.py

echo 2. Launching FastAPI Backend on http://127.0.0.1:8000 in background...
start "DocuMind Backend API" cmd /k "cd /d "%~dp0backend" && uvicorn app.main:app --reload --port 8000"

echo 3. Launching Vite Frontend on http://localhost:5173...
start "DocuMind Frontend UI" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo ============================================================
echo Both servers launched!
echo - Frontend UI:   http://localhost:5173
echo - Backend API:    http://localhost:8000
echo - Swagger Docs:   http://localhost:8000/docs
echo - Demo Login:     demo@documind.ai / password123
echo ============================================================
