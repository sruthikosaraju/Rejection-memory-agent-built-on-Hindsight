"""Compare a stateless agent against a Hindsight-backed agent on the same tasks
for the same simulated user. Writes results/results.json."""
import argparse
import json
import os
import time

from rejmem import agent, config, simuser
from rejmem.tasks import TASKS


def run_series(label, tasks, make_memory, chat):
    memory = make_memory() if make_memory else None
    rules, rows = "", []
    for i, task in enumerate(tasks, 1):
        res = agent.run_task(task, simuser.judge, memory=memory, rules=rules, chat=chat)
        rows.append({"round": i, **res})
        print(f"[{label}] task {i:>2}: rejections={res['rejections']} accepted={res['accepted']}")
        if memory and i % config.REFLECT_EVERY == 0:
            rules = memory.reflect_rules()
            print(f"[{label}] reflected rules after task {i}:\n{rules}\n")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true", help="offline pipeline test only")
    ap.add_argument("--tasks", type=int, default=15)
    ap.add_argument("--out", default="results/results.json")
    args = ap.parse_args()

    tasks = TASKS[: args.tasks]
    if args.mock:
        from rejmem.mock import FakeMemory, fake_chat

        chat, make_memory = fake_chat, lambda: FakeMemory()
    else:
        from rejmem import llm
        from rejmem.memory import RejectionMemory

        missing = [k for k in ("GROQ_API_KEY", "HINDSIGHT_API_KEY") if not os.getenv(k)]
        if missing and "localhost" not in config.HINDSIGHT_BASE_URL:
            raise SystemExit(f"Set {', '.join(missing)} in .env first.")
        chat = llm.chat
        make_memory = lambda: RejectionMemory(f"rejmem-{int(time.time())}")  # noqa: E731

    baseline = run_series("baseline", tasks, None, chat)
    with_mem = run_series("hindsight", tasks, make_memory, chat)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as f:
        json.dump({"mock": args.mock, "baseline": baseline, "hindsight": with_mem}, f, indent=2)

    b = sum(r["rejections"] for r in baseline)
    h = sum(r["rejections"] for r in with_mem)
    print(f"\nTotal rejections  baseline={b}  hindsight={h}  (mock={args.mock})")


if __name__ == "__main__":
    main()
