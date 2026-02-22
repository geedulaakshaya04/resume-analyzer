"""
suggester.py
Rule-based improvement suggestions.
Maps missing skills → concrete, actionable advice.
"""

from typing import List, Dict

# skill → suggestion template
_SUGGESTION_MAP = {
    # Languages
    "python":       "Add Python projects (FastAPI automation, data scripts, web scrapers) to your Projects section.",
    "java":         "Include Java-based projects or internship work; highlight Spring Boot if applicable.",
    "javascript":   "Showcase JavaScript projects (interactive UIs, browser extensions, Node.js scripts).",
    "typescript":   "Convert a JS project to TypeScript and highlight strong typing skills.",
    "c++":          "Add competitive programming or systems-programming projects in C++.",
    "go":           "Build a small REST service or CLI tool in Go and add it to your GitHub.",
    "rust":         "Include systems programming or WebAssembly projects in Rust.",
    "r":            "Add analytical notebooks or Shiny dashboards using R to your portfolio.",
    "scala":        "Highlight Scala in data-engineering or Spark pipelines.",

    # Web / Frontend
    "react":        "Build a React project (dashboard, portfolio, or CRUD app) and deploy it.",
    "reactjs":      "Build a React project (dashboard, portfolio, or CRUD app) and deploy it.",
    "angular":      "Add an Angular project demonstrating component architecture and services.",
    "vue":          "Create a Vue.js SPA and document it in your Projects section.",
    "html":         "Ensure your projects showcase semantic HTML5 for accessibility.",
    "css":          "Add a responsive design project demonstrating Flexbox/Grid mastery.",
    "tailwind":     "Restyle a project using TailwindCSS and mention it explicitly.",
    "next.js":      "Build a Next.js project with SSR/SSG and deploy on Vercel.",

    # Backend
    "fastapi":      "Build a REST API with FastAPI; highlight async endpoints and Pydantic models.",
    "flask":        "Include a Flask microservice or REST API project.",
    "django":       "Add a Django project with ORM, authentication, and REST framework.",
    "node.js":      "Create a Node.js backend with Express 和 mention it in your experience.",
    "nodejs":       "Create a Node.js backend with Express and mention it in your experience.",
    "spring boot":  "Add a Spring Boot REST API project with JPA and security.",

    # Data / ML
    "machine learning": "Add end-to-end ML projects: data collection → training → evaluation → deployment.",
    "deep learning":    "Include a neural network project (image classification, NLP model) with metrics.",
    "nlp":              "Showcase NLP projects (sentiment analysis, chatbot, text classification).",
    "tensorflow":       "Build and deploy a TensorFlow model; share weights on Hugging Face.",
    "pytorch":          "Add a PyTorch training pipeline to your GitHub with README.",
    "scikit-learn":     "Include ML projects using scikit-learn with clear metric comparisons.",
    "sklearn":          "Include ML projects using scikit-learn with clear metric comparisons.",
    "pandas":           "Highlight data-wrangling or EDA projects using Pandas.",
    "numpy":            "Mention NumPy in the context of data analysis or scientific computing projects.",
    "opencv":           "Add a Computer Vision project (object detection, face recognition) using OpenCV.",
    "bert":             "Fine-tune a BERT model on a custom NLP task and document it.",
    "hugging face":     "Publish a fine-tuned model or dataset on Hugging Face Hub.",
    "langchain":        "Build a RAG chatbot or LLM agent using LangChain.",
    "openai":           "Integrate OpenAI API in a project (summariser, assistant, code reviewer).",
    "rag":              "Build a Retrieval-Augmented Generation system and document the architecture.",

    # Databases
    "sql":          "Add SQL queries or a database design project; highlight complex JOIN/aggregation skills.",
    "mysql":        "Include a MySQL-backed CRUD project with schema design.",
    "postgresql":   "Use PostgreSQL in a project; highlight transactions, indexing, and full-text search.",
    "mongodb":      "Add a NoSQL project using MongoDB with aggregation pipelines.",
    "redis":        "Integrate Redis caching in a backend project and highlight the performance gains.",

    # Cloud / DevOps
    "aws":          "Get AWS Certified Cloud Practitioner or add S3/Lambda/EC2 usage to a project.",
    "gcp":          "Mention GCP services (Cloud Run, BigQuery, Vertex AI) in a project.",
    "azure":        "Include Azure DevOps or Azure Functions in a project or certification.",
    "docker":       "Dockerize one of your existing projects and push the image to Docker Hub.",
    "kubernetes":   "Deploy a Dockerized app on a local Kubernetes cluster (Minikube/k3s).",
    "terraform":    "Write Terraform IaC scripts for cloud infrastructure and add to your GitHub.",
    "ci/cd":        "Set up a GitHub Actions CI/CD pipeline for one of your projects.",
    "jenkins":      "Add a Jenkins pipeline configuration to a DevOps project.",
    "linux":        "Highlight Linux command-line proficiency and any bash scripting work.",
    "bash":         "Add shell/bash automation scripts to your GitHub.",
    "git":          "Ensure all projects are on GitHub with descriptive commits and a good README.",
    "github":       "Maintain an active GitHub profile with pinned, well-documented repositories.",

    # APIs
    "rest api":     "Build and document a REST API with OpenAPI/Swagger; host it on Render or Railway.",
    "graphql":      "Add a GraphQL API project with Apollo Server or Strawberry Python.",
    "microservices":"Document an architecture decision for microservices in your projects.",

    # Analytics
    "powerbi":      "Add a Power BI dashboard project showcasing data storytelling.",
    "tableau":      "Create a public Tableau dashboard and link it in your resume.",
    "excel":        "Highlight advanced Excel (VLOOKUP, Pivot Tables, Power Query) in your skills.",

    # Soft / Process
    "agile":        "Mention Agile/Scrum experience from team projects or coursework.",
    "scrum":        "Prepare to discuss sprint ceremonies and your role in Agile teams.",
    "jira":         "Mention Jira or project-management tools used in collaborative projects.",
}

_DEFAULT_TEMPLATE = "Gain hands-on experience with {skill} and add a related project or certification to your resume."


def generate_suggestions(missing_skills: List[Dict]) -> List[str]:
    """
    Given a list of {"skill": str, "weight": float} dicts (sorted by weight desc),
    return up to 7 actionable improvement suggestions.
    """
    seen = set()
    suggestions = []

    for entry in missing_skills:
        skill = entry["skill"].lower()
        if skill in seen:
            continue
        seen.add(skill)

        tip = _SUGGESTION_MAP.get(skill, _DEFAULT_TEMPLATE.format(skill=entry["skill"].title()))
        suggestions.append(tip)

        if len(suggestions) >= 7:
            break

    return suggestions
