from typing import Dict, List
import numpy as np

from app.core.config import get_settings
from app.nlp.vectorizers.tfidf_vectorizer import build_tfidf_vectorizer
from app.nlp.similarity.metrics import cosine_pair

settings = get_settings()


class WeightedRanker:
    def __init__(self):
        self.vectorizer = None  # Lazy initialization per scoring session

    def score(self, resume_tokens: List[str], job_tokens: List[str], features: Dict[str, List[str]]) -> Dict[str, float]:
        resume_text = " ".join(resume_tokens)
        job_text = " ".join(job_tokens)
        
        # Create fresh vectorizer for consistent feature space
        vectorizer = build_tfidf_vectorizer()
        try:
            corpus = [job_text, resume_text]
            vectorizer.fit(corpus)
            vectors = vectorizer.transform(corpus)
            job_vec = vectors[0]
            resume_vec = vectors[1]
            keyword_score = cosine_pair(job_vec, resume_vec)
        except (ValueError, IndexError) as e:
            # Handle empty corpus or vectorization failures
            keyword_score = 0.0

        skill_overlap = self._overlap(features.get("resume_skills", []), features.get("job_keywords", []))
        experience_overlap = self._overlap(features.get("resume_experience", []), features.get("job_requirements", []))
        education_overlap = self._overlap(features.get("resume_education", []), features.get("job_keywords", []))

        weighted = (
            settings.skill_weight * skill_overlap
            + settings.experience_weight * experience_overlap
            + settings.education_weight * education_overlap
            + settings.keyword_weight * keyword_score
        )
        return {
            "aggregate": float(weighted),
            "skill": float(skill_overlap),
            "experience": float(experience_overlap),
            "education": float(education_overlap),
            "keyword": float(keyword_score),
        }

    @staticmethod
    def _overlap(left: List[str], right: List[str]) -> float:
        if not left or not right:
            return 0.0
        left_set = {t.lower() for t in left if t}
        right_set = {t.lower() for t in right if t}
        if not left_set or not right_set:
            return 0.0
        union = left_set | right_set
        if len(union) == 0:
            return 0.0
        return len(left_set & right_set) / len(union)

    @staticmethod
    def rank(results: List[Dict[str, float]]) -> List[Dict[str, float]]:
        sorted_results = sorted(results, key=lambda r: r["aggregate"], reverse=True)
        for idx, item in enumerate(sorted_results, start=1):
            item["rank"] = idx
        return sorted_results
