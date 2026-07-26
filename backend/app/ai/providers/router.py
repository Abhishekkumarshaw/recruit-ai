from typing import Dict, Optional

from app.config import get_settings
from app.core.logging import get_logger
from app.ai.providers.base import BaseLLMProvider
from app.ai.providers.openai_provider import OpenAIProvider
from app.ai.providers.claude_provider import ClaudeProvider
from app.ai.providers.gemini_provider import GeminiProvider
from app.ai.providers.ollama_provider import OllamaProvider

logger = get_logger(__name__)
settings = get_settings()

class ModelRouter:
    """
    Router and Factory for LLM Providers.
    Follows Singleton pattern for provider instances to avoid recreating clients.
    """
    _instances: Dict[str, BaseLLMProvider] = {}

    @classmethod
    def get_provider(cls, provider_name: Optional[str] = None) -> BaseLLMProvider:
        """
        Get the requested LLM provider instance.
        If no provider is specified, falls back to settings.DEFAULT_LLM_PROVIDER.
        """
        name = provider_name or settings.DEFAULT_LLM_PROVIDER
        name = name.lower()

        # Normalize common names
        if name == "anthropic":
            name = "claude"
        elif name == "google":
            name = "gemini"

        if name in cls._instances:
            return cls._instances[name]

        logger.info(f"Initializing LLM Provider: {name}")

        try:
            if name == "openai":
                provider = OpenAIProvider()
            elif name == "claude":
                provider = ClaudeProvider()
            elif name == "gemini":
                provider = GeminiProvider()
            elif name == "ollama":
                provider = OllamaProvider()
            else:
                logger.warning(f"Unknown provider '{name}', falling back to default '{settings.DEFAULT_LLM_PROVIDER}'")
                return cls.get_provider(settings.DEFAULT_LLM_PROVIDER)
            
            cls._instances[name] = provider
            return provider
            
        except Exception as e:
            logger.error(f"Failed to initialize provider '{name}': {str(e)}")
            # Fallback logic if the requested provider is not the default
            if name != settings.DEFAULT_LLM_PROVIDER:
                logger.info(f"Falling back to default provider '{settings.DEFAULT_LLM_PROVIDER}'")
                return cls.get_provider(settings.DEFAULT_LLM_PROVIDER)
            raise RuntimeError(f"Could not initialize default provider '{name}': {str(e)}")
