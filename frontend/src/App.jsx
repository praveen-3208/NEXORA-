
import { useEffect, useState } from 'react'
import {
  Activity, BrainCircuit, Cpu, Database, Gauge, Search,
  FileText, Upload, Zap, Clock, ShieldCheck, RefreshCw,
  Server, Menu, X, Send, Monitor
} from 'lucide-react'
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis,
  CartesianGrid, Tooltip, Legend
} from 'recharts'
import './App.css'

const API = import.meta.env.VITE_API_URL || 'https://nexora-backend-p2dp.onrender.com'

const pages = {
  overview: {
    title: 'Intelligence Overview',
    description: 'Monitor your adaptive local intelligence platform.'
  },
  knowledge: {
    title: 'Knowledge Search',
    description: 'Ask questions and retrieve evidence from your documents.'
  },
  documents: {
    title: 'Document Management',
    description: 'Upload PDF and TXT files to your knowledge base.'
  },
  system: {
    title: 'System Monitor',
    description: 'Track live CPU and memory utilization.'
  },
  history: {
    title: 'Search History',
    description: 'Review previously submitted knowledge queries.'
  },
  routing: {
    title: 'Adaptive Routing',
    description: 'Analyze queries using PS1 resource-aware intelligent routing.'
  }
}

function getPageFromHash() {
  const page = window.location.hash.replace('#', '')
  return pages[page] ? page : 'overview'
}

function App() {
  const [health, setHealth] = useState(null)
  const [resources, setResources] = useState(null)
  const [cache, setCache] = useState(null)
  const [history, setHistory] = useState([])
  const [monitorHistory, setMonitorHistory] = useState([])
  const [activePage, setActivePage] = useState(getPageFromHash)
  const [query, setQuery] = useState('')
  const [answer, setAnswer] = useState(null)
  const [loading, setLoading] = useState(false)
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [menuOpen, setMenuOpen] = useState(false)
  const [error, setError] = useState('')

  // PS1 Adaptive Routing state
  const [routingQuery, setRoutingQuery] = useState('')
  const [routingResult, setRoutingResult] = useState(null)
  const [routingLoading, setRoutingLoading] = useState(false)
  const [routingError, setRoutingError] = useState('')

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

      const resourceData = data[1]

      setHealth(data[0])
      setResources(resourceData)
      setCache(data[2])
      setHistory(data[3].search_history || [])

      setMonitorHistory(previous => [
        ...previous,
        {
          time: new Date().toLocaleTimeString(),
          cpu: Number(resourceData?.cpu_percent ?? 0),
          ram: Number(resourceData?.memory?.percent ?? 0)
        }
      ].slice(-30))

      setError('')
    } catch {
      setError('Backend unavailable. Check the deployed backend or start the NEXORA FastAPI server.')
    }
  }

  useEffect(() => {
    function handleHashChange() {
      setActivePage(getPageFromHash())
      setMenuOpen(false)
    }

    window.addEventListener('hashchange', handleHashChange)
    return () => window.removeEventListener('hashchange', handleHashChange)
  }, [])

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
      const response = await fetch(API + '/api/v1/knowledge/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: normalizedQuery,
          top_k: 5
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Search failed')
      }

      setAnswer(data)
      await loadDashboard()
    } catch (err) {
      setError(err.message || 'Search failed. Check the backend connection.')
    } finally {
      setLoading(false)
    }
  }

  // PS1: Send a query to the adaptive routing backend
  async function runRouting(e) {
    e.preventDefault()

    const normalizedQuery = routingQuery.trim()
    if (!normalizedQuery) return

    setRoutingLoading(true)
    setRoutingResult(null)
    setRoutingError('')

    try {
      const response = await fetch(API + '/api/v1/route', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: normalizedQuery
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Adaptive routing request failed.'
        )
      }

      setRoutingResult(data)
    } catch (err) {
      setRoutingError(
        err.message || 'Unable to connect to the routing backend.'
      )
    } finally {
      setRoutingLoading(false)
    }
  }

  async function uploadDocument(e) {
    e.preventDefault()
    if (!file) return

    setUploading(true)
    setError('')

    try {
      const form = new FormData()
      form.append('file', file)

      const response = await fetch(API + '/api/v1/knowledge/upload', {
        method: 'POST',
        body: form
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Upload failed')
      }

      alert('Document uploaded successfully.')
      setFile(null)
      e.target.reset()
      await loadDashboard()
    } catch (err) {
      setError(err.message || 'Document upload failed.')
    } finally {
      setUploading(false)
    }
  }

  const cpu = Number(resources?.cpu_percent ?? 0)
  const ram = Number(resources?.memory?.available_gb ?? 0)
  const memoryPercent = Number(resources?.memory?.percent ?? 0)
  const backendStatus = health?.status || 'Connecting...'
  const page = pages[activePage]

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

        <a className={`nav-item ${activePage === 'overview' ? 'active' : ''}`}
          href="#overview" onClick={() => setMenuOpen(false)}>
          <Gauge /> Overview
        </a>

        <a className={`nav-item ${activePage === 'knowledge' ? 'active' : ''}`}
          href="#knowledge" onClick={() => setMenuOpen(false)}>
          <Search /> Knowledge Search
        </a>

        <a className={`nav-item ${activePage === 'documents' ? 'active' : ''}`}
          href="#documents" onClick={() => setMenuOpen(false)}>
          <FileText /> Documents
        </a>

        <a className={`nav-item ${activePage === 'system' ? 'active' : ''}`}
          href="#system" onClick={() => setMenuOpen(false)}>
          <Activity /> System Monitor
        </a>

        <a className={`nav-item ${activePage === 'history' ? 'active' : ''}`}
          href="#history" onClick={() => setMenuOpen(false)}>
          <Clock /> Search History
        </a>

        <a className={`nav-item ${activePage === 'routing' ? 'active' : ''}`}
          href="#routing" onClick={() => setMenuOpen(false)}>
          <Zap /> Adaptive Routing
        </a>

        <div className="sidebar-bottom">
          <div className="status-card">
            <span className="status-dot"></span>
            <div>
              <strong>Local Intelligence</strong>
              <small>{backendStatus}</small>
            </div>
          </div>

          <div className="version">NEXORA v1.5.0</div>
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
            <span className="breadcrumb">Workspace /</span> {page.title}
          </div>

          <div className="topbar-right">
            <span className="live-indicator">
              <i></i> LIVE MONITORING
            </span>

            <button className="refresh-button" onClick={loadDashboard}>
              <RefreshCw size={17} />
            </button>
          </div>
        </header>

        <section className="page-heading">
          <div>
            <div className="eyebrow">
              ADAPTIVE RESOURCE-AWARE INTELLIGENCE
            </div>
            <h1>{page.title}</h1>
            <p>{page.description}</p>
          </div>

          <div className="system-pill">
            <span></span>
            {backendStatus}
          </div>
        </section>

        {error && <div className="error-banner">{error}</div>}

        {activePage === 'overview' && (
          <>
            <section className="stats-grid">
              <Stat icon={<Cpu />} label="CPU USAGE"
                value={`${cpu.toFixed(1)}%`} note="Latest backend reading" />

              <Stat icon={<Database />} label="AVAILABLE RAM"
                value={`${ram.toFixed(2)} GB`} note="Available memory" />

              <Stat icon={<Zap />} label="CACHE ENTRIES"
                value={cache?.entries ?? '—'}
                note={`${cache?.max_entries ?? 100} maximum entries`} />

              <Stat icon={<Clock />} label="SEARCH HISTORY"
                value={history.length} note="Stored database records" />
            </section>

            <section className="content-grid">
              <div className="panel">
                <div className="panel-heading">
                  <div className="panel-icon green"><Activity /></div>
                  <div>
                    <h3>System Resource Snapshot</h3>
                    <p>Latest available backend readings</p>
                  </div>
                </div>

                <ResourceBar label="CPU Utilization" value={cpu} />
                <ResourceBar label="Memory Usage" value={memoryPercent} />

                <div className="resource-note">
                  <Server size={15} />
                  Automatically refreshed every 10 seconds
                </div>

                <a className="page-link" href="#system">
                  Open System Monitor →
                </a>
              </div>

              <div className="panel">
                <div className="panel-heading">
                  <div className="panel-icon purple"><BrainCircuit /></div>
                  <div>
                    <h3>Knowledge Workspace</h3>
                    <p>Search documents and manage your knowledge base</p>
                  </div>
                </div>

                <p className="overview-description">
                  Use NEXORA to retrieve information from your uploaded
                  documents with evidence-based knowledge search.
                </p>

                <a className="page-link" href="#knowledge">
                  Open Knowledge Search →
                </a>
                <a className="page-link" href="#documents">
                  Manage Documents →
                </a>
                <a className="page-link" href="#routing">
                  Explore Adaptive Routing →
                </a>
              </div>
            </section>

            <section className="panel overview-history">
              <div className="panel-heading">
                <div className="panel-icon orange"><Clock /></div>
                <div>
                  <h3>Recent Search Activity</h3>
                  <p>Your latest stored queries</p>
                </div>
              </div>
              <HistoryList history={history.slice(0, 5)} />
              <a className="page-link" href="#history">
                View all search history →
              </a>
            </section>
          </>
        )}

        {activePage === 'knowledge' && (
          <section className="panel">
            <div className="panel-heading">
              <div className="panel-icon purple"><BrainCircuit /></div>
              <div>
                <h3>Knowledge Intelligence</h3>
                <p>Ask questions about your uploaded documents.</p>
              </div>
            </div>

            <form className="search-form" onSubmit={searchKnowledge}>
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
                <p>{answer.answer || answer.message || 'Search completed.'}</p>

                <div className="answer-meta">
                  <span>Evidence: {answer.evidence_found ? 'Found' : 'Not found'}</span>
                  <span>
                    Confidence: {
                      answer.verification?.confidence != null
                        ? `${(answer.verification.confidence * 100).toFixed(0)}%`
                        : '—'
                    }
                  </span>
                  <span>Cache: {answer.cache_hit ? 'Hit' : 'Miss'}</span>
                </div>

                {answer.results?.map((item, index) => (
                  <div className="result-item" key={index}>
                    <strong>{item.source || item.filename || `Result ${index + 1}`}</strong>
                    <p>{item.text || item.content || JSON.stringify(item)}</p>
                  </div>
                ))}
              </div>
            )}
          </section>
        )}

        {activePage === 'documents' && (
          <section className="panel">
            <div className="panel-heading">
              <div className="panel-icon blue"><Upload /></div>
              <div>
                <h3>Document Upload</h3>
                <p>Add PDF or TXT documents to your knowledge base.</p>
              </div>
            </div>

            <form className="upload-area" onSubmit={uploadDocument}>
              <FileText size={30} />
              <strong>Select a document</strong>
              <span>PDF or TXT files supported</span>

              <input
                type="file"
                accept=".pdf,.txt"
                onChange={e => setFile(e.target.files?.[0] || null)}
              />

              {file && <small>{file.name}</small>}

              <button disabled={!file || uploading}>
                <Upload size={16} />
                {uploading ? 'Uploading...' : 'Upload Document'}
              </button>
            </form>
          </section>
        )}

        {activePage === 'system' && (
          <>
            <section className="stats-grid monitor-stats">
              <Stat icon={<Cpu />} label="CURRENT CPU"
                value={`${cpu.toFixed(1)}%`} note="Latest backend reading" />
              <Stat icon={<Database />} label="AVAILABLE RAM"
                value={`${ram.toFixed(2)} GB`} note="Available memory" />
              <Stat icon={<Activity />} label="MEMORY USAGE"
                value={`${memoryPercent.toFixed(1)}%`} note="Latest backend reading" />
              <Stat icon={<Monitor />} label="DATA POINTS"
                value={monitorHistory.length} note="Recorded readings (max 30)" />
            </section>

            <section className="panel chart-panel">
              <div className="panel-heading">
                <div className="panel-icon purple"><Cpu /></div>
                <div>
                  <h3>CPU Utilization</h3>
                  <p>Resource usage over recorded monitoring intervals</p>
                </div>
              </div>
              {monitorHistory.length > 0 ? (
                <div className="chart-container">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={monitorHistory}>
                      <CartesianGrid stroke="#29364b" strokeDasharray="3 3" />
                      <XAxis dataKey="time" stroke="#8290a9" tick={{ fontSize: 10 }} />
                      <YAxis domain={[0, 100]} stroke="#8290a9" tick={{ fontSize: 10 }} />
                      <Tooltip contentStyle={{ background: '#101827', border: '1px solid #35445e', borderRadius: 8 }} />
                      <Legend />
                      <Line type="monotone" dataKey="cpu" name="CPU %" stroke="#9b83ff" strokeWidth={2} dot={false} activeDot={{ r: 5 }} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              ) : <p className="empty-state">Waiting for real resource readings...</p>}
            </section>

            <section className="panel chart-panel">
              <div className="panel-heading">
                <div className="panel-icon blue"><Database /></div>
                <div>
                  <h3>Memory Utilization</h3>
                  <p>Memory usage over recorded monitoring intervals</p>
                </div>
              </div>
              {monitorHistory.length > 0 ? (
                <div className="chart-container">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={monitorHistory}>
                      <CartesianGrid stroke="#29364b" strokeDasharray="3 3" />
                      <XAxis dataKey="time" stroke="#8290a9" tick={{ fontSize: 10 }} />
                      <YAxis domain={[0, 100]} stroke="#8290a9" tick={{ fontSize: 10 }} />
                      <Tooltip contentStyle={{ background: '#101827', border: '1px solid #35445e', borderRadius: 8 }} />
                      <Legend />
                      <Line type="monotone" dataKey="ram" name="Memory %" stroke="#54c9a0" strokeWidth={2} dot={false} activeDot={{ r: 5 }} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              ) : <p className="empty-state">Waiting for real memory readings...</p>}
            </section>

            <section className="panel">
              <div className="panel-heading">
                <div className="panel-icon green"><Server /></div>
                <div>
                  <h3>Resource Details</h3>
                  <p>Current backend resource information</p>
                </div>
              </div>
              <ResourceBar label="CPU Utilization" value={cpu} />
              <ResourceBar label="Memory Usage" value={memoryPercent} />
              <div className="resource-note">
                <Activity size={15} />
                New readings are requested every 10 seconds.
              </div>
            </section>
          </>
        )}

        {activePage === 'history' && (
          <section className="panel">
            <div className="panel-heading">
              <div className="panel-icon orange"><Clock /></div>
              <div>
                <h3>Search History</h3>
                <p>Previously submitted queries from the database.</p>
              </div>
            </div>
            <HistoryList history={history} />
          </section>
        )}

        {/* PS1 Adaptive Routing page */}
        {activePage === 'routing' && (
          <>
            <section className="routing-layout">
              <div className="panel">
                <div className="panel-heading">
                  <div className="panel-icon purple"><Zap /></div>
                  <div>
                    <h3>Intelligent Request Router</h3>
                    <p>Submit a query to evaluate its routing strategy.</p>
                  </div>
                </div>

                <form className="routing-form" onSubmit={runRouting}>
                  <textarea
                    value={routingQuery}
                    onChange={e => setRoutingQuery(e.target.value)}
                    placeholder="Example: Explain how NEXORA uses CPU and RAM to select an execution strategy..."
                  />

                  <div className="search-footer">
                    <span>
                      <ShieldCheck size={15} />
                      PS1 resource-aware routing
                    </span>
                    <button disabled={routingLoading || !routingQuery.trim()}>
                      <Zap size={16} />
                      {routingLoading ? 'Analyzing...' : 'Analyze Query'}
                    </button>
                  </div>
                </form>

                {routingError && (
                  <div className="error-banner" style={{ marginTop: 16 }}>
                    {routingError}
                  </div>
                )}

                {!routingResult && !routingLoading && !routingError && (
                  <div className="answer-box">
                    <h4>Ready for analysis</h4>
                    <p>
                      Enter a query and submit it. NEXORA will request a
                      routing decision from the backend.
                    </p>
                  </div>
                )}

                {routingLoading && (
                  <div className="answer-box">
                    <h4>Analyzing request...</h4>
                    <p>Waiting for the backend routing decision.</p>
                  </div>
                )}
              </div>

              <div className="panel">
                <div className="panel-heading">
                  <div className="panel-icon green"><Activity /></div>
                  <div>
                    <h3>Routing Environment</h3>
                    <p>Latest available backend resource readings.</p>
                  </div>
                </div>

                <div className="routing-metrics">
                  <RoutingMetric label="CURRENT CPU" value={`${cpu.toFixed(1)}%`} />
                  <RoutingMetric label="AVAILABLE RAM" value={`${ram.toFixed(2)} GB`} />
                  <RoutingMetric label="MEMORY USAGE" value={`${memoryPercent.toFixed(1)}%`} />
                  <RoutingMetric label="BACKEND STATUS" value={backendStatus} />
                </div>

                <div className="resource-note">
                  <Server size={15} />
                  Resource readings refresh every 10 seconds.
                </div>
              </div>
            </section>

            {routingResult && (
              <section className="panel chart-panel">
                <div className="panel-heading">
                  <div className="panel-icon purple"><BrainCircuit /></div>
                  <div>
                    <h3>Routing Decision</h3>
                    <p>Actual response returned by the NEXORA backend.</p>
                  </div>
                </div>

                <div style={{ marginBottom: 18 }}>
                  <span className="routing-badge">
                    {routingResult.selected_strategy ||
                      routingResult.strategy ||
                      'Strategy not returned'}
                  </span>
                </div>

                <div className="routing-metrics">
                  <RoutingMetric
                    label="SELECTED STRATEGY"
                    value={routingResult.selected_strategy || routingResult.strategy || 'Not returned'}
                  />
                  <RoutingMetric
                    label="QUERY COMPLEXITY"
                    value={routingResult.complexity || 'Not returned'}
                  />
                  <RoutingMetric
                    label="CPU AT ROUTING"
                    value={routingResult.cpu_percent != null
                      ? `${Number(routingResult.cpu_percent).toFixed(1)}%`
                      : 'Not returned'}
                  />
                  <RoutingMetric
                    label="AVAILABLE RAM"
                    value={routingResult.available_ram_gb != null
                      ? `${Number(routingResult.available_ram_gb).toFixed(2)} GB`
                      : 'Not returned'}
                  />
                  <RoutingMetric
                    label="LATENCY"
                    value={routingResult.latency_ms != null
                      ? `${Number(routingResult.latency_ms).toFixed(2)} ms`
                      : 'Not returned'}
                  />
                  <RoutingMetric
                    label="CACHE"
                    value={routingResult.cache_hit == null
                      ? 'Not returned'
                      : routingResult.cache_hit ? 'Hit' : 'Miss'}
                  />
                </div>

                <div className="answer-box">
                  <h4>Routing Explanation</h4>
                  <p className="routing-detail">
                    {routingResult.reason || 'The backend did not return a routing explanation.'}
                  </p>
                </div>

                <div className="answer-box">
                  <h4>Execution Information</h4>
                  <p className="routing-detail">
                    Execution path: {routingResult.execution_path || 'Not returned'}
                  </p>
                  <p className="routing-detail">
                    Fallback used: {routingResult.fallback_used == null
                      ? 'Not returned'
                      : routingResult.fallback_used ? 'Yes' : 'No'}
                  </p>
                  <p className="routing-detail">
                    Status: {routingResult.status || 'Not returned'}
                  </p>
                </div>

                {(routingResult.answer || routingResult.message) && (
                  <div className="answer-box">
                    <h4>Generated Response</h4>
                    <p className="routing-detail">
                      {routingResult.answer || routingResult.message}
                    </p>
                  </div>
                )}

                {routingResult.confidence != null && (
                  <div className="answer-box">
                    <h4>Answer Confidence</h4>
                    <p className="routing-detail">
                      {Number(routingResult.confidence) <= 1
                        ? `${(Number(routingResult.confidence) * 100).toFixed(0)}%`
                        : `${Number(routingResult.confidence).toFixed(0)}%`}
                    </p>
                  </div>
                )}

                {Array.isArray(routingResult.sources) && (
                  <div className="answer-box">
                    <h4>Evidence Sources ({routingResult.sources.length})</h4>
                    {routingResult.sources.length > 0 ? (
                      routingResult.sources.map((source, index) => (
                        <div className="routing-source" key={index}>
                          <strong>
                            {source.source || source.filename ||
                              source.record_id || `Source ${index + 1}`}
                          </strong>
                          <p>
                            {source.snippet || source.text ||
                              source.content || JSON.stringify(source)}
                          </p>
                        </div>
                      ))
                    ) : (
                      <p className="routing-detail">No evidence sources returned.</p>
                    )}
                  </div>
                )}

                <div className="resource-note">
                  <ShieldCheck size={15} />
                  Values shown above are taken from the actual API response.
                </div>
              </section>
            )}
          </>
        )}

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

function RoutingMetric({ label, value }) {
  return (
    <div className="routing-metric">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  )
}

function ResourceBar({ label, value }) {
  const amount = Math.max(0, Math.min(100, Number(value) || 0))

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

function HistoryList({ history }) {
  return (
    <div className="history-list">
      {history.length ? (
        history.map((item, index) => (
          <div className="history-item" key={item.id || index}>
            <Search size={15} />
            <span>{item.query || item.question || 'Previous search'}</span>
          </div>
        ))
      ) : (
        <p className="empty-state">No search history available.</p>
      )}
    </div>
  )
}

export default App
