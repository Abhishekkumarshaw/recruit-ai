import json
import time
from typing import Any, AsyncGenerator, Dict, Optional

from app.config import get_settings
from app.core.logging import get_logger
from app.ai.providers.base import BaseLLMProvider

logger = get_logger(__name__)
settings = get_settings()

class OllamaProvider(BaseLLMProvider):
    """
    Ollama Provider utilizing the OpenAI compatible endpoints.
    Used primarily for local, PII-sensitive LLM processing.
    """
    def __init__(self):
        try:
            from openai import AsyncOpenAI
            # Expects something like http://localhost:11434/v1
            base_url = getattr(settings, "OLLAMA_BASE_URL", "http://localhost:11434/v1")
            self.client = AsyncOpenAI(api_key="ollama", base_url=base_url)
        except ImportError:
            logger.error("OpenAI library not installed.")
            self.client = None

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        response_format: Optional[str] = None,
        max_tokens: int = 2000,
        temperature: float = 0.3,
        **kwargs: Any
    ) -> Dict[str, Any]:
        if not self.client:
            raise RuntimeError("Ollama client not initialized.")
            
        model = kwargs.get("model", getattr(settings, "OLLAMA_MODEL", "llama3"))
        
        req_kwargs = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        if response_format == "json_object":
            req_kwargs["response_format"] = {"type": "json_object"}
            
        start_time = time.time()
        response = await self.client.chat.completions.create(**req_kwargs)
        latency = time.time() - start_time
        
        content = response.choices[0].message.content
        
        # Parse if JSON
        parsed_content = content
        if response_format == "json_object" and content:
            try:
                parsed_content = json.loads(content)
            except json.JSONDecodeError:
                pass
                
        return {
            "content": parsed_content,
            "metadata": {
                "provider": "ollama",
                "model": model,
                "latency_sec": latency,
                "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                "completion_tokens": response.usage.completion_tokens if response.usage else 0,
            }
        }

    async def generate_stream(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 2000,
        temperature: float = 0.3,
        **kwargs: Any
    ) -> AsyncGenerator[str, None]:
        if not self.client:
            raise RuntimeError("Ollama client not initialized.")
            
        model = kwargs.get("model", getattr(settings, "OLLAMA_MODEL", "llama3"))
        
        response = await self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=max_tokens,
            temperature=temperature,
            stream=True
        )
        
        async for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
