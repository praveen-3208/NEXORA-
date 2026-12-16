# NEXORA – Adaptive Resource-Aware Local Intelligence Platform

NEXORA is a local intelligence platform designed to retrieve knowledge from uploaded documents while monitoring system resources and adapting its query-handling strategy.

## 🚀 Features

- **Knowledge Search:** Search information from uploaded PDF and TXT documents.
- **Document Processing:** Extract text, split it into chunks, and index content for retrieval.
- **Resource Monitoring:** Monitor CPU usage and available RAM.
- **Adaptive Query Routing:** Classify queries and select a processing strategy based on query complexity and system resources.
- **Query Caching:** Store repeated search results temporarily to improve response time.
- **Search History:** Maintain search records using SQLite.
- **Evidence Verification:** Estimate keyword overlap between queries and retrieved evidence.
- **Web Dashboard:** Monitor system resources, search documents, upload files, and view search history.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI |
| Database | SQLite |
| Document Extraction | PyMuPDF |
| Retrieval | BM25 and keyword matching |
| Resource Monitoring | psutil |
| Testing | pytest |

## 🏗️ Project Structure

```text
NEXORA/
├── backend/
│   ├── app/
│   │   ├── cache/
│   │   ├── database/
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
│   ├── test_api.py
│   ├── test_cache.py
│   ├── test_database.py
│   ├── test_router.py
│   └── test_verification.py
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/praveen-3208/NEXORA-.git
cd NEXORA-
```

### 2. Set up the Python environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

```powershell
pip install -r backend/requirements.txt
```

### 4. Start the backend

From the project root:

```powershell
uvicorn backend.app.main:app --reload
```

Backend: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 5. Start the frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

Keep both servers running while using the application locally.

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Backend health |
| GET | `/api/v1/resource-status` | CPU and RAM status |
| GET | `/api/v1/cache/status` | Cache statistics |
| GET | `/api/v1/database/status` | Database status |
| GET | `/api/v1/database/history` | Search history |
| POST | `/api/v1/route` | Query routing |
| POST | `/api/v1/knowledge/upload` | Upload documents |
| POST | `/api/v1/knowledge/search` | Search document knowledge |

## 🧪 Run Tests

From the project root with the virtual environment activated:

```powershell
python -m pytest tests/ -v
```

### Current Test Results

- Backend tests: **26 passed**
- Frontend production build: **Successful**

## 📌 Current Implementation Notes

- Document ingestion supports PDF and TXT files.
- Retrieval uses BM25 and keyword-based matching, not embedding-based semantic search.
- Query routing uses rule-based classification and system resource thresholds.
- Evidence confidence is based on keyword overlap; it is not a guarantee of factual correctness.
- Query cache is stored in memory and resets when the backend restarts.
- Search history is stored in SQLite.

## 🔮 Future Improvements

- Semantic search using embedding models.
- More advanced retrieval and evidence evaluation.
- Improved adaptive processing strategies.
- Authentication and user management.
- Cloud deployment and persistent document storage.
- Expanded automated testing.

## 👨‍💻 Project

**NEXORA – Adaptive Resource-Aware Local Intelligence Platform**

GitHub: https://github.com/praveen-3208/NEXORA-

---

*Built as a software-based local intelligence platform.*
