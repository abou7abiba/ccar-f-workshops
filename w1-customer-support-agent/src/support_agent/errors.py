"""Structured tool errors (PROVIDED). Exercise 1, step 3 · Task statement 2.2.

Every tool failure reaches the model as a JSON body with:
  errorCategory  transient | validation | business | permission | internal
  isRetryable    whether calling again (unchanged) could succeed
  message        a human-readable explanation the agent can act on

`internal` means a bug in the tool itself (not the input, not a policy). run_tool() reports it
as not retryable and tells the agent to escalate, and logs the traceback for you.
"""
from __future__ import annotations

from enum import Enum
from typing import Any


class ErrorCategory(str, Enum):
    TRANSIENT = "transient"    # timeout, rate limit, outage. Retry may work
    VALIDATION = "validation"  # bad or missing input. Fix the input, don't retry as-is
    BUSINESS = "business"      # a policy forbids it. Explain to the customer / escalate
    PERMISSION = "permission"  # caller isn't allowed (e.g. identity not verified)
    INTERNAL = "internal"      # a bug in the tool. Not the customer's fault, don't retry, escalate


class ToolError(Exception):
    def __init__(self, category: ErrorCategory, message: str, *, retryable: bool | None = None,
                 details: dict[str, Any] | None = None):
        super().__init__(message)
        self.category = category
        self.message = message
        self.retryable = (category is ErrorCategory.TRANSIENT) if retryable is None else retryable
        self.details = details or {}

    def to_payload(self) -> dict[str, Any]:
        body: dict[str, Any] = {"errorCategory": self.category.value, "isRetryable": self.retryable,
                                "message": self.message}
        if self.details:
            body["details"] = self.details
        return body
