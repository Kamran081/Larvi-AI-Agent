import sys
import uvicorn
from app.config import settings

def main():
    print("=" * 60)
    print("🤖 Starting Larvi — Autonomous Email & Calendar AI Agent")
    print(f"🌐 Server running at: http://{settings.HOST}:{settings.PORT}")
    print(f"📁 Mode: {settings.LARVI_MODE.upper()}")
    print("=" * 60)
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )

if __name__ == "__main__":
    main()
