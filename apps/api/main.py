from typing import Optional
from fastapi import Query
from core.queries import get_recent_events, get_recent_clusters, get_cluster_by_hash
from core.analytics import count_errors_by_minute, detect_spikes
from core.rca import rca_for_cluster


from fastapi import FastAPI
from dotenv import load_dotenv
#import structlog
from contextlib import asynccontextmanager
from core.storage import init_db

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # create tables every start (needed for :memory:)
    yield

app = FastAPI(lifespan=lifespan)

load_dotenv()  # loads variables from .env (later we’ll add OPENAI_API_KEY, etc.)
#log = structlog.get_logger()

app = FastAPI(title="AI Ops Log Analyzer", version="0.0.1")

from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI(title="AI Ops Log Analyzer", version="0.1.0")

@app.get("/healthz")
def healthz():
    try:
        # ultra-safe: don't import anything else here
        return {"status": "ok", "service": "ai-ops-log-analyzer"}
    except Exception as e:
        # never crash healthz; always return JSON
        return JSONResponse(status_code=503, content={"status": "degraded", "error": str(e)})


from fastapi.middleware.cors import CORSMiddleware

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "https://euphonious-cuchufli-535552.netlify.app",  # your Netlify site
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.get("/healthz")
def healthz():
    """
    Liveness endpoint: lets us and orchestration (Docker/K8s) know the API is alive.
    """
    log.info("healthz_ok")
    return {"status": "ok", "service": "ai-ops-log-analyzer"}

@app.get("/events/recent")
def api_recent_events(limit: int = Query(50, ge=1, le=500)):
    """
    Return most recent events (debugging & UI list).
    """
    return {"items": get_recent_events(limit=limit)}

@app.get("/clusters/recent")
def api_recent_clusters(window_minutes: int = Query(60, ge=1, le=10080), limit: int = Query(50, ge=1, le=500)):
    """
    Return recent clusters aggregated by template_hash over a time window.
    window_minutes: how far back to look (default 60 mins)
    """
    return {"items": get_recent_clusters(window_minutes=window_minutes, limit=limit)}

@app.get("/clusters/{thash}")
def api_cluster_detail(thash: str, limit: int = Query(100, ge=1, le=1000)):
    """
    Drill-down: recent events for a specific cluster hash.
    """
    return {"items": get_cluster_by_hash(thash=thash, limit=limit)}

@app.get("/anomalies/errors")
def api_error_anomalies(window_minutes: int = Query(60, ge=5, le=10080),
                        app: str | None = None,
                        z: float = Query(3.0, ge=1.0, le=5.0)):
    """
    Simple anomaly check on ERROR counts per minute.
    - window_minutes: lookback window
    - app: optional filter for a single app/service
    - z: # of standard deviations over mean to define a spike (default 3.0)
    """
    counts = count_errors_by_minute(window_minutes=window_minutes, app=app)
    result = detect_spikes(counts, z=z)
    return {"series": counts, "result": result}

@app.get("/rca/cluster/{thash}")
def api_rca_cluster(thash: str, window_minutes: int = Query(60, ge=5, le=10080), sample_limit: int = Query(20, ge=3, le=50)):
    """
    Run RCA for a cluster (template_hash).
    Returns structured JSON: summary, root_cause, diagnostic_steps, remediation_steps, confidence.
    """
    return rca_for_cluster(thash=thash, window_minutes=window_minutes, sample_limit=sample_limit)


from fastapi import APIRouter
from scripts.run_ingestor_test import main as seed_main

seed_router = APIRouter()

@seed_router.post("/admin/seed")
def seed():
    seed_main()  # reads logs/sample.log in the container and writes to the DB
    return {"ok": True}

app.include_router(seed_router)
