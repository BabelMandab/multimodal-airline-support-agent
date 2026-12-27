from base64 import b64encode
import json
import logging
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse

from app.config import get_settings
from app.schemas import ChatRequest, ChatResponse
from app.agent.runtime import run_agent
from app.conversations import conversation_store
from app.observability import request_metrics
from app.rate_limit import FixedWindowRateLimiter

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="0.3.0",
    description="Airline support assistant with a synthetic read-only airline adapter, chat UI, and conversation context.",
)
WEB_DIR = Path(__file__).parent / "web"
MAX_IMAGE_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
logger = logging.getLogger("airline_support")
rate_limiter = FixedWindowRateLimiter(
    limit=settings.rate_limit_requests,
    window_seconds=settings.rate_limit_window_seconds,
)


@app.middleware("http")
async def request_observability(request, call_next):
    """Attach a request ID, enforce API limits and log metadata without request bodies."""
    request_id = uuid4().hex
    started = perf_counter()
    path = request.url.path
    status_code = 500

    if path.startswith("/api/"):
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                too_large = int(content_length) > settings.max_request_bytes
            except ValueError:
                too_large = True
            if too_large:
                response = JSONResponse(
                    status_code=413,
                    content={"detail": "Request body is too large.", "request_id": request_id},
                )
                response.headers["X-Request-ID"] = request_id
                elapsed = (perf_counter() - started) * 1000
                request_metrics.record(path, 413, elapsed)
                logger.info(json.dumps({
                    "event": "http_request", "request_id": request_id, "path": path,
                    "status_code": 413, "latency_ms": round(elapsed, 2),
                }))
                return response

        client_ip = request.client.host if request.client else "unknown"
        if not rate_limiter.allow(client_ip):
            response = JSONResponse(
                status_code=429,
                content={"detail": "Too many requests. Please wait and try again.", "request_id": request_id},
            )
            response.headers["X-Request-ID"] = request_id
            elapsed = (perf_counter() - started) * 1000
            request_metrics.record(path, 429, elapsed)
            logger.info(json.dumps({
                "event": "http_request", "request_id": request_id, "path": path,
                "status_code": 429, "latency_ms": round(elapsed, 2),
            }))
            return response

    try:
        response = await call_next(request)
        status_code = response.status_code
    except Exception:
        elapsed = (perf_counter() - started) * 1000
        logger.error(json.dumps({
            "event": "http_request_error", "request_id": request_id, "path": path,
            "status_code": status_code, "latency_ms": round(elapsed, 2),
        }))
        response = JSONResponse(
            status_code=500,
            content={"detail": "An unexpected server error occurred.", "request_id": request_id},
        )

    elapsed = (perf_counter() - started) * 1000
    request_metrics.record(path, status_code, elapsed)
    response.headers["X-Request-ID"] = request_id
    logger.info(json.dumps({
        "event": "http_request", "request_id": request_id, "path": path,
        "status_code": status_code, "latency_ms": round(elapsed, 2),
    }))
    return response


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(WEB_DIR / "index.html")


@app.get("/metrics")
def metrics():
    """Return low-cardinality process metrics; prompts and user data are never included."""
    return request_metrics.snapshot()


@app.get("/health")
def health():
    return {
        "status": "ok",
        "provider": settings.llm_provider,
        "version": app.version,
        "active_conversations": conversation_store.count(),
    }


@app.get("/api/tools")
def list_tools():
    from app.tools.registry import TOOL_SPECS
    return [{"name": tool.name, "description": tool.description} for tool in TOOL_SPECS]


def _looks_like_image(content_type: str, raw: bytes) -> bool:
    if content_type == "image/png":
        return raw.startswith(b"\x89PNG\r\n\x1a\n")
    if content_type == "image/jpeg":
        return raw.startswith(b"\xff\xd8\xff")
    if content_type == "image/webp":
        return len(raw) >= 12 and raw[:4] == b"RIFF" and raw[8:12] == b"WEBP"
    return False


def _handle_chat(message: str, conversation_id: str | None, image_data_url: str | None = None):
    key, history = conversation_store.get_or_create(conversation_id)
    try:
        answer, tools_used, provider, model = run_agent(
            message, history=history, image_data_url=image_data_url
        )
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Agent request failed: {exc}") from exc

    conversation_store.append(key, message or "[Image attachment]", answer)
    return ChatResponse(
        conversation_id=key,
        answer=answer,
        tools_used=tools_used,
        provider=provider,
        model=model,
        context_messages=len(history),
        attachment_processed=bool(image_data_url and provider != "demo"),
    )


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    return _handle_chat(request.message, request.conversation_id)


@app.post("/api/chat/attachment", response_model=ChatResponse)
async def chat_with_attachment(
    message: str = Form(default="Please describe this travel-related image."),
    conversation_id: str | None = Form(default=None),
    image: UploadFile = File(...),
):
    content_type = (image.content_type or "").lower()
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=415, detail="Upload a JPEG, PNG, or WEBP image.")
    raw = await image.read(MAX_IMAGE_BYTES + 1)
    if not raw:
        raise HTTPException(status_code=400, detail="The uploaded image is empty.")
    if len(raw) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image must be 5 MB or smaller.")
    if not _looks_like_image(content_type, raw):
        raise HTTPException(status_code=400, detail="The file contents do not match the selected image type.")

    data_url = f"data:{content_type};base64,{b64encode(raw).decode('ascii')}"
    # The image is processed in memory and is not written to disk.
    return _handle_chat(message[:4000], conversation_id, data_url)


@app.delete("/api/conversations/{conversation_id}")
def clear_conversation(conversation_id: str):
    return {
        "cleared": conversation_store.clear(conversation_id),
        "conversation_id": conversation_id,
    }
