"""FastAPI application entry point."""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api import auth, cameras, streams
from app.websocket.manager import websocket_manager
from app.storage.manager import check_database_availability, get_storage_mode
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(cameras.router)
app.include_router(streams.router)


@app.get("/health", tags=["health"])
async def health_check() -> dict:
    """
    Health check endpoint.
    
    Returns:
        Health status
    """
    db_available = await check_database_availability()
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "storage_mode": get_storage_mode(),
        "database_available": db_available
    }


@app.on_event("startup")
async def startup_event():
    """Initialize on startup."""
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    db_available = await check_database_availability()
    mode = get_storage_mode()
    logger.info(f"Storage mode: {mode}")
    if not db_available:
        logger.warning("Database not available - using in-memory storage")
    else:
        logger.info("Database connection established")


@app.websocket("/ws/events")
async def websocket_events(websocket: WebSocket) -> None:
    """
    WebSocket endpoint for receiving real-time events.
    
    Events include:
    - camera.online
    - camera.offline
    - stream.started
    - stream.stopped
    - stream.error
    """
    await websocket_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and handle incoming messages if needed
            # For now, we only broadcast events, so we just wait
            data = await websocket.receive_text()
            # Echo back or handle client messages if needed
            await websocket_manager.send_personal_message(
                {"message": "Event subscription active"},
                websocket
            )
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
