import json
import time
from typing import Any, AsyncGenerator, Dict, Optional

from app.config import get_settings
from app.core.logging import get_logger
from app.ai.providers.base import BaseLLMProvider

logger = get_logger(__name__)
settings = get_settings()

class GeminiProvider(BaseLLMProvider):
    def __init__(self):
        try:
            import google.generativeai as genai
            api_key = getattr(settings, "GEMINI_API_KEY", "")
            if api_key:
                genai.configure(api_key=api_key)
                self.genai = genai
            else:
                self.genai = None
        except ImportError:
            logger.error("Google GenerativeAI library not installed.")
            self.genai = None

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        response_format: Optional[str] = None,
        max_tokens: int = 2000,
        temperature: float = 0.3,
        **kwargs: Any
    ) -> Dict[str, Any]:
        if not self.genai:
            raise RuntimeError("Gemini client not initialized or missing API key.")
            
        model_name = kwargs.get("model", getattr(settings, "GEMINI_MODEL", "gemini-1.5-pro"))
        model = self.genai.GenerativeModel(
            model_name=model_name,
            system_instruction=system_prompt,
        )
        
        generation_config = self.genai.types.GenerationConfig(
            max_output_tokens=max_tokens,
            temperature=temperature,
        )
        if response_format == "json_object":
            generation_config.response_mime_type = "application/json"

        start_time = time.time()
        # Note: using generate_content_async for async operation
        response = await model.generate_content_async(
            user_prompt,
            generation_config=generation_config
        )
        latency = time.time() - start_time
        
        content = response.text
        
        # Parse if JSON
        parsed_content = content
        if response_format == "json_object" and content:
            try:
                parsed_content = json.loads(content)
            except json.JSONDecodeError:
                pass
                
        # Approximate token usage for Gemini
        return {
            "content": parsed_content,
            "metadata": {
                "provider": "gemini",
                "model": model_name,
                "latency_sec": latency,
                "prompt_tokens": 0, # Could be fetched via model.count_tokens
                "completion_tokens": 0,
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
        if not self.genai:
            raise RuntimeError("Gemini client not initialized.")
            
        model_name = kwargs.get("model", getattr(settings, "GEMINI_MODEL", "gemini-1.5-pro"))
        model = self.genai.GenerativeModel(
            model_name=model_name,
            system_instruction=system_prompt,
        )
        
        generation_config = self.genai.types.GenerationConfig(
            max_output_tokens=max_tokens,
            temperature=temperature,
        )
        
        response = await model.generate_content_async(
            user_prompt,
            generation_config=generation_config,
            stream=True
        )
        
        async for chunk in response:
            if chunk.text:
                yield chunk.text
