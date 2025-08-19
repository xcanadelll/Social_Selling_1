from __future__ import annotations
from typing import Optional
from pydantic import BaseModel

class HumanReviewRequest(BaseModel):
    reason: str
    content: str
    metadata: dict

class HumanReviewResponse(BaseModel):
    approved: bool
    feedback: Optional[str] = None

class HumanInterface:
    def request_review(self, req: HumanReviewRequest) -> HumanReviewResponse:
        # Placeholder: integrate with UI / queue / webhook
        return HumanReviewResponse(approved=True, feedback="(auto-approved placeholder)")

__all__ = [
    "HumanReviewRequest",
    "HumanReviewResponse",
    "HumanInterface",
]
