from fastapi import Depends, FastAPI, Query
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from app.error_handler import add_exception_handlers
from app.graph_manager import GraphState, build_graph
from app.monitoring.metrics import GRAPH_FAILURE, GRAPH_SUCCESS
from app.monitoring.middleware import MetricsMiddleware
from app.monitoring.metrics import router as metrics_router
from app.security.auth import verify_api_key
from app.state_manager.memory_state import RedisMemory

app = FastAPI(title="Enterprise RAG Agent")
app.add_middleware(MetricsMiddleware)
app.include_router(metrics_router)
add_exception_handlers(app)

memory = RedisMemory()
graph = build_graph()


class QueryRequest(BaseModel):
    question: str = Field(min_length=1)
    session_id: str = Field(default="user123-session", min_length=1)


class QueryResponse(BaseModel):
    final_answer: str


@app.post("/ask", dependencies=[Depends(verify_api_key)], response_model=QueryResponse)
async def ask_question(query: QueryRequest):
    prior_turns = await run_in_threadpool(memory.get_chat_history, query.session_id)
    state: GraphState = {
        "question": query.question,
        "chat_history": prior_turns,
    }
    try:
        result = await run_in_threadpool(graph.invoke, state)
        final_answer = result.get("final_answer", "No answer generated.")
        await run_in_threadpool(
            memory.append_turn, query.session_id, query.question, final_answer
        )
    except Exception:
        GRAPH_FAILURE.inc()
        raise

    GRAPH_SUCCESS.inc()
    return QueryResponse(final_answer=final_answer)


@app.get("/history", dependencies=[Depends(verify_api_key)])
async def get_chat_history(session_id: str = Query(..., min_length=1)):
    history = await run_in_threadpool(memory.get_chat_history, session_id)
    return {"session_id": session_id, "chat_history": history}
