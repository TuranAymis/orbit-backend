from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.api.routes.auth import router as auth_router
from app.api.routes.chats import router as chats_router
from app.api.routes.chat_rooms import router as chat_rooms_router
from app.api.routes.chat_ws import router as chat_ws_router
from app.api.routes.discover import router as discover_router
from app.api.routes.events import router as events_router
from app.api.routes.groups import router as groups_router
from app.api.routes.group_gallery import router as group_gallery_router
from app.api.routes.membership import router as membership_router
from app.api.routes.memberships import router as memberships_router
from app.api.routes.notifications import router as notifications_router
from app.api.routes.payments import router as payments_router
from app.api.routes.profile import router as profile_router
from app.api.routes.settings import router as settings_router
from app.api.routes.users import router as users_router
from app.core.analytics import configure_analytics
from app.core.config import settings, validate_production_settings
from app.core.exceptions import AppException
from app.core.operational_log import OperationalLogMiddleware, configure_operational_logging


class SecurityHeadersMiddleware:
    def __init__(self, app: ASGIApp, *, production: bool) -> None:
        self.app = app
        self.production = production

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["X-Content-Type-Options"] = "nosniff"
                headers["X-Frame-Options"] = "DENY"
                headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
                headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
                if self.production:
                    headers["Strict-Transport-Security"] = "max-age=31536000"
            await send(message)

        await self.app(scope, receive, send_with_headers)


validate_production_settings(settings)
configure_operational_logging()
configure_analytics(settings.ANALYTICS_MODE)

app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    debug=settings.DEBUG,
    description="Orbit backend starter for communities, groups, events, chats, and payments.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(SecurityHeadersMiddleware, production=settings.ENVIRONMENT == "production")
app.add_middleware(OperationalLogMiddleware)


@app.exception_handler(AppException)
async def handle_app_exception(_, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=dict(exc.headers or {}),
    )


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "app": settings.APP_NAME}


app.include_router(auth_router)
app.include_router(membership_router)
app.include_router(notifications_router)
app.include_router(profile_router)
app.include_router(settings_router)
app.include_router(users_router)
app.include_router(discover_router)
app.include_router(groups_router)
app.include_router(group_gallery_router)
app.include_router(memberships_router)
app.include_router(events_router)
app.include_router(chats_router)
app.include_router(chat_rooms_router)
app.include_router(chat_ws_router)
app.include_router(payments_router)
