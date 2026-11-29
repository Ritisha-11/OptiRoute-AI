"""Prompting strategies matched to question difficulty."""

from typing import Literal

from optiroute.router import Tier

Strategy = Literal["direct", "step_by_step", "none"]

_INSTRUCTIONS: dict[Strategy, str] = {
    "direct": "Answer directly and concisely. Do not add background or restate the question.",
    "step_by_step": (
        "Work through the problem step by step, keeping each step short. "
        "Check the result against every condition in the question before you answer."
    ),
    "none": "",
}


def strategy_for(tier: Tier) -> Strategy:
    return "step_by_step" if tier == "large" else "direct"


def system_prompt(strategy: Strategy, extra: str = "") -> str:
    return "\n".join(part for part in (_INSTRUCTIONS[strategy], extra) if part)
