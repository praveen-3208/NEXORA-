
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
from contextlib import asynccontextmanager
import logging
import time
import re

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.app.router.engine import router
from backend.app.retrieval.engine import knowledge_engine
from backend.app.monitoring.engine import resource_monitor
from backend.app.cache.engine import query_cache
from backend.app.database.engine import database
from backend.app.verification.engine import answer_verifier
from backend.app.llm.qa_engine import qa_engine


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("NEXORA")


# --------------------------------------------------
# STORAGE CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DOCUMENT_DIR = PROJECT_ROOT / "data" / "documents"
DOCUMENT_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 15 * 1024 * 1024


# --------------------------------------------------
# FAST EXTRACTIVE ANSWER GENERATOR
# --------------------------------------------------

def build_extractive_answer(query, results, max_sentences=3):
    """
    Extract relevant complete sentences from retrieved documents.

    Uses keyword coverage and retrieval relevance.
    Does not generate unsupported AI statements.
    """

    stopwords = {
        "what", "which", "when", "where", "who", "does",
        "this", "that", "with", "from", "have", "has",
        "are", "the", "and", "for", "how", "why", "was",
        "were", "can", "could", "would", "should", "explain",
        "describe", "tell", "give", "about", "using",
        "provide", "features", "feature", "is", "a", "an",
        "do", "of", "in", "on", "to", "its"
    }

    query_terms = {
        word
        for word in re.findall(r"\b[a-zA-Z0-9]+\b", query.lower())
        if word not in stopwords and len(word) > 1
    }

    if not results or not query_terms:
        return (
            "No concise answer could be extracted "
            "from the available evidence."
        )

    candidates = []
    seen = set()

    metadata_patterns = [
        r"unique test code",
        r"pdf extraction test",
        r"this document tests",
        r"test document",
        r"document is created to test"
    ]

    for result in results:

        text = result.get("text", "")

        if not isinstance(text, str):
            continue

        text = re.sub(
            r"Unique test code:\s*\S+",
            "",
            text,
            flags=re.IGNORECASE
        )

        sentences = re.split(
            r"(?<=[.!?])\s+",
            text.strip()
        )

        for sentence in sentences:

            sentence = sentence.strip()
            normalized = sentence.lower()

            if len(sentence) < 30 or len(sentence) > 350:
                continue

            if any(
                re.search(pattern, normalized)
                for pattern in metadata_patterns
            ):
                continue

            if re.fullmatch(r"[\d\s.)-]+", sentence):
                continue

            sentence_terms = set(
                re.findall(
                    r"\b[a-zA-Z0-9]+\b",
                    normalized
                )
            )

            matched = query_terms.intersection(sentence_terms)

            if not matched:
                continue

            coverage = len(matched) / len(query_terms)

            if len(query_terms) >= 3 and coverage < 0.40:
                continue

            if normalized in seen:
                continue

            seen.add(normalized)

            relevance = result.get("relevance", 0)

            if not isinstance(relevance, (int, float)):
                relevance = 0.0

            relevance = max(
                0.0,
                min(float(relevance), 1.0)
            )

            score = (
                0.70 * coverage
                + 0.20 * relevance
                + 0.10 * min(len(matched) / 4, 1.0)
            )

            if len(sentence) > 220:
                score -= 0.05

            candidates.append((score, sentence))

    if not candidates:
        return (
            "Relevant documents were found, but no sufficiently "
            "relevant complete answer could be extracted. "
            "Please review the evidence sources."
        )

    candidates.sort(
        key=lambda item: item[0],
        reverse=True
    )

    selected = [
        sentence
        for _, sentence in candidates[:max_sentences]
    ]

    return " ".join(selected)


# --------------------------------------------------
# APPLICATION LIFESPAN
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("NEXORA: Loading saved documents...")

    for file_path in DOCUMENT_DIR.iterdir():

        if file_path.suffix.lower() not in [".pdf", ".txt"]:
            continue

        try:

            result = knowledge_engine.add_document(
                str(file_path)
            )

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


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = FastAPI(
    title="NEXORA Intelligence Platform",
    description="Adaptive Resource-Aware Local Intelligence Platform",
    version="1.5.0",
    lifespan=lifespan
)


# --------------------------------------------------
# CORS
# --------------------------------------------------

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


# --------------------------------------------------
# REQUEST MODELS
# --------------------------------------------------

class RouteRequest(BaseModel):
    query: str = Field(min_length=1, max_length=5000)


class KnowledgeSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=5000)
    top_k: int = Field(default=5, ge=1, le=10)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=5000)
    user_id: str | None = None


# --------------------------------------------------
# ROOT
# --------------------------------------------------

@app.get("/")
def root():

    return {
        "project": "NEXORA",
        "status": "running",
        "message": "Adaptive Resource-Aware Local Intelligence Platform",
        "version": app.version
    }


# --------------------------------------------------
# HEALTH
# --------------------------------------------------

@app.get("/api/v1/health")
def health_check():

    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# --------------------------------------------------
# RESOURCE MONITORING
# --------------------------------------------------

@app.get("/api/v1/resource-status")
def resource_status():

    return resource_monitor.get_resource_status()


# --------------------------------------------------
# CACHE STATUS
# --------------------------------------------------

@app.get("/api/v1/cache/status")
def cache_status():

    return query_cache.get_stats()


# --------------------------------------------------
# DATABASE STATUS
# --------------------------------------------------

@app.get("/api/v1/database/status")
def database_status():

    return database.get_database_stats()


# --------------------------------------------------
# DATABASE HISTORY
# --------------------------------------------------

@app.get("/api/v1/database/history")
def database_history():

    return {
        "search_history": database.get_search_history(limit=20)
    }


# --------------------------------------------------
# ADAPTIVE INTELLIGENT ROUTING
# --------------------------------------------------

@app.post("/api/v1/route")
def route_request(payload: RouteRequest):

    start_time = time.perf_counter()

    query = payload.query.strip()

    if not query:

        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty."
        )

    decision = router.decide(query)

    logger.info(
        "Routing decision: strategy=%s complexity=%s",
        decision.strategy,
        decision.complexity
    )

    cache_key = f"route:{decision.strategy}:{query.lower()}"

    cached_result = query_cache.get(cache_key)

    if cached_result is not None:

        response = {
            **cached_result,
            "cache_hit": True,
            "original_execution_path": cached_result.get(
                "execution_path",
                "unknown"
            ),
            "execution_path": "cache"
        }

    else:

        try:

            if decision.strategy == "local_ai":

                logger.info(
                    "Executing local AI through Ollama."
                )

                result = qa_engine.ask(query)

                response = {
                    "answer": result["answer"],
                    "sources": result["sources"],
                    "confidence": result["confidence"],
                    "status": result["status"],
                    "execution_path": "ollama_qwen_local",
                    "fallback_used": False,
                    "cache_hit": False
                }

            else:

                logger.info(
                    "Executing BM25 retrieval using strategy: %s",
                    decision.strategy
                )

                top_k = (
                    3 if decision.strategy == "lightweight" else 5
                )

                results = knowledge_engine.search(
                    query,
                    top_k
                )

                verification = answer_verifier.verify(
                    query,
                    results
                )

                response = {
                    "answer": (
                        build_extractive_answer(query, results)
                        if results
                        else "No relevant document evidence was found."
                    ),
                    "sources": results,
                    "confidence": verification["confidence"],
                    "status": (
                        "evidence_found"
                        if results
                        else "no_evidence"
                    ),
                    "execution_path": (
                        "bm25_lightweight_retrieval"
                        if decision.strategy == "lightweight"
                        else "bm25_fast_retrieval"
                    ),
                    "fallback_used": False,
                    "cache_hit": False
                }

            query_cache.set(
                cache_key,
                response
            )

        except Exception as exc:

            if decision.strategy != "local_ai":

                logger.exception(
                    "Selected BM25 execution path failed."
                )

                raise HTTPException(
                    status_code=503,
                    detail=f"Selected execution path failed: {exc}"
                )

            logger.warning(
                "Local AI unavailable. Activating BM25 offline fallback: %s",
                exc
            )

            try:

                results = knowledge_engine.search(
                    query,
                    5
                )

                verification = answer_verifier.verify(
                    query,
                    results
                )

                response = {
                    "answer": (
                        "Local AI is unavailable. Offline BM25 fallback "
                        "retrieved document evidence. No AI-generated "
                        "answer was produced."
                        if results
                        else "Local AI is unavailable. No relevant "
                             "document evidence was found."
                    ),
                    "sources": results,
                    "confidence": verification["confidence"],
                    "status": (
                        "offline_fallback_evidence_found"
                        if results
                        else "offline_fallback_no_evidence"
                    ),
                    "execution_path": "bm25_offline_fallback",
                    "fallback_used": True,
                    "cache_hit": False
                }

                logger.info(
                    "BM25 offline fallback completed. Evidence count: %s",
                    len(results)
                )

            except Exception as fallback_exc:

                logger.exception(
                    "BM25 offline fallback failed."
                )

                raise HTTPException(
                    status_code=503,
                    detail=f"Offline fallback failed: {fallback_exc}"
                )

    latency_ms = round(
        (time.perf_counter() - start_time) * 1000,
        2
    )

    database.save_log(
        "routing",
        (
            f"Complexity: {decision.complexity}; "
            f"selected: {decision.strategy}; "
            f"executed: {response['execution_path']}; "
            f"fallback: {response.get('fallback_used', False)}"
        )
    )

    return {
        "query": query,
        "strategy": decision.strategy,
        "selected_strategy": decision.strategy,
        "complexity": decision.complexity,
        "reason": decision.reason,
        "available_ram_gb": decision.available_ram_gb,
        "cpu_percent": decision.cpu_percent,
        "latency_ms": latency_ms,
        "answer": response["answer"],
        "sources": response["sources"],
        "confidence": response["confidence"],
        "status": response["status"],
        "execution_path": response["execution_path"],
        "original_execution_path": response.get(
            "original_execution_path"
        ),
        "fallback_used": response["fallback_used"],
        "cache_hit": response["cache_hit"]
    }


# --------------------------------------------------
# DOCUMENT UPLOAD
# --------------------------------------------------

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

        result = knowledge_engine.add_document(
            str(file_path)
        )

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

        logger.exception(
            "Document processing failed."
        )

        raise HTTPException(
            status_code=400,
            detail=f"Document processing failed: {str(exc)}"
        )

    finally:

        await file.close()


# --------------------------------------------------
# KNOWLEDGE SEARCH WITH VERIFICATION
# --------------------------------------------------

@app.post("/api/v1/knowledge/search")
def search_knowledge(payload: KnowledgeSearchRequest):

    query = payload.query.strip()

    if not query:

        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty."
        )

    cache_key = f"{query.lower()}:{payload.top_k}"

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

    results = knowledge_engine.search(
        query,
        payload.top_k
    )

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

    query_cache.set(
        cache_key,
        response
    )

    database.save_search(
        query,
        len(results),
        False
    )

    return {
        **response,
        "cache_hit": False
    }


# --------------------------------------------------
# LOCAL AI QUESTION ANSWERING
# --------------------------------------------------

@app.post("/api/v1/ask")
def ask_question(payload: AskRequest):

    question = payload.question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:

        result = qa_engine.ask(question)

        database.save_search(
            question,
            len(result["sources"]),
            False
        )

        database.save_log(
            "question_answering",
            f"Question answered with status: {result['status']}"
        )

        return result

    except RuntimeError as exc:

        logger.exception(
            "Local AI generation failed."
        )

        raise HTTPException(
            status_code=503,
            detail=str(exc)
        )

    except Exception:

        logger.exception(
            "Question answering failed."
        )

        raise HTTPException(
            status_code=500,
            detail="Question answering failed."
        )
