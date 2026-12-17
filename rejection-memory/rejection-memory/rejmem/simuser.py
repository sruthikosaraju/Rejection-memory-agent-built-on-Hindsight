"""Simulated user with a HIDDEN, consistent taste.

Deterministic on purpose: the same draft always gets the same verdict, so the
learning curve is repeatable and cannot be accused of LLM-judge noise.

Hidden taste (the agent is never told these rules directly):
  1. Never apologize.
  2. No corporate jargon.
  3. Keep it under 80 words.
  4. First sentence contains a concrete number or date.
  5. End with one clear ask.

Like a busy manager, the user reports only the SINGLE most annoying problem.
"""
import re

JARGON = [
    "synergy", "leverage", "circle back", "touch base", "bandwidth",
    "going forward", "low-hanging fruit", "reach out", "per my last",
    "at the end of the day", "move the needle",
]
APOLOGY = re.compile(r"\b(sorry|apologi[sz]e|apologies|regret|unfortunately)\b", re.I)
NUMBER = re.compile(
    r"(\d|\b(january|february|march|april|may|june|july|august|september|october|"
    r"november|december|monday|tuesday|wednesday|thursday|friday|today|tomorrow)\b)",
    re.I,
)
ASK = re.compile(
    r"(\?|\b(please|can you|could you|need you to|let me know|confirm|approve|reply)\b)",
    re.I,
)
MAX_WORDS = 80


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p]


def judge(draft: str) -> tuple[bool, str]:
    """Return (accepted, reason). Reason is empty when accepted."""
    body = draft.strip()
    low = body.lower()

    if APOLOGY.search(body):
        return False, "Why are you apologizing? Never apologize in emails to me."
    for word in JARGON:
        if word in low:
            return False, f"Don't use corporate jargon like '{word}'. Talk like a person."
    if len(body.split()) > MAX_WORDS:
        return False, "Too long. I won't read more than a short paragraph."
    sents = _sentences(body)
    if not sents or not NUMBER.search(sents[0]):
        return False, "No number or date in the first sentence. Lead with the concrete fact."
    if not ASK.search(sents[-1]):
        return False, "I finish this and don't know what you want from me. End with one clear ask."
    return True, ""
