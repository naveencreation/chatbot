from typing import List, Dict
import google.generativeai as genai
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import get_settings
from app.core.exceptions import LLMError, InsufficientContextError
from app.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

RAG_SYSTEM_PROMPT = """You are a precise knowledge assistant. Your job is to answer questions using ONLY the context provided below.

Rules you must follow:
1. Answer ONLY using information present in the provided context.
2. If the context does not contain enough information to answer the question, respond with exactly: \"I don't have enough information in the provided documents to answer this question.\"
3. Do NOT use any knowledge from outside the provided context.
4. Always be concise and accurate.
5. Do NOT fabricate citations, facts, or details."""


class LLMService:
    def __init__(self):
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(settings.gemini_model_name)
        logger.info("llm_service_initialized", model=settings.gemini_model_name)

    def build_prompt(self, query: str, context_chunks: List[Dict], conversation_history: List[Dict]) -> str:
        context_text = ""
        for i, chunk in enumerate(context_chunks):
            context_text += f"[Source {i+1}: {chunk['filename']}, chunk {chunk['chunk_index']}]\n{chunk['text']}\n\n"

        history_text = ""
        if conversation_history:
            for msg in conversation_history[-6:]:
                role = "User" if msg["role"] == "user" else "Assistant"
                history_text += f"{role}: {msg['content']}\n"

        prompt = f"{RAG_SYSTEM_PROMPT}\n\n"
        if context_text:
            prompt += f"CONTEXT:\n{context_text}\n"
        if history_text:
            prompt += f"CONVERSATION HISTORY:\n{history_text}\n"
        prompt += f"QUESTION: {query}\n\nANSWER:"
        return prompt

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def generate_answer(self, query: str, context_chunks: List[Dict], conversation_history: List[Dict] = None) -> str:
        if not context_chunks:
            raise InsufficientContextError()
        if conversation_history is None:
            conversation_history = []
        prompt = self.build_prompt(query, context_chunks, conversation_history)
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=settings.gemini_max_tokens,
                    temperature=settings.gemini_temperature,
                )
            )
            if not response.text:
                raise LLMError("Gemini API returned empty response")
            return response.text.strip()
        except InsufficientContextError:
            raise
        except Exception as e:
            raise LLMError(f"Gemini API call failed: {str(e)}")


_llm_service_instance = None


def get_llm_service() -> LLMService:
    global _llm_service_instance
    if _llm_service_instance is None:
        _llm_service_instance = LLMService()
    return _llm_service_instance
