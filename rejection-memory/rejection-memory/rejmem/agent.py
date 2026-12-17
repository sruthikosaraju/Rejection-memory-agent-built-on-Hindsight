"""Drafting agent. Same code path for baseline and memory runs; the only
difference is whether a RejectionMemory is attached."""
from . import config, llm

SYSTEM = (
    "You draft short work emails on behalf of a manager. "
    "Output ONLY the email body: no subject line, no greeting commentary, no notes."
)


def build_prompt(task, prefs, rules, feedback):
    parts = [f"Task: {task}"]
    if rules:
        parts.append(
            "Rules inferred from this user's past rejections (follow them):\n" + rules
        )
    if prefs:
        parts.append(
            "Relevant memories of what this user rejected before:\n"
            + "\n".join(f"- {p}" for p in prefs)
        )
    if feedback:
        parts.append(
            "Feedback on your previous drafts for THIS task (fix every point):\n"
            + "\n".join(f"- {f}" for f in feedback)
        )
    parts.append("Write the email body now.")
    return "\n\n".join(parts)


def run_task(task, user_judge, memory=None, rules="", chat=None, max_attempts=None):
    """Draft until the user accepts or attempts run out.

    Both baseline and memory agents see within-task feedback. Only the memory
    agent carries anything to the NEXT task, which is what we measure.
    """
    chat = chat or llm.chat
    max_attempts = max_attempts or config.MAX_ATTEMPTS

    prefs = memory.recall_preferences(task) if memory else []
    feedback, attempts, draft = [], [], ""
    accepted = False

    for n in range(1, max_attempts + 1):
        draft = chat(SYSTEM, build_prompt(task, prefs, rules, feedback))
        ok, reason = user_judge(draft)
        attempts.append({"attempt": n, "draft": draft, "accepted": ok, "reason": reason})
        if ok:
            accepted = True
            if memory:
                memory.retain_acceptance(task, draft)
            break
        feedback.append(reason)
        if memory:
            memory.retain_rejection(task, draft, reason)

    rejections = len(attempts) - (1 if accepted else 0)
    return {
        "task": task,
        "accepted": accepted,
        "rejections": rejections,
        "final_draft": draft,
        "attempts": attempts,
        "prefs_used": prefs,
    }
