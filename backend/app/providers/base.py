from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class ModelInfo:
    provider: str
    model: str
    supports_json: bool = False
    supports_embeddings: bool = False


class AIProvider(ABC):
    name: str

    @abstractmethod
    async def generate(self, prompt: str, *, system: str = "", json_mode: bool = False,
                       temperature: float = 0.1, model: str | None = None) -> str:
        """Generate text. Implementations must not execute model output."""

    async def embed(self, texts: list[str], *, model: str | None = None) -> list[list[float]]:
        raise NotImplementedError(f"{self.name} does not expose embeddings in this adapter")

    async def health_check(self) -> bool:
        return True


class ProviderUnavailable(RuntimeError):
    pass


class ProviderRouter:
    def __init__(self, providers: dict[str, AIProvider], default: str, fallback: str,
                 allow_remote_fallback: bool = False):
        self.providers = providers
        self.default = default
        self.fallback = fallback
        self.allow_remote_fallback = allow_remote_fallback

    async def generate(self, prompt: str, *, task: str = "general", provider: str | None = None,
                       system: str = "", json_mode: bool = False) -> dict[str, Any]:
        selected = provider or self.default
        if selected not in self.providers:
            raise ProviderUnavailable(f"Provider '{selected}' is not configured")
        try:
            output = await self.providers[selected].generate(prompt, system=system, json_mode=json_mode)
            return {"text": output, "provider": selected, "fallback_used": False}
        except Exception as first_error:
            fallback = self.providers.get(self.fallback)
            if fallback is None or self.fallback == selected:
                raise ProviderUnavailable(f"{selected} failed: {first_error}") from first_error
            if selected in {"openai", "gemini", "nvidia", "openrouter"} and not self.allow_remote_fallback:
                # No unexpected paid/remote fallback when the preferred remote provider fails.
                raise ProviderUnavailable(f"{selected} failed; remote fallback disabled: {first_error}") from first_error
            try:
                output = await fallback.generate(prompt, system=system, json_mode=json_mode)
                return {"text": output, "provider": self.fallback, "fallback_used": True}
            except Exception as second_error:
                raise ProviderUnavailable(f"Primary and fallback providers failed: {second_error}") from second_error