"""LLM configuration for AutoGen agents."""

from middling.config import settings


def get_llm_config() -> dict:
    """Get LLM config based on provider setting."""
    provider = settings.model_provider
    model = settings.default_model

    if provider == "openrouter":
        return {
            "config_list": [
                {
                    "model": model,
                    "api_key": settings.openrouter_api_key,
                    "base_url": "https://openrouter.ai/api/v1",
                    "api_type": "openai",
                    "extra_headers": {
                        "HTTP-Referer": settings.openrouter_site_url,
                        "X-Title": settings.openrouter_app_name,
                    },
                }
            ],
            "temperature": 0.7,
        }
    elif provider == "anthropic":
        return {
            "config_list": [
                {
                    "model": model,
                    "api_key": settings.anthropic_api_key,
                    "api_type": "anthropic",
                }
            ],
            "temperature": 0.7,
        }
    else:  # default to openai
        return {
            "config_list": [
                {
                    "model": model,
                    "api_key": settings.openai_api_key,
                }
            ],
            "temperature": 0.7,
        }


# Initialize at module load
LLM_CONFIG = get_llm_config()
