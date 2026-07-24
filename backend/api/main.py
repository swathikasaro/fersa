from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import chat, audit
from db.session import db_manager
import uvicorn
from config import get_settings

settings = get_settings()

app = FastAPI(
    title="Fersa AI Agent API",
    description="Backend API for managing stock reservations and orders via NL.",
    version="0.1.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    # 1. Initialize Database Tables
    db_manager.init_db()

from api.routes import chat, audit, auth, dashboard

# Include Routes
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(audit.router, prefix="/api/audit", tags=["Audit"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["Dashboard"])

@app.get("/health")
def health_check():
    return {"status": "ok", "env": settings.app_env}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
