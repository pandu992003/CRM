import { useEffect, useMemo, useState } from 'react'
import { BrowserRouter, Link, Navigate, Route, Routes, useLocation, useNavigate } from 'react-router-dom'
import './App.css'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000/api'

function AppShell() {
  const navigate = useNavigate()
  const location = useLocation()
  const [token, setToken] = useState(localStorage.getItem('accessToken') || '')
  const [currentUser, setCurrentUser] = useState(
    JSON.parse(localStorage.getItem('currentUser') || 'null')
  )
  const [loginForm, setLoginForm] = useState({ username: '', password: '' })
  const [leadForm, setLeadForm] = useState({ name: '', phone: '', email: '' })
  const [publicLeadForm, setPublicLeadForm] = useState({
    name: '',
    phone: '',
    email: '',
  })
  const [leads, setLeads] = useState([])
  const [page, setPage] = useState(1)
  const [pageCount, setPageCount] = useState(1)
  const [analytics, setAnalytics] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const authHeaders = useMemo(() => {
    return token ? { Authorization: `Bearer ${token}` } : {}
  }, [token])

  const handleLogin = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/login/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(loginForm),
      })
      const data = await res.json()
      if (!res.ok) {
        throw new Error(data?.message || 'Login failed')
      }
      localStorage.setItem('accessToken', data.access)
      localStorage.setItem('currentUser', JSON.stringify(data.user))
      setToken(data.access)
      setCurrentUser(data.user)
      setPage(1)
      navigate('/crm')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    localStorage.removeItem('accessToken')
    localStorage.removeItem('currentUser')
    setToken('')
    setCurrentUser(null)
    setLeads([])
    setPage(1)
    setPageCount(1)
    navigate('/public')
  }

  const fetchLeads = async (pageNumber = 1) => {
    setError('')
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/leads/?page=${pageNumber}`, {
        headers: { ...authHeaders },
      })
      const data = await res.json()
      if (!res.ok) {
        throw new Error(data?.message || 'Failed to load leads')
      }
      setLeads(data.results || [])
      setPage(pageNumber)
      const total = data.count || 0
      setPageCount(Math.max(1, Math.ceil(total / 3)))
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const fetchAnalytics = async () => {
    setError('')
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/admin/agent-analytics/`, {
        headers: { ...authHeaders },
      })
      const data = await res.json()
      if (!res.ok) {
        throw new Error(data?.message || 'Failed to load analytics')
      }
      setAnalytics(data || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const createLead = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/leads/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...authHeaders,
        },
        body: JSON.stringify(leadForm),
      })
      const data = await res.json()
      if (!res.ok) {
        throw new Error(data?.message || 'Failed to create lead')
      }
      setLeadForm({ name: '', phone: '', email: '' })
      await fetchLeads(1)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const createPublicLead = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/public/lead/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(publicLeadForm),
      })
      const data = await res.json()
      if (!res.ok) {
        throw new Error(data?.message || 'Failed to submit lead')
      }
      setPublicLeadForm({ name: '', phone: '', email: '' })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    if (token) {
      fetchLeads(1)
      if (currentUser?.role === 'ADMIN') {
        fetchAnalytics()
      }
    }
  }, [token])

  return (
    <div className="app">
      <header className="header">
        <h1>Real Estate CRM</h1>
        {location.pathname === '/crm' && token ? (
          <button className="button ghost" onClick={handleLogout}>
            Logout
          </button>
        ) : null}
      </header>

      <Routes>
        <Route path="/" element={<Navigate to="/public" replace />} />
        <Route
          path="/public"
          element={
            <PublicLeadPage
              publicLeadForm={publicLeadForm}
              setPublicLeadForm={setPublicLeadForm}
              createPublicLead={createPublicLead}
              loading={loading}
            />
          }
        />
        <Route
          path="/login"
          element={
            <LoginPage
              loginForm={loginForm}
              setLoginForm={setLoginForm}
              handleLogin={handleLogin}
              loading={loading}
            />
          }
        />
        <Route
          path="/crm"
          element={
            <CRMPage
              token={token}
              currentUser={currentUser}
              leadForm={leadForm}
              setLeadForm={setLeadForm}
              createLead={createLead}
              leads={leads}
              page={page}
              pageCount={pageCount}
              loading={loading}
              fetchLeads={fetchLeads}
              analytics={analytics}
              fetchAnalytics={fetchAnalytics}
            />
          }
        />
      </Routes>

      {error ? <div className="error">{error}</div> : null}
    </div>
  )
}

function PublicLeadPage({ publicLeadForm, setPublicLeadForm, createPublicLead, loading }) {
  return (
    <section className="card">
      <h2>Public Lead Form</h2>
      <p className="muted">No login required. Submit a lead and our team will contact you.</p>
      <form className="form" onSubmit={createPublicLead}>
        <label>
          Name
          <input
            type="text"
            value={publicLeadForm.name}
            onChange={(e) =>
              setPublicLeadForm({ ...publicLeadForm, name: e.target.value })
            }
            required
          />
        </label>
        <label>
          Phone
          <input
            type="text"
            value={publicLeadForm.phone}
            onChange={(e) =>
              setPublicLeadForm({ ...publicLeadForm, phone: e.target.value })
            }
            required
          />
        </label>
        <label>
          Email
          <input
            type="email"
            value={publicLeadForm.email}
            onChange={(e) =>
              setPublicLeadForm({ ...publicLeadForm, email: e.target.value })
            }
          />
        </label>
        <button className="button" type="submit" disabled={loading}>
          {loading ? 'Submitting...' : 'Submit Lead'}
        </button>
      </form>
    </section>
  )
}

function LoginPage({ loginForm, setLoginForm, handleLogin, loading }) {
  return (
    <section className="card">
      <h2>Login</h2>
      <form className="form" onSubmit={handleLogin}>
        <label>
          Username
          <input
            type="text"
            value={loginForm.username}
            onChange={(e) =>
              setLoginForm({ ...loginForm, username: e.target.value })
            }
            required
          />
        </label>
        <label>
          Password
          <input
            type="password"
            value={loginForm.password}
            onChange={(e) =>
              setLoginForm({ ...loginForm, password: e.target.value })
            }
            required
          />
        </label>
        <button className="button" type="submit" disabled={loading}>
          {loading ? 'Signing in...' : 'Login'}
        </button>
      </form>
    </section>
  )
}

function CRMPage({
  token,
  currentUser,
  leadForm,
  setLeadForm,
  createLead,
  leads,
  page,
  pageCount,
  loading,
  fetchLeads,
  analytics,
  fetchAnalytics,
}) {
  if (!token) {
    return <Navigate to="/login" replace />
  }

  return (
    <div className="grid">
      <section className="card">
        <h2>Dashboard</h2>
        <p className="muted">
          {currentUser?.role === 'ADMIN'
            ? 'You can view all leads.'
            : 'You can only view leads assigned to you.'}
        </p>
      </section>

      {currentUser?.role === 'ADMIN' ? (
        <section className="card">
          <div className="row">
            <h2>Agent Analytics</h2>
            <button className="button ghost" onClick={fetchAnalytics} disabled={loading}>
              Refresh
            </button>
          </div>
          {analytics.length === 0 ? (
            <p className="muted">No analytics yet.</p>
          ) : (
            <div className="table">
              <div className="table-row header">
                <span>Agent</span>
                <span>Total</span>
                <span>New</span>
                <span>Contacted</span>
                <span>Qualified</span>
                <span>Closed</span>
                <span>Conversion %</span>
                <span>Workload %</span>
              </div>
              {analytics.map((row) => (
                <div key={row.agent} className="table-row">
                  <span>{row.agent}</span>
                  <span>{row.total_leads}</span>
                  <span>{row.new}</span>
                  <span>{row.contacted}</span>
                  <span>{row.qualified}</span>
                  <span>{row.closed}</span>
                  <span>{row.conversion_rate}</span>
                  <span>{row.workload_percent}</span>
                </div>
              ))}
            </div>
          )}
        </section>
      ) : null}

      <section className="card">
        <div className="row">
          <h2>Leads {currentUser?.role ? `(${currentUser.role})` : ''}</h2>
          <button className="button ghost" onClick={() => fetchLeads(page)} disabled={loading}>
            Refresh
          </button>
        </div>
        <div className="list">
          {leads.length === 0 ? (
            <p className="muted">No leads yet.</p>
          ) : (
            leads.map((lead) => (
              <div key={lead.id} className="lead">
                <div className="lead-title">
                  {lead.name}
                  <span className="badge">{lead.status}</span>
                </div>
                <div className="lead-meta">
                  <span>{lead.phone}</span>
                  <span>{lead.email || '-'}</span>
                  <span>Assigned to: {lead.assigned_to ?? '-'}</span>
                </div>
              </div>
            ))
          )}
        </div>
        <div className="pager">
          <button
            className="button ghost"
            onClick={() => fetchLeads(page - 1)}
            disabled={loading || page <= 1}
          >
            Previous
          </button>
          <span className="muted">Page {page} of {pageCount}</span>
          <button
            className="button ghost"
            onClick={() => fetchLeads(page + 1)}
            disabled={loading || page >= pageCount}
          >
            Next
          </button>
        </div>
      </section>
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AppShell />
    </BrowserRouter>
  )
}
