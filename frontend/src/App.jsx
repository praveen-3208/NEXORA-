
import { useEffect, useState } from 'react'
import {
  Activity, BrainCircuit, Cpu, Database, Gauge, Search,
  FileText, Upload, Zap, Clock, ShieldCheck, RefreshCw,
  Server, Menu, X, Send
} from 'lucide-react'
import './App.css'

const API = 'https://nexora-backend-p2dp.onrender.com'

function App() {
  const [health, setHealth] = useState(null)
  const [resources, setResources] = useState(null)
  const [cache, setCache] = useState(null)
  const [history, setHistory] = useState([])
  const [query, setQuery] = useState('')
  const [answer, setAnswer] = useState(null)
  const [loading, setLoading] = useState(false)
  const [file, setFile] = useState(null)
  const [menuOpen, setMenuOpen] = useState(false)
  const [error, setError] = useState('')

  async function loadDashboard() {
    try {
      const endpoints = [
        '/api/v1/health',
        '/api/v1/resource-status',
        '/api/v1/cache/status',
        '/api/v1/database/history'
      ]

      const responses = await Promise.all(
        endpoints.map(path => fetch(API + path))
      )

      const data = await Promise.all(
        responses.map(response => {
          if (!response.ok) {
            throw new Error('Backend request failed')
          }
          return response.json()
        })
      )

      setHealth(data[0])
      setResources(data[1])
      setCache(data[2])
      setHistory(data[3].search_history || [])
      setError('')
    } catch {
      setError('Backend unavailable. Start the NEXORA FastAPI server.')
    }
  }

  useEffect(() => {
    loadDashboard()

    const timer = setInterval(loadDashboard, 10000)

    return () => clearInterval(timer)
  }, [])

  async function searchKnowledge(e) {
    e.preventDefault()

    const normalizedQuery = query.trim()

    if (!normalizedQuery) return

    setLoading(true)
    setAnswer(null)
    setError('')

    try {
      const response = await fetch(
        API + '/api/v1/knowledge/search',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            query: normalizedQuery,
            top_k: 5
          })
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || 'Search failed'
        )
      }

      setAnswer(data)

      await loadDashboard()
    } catch (err) {
      setError(
        err.message || 'Search failed. Check that the backend is running.'
      )
    } finally {
      setLoading(false)
    }
  }

  async function uploadDocument(e) {
    e.preventDefault()

    if (!file) return

    const form = new FormData()
    form.append('file', file)

    try {
      const response = await fetch(
        API + '/api/v1/knowledge/upload',
        {
          method: 'POST',
          body: form
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Upload failed')
      }

      alert('Document uploaded successfully.')

      setFile(null)

      await loadDashboard()
    } catch (err) {
      setError(err.message)
    }
  }

  const cpu = resources?.cpu_percent ?? 0
  const ram = resources?.memory?.available_gb ?? 0

  return (
    <div className="app-shell">

      <aside className={`sidebar ${menuOpen ? 'open' : ''}`}>

        <div className="brand">
          <div className="brand-icon">
            <BrainCircuit size={25} />
          </div>

          <div>
            <h2>NEXORA</h2>
            <span>INTELLIGENCE PLATFORM</span>
          </div>

          <button
            className="mobile-close"
            onClick={() => setMenuOpen(false)}
          >
            <X />
          </button>
        </div>

        <div className="nav-label">WORKSPACE</div>

        <a className="nav-item active" href="#overview">
          <Gauge /> Overview
        </a>

        <a className="nav-item" href="#knowledge">
          <Search /> Knowledge Search
        </a>

        <a className="nav-item" href="#documents">
          <FileText /> Documents
        </a>

        <a className="nav-item" href="#system">
          <Activity /> System Monitor
        </a>

        <a className="nav-item" href="#history">
          <Clock /> Search History
        </a>

        <div className="sidebar-bottom">

          <div className="status-card">
            <span className="status-dot"></span>

            <div>
              <strong>Local Intelligence</strong>
              <small>{health?.status || 'Connecting...'}</small>
            </div>
          </div>

          <div className="version">
            NEXORA v1.5.0
          </div>

        </div>
      </aside>

      <main className="main-content">

        <header className="topbar">

          <button
            className="menu-button"
            onClick={() => setMenuOpen(true)}
          >
            <Menu />
          </button>

          <div>
            <span className="breadcrumb">Workspace /</span> Overview
          </div>

          <div className="topbar-right">

            <span className="live-indicator">
              <i></i> LIVE MONITORING
            </span>

            <button
              className="refresh-button"
              onClick={loadDashboard}
            >
              <RefreshCw size={17} />
            </button>

          </div>
        </header>

        <section className="page-heading" id="overview">

          <div>
            <div className="eyebrow">
              ADAPTIVE RESOURCE-AWARE INTELLIGENCE
            </div>

            <h1>Intelligence Overview</h1>

            <p>
              Monitor, search and manage your local intelligence platform.
            </p>
          </div>

          <div className="system-pill">
            <span></span>
            {health?.status || 'Connecting'}
          </div>

        </section>

        {error && (
          <div className="error-banner">
            {error}
          </div>
        )}

        <section className="stats-grid">

          <Stat
            icon={<Cpu />}
            label="CPU USAGE"
            value={`${cpu}%`}
            note="Live system reading"
          />

          <Stat
            icon={<Database />}
            label="AVAILABLE RAM"
            value={`${Number(ram).toFixed(2)} GB`}
            note="Available memory"
          />

          <Stat
            icon={<Zap />}
            label="CACHE ENTRIES"
            value={cache?.entries ?? '—'}
            note={`${cache?.max_entries ?? 100} maximum entries`}
          />

          <Stat
            icon={<Clock />}
            label="SEARCH HISTORY"
            value={history.length}
            note="Stored database records"
          />

        </section>

        <section className="content-grid">

          <div className="panel search-panel" id="knowledge">

            <div className="panel-heading">

              <div className="panel-icon purple">
                <BrainCircuit />
              </div>

              <div>
                <h3>Knowledge Intelligence</h3>
                <p>
                  Ask questions about your uploaded documents.
                </p>
              </div>

            </div>

            <form
              className="search-form"
              onSubmit={searchKnowledge}
            >

              <textarea
                value={query}
                onChange={e => setQuery(e.target.value)}
                placeholder="Ask NEXORA anything about your knowledge base..."
              />

              <div className="search-footer">

                <span>
                  <ShieldCheck size={15} />
                  Local knowledge retrieval
                </span>

                <button disabled={loading || !query.trim()}>
                  <Send size={16} />
                  {loading ? 'Searching...' : 'Search'}
                </button>

              </div>

            </form>

            {answer && (

              <div className="answer-box">

                <h4>Search Results</h4>

                <p>
                  {answer.answer || answer.message || 'Search completed.'}
                </p>

                <div className="answer-meta">

                  <span>
                    Evidence: {answer.evidence_found ? 'Found' : 'Not found'}
                  </span>

                  <span>
                    Confidence: {
                      answer.verification?.confidence != null
                        ? `${(answer.verification.confidence * 100).toFixed(0)}%`
                        : '—'
                    }
                  </span>

                  <span>
                    Cache: {answer.cache_hit ? 'Hit' : 'Miss'}
                  </span>

                </div>

                {answer.results?.map((item, index) => (

                  <div className="result-item" key={index}>

                    <strong>
                      {item.source || item.filename || `Result ${index + 1}`}
                    </strong>

                    <p>
                      {item.text || item.content || JSON.stringify(item)}
                    </p>

                  </div>

                ))}

              </div>

            )}

          </div>

          <div className="panel" id="documents">

            <div className="panel-heading">

              <div className="panel-icon blue">
                <Upload />
              </div>

              <div>
                <h3>Document Upload</h3>
                <p>Add knowledge to your platform.</p>
              </div>

            </div>

            <form
              className="upload-area"
              onSubmit={uploadDocument}
            >

              <FileText size={30} />

              <strong>Select a document</strong>

              <span>PDF or TXT files supported</span>

              <input
                type="file"
                accept=".pdf,.txt"
                onChange={e => setFile(e.target.files[0])}
              />

              {file && (
                <small>{file.name}</small>
              )}

              <button disabled={!file}>
                <Upload size={16} />
                Upload Document
              </button>

            </form>

          </div>

        </section>

        <section className="content-grid lower-grid">

          <div className="panel" id="system">

            <div className="panel-heading">

              <div className="panel-icon green">
                <Activity />
              </div>

              <div>
                <h3>System Resource Monitor</h3>
                <p>Live resource availability</p>
              </div>

            </div>

            <ResourceBar
              label="CPU Utilization"
              value={cpu}
            />

            <ResourceBar
              label="Memory Usage"
              value={resources?.memory?.percent ?? 0}
            />

            <div className="resource-note">
              <Server size={15} />
              Updated automatically every 10 seconds
            </div>

          </div>

          <div className="panel" id="history">

            <div className="panel-heading">

              <div className="panel-icon orange">
                <Clock />
              </div>

              <div>
                <h3>Recent Search History</h3>
                <p>Previously submitted queries</p>
              </div>

            </div>

            <div className="history-list">

              {history.length ? (

                history.slice(0, 5).map((item, index) => (

                  <div
                    className="history-item"
                    key={item.id || index}
                  >

                    <Search size={15} />

                    <span>
                      {item.query || item.question || 'Previous search'}
                    </span>

                  </div>

                ))

              ) : (

                <p className="empty-state">
                  No search history available.
                </p>

              )}

            </div>

          </div>

        </section>

        <footer>
          <span>NEXORA Intelligence Platform</span>
          <span>Built for adaptive local intelligence · v1.5.0</span>
        </footer>

      </main>

    </div>
  )
}

function Stat({ icon, label, value, note }) {
  return (
    <div className="stat-card">

      <div className="stat-top">
        <span>{label}</span>
        <div>{icon}</div>
      </div>

      <strong>{value}</strong>

      <small>{note}</small>

    </div>
  )
}

function ResourceBar({ label, value }) {

  const amount = Math.max(
    0,
    Math.min(100, Number(value) || 0)
  )

  return (
    <div className="resource-bar">

      <div>
        <span>{label}</span>
        <strong>{amount.toFixed(1)}%</strong>
      </div>

      <div className="track">
        <div style={{ width: `${amount}%` }} />
      </div>

    </div>
  )
}

export default App
