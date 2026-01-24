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
    # Job posting specific noise
    "job", "description", "position", "role", "vacancy", "opening",
    # Common verbs that don't indicate skills
    "help", "get", "got", "make", "made", "provide",
}


def extract_requirements(text: str) -> List[str]:
    """Extract job requirements from description."""
    if not text or not text.strip():
        return []
    
    # Split by newlines, semicolons, or bullet markers
    bullet_like = re.split(r"\n|;|\u2022|\*|\-\s", text)
    requirements = [b.strip() for b in bullet_like if len(b.strip()) > 5]
    
    # Deduplicate while preserving order
    return list(dict.fromkeys(requirements))


def extract_keywords(text: str) -> List[str]:
    """Extract technical keywords from job description."""
    if not text or not text.strip():
        return []
    
    # Extract alphanumeric tokens
    tokens = re.findall(r"[A-Za-z0-9+#\.]{2,}", text)
    
    # Filter noise
    keywords = []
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
        
        keywords.append(t_lower)
    
    return list(dict.fromkeys(keywords))  # Deduplicate


def parse_job_description(text: str) -> Dict[str, List[str]]:
    normalized = normalize_text(text)
    return {
        "requirements": extract_requirements(normalized),
        "keywords": extract_keywords(normalized),
    }
