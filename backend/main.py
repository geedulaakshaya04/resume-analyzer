"""
main.py — FastAPI entry point for the Resume Analyzer
"""

import os

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from embedder import load_model
from extractor import extract_text_from_pdf
from analyzer import analyze
from suggester import generate_suggestions

# ── App setup ─────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Resume Analyzer API",
    description="AI-powered resume vs JD analysis using sentence-transformers",
    version="1.0.0",
)

# ── CORS ─────────────────────────────────────────────────────────────────────
# In development: ALLOWED_ORIGINS defaults to localhost:5173
# In production (Render): set ALLOWED_ORIGINS=https://your-app.vercel.app
_raw_origins = os.environ.get(
    "ALLOWED_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173"
)
ALLOWED_ORIGINS = [o.strip() for o in _raw_origins.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
print(f"[CORS] Allowed origins: {ALLOWED_ORIGINS}")

MAX_PDF_BYTES = 5 * 1024 * 1024   # 5 MB hard limit
MIN_JD_CHARS  = 30
MAX_JD_CHARS  = 8000               # truncate oversized JDs


# ── Load model ONCE at startup — NOT inside the endpoint ─────────────────────
@app.on_event("startup")
async def startup_event():
    print("🔄 Loading sentence-transformer model (all-MiniLM-L6-v2)...")
    load_model()
    print("✅ Model loaded and ready.")


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/")
async def health():
    return {"status": "ok", "message": "Resume Analyzer API is running 🚀"}


# ── Main endpoint ─────────────────────────────────────────────────────────────
@app.post("/analyze")
async def analyze_resume(
    resume: UploadFile = File(..., description="PDF resume file"),
    job_description: str = Form(..., description="Paste the job description text"),
):
    """
    Analyze a PDF resume against a job description.

    Score formula:
        overall = 0.70 × semantic_similarity + 0.30 × skill_match_rate

    Returns:
      - overall_score, semantic_score, skill_match_rate
      - rating  (Excellent ≥85 / Strong ≥65 / Moderate ≥40 / Poor <40)
      - section scores (null if section header not found in resume)
      - matched_skills, missing_skills (sorted by JD frequency importance)
      - improvement suggestions
    """
    # ── Validate file type ────────────────────────────────────────────────────
    if not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # ── Validate JD ───────────────────────────────────────────────────────────
    jd_clean = (job_description or "").strip()
    if len(jd_clean) < MIN_JD_CHARS:
        raise HTTPException(
            status_code=400,
            detail=f"Job description is too short (min {MIN_JD_CHARS} chars). Paste the actual JD text.",
        )
    jd_clean = jd_clean[:MAX_JD_CHARS]  # cap to avoid embedding memory issues

    # ── Read & guard PDF bytes ────────────────────────────────────────────────
    try:
        pdf_bytes = await resume.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read uploaded file: {e}")

    if not pdf_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if len(pdf_bytes) > MAX_PDF_BYTES:
        mb = len(pdf_bytes) / (1024 * 1024)
        raise HTTPException(
            status_code=413,
            detail=f"PDF is too large ({mb:.1f} MB). Maximum allowed size is 5 MB.",
        )

    # ── Extract text ──────────────────────────────────────────────────────────
    extraction = extract_text_from_pdf(pdf_bytes)
    if extraction["error"]:
        raise HTTPException(status_code=422, detail=extraction["error"])

    resume_text = extraction["text"]
    if len(resume_text.strip()) < 50:
        raise HTTPException(
            status_code=422,
            detail=(
                "Extracted text too short — the PDF may be image-based or scanned. "
                "Please use a text-based (selectable text) PDF."
            ),
        )

    # ── Run analysis ──────────────────────────────────────────────────────────
    try:
        result = analyze(resume_text, jd_clean)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {e}")

    # ── Generate suggestions ──────────────────────────────────────────────────
    try:
        suggestions = generate_suggestions(result["missing_skills"])
    except Exception:
        suggestions = []

    return {
        # Scores
        "overall_score":    result["overall_score"],      # 70% semantic + 30% skill
        "semantic_score":   result["semantic_score"],     # raw embedding similarity
        "skill_match_rate": result["skill_match_rate"],   # % of JD skills found
        "full_text_score":  result["full_text_score"],
        "score_method":     result["score_method"],
        # Rating
        "rating":           result["rating"],
        # Section scores (null = section not detected)
        "skills_score":     result["skills_score"],
        "experience_score": result["experience_score"],
        "projects_score":   result["projects_score"],
        "sections_detected":result["sections_detected"],
        # Skills
        "matched_skills":   result["matched_skills"],
        "missing_skills":   result["missing_skills"],
        "resume_skills":    result["resume_skills"],
        "jd_skills":        result["jd_skills"],
        # Suggestions
        "suggestions":      suggestions,
    }
