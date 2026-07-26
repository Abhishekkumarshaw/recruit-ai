from abc import ABC, abstractmethod
from typing import Any, AsyncGenerator, Dict, List, Optional

class BaseLLMProvider(ABC):
    """
    Abstract Base Class for LLM Providers (OpenAI, Claude, Gemini, Ollama).
    Ensures a consistent interface for all AI interactions.
    """

    @abstractmethod
    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        response_format: Optional[str] = None,
        max_tokens: int = 2000,
        temperature: float = 0.3,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Generate a complete response from the LLM.
        
        Args:
            system_prompt: System instruction context.
            user_prompt: The user query or data.
            response_format: e.g., "json_object" if structured output is required.
            max_tokens: Limit on generated tokens.
            temperature: Creativity/randomness (0.0 to 1.0).
            **kwargs: Provider-specific overrides.
            
        Returns:
            Dict containing the response content and metadata (usage, model, latency).
        """
        pass

    @abstractmethod
    async def generate_stream(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 2000,
        temperature: float = 0.3,
        **kwargs: Any
    ) -> AsyncGenerator[str, None]:
        """
        Stream the response from the LLM (for Server-Sent Events).
        
        Returns:
            An async generator yielding text chunks.
        """
        pass
