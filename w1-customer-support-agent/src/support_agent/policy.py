"""Policy numbers in one place (PROVIDED). Read by the tools, the hooks, the prompt and the tests.

The rules themselves are in data/policies.md (POL-1 … POL-9). Keeping each number here once means
the tool, the hook and the prompt can't drift apart: change a limit here and all three follow.
"""
from __future__ import annotations

REFUND_CAP_USD = 500.0            # POL-3: autonomous refunds per case (cumulative); above it a human approves
STORE_CREDIT_MAX_PER_ORDER = 50.0  # POL-5: store credit per order, in total
LATE_DAYS_FOR_CREDIT = 5          # POL-5: credit only when a delivery is MORE than this many days late
RETURN_WINDOW_DAYS = 30           # POL-2
DAMAGED_WINDOW_DAYS = 60          # POL-2
PRICE_DROP_WINDOW_DAYS = 14       # POL-6
MAX_VERIFY_FAILURES = 3           # POL-1: failed second-factor attempts per case before the agent must escalate

# The same escalation triggers appear in the escalate_to_human description and in the system prompt.
# tests/test_m5_prompts.py checks that both mention each of these keywords.
ESCALATION_KEYWORDS = ("human", f"${REFUND_CAP_USD:.0f}", "fraud", "not covered by policy", "one retry")
