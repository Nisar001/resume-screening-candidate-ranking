import asyncio
from typing import Dict, Any, Optional

import httpx

from app.core.config import Settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class GeminiClient:
    def __init__(self):
        # Create a fresh Settings instance (not cached) to pick up environment changes
        settings = Settings()
        self.api_key = settings.gemini_api_key
        self.model = settings.gemini_model
        self.api_base_url = settings.gemini_api_base_url
        self.timeout = settings.gemini_timeout_seconds
        self.retries = settings.gemini_max_retries
        self.endpoint = f"{self.api_base_url}/{self.model}:generateContent"
        self.available = bool(self.api_key)  # Track if API is configured
        logger.info(f"GeminiClient initialized: available={self.available}, model={self.model}, key_len={len(self.api_key) if self.api_key else 0}")
        # Preferred free fallback models to try if current model is not permitted
        self.fallback_models = [
            self.model,  # Try the configured model first
            "models/gemini-2.5-flash",
            "models/gemini-2.0-flash",
            "models/gemini-flash-latest",
        ]

    async def generate(self, prompt: str) -> Optional[str]:
        """Generate content using Gemini API with graceful fallback.
        
        Args:
            prompt: The prompt text to send to Gemini
            
        Returns:
            Generated text or None if API is not available/fails
        """
        if not self.available:
            logger.warning("Gemini API not configured (GEMINI_API_KEY not set). Skipping GenAI features.")
            return None
            
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ]
        }
        headers = {"Content-Type": "application/json", "x-goog-api-key": self.api_key}

        # Try current model first, then fall back to free models on 403/404
        models_to_try = [self.model] + [m for m in self.fallback_models if m != self.model]

        for model_idx, model_id in enumerate(models_to_try):
            endpoint = f"{self.api_base_url}/{model_id}:generateContent"
            for attempt in range(self.retries + 1):
                try:
                    async with httpx.AsyncClient(timeout=self.timeout) as client:
                        resp = await client.post(endpoint, json=payload, headers=headers)
                        resp.raise_for_status()
                        data = resp.json()
                        candidates = data.get("candidates", [])
                        if not candidates:
                            logger.error("Gemini (%s) returned empty candidates list", model_id)
                            break  # try next model
                        text = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                        if not text:
                            logger.error("Gemini (%s) returned empty text response", model_id)
                            break  # try next model
                        # Success: remember working model for future calls
                        if model_id != self.model:
                            logger.info("Gemini switched to fallback model: %s", model_id)
                            self.model = model_id
                            self.endpoint = endpoint
                        logger.info("Gemini generation succeeded on attempt %s using model %s", attempt + 1, model_id)
                        return text
                except httpx.HTTPStatusError as exc:
                    status_code = exc.response.status_code
                    error_detail = f"HTTP {status_code}: {exc.response.text[:200] if exc.response.text else 'No details'}"
                    logger.warning("Gemini HTTP error (model=%s attempt %s/%s): %s", model_id, attempt + 1, self.retries + 1, error_detail)
                    # If unauthorized/forbidden/not found, try next model
                    if status_code in (401, 403, 404):
                        logger.info("Model %s not permitted or not found (HTTP %s). Trying fallback model if available.", model_id, status_code)
                        break  # move to next model
                    if attempt >= self.retries:
                        logger.error("Gemini generation failed after %s attempts for model %s.", self.retries + 1, model_id)
                        break
                    await asyncio.sleep(1.5 * (attempt + 1))
                except httpx.TimeoutException as exc:
                    logger.warning("Gemini timeout (model=%s attempt %s/%s): %s", model_id, attempt + 1, self.retries + 1, str(exc))
                    if attempt >= self.retries:
                        logger.error("Gemini generation timed out after %s attempts for model %s", self.retries + 1, model_id)
                        break
                    await asyncio.sleep(1.5 * (attempt + 1))
                except Exception as exc:  # noqa: BLE001
                    logger.warning("Gemini call failed (model=%s attempt %s/%s): %s", model_id, attempt + 1, self.retries + 1, exc)
                    if attempt >= self.retries:
                        logger.error("Gemini generation failed for model %s: %s", model_id, exc)
                        break
                    await asyncio.sleep(1.5 * (attempt + 1))
        # All models failed
        logger.error("Gemini generation failed across all models tried: %s", models_to_try)
        return None
