"""Provider-neutral intelligence contract. No network or paid calls."""
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class Message:
    role: str
    text: str

@dataclass(frozen=True)
class Request:
    messages: tuple[Message, ...]
    model: str
    instructions: str = ""
    capability: str = "text"

@dataclass(frozen=True)
class Result:
    text: str
    provider: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    cost_usd: str | None = None
    simulated: bool = False

class ProviderUnavailable(Exception):
    pass

class Provider(Protocol):
    id: str
    capabilities: frozenset[str]
    def generate(self, request: Request) -> Result: ...

class Router:
    def __init__(self):
        self.providers: dict[str, Provider] = {}
    def register(self, provider: Provider):
        if not provider.id or provider.id in self.providers:
            raise ValueError("duplicate or empty provider")
        self.providers[provider.id] = provider
    def generate(self, request: Request, primary: str, fallback: tuple[tuple[str, str], ...] = ()) -> Result:
        if not request.messages or not request.model:
            raise ValueError("missing messages or model")
        for provider_id, model in ((primary, request.model), *fallback):
            provider = self.providers.get(provider_id)
            if provider is None or request.capability not in provider.capabilities:
                continue
            try:
                result = provider.generate(Request(request.messages, model, request.instructions, request.capability))
                if result.provider != provider_id or result.model != model:
                    raise ValueError("provider identity mismatch")
                return result
            except ProviderUnavailable:
                continue
        raise ProviderUnavailable("no compatible provider")

class TestProvider:
    id = "test"
    capabilities = frozenset({"text"})
    def generate(self, request: Request) -> Result:
        return Result("Тестовий режим ЕФІР. Це не консультація ШІ.", self.id, request.model, 0, 0, "0", True)
