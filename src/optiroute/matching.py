"""Model-based check that two questions have the same answer."""

from optiroute.llm import Generation, LLMClient

_INSTRUCTION = (
    "You compare two questions. Reply with one word: SAME if every correct answer to one is also "
    "correct for the other, or DIFFERENT if any number, name, unit, condition, negation or "
    "direction that affects the answer differs, or if they ask for different things."
)


def compare_questions(
    llm: LLMClient, model: str, stored: str, asked: str
) -> tuple[bool, Generation]:
    """Return whether the questions match, plus the model call so its cost can be counted."""
    prompt = f"Question 1:\n{stored}\n\nQuestion 2:\n{asked}\n\nSAME or DIFFERENT?"
    generation = llm.generate(model, prompt, _INSTRUCTION)
    return generation.text.strip().upper().startswith("SAME"), generation
