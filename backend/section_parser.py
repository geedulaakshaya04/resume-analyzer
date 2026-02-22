"""
section_parser.py
Splits resume plain-text into labelled sections:
  skills, experience, projects  (+ a catch-all 'other')

Strategy:
  1. Detect section header lines using a regex bank.
  2. Accumulate lines into the active section bucket.
  3. Return a dict of section→text (empty string if section absent).
"""

import re
from typing import Dict

# Map canonical bucket → list of header patterns (case-insensitive)
SECTION_PATTERNS: Dict[str, list] = {
    "skills": [
        r"^\s*(technical\s+)?skills?\s*$",
        r"^\s*core\s+competencies\s*$",
        r"^\s*technologies\s*$",
        r"^\s*tools\s*(and\s+technologies)?\s*$",
    ],
    "experience": [
        r"^\s*(work\s+)?experience\s*$",
        r"^\s*professional\s+experience\s*$",
        r"^\s*employment\s+(history)?\s*$",
        r"^\s*internship(s)?\s*$",
        r"^\s*work\s+history\s*$",
    ],
    "projects": [
        r"^\s*projects?\s*$",
        r"^\s*personal\s+projects?\s*$",
        r"^\s*academic\s+projects?\s*$",
        r"^\s*portfolio\s*$",
    ],
    "education": [
        r"^\s*education\s*$",
        r"^\s*academic\s+background\s*$",
        r"^\s*qualifications?\s*$",
    ],
    "summary": [
        r"^\s*(professional\s+)?summary\s*$",
        r"^\s*objective\s*$",
        r"^\s*profile\s*$",
        r"^\s*about\s+(me)?\s*$",
    ],
}

# Compiled for speed
_COMPILED: Dict[str, list] = {
    bucket: [re.compile(p, re.IGNORECASE) for p in patterns]
    for bucket, patterns in SECTION_PATTERNS.items()
}


def _detect_section(line: str):
    """Return canonical section name if line is a section header, else None."""
    stripped = line.strip()
    if not stripped:
        return None
    for bucket, patterns in _COMPILED.items():
        for pat in patterns:
            if pat.match(stripped):
                return bucket
    return None


def split_sections(text: str) -> Dict[str, str]:
    """
    Split resume text into sections.

    Returns:
        {
          "skills":     "...",
          "experience": "...",
          "projects":   "...",
          "education":  "...",
          "summary":    "...",
          "other":      "...",
          "full":       original text
        }
    """
    buckets: Dict[str, list] = {k: [] for k in list(SECTION_PATTERNS.keys()) + ["other"]}
    current = "other"

    for line in text.splitlines():
        detected = _detect_section(line)
        if detected:
            current = detected
        else:
            buckets[current].append(line)

    result = {k: "\n".join(v).strip() for k, v in buckets.items()}
    result["full"] = text
    return result
