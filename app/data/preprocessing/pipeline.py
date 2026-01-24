from typing import List
import re

try:
    import spacy  # type: ignore
    _NLP = spacy.load("en_core_web_sm")
except Exception:  # noqa: BLE001
    _NLP = None


class TextPreprocessor:
    def __init__(self, language: str = "en"):
        self.language = language

    def tokenize(self, text: str) -> List[str]:
        if _NLP:
            doc = _NLP(text)
            return [token.lemma_.lower() for token in doc if not token.is_stop]
        return [t.lower() for t in re.findall(r"[A-Za-z0-9]+", text)]

    def join(self, tokens: List[str]) -> str:
        return " ".join(tokens)

    def transform(self, text: str) -> str:
        tokens = self.tokenize(text)
        return self.join(tokens)
