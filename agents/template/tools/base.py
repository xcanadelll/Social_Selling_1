from __future__ import annotations
from typing import Protocol, Any, Dict
from pydantic import BaseModel

class ToolInput(BaseModel):
    pass

class ToolOutput(BaseModel):
    success: bool
    data: Any | None = None
    error: str | None = None

class Tool(Protocol):
    name: str
    description: str
    def run(self, tool_input: ToolInput) -> ToolOutput: ...

