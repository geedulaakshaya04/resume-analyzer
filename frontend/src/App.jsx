import { useState } from 'react'
import './App.css'
import Uploader from './components/Uploader'
import JDInput from './components/JDInput'
import ResultsDash from './components/ResultsDash'

const API_URL = `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/analyze`

export default function App() {
  const [file, setFile] = useState(null)
  const [jd, setJd] = useState('')
  const [status, setStatus] = useState('idle')   // idle | loading | results
  const [results, setResults] = useState(null)
  const [error, setError] = useState(null)

  const canAnalyze = file !== null && jd.trim().length >= 20

  const handleAnalyze = async () => {
    setError(null)
    setStatus('loading')

    const formData = new FormData()
    formData.append('resume', file)
    formData.append('job_description', jd.trim())

    try {
      const res = await fetch(API_URL, { method: 'POST', body: formData })
      const json = await res.json()

      if (!res.ok) {
        throw new Error(json.detail || `Server error ${res.status}`)
      }

      setResults(json)
      setStatus('results')
    } catch (e) {
      setError(e.message || 'Something went wrong. Make sure the backend is running.')
      setStatus('idle')
    }
  }

  const handleReset = () => {
    setFile(null)
    setJd('')
    setResults(null)
    setError(null)
    setStatus('idle')
  }

  return (
    <div className="app">
      {/* ── Header ── */}
      <header className="header">
        <div className="header-badge">
          <span>🤖</span> AI-Powered
        </div>
        <h1>Resume Analyzer</h1>
        <p>
          Upload your resume and paste a job description.<br />
          Our AI computes semantic alignment, detects skill gaps, and suggests improvements.
        </p>
      </header>

      {/* ── Input Form ── */}
      {status !== 'results' && (
        <div className="gap-20">
          <div className="card">
            <p className="card-title">📄 Step 1 — Upload Resume (PDF)</p>
            <Uploader file={file} setFile={setFile} />
          </div>

          <div className="card">
            <p className="card-title">📋 Step 2 — Paste Job Description</p>
            <JDInput value={jd} onChange={setJd} />
          </div>

          {error && (
            <div className="error-banner">
              <span>⚠️</span>
              <span>{error}</span>
            </div>
          )}

          <button
            id="analyze-btn"
            className="btn-analyze"
            onClick={handleAnalyze}
            disabled={!canAnalyze || status === 'loading'}
          >
            {status === 'loading'
              ? <><span className="spinner" style={{ width: 18, height: 18, borderWidth: 2, margin: 0 }} /> Analyzing…</>
              : <><span>⚡</span> Analyze Resume</>
            }
          </button>

          {!canAnalyze && (
            <p style={{ textAlign: 'center', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              {!file ? '↑ Upload a PDF resume to continue' : 'Job description needs at least 20 characters'}
            </p>
          )}
        </div>
      )}

      {/* ── Loading state ── */}
      {status === 'loading' && (
        <div className="loading-wrap">
          <div className="spinner" />
          <h3>Analyzing your resume…</h3>
          <p>Computing embeddings · detecting skills · calculating similarity</p>
        </div>
      )}

      {/* ── Results ── */}
      {status === 'results' && results && (
        <div className="gap-20">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>📊 Analysis Complete</h2>
            <button className="btn-reset" onClick={handleReset}>↩ Analyze Another</button>
          </div>
          <ResultsDash data={results} />
        </div>
      )}
    </div>
  )
}
