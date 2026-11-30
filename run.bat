@echo off
title DevstartBridge (8000)
color 0B
echo ================================================================
echo   Devstart Bridge
echo ================================================================
echo.
echo Kutubxonalar tekshirilmoqda...
pip install -r requirements.txt
echo.
echo ================================================================
echo  🌐 Asosiy Web Sayt:          http://localhost:8000
echo  🛡️ To'g'ridan-to'g'ri Admin: http://localhost:8000/admin
echo  📖 Swagger API Docs:         http://localhost:8000/docs
echo  👤 mentor panel:             http://localhost:8000/mentor
echo ================================================================
echo.
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
pause

