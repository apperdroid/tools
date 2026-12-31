from openai import AsyncOpenAI

from app.core.config import settings
from app.providers.base import AIProvider, ProviderUnavailable


class OpenAICompatibleProvider(AIProvider):
    def __init__(self, name: str, *, api_key: str, base_url: str | None, default_model: str):
        self.name, self.default_model = name, default_model
        if not api_key:
            raise ProviderUnavailable(f"{name} API key is not configured")
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)

    async def generate(self, prompt: str, *, system: str = "", json_mode: bool = False,
                       temperature: float = 0.1, model: str | None = None) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        kwargs = {"model": model or self.default_model, "messages": messages,
                  "temperature": temperature}
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        response = await self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content or ""

    async def embed(self, texts: list[str], *, model: str | None = None) -> list[list[float]]:
        response = await self.client.embeddings.create(model=model or self.default_model, input=texts)
        return [item.embedding for item in response.data]

    async def health_check(self) -> bool:
        try:
            await self.client.models.list()
            return True
        except (TimeoutError, ConnectionError):
            return False


def configured_providers() -> dict[str, AIProvider]:
    providers: dict[str, AIProvider] = {}
    candidates = [
        ("openai", settings.openai_api_key, None, settings.openai_model),
        ("gemini", settings.google_api_key, "https://generativelanguage.googleapis.com/v1beta/openai/", settings.gemini_model),
        ("nvidia", settings.nvidia_api_key, settings.nvidia_base_url, settings.nvidia_model),
        ("openrouter", settings.openrouter_api_key, settings.openrouter_base_url, settings.openrouter_model),
        ("ollama", settings.ollama_api_key, settings.ollama_base_url, settings.ollama_model),
    ]
    for name, key, base_url, model in candidates:
        try:
            providers[name] = OpenAICompatibleProvider(name, api_key=key, base_url=base_url, default_model=model)
        except ProviderUnavailable:
            continue
    return providers