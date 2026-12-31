from app.core.config import settings
from app.providers.adapters import configured_providers
from app.providers.base import ProviderRouter


def get_provider_router() -> ProviderRouter:
    return ProviderRouter(configured_providers(), settings.ai_default_provider,
                          settings.ai_fallback_provider, settings.ai_allow_remote_fallback)