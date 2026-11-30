import uvicorn
from app.config import settings

if __name__ == "__main__":
    host = settings.HOST if settings.HOST else "127.0.0.1"
    port = settings.PORT if settings.PORT else 8000
    print(f"🚀 DevStartBridge server ishga tushmoqda: http://{host}:{port}")
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=settings.RELOAD
    )
