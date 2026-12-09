import threading

from . import config

_lock = threading.Lock()
_records: list[dict] = []


def reset() -> None:
    with _lock:
        _records.clear()


def record(stage: str, attempts: list[dict] | None, cached: bool) -> None:
    """attempts: one {input_tokens, output_tokens} per API request behind a call. None when unknown (old cache entry)."""
    with _lock:
        _records.append({"stage": stage, "attempts": attempts, "cached": cached})


def request_cost(model: str | None, input_tokens: int, output_tokens: int) -> float | None:
    price = config.PRICING_PER_MTOK.get(model or "")
    if price is None:
        return None
    long_prompt = input_tokens > config.LONG_CONTEXT_THRESHOLD
    in_rate = price["long_input"] if long_prompt else price["input"]
    out_rate = price["long_output"] if long_prompt else price["output"]
    return (input_tokens * in_rate + output_tokens * out_rate) / 1_000_000


def _blank() -> dict:
    return {"calls": 0, "cached_calls": 0, "api_requests": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0}


def summary(model: str | None) -> dict:
    """Token and dollar totals per pipeline stage.

    Totals cover every call whose usage is known, including cache hits, so they show what building
    this brief from scratch costs. billed_this_run_usd counts only the requests made in this run.
    """
    with _lock:
        records = list(_records)

    by_stage: dict[str, dict] = {}
    total = _blank()
    billed = 0.0
    unknown_calls = 0
    price_known = model in config.PRICING_PER_MTOK

    for r in records:
        s = by_stage.setdefault(r["stage"], _blank())
        for bucket in (s, total):
            bucket["calls"] += 1
            bucket["cached_calls"] += r["cached"]
        if r["attempts"] is None:
            unknown_calls += 1
            continue
        for a in r["attempts"]:
            cost = request_cost(model, a["input_tokens"], a["output_tokens"]) or 0.0
            for bucket in (s, total):
                bucket["api_requests"] += 1
                bucket["input_tokens"] += a["input_tokens"]
                bucket["output_tokens"] += a["output_tokens"]
                bucket["cost_usd"] += cost
            if not r["cached"]:
                billed += cost

    def rounded(b: dict) -> dict:
        return {**b, "cost_usd": round(b["cost_usd"], 6)}

    return {
        "model": model,
        "price_known": price_known,
        "pricing_per_mtok": config.PRICING_PER_MTOK.get(model or ""),
        "by_stage": {k: rounded(v) for k, v in by_stage.items()},
        "total": rounded(total),
        "billed_this_run_usd": round(billed, 6),
        "calls_without_usage": unknown_calls,
    }
