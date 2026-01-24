from pathlib import Path
import os
from typing import Optional

from app.core.config import Settings
from app.core.logging import get_logger
from app.genai.gemini_client import GeminiClient

PROMPT_DIR = Path(__file__).parent / "prompts"
logger = get_logger(__name__)


class FeedbackEngine:
    def __init__(self):
        # Create fresh instances that will pick up environment changes
        self.client = GeminiClient()
        logger.info(f"FeedbackEngine initialized: client.available={self.client.available}")

    def _load_prompt(self, name: str) -> str:
        with open(PROMPT_DIR / name, "r", encoding="utf-8") as f:
            return f.read()
    
    def _should_use_mock(self) -> bool:
        """Check at call time whether to use mocked feedback."""
        settings = Settings()
        return settings.environment in {"test", "dev", "development"}

    async def resume_feedback(self, resume_text: str, jd_text: str) -> Optional[str]:
        template = self._load_prompt("resume_feedback.txt")
        prompt = template.format(resume=resume_text, job=jd_text)
        if not self.client.available:
            return "Mocked Gemini feedback" if self._should_use_mock() else None
        return await self.client.generate(prompt)

    async def jd_alignment(self, resume_text: str, jd_text: str) -> Optional[str]:
        template = self._load_prompt("jd_alignment.txt")
        prompt = template.format(resume=resume_text, job=jd_text)
        if not self.client.available:
            return "Mocked Gemini feedback" if self._should_use_mock() else None
        return await self.client.generate(prompt)
