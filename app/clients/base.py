from abc import ABC, abstractmethod

class BaseClient(ABC):
    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> str:
        pass
