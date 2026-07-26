import json
import time
from typing import Any, AsyncGenerator, Dict, Optional

from app.config import get_settings
from app.core.logging import get_logger
from app.ai.providers.base import BaseLLMProvider

logger = get_logger(__name__)
settings = get_settings()

class ClaudeProvider(BaseLLMProvider):
    def __init__(self):
        try:
            from anthropic import AsyncAnthropic
            api_key = getattr(settings, "ANTHROPIC_API_KEY", "")
            self.client = AsyncAnthropic(api_key=api_key) if api_key else None
        except ImportError:
            logger.error("Anthropic library not installed. Claude provider unavailable.")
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
            raise RuntimeError("Anthropic client not initialized or missing API key.")
            
        model = kwargs.get("model", getattr(settings, "ANTHROPIC_MODEL", "claude-3-opus-20240229"))
        
        # Anthropic separates system prompt
        req_kwargs = {
            "model": model,
            "system": system_prompt,
            "messages": [
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        start_time = time.time()
        response = await self.client.messages.create(**req_kwargs)
        latency = time.time() - start_time
        
        content = response.content[0].text
        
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
                "provider": "claude",
                "model": model,
                "latency_sec": latency,
                "prompt_tokens": response.usage.input_tokens if response.usage else 0,
                "completion_tokens": response.usage.output_tokens if response.usage else 0,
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
            raise RuntimeError("Anthropic client not initialized.")
            
        model = kwargs.get("model", getattr(settings, "ANTHROPIC_MODEL", "claude-3-opus-20240229"))
        
        async with self.client.messages.stream(
            model=model,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            max_tokens=max_tokens,
            temperature=temperature
        ) as stream:
            async for text in stream.text_stream:
                yield text
