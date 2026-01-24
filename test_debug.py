import asyncio
import os
import pytest
from app.core.config import Settings
from app.genai.feedback_engine import FeedbackEngine

@pytest.mark.asyncio
async def test_debug(monkeypatch):
    # Set env vars
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("ENVIRONMENT", "test")
    
    # Create fresh Settings
    s = Settings()
    print(f"\nSettings ENVIRONMENT: '{s.environment}'")
    print(f"Settings GEMINI_API_KEY: '{s.gemini_api_key}'")
    
    # Create FeedbackEngine
    fe = FeedbackEngine()
    print(f"FeedbackEngine should_use_mock: {fe._should_use_mock()}")
    
    # Test the logic
    assert fe._should_use_mock() == True
    assert fe.client.available == False
    
    # Test resume_feedback
    feedback = await fe.resume_feedback("test resume", "test job")
    print(f"Feedback: '{feedback}'")
    assert feedback == "Mocked Gemini feedback"

if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
