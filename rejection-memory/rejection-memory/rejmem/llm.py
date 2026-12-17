import time

from groq import Groq

from . import config

_client = None


def chat(system: str, user: str, temperature: float = 0.4, retries: int = 3) -> str:
    """Single LLM call with simple retry (Groq models can flake on load)."""
    global _client
    if _client is None:
        _client = Groq(api_key=config.GROQ_API_KEY)
    last = None
    for i in range(retries):
        try:
            resp = _client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                temperature=temperature,
            )
            return (resp.choices[0].message.content or "").strip()
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"LLM call failed after {retries} tries: {last}")
