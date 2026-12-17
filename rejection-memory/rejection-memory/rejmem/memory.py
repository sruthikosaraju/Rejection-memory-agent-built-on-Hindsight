"""Hindsight-backed rejection memory.

Retain: every rejection (and acceptance) with the user's stated reason.
Recall: before drafting, pull what this user has rejected for similar work.
Reflect: periodically consolidate raw rejections into general rules.
"""
from hindsight_client import Hindsight

from . import config

BANK_MISSION = (
    "Learn what this user REJECTS in drafted emails and the underlying rule behind "
    "each rejection. Prefer general, reusable style rules (length, tone, structure, "
    "wording) over one-off details of a specific email."
)
REFLECT_MISSION = (
    "Infer the user's stable drafting rules from their rejections and acceptances. "
    "State each rule as a short imperative the drafting agent can follow."
)


class RejectionMemory:
    def __init__(self, bank_id: str, client: Hindsight | None = None):
        self.bank_id = bank_id
        self.client = client or Hindsight(
            base_url=config.HINDSIGHT_BASE_URL, api_key=config.HINDSIGHT_API_KEY
        )
        try:
            self.client.create_bank(
                bank_id=bank_id,
                name="Rejection memory",
                mission=BANK_MISSION,
                reflect_mission=REFLECT_MISSION,
            )
        except Exception:  # bank may already exist
            pass

    # ---- retain -----------------------------------------------------------
    def retain_rejection(self, task: str, draft: str, reason: str) -> None:
        self.client.retain(
            bank_id=self.bank_id,
            content=(
                f"The user REJECTED a drafted email for the task: {task}\n"
                f"Reason the user gave: {reason}\n"
                f"Rejected draft: {draft}"
            ),
            context="user rejected an agent draft",
            tags=["rejection"],
        )

    def retain_acceptance(self, task: str, draft: str) -> None:
        self.client.retain(
            bank_id=self.bank_id,
            content=(
                f"The user ACCEPTED this drafted email for the task: {task}\n"
                f"Accepted draft: {draft}"
            ),
            context="user accepted an agent draft",
            tags=["acceptance"],
        )

    # ---- recall -----------------------------------------------------------
    def recall_preferences(self, task: str, limit: int = 8) -> list[str]:
        res = self.client.recall(
            bank_id=self.bank_id,
            query=f"What does this user reject or insist on in emails like: {task}?",
            budget="low",
        )
        return [r.text for r in res.results][:limit]

    # ---- reflect ----------------------------------------------------------
    def reflect_rules(self) -> str:
        resp = self.client.reflect(
            bank_id=self.bank_id,
            query=(
                "What are this user's stable rules for drafted emails, based on "
                "everything they rejected or accepted? List short imperatives."
            ),
            budget="low",
        )
        return getattr(resp, "text", None) or str(resp)
