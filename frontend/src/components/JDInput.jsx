import { useState } from 'react'

/**
 * JDInput.jsx
 * Job description textarea with character counter.
 */
export default function JDInput({ value, onChange }) {
    const MAX = 5000
    const count = value.length

    return (
        <div>
            <textarea
                id="jd-textarea"
                className="jd-textarea"
                placeholder="Paste the job description here…

Example:
We are looking for a Python developer with experience in FastAPI, PostgreSQL, Docker, and machine learning. The candidate should have 2+ years of backend development experience..."
                value={value}
                onChange={(e) => onChange(e.target.value.slice(0, MAX))}
                spellCheck={false}
            />
            <div className="char-count" style={{ color: count > MAX * 0.9 ? 'var(--orange)' : undefined }}>
                {count} / {MAX}
            </div>
        </div>
    )
}
