import hashlib
import json
from typing import TypeVar

import anthropic
from pydantic import BaseModel, ValidationError

from . import config

T = TypeVar("T", bound=BaseModel)

_client: anthropic.Anthropic | None = None


def client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(max_retries=5)
    return _client


def call_structured(system: str, user: str, schema: type[T], max_tokens: int = 2000) -> T:
    """Force the model to answer through a tool whose input schema is the Pydantic model, with an on-disk cache."""
    config.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(
        json.dumps([config.MODEL, config.PROMPT_VERSION, schema.__name__, system, user]).encode()
    ).hexdigest()
    cache_file = config.CACHE_DIR / f"{key}.json"
    if cache_file.exists():
        return schema.model_validate_json(cache_file.read_text())

    tool = {
        "name": "submit",
        "description": "Submit the structured result.",
        "input_schema": schema.model_json_schema(),
    }
    last_error: Exception | None = None
    for _ in range(3):
        response = client().messages.create(
            model=config.MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
            tools=[tool],
            tool_choice={"type": "tool", "name": "submit"},
        )
        block = next((b for b in response.content if b.type == "tool_use"), None)
        if block is None:
            last_error = RuntimeError("model returned no tool call")
            continue
        try:
            result = schema.model_validate(block.input)
        except ValidationError as e:
            last_error = e
            continue
        cache_file.write_text(result.model_dump_json())
        return result
    raise RuntimeError(f"structured call failed for {schema.__name__}: {last_error}")
