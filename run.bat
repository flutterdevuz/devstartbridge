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
echo  🌐 Asosiy Web Sayt:          https://devstartbridge.uz / http://localhost:8000
echo  🛡️ Maxfiy Admin Panel:       https://mkmkmkmkmkwoqqpsow.devstartbridge.uz
echo  👤 Mentor / Menejer Portali: https://manager.devstartbridge.uz
echo  📖 Swagger API Docs:         https://api.devstartbridge.uz/docs
echo ================================================================
echo.
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
pause

