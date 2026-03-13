import pytest
from unittest.mock import patch, MagicMock
from app.services.conversation_service import ConversationService
from app.services.llm_service import LLMService
from app.core.exceptions import InsufficientContextError

# --- Conversation Service Tests ---
def test_conversation_session_creation():
    service = ConversationService()
    session_id = service.create_session()
    assert session_id is not None
    assert service.get_session(session_id) == []

def test_conversation_history_limit():
    service = ConversationService()
    session_id = service.create_session()
    # Add 25 messages (limit is 20)
    for i in range(25):
        service.add_message(session_id, "user", f"msg {i}")
    
    history = service.get_history(session_id)
    assert len(history) == 20
    assert history[-1]["content"] == "msg 24"
    assert history[0]["content"] == "msg 5"

def test_conversation_clear_session():
    service = ConversationService()
    session_id = service.create_session()
    service.add_message(session_id, "user", "hello")
    service.clear_session(session_id)
    assert service.get_history(session_id) == []

# --- LLM Service Tests ---
@patch("app.services.llm_service.genai")
def test_llm_build_prompt(mock_genai):
    service = LLMService()
    context = [{"filename": "policy.pdf", "chunk_index": 1, "text": "PTO is 20 days."}]
    history = [{"role": "user", "content": "Hi"}]
    
    prompt = service.build_prompt("How much PTO?", context, history)
    
    assert "PTO is 20 days." in prompt
    assert "[Source 1: policy.pdf, chunk 1]" in prompt
    assert "User: Hi" in prompt
    assert "QUESTION: How much PTO?" in prompt

@patch("app.services.llm_service.genai")
def test_llm_insufficient_context(mock_genai):
    service = LLMService()
    # the tenacity decorator wraps the original exception inside RetryError
    from tenacity import RetryError
    with pytest.raises((InsufficientContextError, RetryError)):
        service.generate_answer("What is the policy?", context_chunks=[])
