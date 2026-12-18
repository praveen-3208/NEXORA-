# NEXORA – Adaptive Resource-Aware Local Intelligence Platform

NEXORA is an adaptive, resource-aware local intelligence platform that combines system resource monitoring, intelligent query routing, document knowledge retrieval, local AI processing, caching, and evidence verification.

It is designed to select suitable processing strategies according to query complexity and available system resources, while supporting local document-based question answering.

## Features

- **CPU Monitoring:** Tracks CPU utilization.
- **RAM Monitoring:** Monitors available system memory.
- **Adaptive Query Routing:** Selects processing strategies based on query complexity and system resources.
- **FAST Retrieval:** Uses lightweight BM25-based retrieval for simple queries.
- **Local AI Processing:** Integrates Ollama with the `qwen2.5:1.5b` model for complex queries.
- **Knowledge Retrieval:** Supports PDF and TXT document ingestion and search.
- **Response Caching:** Reduces repeated query processing time.
- **Evidence Verification:** Estimates retrieval support using query-term coverage and evidence relevance.
- **Search History:** Stores search records using SQLite.
- **Web Dashboard:** Provides a frontend for monitoring, document interaction, and adaptive routing.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI |
| Database | SQLite |
| Retrieval | BM25 and keyword matching |
| Local AI | Ollama, Qwen 2.5 1.5B |
| Document Processing | PyMuPDF and supported extraction tools |
| Resource Monitoring | psutil |
| Testing | pytest |

## Architecture

```text
User Query
    |
    v
Resource Monitoring
(CPU and RAM)
    |
    v
Intelligent Query Router
    |
    +----------------------+
    |                      |
    v                      v
FAST Retrieval          LOCAL AI
(BM25 Search)           (Ollama)
    |                      |
    +----------+-----------+
               |
               v
       Knowledge Retrieval
               |
               v
       Evidence Verification
               |
               v
        Response Caching
               |
               v
          API Response
               |
               v
         React Dashboard
```

## Project Structure

```text
NEXORA/
├── backend/
│   ├── app/
│   │   ├── cache/
│   │   ├── database/
│   │   ├── llm/
│   │   │   ├── ollama_client.py
│   │   │   └── qa_engine.py
│   │   ├── monitoring/
│   │   ├── retrieval/
│   │   ├── router/
│   │   ├── verification/
│   │   └── main.py
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   └── package.json
├── tests/
├── nexora_production_knowledge.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/praveen-3208/NEXORA-.git
cd NEXORA-
```

### 2. Create Python environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

```powershell
pip install -r backend/requirements.txt
```

### 4. Install Ollama

Install Ollama from:

https://ollama.com/

Download the local model:

```powershell
ollama pull qwen2.5:1.5b
```

Verify the model:

```powershell
ollama list
```

Ensure the Ollama service is running before using LOCAL AI processing.

### 5. Start the backend

From the project root:

```powershell
uvicorn backend.app.main:app --host 127.0.0.1 --port 8002
```

Backend:

http://127.0.0.1:8002

API documentation:

http://127.0.0.1:8002/docs

### 6. Start the frontend

Open another terminal:

```powershell
cd frontend
npm install
```

Create `frontend/.env.local` with:

```text
VITE_API_URL=http://127.0.0.1:8002
```

Start the frontend:

```powershell
npm run dev
```

Frontend:

http://localhost:5173

Keep the backend, frontend, and Ollama service running while using LOCAL AI functionality.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Backend health |
| GET | `/api/v1/resource-status` | CPU and RAM status |
| GET | `/api/v1/cache/status` | Cache statistics |
| GET | `/api/v1/database/status` | Database status |
| GET | `/api/v1/database/history` | Search history |
| POST | `/api/v1/route` | Intelligent query routing |
| POST | `/api/v1/knowledge/upload` | Upload documents |
| POST | `/api/v1/knowledge/search` | Search document knowledge |

## Testing

Run the backend test suite:

```powershell
python -m pytest tests/ -v
```

### Latest verified results

- Backend automated tests: **26 passed**
- Backend Python compilation: Successful
- Ollama client and QA engine syntax checks: Successful
- Frontend production build: Successful
- FAST retrieval routing: Tested successfully
- LOCAL AI routing: Tested successfully
- Evidence-based low-confidence response: Tested successfully

These results describe the tested local version and should be rerun after future code changes.

## Evidence and Reliability Notes

- Retrieval uses BM25 and keyword-based matching.
- Evidence confidence estimates retrieval support; it is not a guarantee of factual correctness.
- When retrieved evidence is insufficient, NEXORA can return extracted document evidence and identify missing details.
- Local AI responses depend on the availability of the configured Ollama model.
- Cache data is held in memory and resets when the backend restarts.
- Offline processing depends on locally available models and documents.

## Deployment

**Frontend:** https://nexora-three-coral.vercel.app

**Backend:** https://nexora-backend-p2dp.onrender.com

**GitHub:** https://github.com/praveen-3208/NEXORA-

Note: The deployment URLs are the configured project addresses. Local Ollama processing requires a separately available local Ollama service; it should not be assumed to run on the hosted backend.

## Future Improvements

- Semantic search using embedding models.
- Stronger claim-level evidence verification.
- Expanded QA-engine automated tests.
- Frontend code splitting and performance optimization.
- Authentication and user management.
- Persistent cloud document storage.
- Improved deployment monitoring.

---

**NEXORA – Adaptive Resource-Aware Local Intelligence Platform**

Built as a software-based local intelligence platform.