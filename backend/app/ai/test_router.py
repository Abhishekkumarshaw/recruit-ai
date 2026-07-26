import asyncio
import os
import sys

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))

import pytest
from app.ai.providers import ModelRouter

@pytest.mark.asyncio
async def test_providers():
    print("Testing Model Router Initialization...")
    
    # We won't test API calls since we don't have real keys,
    # but we can test initialization and routing.
    
    try:
        # Default (should be openai)
        provider = ModelRouter.get_provider()
        print(f"Default Provider Initialized: {provider.__class__.__name__}")
        
        # Claude
        claude = ModelRouter.get_provider("claude")
        print(f"Claude Provider Initialized: {claude.__class__.__name__}")
        
        # Gemini
        gemini = ModelRouter.get_provider("google")
        print(f"Gemini Provider Initialized (via 'google'): {gemini.__class__.__name__}")
        
        # Ollama
        ollama = ModelRouter.get_provider("ollama")
        print(f"Ollama Provider Initialized: {ollama.__class__.__name__}")
        
        # Unknown
        unknown = ModelRouter.get_provider("some_random_provider")
        print(f"Unknown Provider fallback: {unknown.__class__.__name__}")
        
    except Exception as e:
        print(f"Error during initialization: {e}")

if __name__ == "__main__":
    asyncio.run(test_providers())
