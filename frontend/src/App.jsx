import { useState } from 'react'

async function api(path, options) {
  const response = await fetch(path, options)
  const body = await response.json().catch(() => null)
  if (!response.ok || !body) {
    throw new Error(body?.detail ?? 'Request failed. Is the backend running?')
  }
  return body
}

function Issue({ issue }) {
  const [status, setStatus] = useState(issue.verification_status)
  const [answer, setAnswer] = useState(null)
  const [problems, setProblems] = useState([])
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')

  async function run(action) {
    setBusy(action)
    setError('')
    try {
      const result = await api(`/api/issues/${issue.id}/${action}`, { method: 'POST' })
      if (action === 'explain') {
        setAnswer(result)
      } else {
        setStatus(result.status)
        setProblems(result.problems)
      }
    } catch (err) {
      setError(err.message)
    }
    setBusy('')
  }

  return (
    <li className="card">
      <span className={`badge ${issue.severity}`}>{issue.severity}</span>
      <strong> {issue.file_path}, line {issue.line_number}</strong>
      <p>{issue.message}</p>
      <p>Fix check: {status}</p>
      {problems.map((problem) => <p key={problem}>• {problem}</p>)}
      {answer && (
        <>
          <p><b>Explanation:</b> {answer.explanation}</p>
          <p><b>AI suggestion (may be wrong):</b> {answer.suggested_fix}</p>
        </>
      )}
      {error && <p className="error">{error}</p>}
      <button disabled={!!busy} onClick={() => run('explain')}>
        {busy === 'explain' ? 'Explaining…' : 'Explain'}
      </button>
      <button disabled={!!busy} onClick={() => run('verify')}>
        {busy === 'verify' ? 'Checking…' : 'Check a fix'}
      </button>
    </li>
  )
}

export default function App() {
  const [url, setUrl] = useState('')
  const [scan, setScan] = useState(null)
  const [filter, setFilter] = useState('ALL')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function startScan() {
    setLoading(true)
    setError('')
    setScan(null)
    try {
      const result = await api('/api/scans', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ repo_url: url }),
      })
      const issues = await api(`/api/scans/${result.id}/issues`)
      setScan({ ...result, issues })
    } catch (err) {
      setError(err.message)
    }
    setLoading(false)
  }

  const shown = scan?.issues.filter((i) => filter === 'ALL' || i.severity === filter)

  return (
    <main>
      <h1>AI Code Review</h1>
      <p>Scan a public Python repository. Use public code only.</p>
      <input
        value={url}
        onChange={(e) => setUrl(e.target.value)}
        placeholder="https://github.com/owner/repository"
      />
      <button disabled={loading || !url} onClick={startScan}>
        {loading ? 'Scanning…' : 'Scan'}
      </button>
      {error && <p className="error">{error}</p>}

      {scan && (
        <>
          <h2>Quality score: {scan.score}/100</h2>
          <p>{scan.files_scanned} files scanned, {scan.issues.length} issues, {scan.hidden_noise} test warnings hidden</p>
          <select value={filter} onChange={(e) => setFilter(e.target.value)}>
            {['ALL', 'HIGH', 'MEDIUM', 'LOW'].map((level) => (
              <option key={level}>{level}</option>
            ))}
          </select>
          <ul>{shown.map((issue) => <Issue key={issue.id} issue={issue} />)}</ul>
        </>
      )}
    </main>
  )
}