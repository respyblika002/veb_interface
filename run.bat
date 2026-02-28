@echo off
chcp 65001 >nul
echo ============================================
echo  1C Conditioner - Запуск
echo ============================================

if not exist "venv" (
    echo Создание venv...
    python -m venv venv
)
call venv\Scripts\activate
pip install -r requirements.txt -q

echo.
echo  Бэкенд:  http://localhost:8000/docs
echo  Фронт:   http://localhost:8501
echo ============================================

start "Backend" cmd /k "call venv\Scripts\activate && cd backend && uvicorn main:app --reload --port 8000"
timeout /t 3 >nul
start "Frontend" cmd /k "call venv\Scripts\activate && streamlit run frontend\app.py --server.port 8501"
