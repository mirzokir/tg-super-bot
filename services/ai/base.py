from abc import ABC, abstractmethod


class BaseAIClient(ABC):
    @abstractmethod
    async def ask(self, message: str, system_prompt: str | None = None) -> str:
        pass
