from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base, migrate_schema
from app.routers import analyses, knowledge, reports, validation, analytics

migrate_schema()
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="GreenChem Copilot",
    description="AI-Powered Green Chemistry Assistant",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3001", "http://frontend:80"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyses.router)
app.include_router(knowledge.router)
app.include_router(reports.router)
app.include_router(validation.router)
app.include_router(analytics.router)


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "service": "greenchen-copilot", "version": "2.0.0"}
