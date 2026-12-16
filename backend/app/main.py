
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.app.router.engine import router
from backend.app.retrieval.engine import knowledge_engine
from backend.app.monitoring.engine import resource_monitor
from backend.app.cache.engine import query_cache
from backend.app.database.engine import database
from backend.app.verification.engine import answer_verifier


# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("NEXORA")


# Storage configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DOCUMENT_DIR = PROJECT_ROOT / "data" / "documents"
DOCUMENT_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 15 * 1024 * 1024


# Application lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("NEXORA: Loading saved documents...")

    for file_path in DOCUMENT_DIR.iterdir():

        if file_path.suffix.lower() not in [".pdf", ".txt"]:
            continue

        try:
            result = knowledge_engine.add_document(str(file_path))

            logger.info(
                "Loaded %s (%s chunks)",
                file_path.name,
                result.get("chunks_added", 0)
            )

        except Exception as exc:
            logger.exception(
                "Could not load %s: %s",
                file_path.name,
                exc
            )

    database.save_log(
        "startup",
        "NEXORA application started and saved documents loaded."
    )

    logger.info("NEXORA: Document loading completed.")

    yield

    logger.info("NEXORA: Application shutting down.")


# Application configuration
app = FastAPI(
    title="NEXORA Intelligence Platform",
    description="Adaptive Resource-Aware Local Intelligence Platform",
    version="1.5.0",
    lifespan=lifespan
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://nexora-three-coral.vercel.app"
],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"]
)


# Request models
class RouteRequest(BaseModel):
    query: str = Field(min_length=1, max_length=5000)


class KnowledgeSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=5000)
    top_k: int = Field(default=5, ge=1, le=10)


# Root endpoint
@app.get("/")
def root():

    return {
        "project": "NEXORA",
        "status": "running",
        "message": "Adaptive Resource-Aware Local Intelligence Platform",
        "version": app.version
    }


# Health endpoint
@app.get("/api/v1/health")
def health_check():

    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# Resource monitoring
@app.get("/api/v1/resource-status")
def resource_status():

    return resource_monitor.get_resource_status()


# Cache status
@app.get("/api/v1/cache/status")
def cache_status():

    return query_cache.get_stats()


# Database status
@app.get("/api/v1/database/status")
def database_status():

    return database.get_database_stats()


# Database search history
@app.get("/api/v1/database/history")
def database_history():

    return {
        "search_history": database.get_search_history(limit=20)
    }


# Intelligent routing
@app.post("/api/v1/route")
def route_request(payload: RouteRequest):

    query = payload.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty."
        )

    decision = router.decide(query)

    database.save_log(
        "routing",
        f"Query classified as {decision.complexity}; "
        f"strategy: {decision.strategy}"
    )

    return {
        "query": query,
        "strategy": decision.strategy,
        "complexity": decision.complexity,
        "reason": decision.reason,
        "available_ram_gb": decision.available_ram_gb,
        "cpu_percent": decision.cpu_percent
    }


# Document upload
@app.post("/api/v1/knowledge/upload")
async def upload_document(file: UploadFile = File(...)):

    original_name = Path(file.filename or "").name
    extension = Path(original_name).suffix.lower()

    if extension not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported."
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 15 MB size limit."
        )

    stored_name = f"{uuid4().hex}_{original_name}"
    file_path = DOCUMENT_DIR / stored_name

    try:
        file_path.write_bytes(content)

        result = knowledge_engine.add_document(str(file_path))

        result["original_filename"] = original_name

        query_cache.clear()

        database.save_log(
            "document_upload",
            f"Uploaded document: {original_name}"
        )

        return {
            "status": "success",
            "message": "Document uploaded and indexed.",
            "document": result
        }

    except Exception as exc:

        file_path.unlink(missing_ok=True)

        logger.exception("Document processing failed.")

        raise HTTPException(
            status_code=400,
            detail=f"Document processing failed: {str(exc)}"
        )

    finally:
        await file.close()


# Knowledge search with verification
@app.post("/api/v1/knowledge/search")
def search_knowledge(payload: KnowledgeSearchRequest):

    query = payload.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty."
        )

    cache_key = f"{query.lower()}:{payload.top_k}"

    # Check cache
    cached_result = query_cache.get(cache_key)

    if cached_result is not None:

        results = cached_result.get("results", [])

        verification = answer_verifier.verify(
            query,
            results
        )

        database.save_search(
            query,
            cached_result["result_count"],
            True
        )

        return {
            **cached_result,
            "verification": verification,
            "cache_hit": True
        }

    # Perform knowledge retrieval
    results = knowledge_engine.search(
        query,
        payload.top_k
    )

    # Verify retrieved evidence
    verification = answer_verifier.verify(
        query,
        results
    )

    response = {
        "query": query,
        "result_count": len(results),
        "evidence_found": len(results) > 0,
        "message": (
            "Relevant evidence retrieved."
            if results
            else "No matching evidence found in uploaded documents."
        ),
        "results": results,
        "verification": verification
    }

    # Save response in cache
    query_cache.set(cache_key, response)

    # Save search history in SQLite
    database.save_search(
        query,
        len(results),
        False
    )

    return {
        **response,
        "cache_hit": False
    }
