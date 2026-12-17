"""Check the LLM before anything uses it: server up, model pulled, model answers.

Reads OLLAMA_BASE_URL and LLM_MODEL from .env (via app.config), so it checks what the bot
will actually call — not what the Makefile pulled. Exits 1 with a fix on the first failure.

Usage:
    make check-llm
    python scripts/check_llm.py --no-generate     # skip the test prompt (instant)
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import CONFIG  # noqa: E402


def fail(msg: str, fix: str) -> int:
    print(f"FAIL  {msg}\n      fix: {fix}")
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Ollama + the configured LLM")
    parser.add_argument("--no-generate", action="store_true", help="Skip the test prompt")
    parser.add_argument("--timeout", type=float, default=180.0, help="Seconds for the test")
    args = parser.parse_args()

    try:
        import ollama
    except ImportError:
        return fail("python package 'ollama' not installed", "pip install -r requirements.txt")

    url, model = CONFIG.ollama_base_url, CONFIG.llm_model
    print(f"Checking {model} at {url} (from .env / defaults)")

    # 1) Server reachable?
    client = ollama.Client(host=url, timeout=10)
    try:
        listed = client.list()
    except Exception as e:  # noqa: BLE001 — connection refused, DNS, timeout...
        return fail(
            f"Ollama server not reachable at {url} ({type(e).__name__})",
            "start it: `ollama serve` (or `sudo systemctl start ollama` on Linux), "
            "and check OLLAMA_BASE_URL in .env",
        )
    print(f"ok    server up at {url}")

    # 2) Model pulled? ("llama3.1:8b" matches itself; a bare "llama3.1" matches ":latest")
    names = {m.model for m in listed.models}
    wanted = {model, f"{model}:latest"} if ":" not in model else {model}
    if not names & wanted:
        have = ", ".join(sorted(names)) or "none"
        return fail(
            f"model '{model}' not pulled (server has: {have})",
            f"`ollama pull {model}` — or set LLM_MODEL in .env to one of the above",
        )
    print(f"ok    model {model} is pulled")

    if args.no_generate:
        return 0

    # 3) Model loads and answers? (First load of an 8B model on CPU can take a while.)
    print(f"...   sending a test prompt (up to {args.timeout:.0f}s; first load is slow)")
    t0 = time.perf_counter()
    try:
        resp = ollama.Client(host=url, timeout=args.timeout).chat(
            model=model,
            messages=[{"role": "user", "content": "Reply with the single word: ready"}],
            options={"num_predict": 5, "temperature": 0, "num_ctx": CONFIG.llm_num_ctx},
        )
    except Exception as e:  # noqa: BLE001
        return fail(
            f"model failed to answer: {type(e).__name__}: {e}",
            "check RAM (`free -h`; an 8B model needs ~6 GB) or use a smaller "
            "LLM_MODEL in .env, e.g. qwen2.5:3b; see `journalctl -u ollama`",
        )
    reply = (resp.message.content or "").strip()
    if not reply:
        return fail("model returned an empty reply", "re-pull it: `ollama pull " + model + "`")
    print(f"ok    {model} answered {reply!r} in {time.perf_counter() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
