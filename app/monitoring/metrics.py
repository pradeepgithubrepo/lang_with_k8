from fastapi import APIRouter, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

router = APIRouter()


@router.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


REQUEST_COUNT = Counter("rag_http_requests_total", "Total number of HTTP requests")
REQUEST_LATENCY = Histogram(
    "rag_http_request_latency_seconds", "HTTP request latency in seconds"
)
GRAPH_SUCCESS = Counter("langgraph_success_total", "Total successful LangGraph runs")
GRAPH_FAILURE = Counter("langgraph_failure_total", "Total failed LangGraph runs")
REDIS_HIT = Counter("redis_cache_hit_total", "Total Redis cache hits")
REDIS_MISS = Counter("redis_cache_miss_total", "Total Redis cache misses")
