import { useEffect, useState } from 'react'

/**
 * ResultsDash.jsx  (v2)
 * Fixes:
 *  - Handles null section scores (section not found in resume)
 *  - Fixes "All key skills matched" showing when 0 skills detected
 *  - 4-tier rating badges
 *  - Similarity explanation text
 */

/* ── Match Category Engine ────────────────────────────────────────────────── */
const getMatchInfo = (score) => {
    if (score >= 85) return {
        label: "Excellent Match",
        category: "EXCELLENT",
        color: "#5b754e",
        accent: "rgba(91, 117, 78, 0.1)",
        advice: "Excellent alignment! Your resume is highly competitive for this specific role."
    }
    if (score >= 65) return {
        label: "Strong Match",
        category: "STRONG",
        color: "#738a6a",
        accent: "rgba(115, 138, 106, 0.1)",
        advice: "Good alignment! Your profile matches most key requirements with only minor refinements needed."
    }
    if (score >= 40) return {
        label: "Moderate Match",
        category: "MODERATE",
        color: "#b08d57", // Ochre/Amber
        accent: "rgba(176, 141, 87, 0.1)",
        advice: "Partial alignment. You have a solid foundation, but focusing on key missing keywords could improve visibility."
    }
    return {
        label: "Poor Match",
        category: "POOR",
        color: "#a65445",
        accent: "rgba(166, 84, 69, 0.1)",
        advice: "Low alignment with this role. Consider tailoring your skills and project descriptions for better relevance."
    }
}

/* ── Score Ring ─────────────────────────────────────────────────────────────── */
function ScoreRing({ score }) {
    const [animated, setAnimated] = useState(0)
    const R = 66
    const CIRC = 2 * Math.PI * R
    const offset = CIRC - (animated / 100) * CIRC

    const { color, category } = getMatchInfo(score)
    const isLow = score < 40

    useEffect(() => {
        const t = setTimeout(() => setAnimated(score), 120)
        return () => clearTimeout(t)
    }, [score])

    return (
        <div className={`score-ring ${isLow ? 'is-pulsing' : ''}`}>
            <svg width="160" height="160" viewBox="0 0 160 160">
                <circle className="score-ring-track" cx="80" cy="80" r={R} strokeWidth="10" />
                <circle
                    className="score-ring-fill"
                    cx="80" cy="80" r={R}
                    strokeWidth="10"
                    stroke={color}
                    strokeDasharray={CIRC}
                    strokeDashoffset={offset}
                />
            </svg>
            <div className="score-ring-label">
                <span className="score-number" style={{ WebkitTextFillColor: color, backgroundImage: 'none' }}>
                    {score}
                </span>
                <span className="score-unit">/ 100</span>
                <span style={{ fontSize: '0.65rem', fontWeight: 700, letterSpacing: '0.1em', marginTop: 4, color: color }}>
                    {category}
                </span>
            </div>
        </div>
    )
}

/* ── Rating Badge ─────────────────────────────────────────────────────── */
function RatingBadge({ score }) {
    const { label, color, accent } = getMatchInfo(score)
    const targetId = score >= 65 ? 'matched-skills' : 'missing-skills'

    const scrollTo = () => {
        document.getElementById(targetId)?.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }

    return (
        <span
            className="match-badge"
            style={{
                backgroundColor: accent,
                color: color,
                borderColor: `${color}40` // Add some transparency to border
            }}
            onClick={scrollTo}
            title="Click to see details"
        >
            {label}
        </span>
    )
}

/* ── Section Score Card ──────────────────────────────────────────────────────── */
function SectionCard({ icon, label, sublabel, score }) {
    const [animated, setAnimated] = useState(0)

    useEffect(() => {
        const t = setTimeout(() => setAnimated(score ?? 0), 200)
        return () => clearTimeout(t)
    }, [score])

    const isNA = score === null || score === undefined

    return (
        <div className="section-card">
            <div className="section-card-icon">{icon}</div>
            <div className="section-card-label">
                {label}
                {sublabel && <span style={{ fontSize: '0.62rem', color: 'var(--text-muted)', marginLeft: 4 }}>{sublabel}</span>}
            </div>
            {isNA ? (
                <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', margin: '6px 0 10px' }}>
                    Not detected
                </div>
            ) : (
                <>
                    <div className="section-card-score">{score}%</div>
                    <div className="score-bar-bg">
                        <div className="score-bar-fill" style={{ width: `${animated}%` }} />
                    </div>
                </>
            )}
        </div>
    )
}


/* ── Main Results Dashboard ─────────────────────────────────────────────────── */
export default function ResultsDash({ data }) {
    const {
        overall_score,
        skills_score, experience_score, projects_score,
        matched_skills = [], missing_skills = [],
        suggestions = [],
        jd_skills = [],
        sections_detected = [],
        full_text_score,
        semantic_score,
        skill_match_rate,
    } = data

    const { advice } = getMatchInfo(overall_score)
    const hasSections = sections_detected.length > 0

    // Skill detection actually ran if JD had any skills
    const skillsDetected = jd_skills.length > 0

    return (
        <div className="results-section gap-20">

            {/* ── Overall Score + Sections ── */}
            <div className="card">
                <p className="card-title">Analysis Overview</p>
                <div className="results-top-row">
                    <div className="score-ring-wrapper">
                        <ScoreRing score={overall_score} />
                        <RatingBadge score={overall_score} />
                        <p style={{
                            fontSize: '0.85rem',
                            fontWeight: 500,
                            color: 'var(--text-secondary)',
                            textAlign: 'center',
                            maxWidth: '240px',
                            marginTop: '12px',
                            lineHeight: '1.4'
                        }}>
                            {advice}
                        </p>
                        {/* Score component breakdown */}
                        <div className="score-breakdown">
                            <div className="score-component">
                                <span className="score-comp-label">Semantic</span>
                                <span className="score-comp-val">{semantic_score ?? overall_score}%</span>
                                <span className="score-comp-weight">×0.70</span>
                            </div>
                            <span style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>+</span>
                            <div className="score-component">
                                <span className="score-comp-label">Skills</span>
                                <span className="score-comp-val">{skill_match_rate ?? 0}%</span>
                                <span className="score-comp-weight">×0.30</span>
                            </div>
                        </div>
                    </div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                        <p style={{ fontSize: '0.83rem', color: 'var(--text-secondary)', marginBottom: 4 }}>
                            Section breakdown
                            {hasSections
                                ? <span style={{ color: 'var(--text-muted)', fontSize: '0.72rem', marginLeft: 6 }}>(weighted results)</span>
                                : <span style={{ color: 'var(--orange)', fontSize: '0.72rem', display: 'block', marginTop: 4 }}>
                                    ⚠️ Add clear section headings in your resume for more accurate weighted scoring
                                </span>
                            }
                        </p>
                        <div className="section-scores">
                            <SectionCard icon="🧠" label="Skills" sublabel="×0.50" score={skills_score} />
                            <SectionCard icon="💼" label="Experience" sublabel="×0.20" score={experience_score} />
                            <SectionCard icon="🚀" label="Projects" sublabel="×0.30" score={projects_score} />
                        </div>
                        <p className="similarity-note" style={{ textAlign: 'left', maxWidth: 'none', marginTop: 12 }}>
                            {hasSections
                                ? <>Weighted scoring enabled based on detected sections.<br />Global full-text context match: {full_text_score}%</>
                                : 'Using full-text cosine similarity (all-MiniLM-L6-v2) for analysis.'}
                        </p>
                    </div>
                </div>

                {/* Rating legend */}
                <div className="rating-legend">
                    {[
                        { range: '0–40', label: 'Poor', color: '#a65445' },
                        { range: '40–65', label: 'Moderate', color: '#8b7e74' },
                        { range: '65–85', label: 'Strong', color: '#738a6a' },
                        { range: '85+', label: 'Excellent', color: '#5b754e' },
                    ].map(t => (
                        <div key={t.range} className="legend-item">
                            <span className="legend-dot" style={{ background: t.color }} />
                            <span className="legend-range">{t.range}</span>
                            <span className="legend-label">{t.label}</span>
                        </div>
                    ))}
                </div>
            </div>

            {/* ── Matched Skills ── */}
            <div id="matched-skills" className="card gap-8">
                <p className="card-title">
                    ✅ Matched Skills ({matched_skills.length})
                </p>
                <div className="chips-wrap">
                    {matched_skills.length > 0
                        ? matched_skills.map((s) => (
                            <span key={s} className="chip chip-matched">{s}</span>
                        ))
                        : (
                            <div style={{
                                background: 'rgba(167, 141, 120, 0.05)',
                                padding: '16px',
                                borderRadius: 'var(--radius-md)',
                                border: '1px solid var(--border)',
                                fontSize: '0.875rem',
                                color: 'var(--text-secondary)'
                            }}>
                                💡 <strong>Tip:</strong> No direct technological matches found. Try explicitly mentioning tools like <strong>Python, React, SQL, or Docker</strong> if you have experience with them.
                            </div>
                        )
                    }
                </div>
            </div>

            {/* ── Missing Skills ── */}
            <div id="missing-skills" className="card gap-8">
                <p className="card-title">
                    ❌ Missing Skills ({missing_skills.length})
                    {missing_skills.length > 0 && <span style={{ marginLeft: 6, fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 400 }}>priority order</span>}
                </p>
                <div className="chips-wrap">
                    {missing_skills.length > 0
                        ? missing_skills.map(({ skill, weight }) => (
                            <span key={skill} className="chip chip-missing">
                                {skill}
                                <span className="chip-weight">{Math.round(weight * 100)}% weight</span>
                            </span>
                        ))
                        : skillsDetected && matched_skills.length > 0
                            ? <span className="empty-msg">All key skills detected! 🎉</span>
                            : <div style={{
                                background: 'rgba(167, 141, 120, 0.05)',
                                padding: '16px',
                                borderRadius: 'var(--radius-md)',
                                border: '1px solid var(--border)',
                                fontSize: '0.875rem',
                                color: 'var(--text-secondary)'
                            }}>
                                No specific tech skills detected in the Job Description. Make sure the JD contains tech keywords for detailed gap analysis.
                            </div>
                    }
                </div>
            </div>

            {/* ── Suggestions ── */}
            {suggestions.length > 0 && (
                <div id="suggestions" className="card gap-8">
                    <p className="card-title">💡 Strategic Suggestions</p>
                    <div className="suggestion-list">
                        {suggestions.map((tip, i) => (
                            <div key={i} className="suggestion-item">
                                <span className="suggestion-num">{i + 1}</span>
                                <span>{tip}</span>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
    )
}
