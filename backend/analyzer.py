"""
analyzer.py  (v4 — section-aware weighted scoring + expanded dictionary)

Key upgrades:
  1. Weighted overall score when sections detected:
       overall = 0.5 × skills_sim + 0.3 × projects_sim + 0.2 × experience_sim
     Falls back to full-text embedding when sections not found.
  2. Expanded skill dictionary (200+ terms) covering all common gaps.
  3. Simple, reliable skill matching: if token in normalized_text.
     Word-boundary regex only for short/ambiguous tokens.
"""

import re
from typing import Dict, List, Optional, Tuple

import numpy as np

from embedder import get_embedding
from section_parser import split_sections


# ─────────────────────────────────────────────────────────────────────────────
#  SKILL DICTIONARY  (display_name, search_token)
#  search_token is matched against _normalize(text).
# ─────────────────────────────────────────────────────────────────────────────

SKILLS: List[Tuple[str, str]] = [
    # ── Languages ──────────────────────────────────────────────────────────
    ("Python",              "python"),
    ("Java",                "java"),
    ("JavaScript",          "javascript"),
    ("TypeScript",          "typescript"),
    ("C++",                 "cpp"),
    ("C#",                  "csharp"),
    ("Go / Golang",         "golang"),
    ("Rust",                "rust"),
    ("Kotlin",              "kotlin"),
    ("Swift",               "swift"),
    ("Scala",               "scala"),
    ("PHP",                 "php"),
    ("Ruby",                "ruby"),
    ("MATLAB",              "matlab"),
    ("Dart",                "dart"),
    ("Lua",                 "lua"),
    ("Perl",                "perl"),
    ("Haskell",             "haskell"),
    ("Elixir",              "elixir"),
    ("Clojure",             "clojure"),
    ("R",                   "r"),               # word-boundary
    # ── Web / Frontend ─────────────────────────────────────────────────────
    ("HTML",                "html"),
    ("CSS",                 "css"),
    ("React",               "react"),
    ("Angular",             "angular"),
    ("Vue.js",              "vuejs"),
    ("Svelte",              "svelte"),
    ("Next.js",             "nextjs"),
    ("Nuxt.js",             "nuxtjs"),
    ("Remix",               "remix"),
    ("Gatsby",              "gatsby"),
    ("Bootstrap",           "bootstrap"),
    ("Tailwind CSS",        "tailwind"),
    ("jQuery",              "jquery"),
    ("Redux",               "redux"),
    ("Webpack",             "webpack"),
    ("Vite",                "vite"),
    ("Three.js",            "threejs"),
    ("WebGL",               "webgl"),
    ("WebAssembly",         "webassembly"),
    ("PWA",                 "pwa"),
    # ── Backend / Frameworks ───────────────────────────────────────────────
    ("Node.js",             "nodejs"),
    ("Express.js",          "express"),
    ("FastAPI",             "fastapi"),
    ("Flask",               "flask"),
    ("Django",              "django"),
    ("Spring Boot",         "springboot"),
    ("Spring",              "spring"),
    ("Laravel",             "laravel"),
    ("Ruby on Rails",       "rails"),
    ("ASP.NET",             "aspnet"),
    ("NestJS",              "nestjs"),
    ("Hapi.js",             "hapijs"),
    ("Fiber",               "fiber"),
    ("Gin",                 "gin framework"),
    ("GraphQL",             "graphql"),
    ("gRPC",                "grpc"),
    ("WebSocket",           "websocket"),
    ("Celery",              "celery"),
    ("Gunicorn",            "gunicorn"),
    # ── Databases ──────────────────────────────────────────────────────────
    ("SQL",                 "sql"),
    ("MySQL",               "mysql"),
    ("PostgreSQL",          "postgresql"),
    ("SQLite",              "sqlite"),
    ("MongoDB",             "mongodb"),
    ("Redis",               "redis"),
    ("Cassandra",           "cassandra"),
    ("Elasticsearch",       "elasticsearch"),
    ("DynamoDB",            "dynamodb"),
    ("Firebase",            "firebase"),
    ("Firestore",           "firestore"),
    ("Supabase",            "supabase"),
    ("Oracle DB",           "oracle"),
    ("MS SQL Server",       "mssql"),
    ("Neo4j",               "neo4j"),
    ("InfluxDB",            "influxdb"),
    ("CockroachDB",         "cockroachdb"),
    ("Prisma",              "prisma"),
    ("SQLAlchemy",          "sqlalchemy"),
    # ── Data Science / ML ──────────────────────────────────────────────────
    ("Machine Learning",    "machine learning"),
    ("Deep Learning",       "deep learning"),
    ("NLP",                 "nlp"),
    ("Computer Vision",     "computer vision"),
    ("TensorFlow",          "tensorflow"),
    ("Keras",               "keras"),
    ("PyTorch",             "pytorch"),
    ("scikit-learn",        "sklearn"),
    ("Pandas",              "pandas"),
    ("NumPy",               "numpy"),
    ("Matplotlib",          "matplotlib"),
    ("Seaborn",             "seaborn"),
    ("Plotly",              "plotly"),
    ("OpenCV",              "opencv"),
    ("Hugging Face",        "huggingface"),
    ("Transformers",        "transformers"),
    ("BERT",                "bert"),
    ("GPT",                 "gpt"),
    ("LLM",                 "llm"),
    ("RAG",                 "rag"),             # word-boundary
    ("LangChain",           "langchain"),
    ("LlamaIndex",          "llamaindex"),
    ("OpenAI API",          "openai"),
    ("Stable Diffusion",    "stable diffusion"),
    ("XGBoost",             "xgboost"),
    ("LightGBM",            "lightgbm"),
    ("CatBoost",            "catboost"),
    ("SciPy",               "scipy"),
    ("NLTK",                "nltk"),
    ("spaCy",               "spacy"),
    ("Gensim",              "gensim"),
    ("MLflow",              "mlflow"),
    ("Weights & Biases",    "wandb"),
    ("ONNX",                "onnx"),
    ("TensorRT",            "tensorrt"),
    ("CUDA",                "cuda"),
    ("Statistical Analysis","statistical analysis"),
    ("A/B Testing",         "a b testing"),
    # ── Data Engineering ────────────────────────────────────────────────────
    ("Apache Spark",        "spark"),
    ("Hadoop",              "hadoop"),
    ("Apache Kafka",        "kafka"),
    ("Apache Airflow",      "airflow"),
    ("dbt",                 "dbt"),             # word-boundary
    ("Databricks",          "databricks"),
    ("Snowflake",           "snowflake"),
    ("BigQuery",            "bigquery"),
    ("Redshift",            "redshift"),
    ("ETL",                 "etl"),
    ("Flink",               "flink"),
    ("Hive",                "hive"),
    # ── Cloud / DevOps ─────────────────────────────────────────────────────
    ("AWS",                 "aws"),
    ("GCP",                 "gcp"),
    ("Azure",               "azure"),
    ("Docker",              "docker"),
    ("Kubernetes",          "kubernetes"),
    ("Terraform",           "terraform"),
    ("Jenkins",             "jenkins"),
    ("CI/CD",               "cicd"),
    ("GitHub Actions",      "github actions"),
    ("GitLab CI",           "gitlab ci"),
    ("CircleCI",            "circleci"),
    ("Ansible",             "ansible"),
    ("Helm",                "helm"),
    ("ArgoCD",              "argocd"),
    ("Prometheus",          "prometheus"),
    ("Grafana",             "grafana"),
    ("Linux",               "linux"),
    ("Bash",                "bash"),
    ("Shell Scripting",     "shell scripting"),
    ("Nginx",               "nginx"),
    ("Apache",              "apache"),
    ("Serverless",          "serverless"),
    ("Lambda",              "lambda"),
    ("CloudFormation",      "cloudformation"),
    ("ECS",                 "ecs"),
    ("EKS",                 "eks"),
    ("GKE",                 "gke"),
    ("Vercel",              "vercel"),
    ("Netlify",             "netlify"),
    ("Heroku",              "heroku"),
    ("DigitalOcean",        "digitalocean"),
    # ── APIs / Architecture ────────────────────────────────────────────────
    ("REST API",            "rest api"),
    ("Microservices",       "microservices"),
    ("RabbitMQ",            "rabbitmq"),
    ("Apache Kafka",        "kafka"),
    ("API Gateway",         "api gateway"),
    ("Service Mesh",        "service mesh"),
    ("System Design",       "system design"),
    ("Load Balancing",      "load balancing"),
    ("Caching",             "caching"),
    # ── Version Control / Collaboration ─────────────────────────────────────────
    ("Git",                 "git"),
    ("GitHub",              "github"),
    ("GitLab",              "gitlab"),
    ("Bitbucket",           "bitbucket"),
    ("Jira",                "jira"),
    ("Confluence",          "confluence"),
    ("Postman",             "postman"),
    ("Swagger / OpenAPI",   "swagger"),
    # ── Mobile ─────────────────────────────────────────────────────────────
    ("React Native",        "react native"),
    ("Flutter",             "flutter"),
    ("Android",             "android"),
    ("iOS",                 "ios"),
    ("Jetpack Compose",     "jetpack compose"),
    ("SwiftUI",             "swiftui"),
    # ── Analytics / BI ─────────────────────────────────────────────────────
    ("Power BI",            "powerbi"),
    ("Tableau",             "tableau"),
    ("Looker",              "looker"),
    ("Excel",               "excel"),
    ("Google Analytics",    "google analytics"),
    ("Mixpanel",            "mixpanel"),
    # ── Security ───────────────────────────────────────────────────────────
    ("OAuth",               "oauth"),
    ("JWT",                 "jwt"),
    ("SSL/TLS",             "ssl"),
    ("Penetration Testing", "penetration testing"),
    ("OWASP",               "owasp"),
    # ── Process ─────────────────────────────────────────────────────────────
    ("Agile",               "agile"),
    ("Scrum",               "scrum"),
    ("Kanban",              "kanban"),
    ("TDD",                 "tdd"),
    ("BDD",                 "bdd"),
    ("DevOps",              "devops"),
    ("MLOps",               "mlops"),
    ("DataOps",             "dataops"),
    # ── Testing ──────────────────────────────────────────────────────────
    ("Unit Testing",        "unit testing"),
    ("Jest",                "jest"),
    ("Pytest",              "pytest"),
    ("Selenium",            "selenium"),
    ("Cypress",             "cypress"),
    ("Playwright",          "playwright"),
]

# Tokens requiring word-boundary search (short or substring-collision risk)
_BOUNDARY_TOKENS = {
    "r", "go", "c", "ml", "ai", "rag", "dbt", "sql",
    "gcp", "aws", "ios", "tdd", "bdd", "jwt", "ssl",
    "pwa", "etl", "ecs", "eks", "gke",
}


# ─────────────────────────────────────────────────────────────────────────────
#  TEXT NORMALISATION
# ─────────────────────────────────────────────────────────────────────────────

def _normalize(text: str) -> str:
    """Lowercase + replace known compound/special forms → plain alphanumeric tokens."""
    t = text.lower()

    # Order: longest / most specific first to avoid partial replacement
    replacements = [
        # special chars
        ("scikit-learn",        " sklearn "),
        ("sci-kit learn",       " sklearn "),
        ("c++",                 " cpp "),
        ("c#",                  " csharp "),
        ("node.js",             " nodejs "),
        ("node js",             " nodejs "),
        ("react.js",            " react "),
        ("next.js",             " nextjs "),
        ("nuxt.js",             " nuxtjs "),
        ("vue.js",              " vuejs "),
        ("three.js",            " threejs "),
        ("hapi.js",             " hapijs "),
        ("asp.net",             " aspnet "),
        ("spring boot",         " springboot "),
        ("ruby on rails",       " rails "),
        # multi-word skills (avoid splitting)
        ("machine learning",    " machine learning "),
        ("deep learning",       " deep learning "),
        ("computer vision",     " computer vision "),
        ("natural language processing", " nlp "),
        ("hugging face",        " huggingface "),
        ("power bi",            " powerbi "),
        ("github actions",      " github actions "),
        ("gitlab ci",           " gitlab ci "),
        ("rest api",            " rest api "),
        ("api gateway",         " api gateway "),
        ("service mesh",        " service mesh "),
        ("system design",       " system design "),
        ("load balancing",      " load balancing "),
        ("react native",        " react native "),
        ("jetpack compose",     " jetpack compose "),
        ("stable diffusion",    " stable diffusion "),
        ("penetration testing", " penetration testing "),
        ("statistical analysis","statistical analysis "),
        ("google analytics",    " google analytics "),
        ("shell scripting",     " shell scripting "),
        ("unit testing",        " unit testing "),
        ("a/b testing",         " a b testing "),
        # short aliases
        ("ci/cd",               " cicd "),
        ("ci / cd",             " cicd "),
        ("ssl/tls",             " ssl "),
        ("postgresql",          " postgresql "),
        ("postgres",            " postgresql "),
        ("wandb",               " wandb "),
    ]

    for old, new in replacements:
        t = t.replace(old, new)

    # Strip all non-alphanumeric except spaces
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


# ─────────────────────────────────────────────────────────────────────────────
#  SKILL EXTRACTION
# ─────────────────────────────────────────────────────────────────────────────

def _match(token: str, norm_text: str) -> bool:
    """Simple substring check; word-boundary regex for ambiguous short tokens."""
    if token in _BOUNDARY_TOKENS or len(token) <= 3:
        return bool(re.search(r"\b" + re.escape(token) + r"\b", norm_text))
    return token in norm_text


def extract_skills(text: str) -> List[str]:
    """Return list of matched skill display names from text."""
    norm = _normalize(text)
    found = [display for display, token in SKILLS if _match(token, norm)]
    print(f"  [SKILLS] {len(found)} found: {found}")
    return found


def _skill_weights(jd_text: str) -> Dict[str, float]:
    """Frequency-normalised importance of each skill in the JD (max = 1.0)."""
    norm = _normalize(jd_text)
    counts: Dict[str, int] = {}
    for display, token in SKILLS:
        if token in _BOUNDARY_TOKENS or len(token) <= 3:
            cnt = len(re.findall(r"\b" + re.escape(token) + r"\b", norm))
        else:
            cnt = norm.count(token)
        if cnt:
            counts[display] = cnt

    if not counts:
        return {}
    mx = max(counts.values())
    return {skill: round(cnt / mx, 3) for skill, cnt in counts.items()}


# ─────────────────────────────────────────────────────────────────────────────
#  SIMILARITY HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def _pct(sim: float) -> float:
    return round(sim * 100, 1)


def _section_sim(text: str, jd_vec: np.ndarray) -> Optional[float]:
    """Similarity of a resume section vs JD. Returns None if section absent."""
    if not text or not text.strip():
        return None
    return _pct(cosine_similarity(get_embedding(text), jd_vec))


def _rating(score: float) -> str:
    if score >= 85:  return "Excellent Match 🎯"
    if score >= 65:  return "Strong Match ✅"
    if score >= 40:  return "Moderate Match 💡"
    return "Poor Match 🔧"


# ─────────────────────────────────────────────────────────────────────────────
#  WEIGHTED SECTION SCORES
#  When sections are detected:
#    overall = 0.50 × skills_sim  (most relevant to JD alignment)
#            + 0.30 × projects_sim
#            + 0.20 × experience_sim
#  When a section is missing its weight is redistributed proportionally.
#  Falls back to full-text similarity if NO sections detected at all.
# ─────────────────────────────────────────────────────────────────────────────

_WEIGHTS = {"skills": 0.50, "projects": 0.30, "experience": 0.20}


def _weighted_score(
    skills_s: Optional[float],
    projects_s: Optional[float],
    experience_s: Optional[float],
    fallback: float,
) -> Tuple[float, str]:
    """
    Compute overall score + explanation string.
    Returns (score, method_string).
    """
    section_scores = {
        "skills":     skills_s,
        "projects":   projects_s,
        "experience": experience_s,
    }

    available = {k: v for k, v in section_scores.items() if v is not None}

    if not available:
        return fallback, "full-text embedding"

    # Redistribute weights for missing sections
    total_weight = sum(_WEIGHTS[k] for k in available)
    weighted_sum = sum(
        (v * _WEIGHTS[k] / total_weight) for k, v in available.items()
    )
    used = ", ".join(f"{k} (×{_WEIGHTS[k]/total_weight:.2f})" for k in available)
    return round(weighted_sum, 1), f"weighted sections: {used}"


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN ANALYSIS PIPELINE
# ─────────────────────────────────────────────────────────────────────────────

def analyze(resume_text: str, jd_text: str) -> Dict:
    print(f"\n{'='*60}")
    print(f"[ANALYZE] Resume {len(resume_text)} chars | JD {len(jd_text)} chars")
    print(f"[RESUME]  {resume_text[:200]!r}")
    print(f"[JD]      {jd_text[:200]!r}")

    # ── 1. Section split ──────────────────────────────────────────────────
    sections  = split_sections(resume_text)
    detected  = {k for k in ("skills", "experience", "projects") if sections.get(k, "").strip()}
    print(f"[SECTIONS] Detected: {detected or 'none – using full text'}")

    # ── 2. Embeddings ─────────────────────────────────────────────────────
    jd_vec     = get_embedding(jd_text)
    resume_vec = get_embedding(resume_text)
    full_sim   = _pct(cosine_similarity(resume_vec, jd_vec))

    skills_score     = _section_sim(sections.get("skills", ""),     jd_vec)
    experience_score = _section_sim(sections.get("experience", ""), jd_vec)
    projects_score   = _section_sim(sections.get("projects", ""),   jd_vec)

    # ── 3. Weighted overall score ─────────────────────────────────────────
    overall_score, score_method = _weighted_score(
        skills_score, projects_score, experience_score, full_sim
    )
    print(f"[SCORE] Overall={overall_score}%  ({score_method})")
    print(f"[SCORE] Full-text={full_sim}%  Skills={skills_score}  Exp={experience_score}  Proj={projects_score}")

    # ── 4. Skill gap analysis ─────────────────────────────────────────────
    print("[SKILLS] Extracting from RESUME...")
    resume_skills = set(extract_skills(resume_text))
    print("[SKILLS] Extracting from JD...")
    jd_skills     = set(extract_skills(jd_text))

    matched  = sorted(resume_skills & jd_skills)
    raw_miss = jd_skills - resume_skills

    jd_weights = _skill_weights(jd_text)
    missing    = sorted(
        [{"skill": s, "weight": jd_weights.get(s, 0.1)} for s in raw_miss],
        key=lambda x: x["weight"],
        reverse=True,
    )

    print(f"[SKILLS] Matched ({len(matched)}): {matched}")
    print(f"[SKILLS] Missing ({len(missing)}): {[m['skill'] for m in missing]}")

    # ── 5. Blend semantic + skill match into final score ──────────────────
    # skill_match_rate = % of JD skills that exist in resume (0–100)
    if jd_skills:
        skill_match_rate = round(len(resume_skills & jd_skills) / len(jd_skills) * 100, 1)
    else:
        skill_match_rate = overall_score  # no JD skills detected → don't penalise

    # Final = 70% semantic score + 30% skill coverage
    final_score = round(0.70 * overall_score + 0.30 * skill_match_rate, 1)
    print(f"[BLEND] semantic={overall_score}% × 0.70  +  skill_rate={skill_match_rate}% × 0.30  =  final={final_score}%")
    print(f"{'='*60}\n")

    return {
        "overall_score":     final_score,
        "semantic_score":    overall_score,       # raw embedding similarity
        "skill_match_rate":  skill_match_rate,    # % of JD skills present
        "full_text_score":   full_sim,
        "score_method":      score_method,
        "rating":            _rating(final_score),
        "skills_score":      skills_score,
        "experience_score":  experience_score,
        "projects_score":    projects_score,
        "matched_skills":    matched,
        "missing_skills":    missing,
        "resume_skills":     sorted(resume_skills),
        "jd_skills":         sorted(jd_skills),
        "sections_detected": sorted(detected),
    }
