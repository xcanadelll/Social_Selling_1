from __future__ import annotations
from typing import Dict, Callable
from .base import Tool, ToolInput, ToolOutput

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Tool] = {}

    def register(self, tool: Tool):
        if tool.name in self._tools:
            raise ValueError(f"Tool already registered: {tool.name}")
        self._tools[tool.name] = tool

    def run(self, name: str, tool_input: ToolInput) -> ToolOutput:
        tool = self._tools.get(name)
        if not tool:
            return ToolOutput(success=False, error=f"Tool not found: {name}")
        return tool.run(tool_input)

    def list(self):
        return list(self._tools.keys())

registry = ToolRegistry()

__all__ = ["registry", "ToolRegistry"]
