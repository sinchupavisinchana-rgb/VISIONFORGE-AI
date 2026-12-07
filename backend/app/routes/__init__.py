
from app.routes.image_routes import router as image_router
from app.routes.video_routes import router as video_router
from app.routes.analytics_routes import router as analytics_router

__all__ = [
    "image_router",
    "video_router",
    "analytics_router"
]
