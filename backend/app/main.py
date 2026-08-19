from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import logger
from app.middleware.cors import setup_cors
from app.api.resume import router as resume_router
from app.api.routes.application import router as application_router

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
)

setup_cors(app)
app.include_router(resume_router)
app.include_router(application_router)

@app.on_event("startup")
def startup():
    logger.info("Application Started")


@app.get("/")
def root():
    logger.info("Root endpoint called")

    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "debug": settings.DEBUG,
        "upload_directory": settings.UPLOAD_DIR,
        "max_file_size": settings.MAX_FILE_SIZE,
        "message": "Backend Running 🚀",
    }