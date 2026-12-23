from uuid import uuid4
from fastapi import FastAPI, HTTPException
from app.config import get_settings
from app.schemas import ChatRequest, ChatResponse
from app.agent.runtime import run_agent

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="A tool-using airline customer-support agent. Day 1 includes a synthetic read-only airline adapter.",
)


@app.get("/health")
def health():
    return {"status": "ok", "provider": settings.llm_provider, "version": app.version}


@app.get("/api/tools")
def list_tools():
    from app.tools.registry import TOOL_SPECS
    return [{"name": t.name, "description": t.description} for t in TOOL_SPECS]


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        answer, tools_used, provider, model = run_agent(request.message)
        return ChatResponse(
            conversation_id=request.conversation_id or str(uuid4()),
            answer=answer,
            tools_used=tools_used,
            provider=provider,
            model=model,
        )
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Agent request failed: {exc}") from exc
