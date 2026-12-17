"""Offline stand-ins used ONLY to test the pipeline logic without API keys.
Results from --mock runs are not evidence of anything; never publish them."""
import re

from .agent import SYSTEM  # noqa: F401


class FakeMemory:
    def __init__(self, bank_id="mock"):
        self.bank_id = bank_id
        self.rejections: list[str] = []

    def retain_rejection(self, task, draft, reason):
        self.rejections.append(reason)

    def retain_acceptance(self, task, draft):
        pass

    def recall_preferences(self, task, limit=8):
        return list(dict.fromkeys(self.rejections))[:limit]

    def reflect_rules(self):
        return "\n".join(f"- {r}" for r in dict.fromkeys(self.rejections))


def fake_chat(system, user, **_):
    """Writes a flawed email, fixing only the problems mentioned in the prompt."""
    u = user.lower()
    apologize = not re.search(r"apolog", u)
    jargon = not re.search(r"jargon", u)
    long_ = not re.search(r"too long", u)
    no_num = not re.search(r"number or date", u)
    no_ask = not re.search(r"clear ask|what you want", u)

    first = "I wanted to touch base about a situation." if no_num else "The date moved by 14 days."
    first = first if jargon else first.replace("touch base about", "write about")
    body = [first]
    if apologize:
        body.append("Sorry for the trouble.")
    if long_:
        body.append("Here is a lot of extra background detail. " * 12)
    if not no_ask:
        body.append("Please confirm by Friday.")
    else:
        body.append("Thanks for reading.")
    return " ".join(body)
