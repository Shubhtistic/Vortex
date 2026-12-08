import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from granian.utils.proxies import wrap_asgi_with_proxy_headers
from scalar_fastapi import get_scalar_api_reference

from src.vortex.api.middleware import CORSMiddlewareWithSettings, log_requests
from src.vortex.api.responses import ApiResponse
from src.vortex.api.routers import router as api_router
from src.vortex.events.buffer import start_event_buffer, stop_event_buffer
from src.vortex.infrastructure.config import get_settings
from src.vortex.infrastructure.logging_config import setup_logging
from src.vortex.infrastructure.redis_client import close_redis, init_redis
from src.vortex.infrastructure.redpanda_client import RedpandaProducer

logger = logging.getLogger(__name__)

# -- setup the loggger ---
setup_logging()


# --- lifespan handler ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await init_redis()
        logger.info("Application startup completed")
        await RedpandaProducer.start()
        await start_event_buffer()

        yield
    except Exception:
        logger.exception("Application lifecycle failed")
        raise
    finally:
        await stop_event_buffer()
        await RedpandaProducer.stop()
        await close_redis()
        logger.info("Application shutdown completed")


# --- create app ---
app = FastAPI(lifespan=lifespan)


# --- exception handler ---


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning(
        "HTTP exception",
        extra={"status_code": exc.status_code, "path": request.url.path},
    )
    return ApiResponse.error(message=exc.detail, code=exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    logger.warning("Request validation failed", extra={"path": request.url.path})
    return ApiResponse.error(
        message="Validation failed",
        code=422,
        data=None,
        meta={
            "path": str(request.url),
            "errors": exc.errors(),
        },
    )


# ===== Add Middlewares ====

# --- Cors Middleware Policy ---
app.add_middleware(CORSMiddlewareWithSettings)

# --- logging midleware ---
if get_settings().app.environment.lower() != "live":

    @app.middleware("http")
    async def request_logging_middleware(request: Request, call_next):
        return await log_requests(request, call_next)


# --- imports routers ---
app.include_router(api_router)


# --- scalar docs ---
@app.get("/", include_in_schema=False)
async def scalar():
    return get_scalar_api_reference(openapi_url=app.openapi_url)


# Granian does not automatically trust forwarded headers. Only honor them when
# the connecting proxy is inside the configured Docker network CIDR(s).
trusted_proxy_hosts = [
    host.strip()
    for host in os.getenv("GRANIAN_PROXY_TRUSTED_HOSTS", "172.16.0.0/12").split(",")
    if host.strip()
]
app = wrap_asgi_with_proxy_headers(app, trusted_hosts=trusted_proxy_hosts)
