import uvicorn
from fastapi import APIRouter, BackgroundTasks, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.services.alert_service import analyze_and_notify
from app.utils.logger import setup_logger

logger = setup_logger(
    {
        "log": {
            "level": settings.LOG_LEVEL,
            "file": settings.LOG_FILE,
            "max_size_mb": settings.LOG_MAX_SIZE_MB,
            "backup_count": settings.LOG_BACKUP_COUNT,
        }
    }
)

app = FastAPI(title=settings.APP_NAME)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

router = APIRouter()


@router.get("/health")
async def health_check():
    return {"status": "ok"}


@router.post("/webhook/alertmanager")
async def alertmanager_webhook(payload: dict, background_tasks: BackgroundTasks):
    """Accept an Alertmanager payload and process it without blocking Alertmanager."""
    alerts = payload.get("alerts", [])
    if not isinstance(alerts, list):
        return JSONResponse(status_code=400, content={"detail": "alerts must be a list"})

    background_tasks.add_task(analyze_and_notify, payload)
    return {"status": "accepted", "alerts": len(alerts)}


app.include_router(router)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled exception: {}", exc, exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


if __name__ == "__main__":
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
