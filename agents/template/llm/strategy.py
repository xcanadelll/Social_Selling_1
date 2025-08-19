from __future__ import annotations
from typing import Dict, Any, Optional, Union
from pydantic import BaseModel

try:
    from openai import OpenAI
except ImportError:  # fallback stub
    OpenAI = None  # type: ignore

class LLMCallSpec(BaseModel):
    mode: str
    prompt_template: str
    variables: Dict[str, Any]
    output_schema: Optional[Any] = None

class LLMStrategy:
    def __init__(self, model_name: str = "gpt-4o-mini", client: Any = None):
        self.model_name = model_name
        self.client = client or (OpenAI() if OpenAI else None)

    def render_prompt(self, spec: LLMCallSpec) -> str:
        text = spec.prompt_template
        for k, v in spec.variables.items():
            text = text.replace(f"{{{{{k}}}}}", str(v))
        return text

    def run(self, spec: LLMCallSpec) -> Dict[str, Any]:
        """Run LLM call returning dict with text + token usage (estimated if mock)."""
        from ..utils.tokens import encode_and_count
        prompt = self.render_prompt(spec)
        if not self.client:
            completion = f"[MOCK LLM OUTPUT for mode={spec.mode}] {prompt[:80]}..."
            prompt_tokens = encode_and_count(prompt, self.model_name)
            completion_tokens = encode_and_count(completion, self.model_name)
            return {
                "text": completion,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
                "mock": True,
            }
        resp = self.client.chat.completions.create(model=self.model_name, messages=[{"role": "user", "content": prompt}])
        content = resp.choices[0].message.content  # type: ignore
        usage = getattr(resp, "usage", None)
        if usage:
            prompt_tokens = getattr(usage, "prompt_tokens", 0)
            completion_tokens = getattr(usage, "completion_tokens", 0)
        else:
            prompt_tokens = encode_and_count(prompt, self.model_name)
            completion_tokens = encode_and_count(content, self.model_name)
        return {
            "text": content,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens,
            "mock": False,
        }

__all__ = ["LLMStrategy", "LLMCallSpec"]
