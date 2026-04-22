"""Agent基类"""
from abc import ABC, abstractmethod
from typing import Any


class BaseAgent(ABC):
    name: str = "BaseAgent"
    description: str = "基础Agent"

    def __init__(self):
        self.context: dict[str, Any] = {}

    def set_context(self, key: str, value: Any):
        self.context[key] = value

    def get_context(self, key: str) -> Any:
        return self.context.get(key)

    @abstractmethod
    def run(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """执行Agent任务"""
        pass

    def __repr__(self) -> str:
        return f"{self.name}()"
