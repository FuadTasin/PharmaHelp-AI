from abc import ABC, abstractmethod
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: dict[str, Any]
    handler: Callable[..., Awaitable[Any]]


class LLMClient(ABC):
    @abstractmethod
    async def generate(
        self,
        messages:list[dict[str, str]],
        system_prompt: str,
        tools:list[ToolSpec]|None=None)->str:
        """Send conversation history to the LLM and return the final text reply."""
        raise NotImplementedError