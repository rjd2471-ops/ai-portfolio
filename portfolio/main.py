
from core.config import get_settings
from fastapi import HTTPException,Request,FastAPI
from core.db import (
    create_connection_pool,
    check_database_connection
)
from contextlib import asynccontextmanager
from features.profile.router import router as profile_router
from features.education.router import router as education_router
from features.experiences.router import router as experience_router
from features.achievements.router import router as achivements_router
from features.skills.router import router as skills_router
from features.projects.router import router as projects_router
from features.project_skills.router import router as project_skills_router
from features.posts.router import router as posts_router
from features.media.router import router as media_router
from features.ai_assistant.router import router as ai_router
from features.admin.router import router as admin_router
from features.admin.content import router as content_router

from fastapi.middleware.cors import CORSMiddleware

# Manage the database connection pool lifecycle.
@asynccontextmanager
async def lifespan(app: FastAPI):

    settings = get_settings()

    # Create and open the connection pool.
    pool = create_connection_pool(settings.DATABASE_URL)
    pool.open(wait=False)

    # Make the pool available to API endpoints.
    app.state.db_pool = pool

    yield

    # Close the pool when the backend shuts down.
    pool.close()


# Create and configure the FastAPI application.
def create_app() -> FastAPI:

    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        description="Personal Portfolio Backend",
        version="1.0.0",
        lifespan=lifespan
    )

    # Allow the local frontend to communicate with this backend.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "https://rajveer-ai-portfolio.vercel.app"
        ],
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Content-Type","Authorization"]
    )
    return app

app = create_app()


# Check whether the backend is running.
@app.get("/health")
def health_check():

    settings = get_settings()

    return {
        "status": "healthy",
        "application": settings.APP_NAME
    }


# Check whether PostgreSQL is accessible.
@app.get("/health/db")
def database_health_check(request: Request):

    pool = request.app.state.db_pool

    try:
        check_database_connection(pool)

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:
        raise HTTPException (
            status_code= 503,
            detail= "Database connection failed.")



app.include_router(profile_router,prefix="/api/v1")
app.include_router(education_router,prefix="/api/v1")
app.include_router(experience_router,prefix="/api/v1")
app.include_router(achivements_router,prefix="/api/v1")
app.include_router(skills_router,prefix="/api/v1")
app.include_router(projects_router,prefix="/api/v1")
app.include_router(project_skills_router, prefix="/api/v1")
app.include_router(posts_router, prefix="/api/v1")
app.include_router(media_router, prefix="/api/v1")
app.include_router(ai_router,prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")
app.include_router(content_router, prefix="/api/v1")