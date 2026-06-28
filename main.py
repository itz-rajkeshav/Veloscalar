from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fapilog import get_logger
import time

from db.ConnectPostgress import init_db
from db.ConnectQdrant import ensure_collection
from src.router import track_router, analytics_router, search_router, similar_users_router

logger = get_logger(preset="dev")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    ensure_collection()
    yield


app = FastAPI(title="Veloscalar Analytics API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.time()
    logger.info(f"→ {request.method} {request.url.path}")
    try:
        response = await call_next(request)
        logger.info(f"← {response.status_code} ({time.time() - start:.3f}s)")
        return response
    except Exception as e:
        logger.error(f"Request failed: {e}", exc_info=True)
        raise


app.include_router(track_router)
app.include_router(analytics_router)
app.include_router(search_router)
app.include_router(similar_users_router)


@app.get("/")
def home():
    return {"message": "server started :)"}
