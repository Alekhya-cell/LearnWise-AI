"""
StudyGap AI - Python FastAPI Backend
Main application entry point.
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import health, users, subjects, quizzes, quiz_results, learning_gaps, chat, progress, dashboard, teacher, flashcards

app = FastAPI(
    title="StudyGap AI API",
    description="AI-Based Educational Study Gap Detection System",
    version="1.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

# CORS middleware - allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount all routers under /api prefix
app.include_router(health.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(subjects.router, prefix="/api")
app.include_router(quizzes.router, prefix="/api")
app.include_router(quiz_results.router, prefix="/api")
app.include_router(learning_gaps.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(progress.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(teacher.router, prefix="/api")
app.include_router(flashcards.router, prefix="/api")


@app.get("/")
async def root():
    return {"message": "StudyGap AI API is running", "docs": "/api/docs"}


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
