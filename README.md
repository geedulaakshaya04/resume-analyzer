# 🎯 AI-Powered Resume Analyzer

An intelligent resume-vs-job-description matching tool built with **FastAPI + sentence-transformers** on the backend and **React + Vite** on the frontend.

[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-61DAFB)](https://react.dev)

> 🚀 **Live Demo**: _[Add your deployed URL here]_

---

## 📸 Screenshots

<!-- Upload screen -->
![Upload Screen](./docs/screenshot-upload.png)

<!-- Results dashboard -->
![Results Dashboard](./docs/screenshot-results.png)

> _To add screenshots: Take a screenshot of each view and save to `docs/` folder_

---

## 🚀 What It Does

Upload a PDF resume, paste a job description, click **Analyze** — get back:

| Output | Description |
|--------|-------------|
| **Overall Match Score** | Blended: 70% semantic similarity + 30% skill coverage |
| **Section Scores** | Skills, Experience, Projects compared separately to JD |
| **Matched Skills** | Tech skills found in both resume and JD |
| **Missing Skills** | JD skills absent from resume, sorted by JD frequency |
| **Improvement Tips** | Rule-based suggestions for each missing skill |

---

## 🧠 How It Works

### 1. Text Extraction
`pdfplumber` extracts text from the uploaded PDF. Falls back to `PyMuPDF` for complex layouts. Both wrapped in `try/except` — server never crashes on bad PDFs.

### 2. Sentence Embeddings
The resume and JD are converted to **384-dimensional vectors** using [`all-MiniLM-L6-v2`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) from `sentence-transformers`.

> The model is loaded **once at startup** via `@app.on_event("startup")`, never inside the request handler.

### 3. Cosine Similarity

```
similarity = dot(A, B) / (||A|| × ||B||)
```

Measures the **angle** between two document vectors — not their magnitude. A score of 0.82 means the resume and JD are semantically 82% aligned.

### 4. Section-Aware Scoring

The resume is split into **Skills / Experience / Projects** sections using regex header detection. If sections are found:

```
section_score = 0.50 × skills_sim + 0.30 × projects_sim + 0.20 × experience_sim
```

Falls back to full-text embedding similarity if no section headers are detected.

### 5. Blended Final Score

```
final_score = 0.70 × semantic_similarity + 0.30 × skill_match_rate
```

`skill_match_rate` = % of JD skill keywords present in the resume. This prevents a high semantic score from masking zero skill overlap.

### 6. Skill Gap Detection

A curated dictionary of **200+ tech skills** is matched against both resume and JD using normalized substring search:

1. Normalize: `c++ → cpp`, `node.js → nodejs`, `scikit-learn → sklearn`, `ci/cd → cicd`
2. Simple `if token in normalized_text` — no spaCy NER dependency
3. Word-boundary regex only for ambiguous short tokens (`r`, `go`, `sql`, `aws`)

Missing skills are sorted by **JD keyword frequency** — skills mentioned more often = higher importance.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│                  React Frontend                  │
│   Uploader → JD Textarea → Results Dashboard    │
└──────────────────────┬──────────────────────────┘
                       │  POST /analyze (multipart)
                       ▼
┌─────────────────────────────────────────────────┐
│               FastAPI Backend                    │
│                                                  │
│  main.py → extractor.py → section_parser.py     │
│          ↓                                       │
│      embedder.py  (all-MiniLM-L6-v2)            │
│          ↓                                       │
│      analyzer.py  (cosine sim + skill gap)       │
│          ↓                                       │
│      suggester.py (rule-based tips)              │
└─────────────────────────────────────────────────┘
```

---

## ⚙️ Local Setup

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**  
API docs: **http://localhost:8000/docs**

---

## 🌐 Deployment

### Backend → Render (free tier)

1. Push this repo to GitHub
2. Go to [render.com](https://render.com) → **New Web Service**
3. Connect your GitHub repo, set **Root Directory** to `backend`
4. Render auto-detects `render.yaml` — build and start commands are set
5. Add environment variable on Render dashboard:
   ```
   ALLOWED_ORIGINS = https://your-app.vercel.app
   ```
6. Your API will be live at `https://resume-analyzer-api.onrender.com`

### Frontend → Vercel (free tier)

1. Go to [vercel.com](https://vercel.com) → **Add New Project**
2. Import your GitHub repo, set **Root Directory** to `frontend`
3. Add environment variable in Vercel dashboard:
   ```
   VITE_API_URL = https://resume-analyzer-api.onrender.com
   ```
4. Deploy — Vercel auto-detects Vite and builds it

### Update API URL for Production

In `frontend/src/App.jsx`, the API call uses `VITE_API_URL`:
```js
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'
```

---

## 📦 Tech Stack

| Layer | Tech |
|-------|------|
| Backend | FastAPI, Uvicorn |
| NLP | sentence-transformers (`all-MiniLM-L6-v2`), scikit-learn |
| PDF | pdfplumber, PyMuPDF |
| Frontend | React 18, Vite |
| Styling | Vanilla CSS (dark glassmorphism) |
| Backend Hosting | Render |
| Frontend Hosting | Vercel |

---

## ⚠️ Known Limitations

- **Scanned / image PDFs** — text extraction fails; only text-based (selectable) PDFs work
- **Skill dictionary** — only detects skills from a predefined list (~200 terms); niche or emerging skills may be missed
- **English only** — NLP pipeline not tested on multilingual resumes
- **Section detection** — requires explicit headings (`Skills`, `Experience`, `Projects`); creative resume formats may not be parsed into sections
- **Not an ATS replacement** — this tool measures semantic and keyword alignment; it does not replicate applicant tracking systems
- **Cold start** — Render free tier sleeps after inactivity; first request after sleep takes ~30s while model loads

---

## 🔮 Future Improvements

- [ ] LLM-powered suggestions (GPT/Gemini API)
- [ ] ATS keyword density scoring
- [ ] Section OCR for scanned PDFs
- [ ] Multi-language support
- [ ] Resume history & analytics dashboard
- [ ] Fine-tuned domain-specific embedding model

---

## 💬 Interview Talking Points

> *"I built an AI resume analyzer using sentence-transformer embeddings and cosine similarity for semantic matching, combined with frequency-weighted keyword extraction for skill gap detection. The final score is a blended metric: 70% semantic alignment + 30% skill coverage rate — making it robust to resumes that are semantically similar but missing key technologies."*
