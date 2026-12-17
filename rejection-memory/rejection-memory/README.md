# Rejection Memory

An email-drafting agent that remembers what you **reject**, and why.

Most agent memory stores what a user said or liked. This stores the *rejections*:
the draft that was refused, the reason given, and the rule behind it. Before
every new draft the agent recalls those rejections and drafts around them, so
the same mistake does not come back tomorrow.

## How Hindsight is used

| Operation | Where | What it does |
|---|---|---|
| `retain` | `rejmem/memory.py` | Stores every rejection (rejected draft + the user's stated reason) and every acceptance, tagged `rejection` / `acceptance`. |
| `recall` | `rejmem/memory.py` | Before drafting, pulls what this user has rejected for similar work. Injected into the prompt. |
| `reflect` | `rejmem/memory.py` | Every 3 tasks, consolidates raw rejections into general rules ("never apologize", "lead with a number"). Injected into the prompt. |
| `create_bank` | `rejmem/memory.py` | One bank per user with a mission focused on learning rejection rules, not one-off details. |

Within a single task both agents see feedback on earlier drafts. **Only the
Hindsight agent carries anything to the next task.** That difference is what the
experiment measures.

## Experiment

`run_experiment.py` runs the same tasks for the same simulated user against:

1. a stateless baseline, and
2. the same agent with a Hindsight bank attached.

The simulated user (`rejmem/simuser.py`) has a hidden, consistent taste and is
deterministic, so the same draft always gets the same verdict. The agent is never
told the rules. It reports only the single most annoying problem per rejection,
like a busy manager would. The metric is rejections before acceptance, per task.

```bash
pip install -r requirements.txt
cp .env.example .env            # add Hindsight + Groq credentials
python run_experiment.py --tasks 15
python make_chart.py            # results/learning_curve.png
streamlit run app.py            # interactive demo
```

`--mock` runs an offline pipeline test with fake stand-ins. Mock output is
watermarked and says nothing about real performance.

## Limitations

- The simulated user is rule-based. It makes the curve repeatable, but real
  people reject for messier reasons.
- One persona and one workflow (short work emails).
- Reflect adds extra LLM calls and latency per consolidation.

## Layout

```
rejmem/agent.py     drafting loop (baseline and memory share one code path)
rejmem/memory.py    Hindsight retain / recall / reflect
rejmem/simuser.py   simulated user with hidden taste
run_experiment.py   baseline vs Hindsight
make_chart.py       learning-curve chart
app.py              Streamlit demo
```
