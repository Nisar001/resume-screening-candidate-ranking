from typing import List
from sklearn.feature_extraction.text import TfidfVectorizer

from app.core.config import get_settings

settings = get_settings()


def build_tfidf_vectorizer() -> TfidfVectorizer:
    return TfidfVectorizer(
        max_features=settings.tfidf_max_features,
        min_df=settings.tfidf_min_df,
        max_df=settings.tfidf_max_df,
        ngram_range=(1, 2),
    )


def vectorize_corpus(vectorizer: TfidfVectorizer, corpus: List[str]):
    return vectorizer.fit_transform(corpus)


def transform_text(vectorizer: TfidfVectorizer, text: List[str]):
    return vectorizer.transform(text)
