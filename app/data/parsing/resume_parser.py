import re
from typing import Dict, List

from app.utils.text import normalize_text

# Comprehensive stop words and noise terms
COMMON_NOISE = {
    # Articles and prepositions
    "and", "the", "with", "for", "from", "to", "in", "on", "at", "by", "of", "or",
    # Pronouns and common verbs
    "i", "you", "he", "she", "it", "we", "they", "me", "him", "her", "us", "them",
    "is", "are", "was", "were", "been", "be", "have", "has", "had", "do", "does", "did",
    "can", "could", "will", "would", "may", "might", "must", "shall", "should",
    # Common adjectives
    "a", "an", "this", "that", "these", "those", "all", "each", "every", "both",
    "few", "more", "most", "other", "such", "no", "nor",
    # Resume/CV specific noise
    "resume", "curriculum", "vitae", "cv", "profile", "summary", "objective",
    # Common verbs that don't indicate skills
    "have", "has", "having", "also", "help", "get", "got", "make", "made",
    # Single letters and numbers (filtered separately)
}

def extract_skills(text: str) -> List[str]:
    """Extract technical skills and keywords from resume."""
    if not text or not text.strip():
        return []
    
    # Extract alphanumeric tokens (skills like Python, C++, etc.)
    tokens = re.findall(r"[A-Za-z0-9+#\.]{2,}", text)
    
    # Filter noise
    skills = []
    for t in tokens:
        t_lower = t.lower()
        
        # Skip stop words
        if t_lower in COMMON_NOISE:
            continue
        
        # Skip pure numbers
        if t.isdigit():
            continue
        
        # Skip single letters
        if len(t) == 1:
            continue
        
        # Skip numbers with dots (like "2.0", "3.14")
        if re.match(r"^\d+(\.\d+)?$", t):
            continue
        
        skills.append(t_lower)
    
    # Deduplicate while preserving order
    return list(dict.fromkeys(skills))


def extract_experience_sentences(text: str) -> List[str]:
    """Extract sentences describing work experience."""
    if not text or not text.strip():
        return []
    
    sentences = re.split(r"(?<=[.!?])\s+", text)
    experience_keywords = [
        "experience", "years", "worked", "responsible", "developed", 
        "managed", "led", "built", "implemented", "designed", "created",
        "programmed", "engineered", "architected", "deployed", "maintained"
    ]
    return [s.strip() for s in sentences if s.strip() and any(term in s.lower() for term in experience_keywords)]


def extract_education(text: str) -> List[str]:
    """Extract education qualifications."""
    if not text or not text.strip():
        return []
    
    patterns = [r"bachelor[s]?,?", r"master[s]?,?", r"ph\.d", r"phd", r"mba", r"b\.sc", r"m\.sc"]
    matches: List[str] = []
    for pat in patterns:
        matches.extend(re.findall(pat, text, flags=re.IGNORECASE))
    return [m.strip() for m in matches]


def parse_resume(text: str) -> Dict[str, List[str]]:
    normalized = normalize_text(text)
    return {
        "skills": extract_skills(normalized),
        "experience": extract_experience_sentences(normalized),
        "education": extract_education(normalized),
    }


def extract_education(text: str) -> List[str]:
    patterns = [r"bachelor[s]?,?", r"master[s]?,?", r"ph\.d", r"phd", r"mba", r"b\.sc", r"m\.sc"]
    matches: List[str] = []
    for pat in patterns:
        matches.extend(re.findall(pat, text, flags=re.IGNORECASE))
    return [m.strip() for m in matches]


def parse_resume(text: str) -> Dict[str, List[str]]:
    normalized = normalize_text(text)
    return {
        "skills": extract_skills(normalized),
        "experience": extract_experience_sentences(normalized),
        "education": extract_education(normalized),
    }
