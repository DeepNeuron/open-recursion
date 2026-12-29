"""Frozen Qwen3-4B chat-completions codec. No transport or model loader."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROFILE_SHA256 = "662e328af0135dc90126d8d073b27073d205f892b2fc09014e05ad6ac0736f09"


def profile():
    data = (ROOT / "profile.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != PROFILE_SHA256:
        raise ValueError("Qwen profile drift")
    return json.loads(data)


def verify_files(directory):
    """Optional, read-only check of three local shards and the tokenizer."""
    for name, expected in profile()["sha256"].items():
        path = Path(directory) / name
        if not path.is_file():
            raise ValueError(f"missing {name}")
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"file drift: {name}")


def request(prompt, prompt_tokens, remaining):
    """Use a supplied count of the complete templated input, never character estimates."""
    p = profile()
    if type(prompt) is not str or not prompt.strip():
        raise ValueError("empty prompt")
    if type(prompt_tokens) is not int or prompt_tokens < 1 or type(remaining) is not int:
        raise ValueError("invalid token count")
    cap = min(remaining, p["context_tokens"]) - prompt_tokens
    if cap < 1:
        raise OverflowError("no completion budget")
    body = dict(p["decoding"], model=p["model"], messages=[{"role": "user", "content": prompt}])
    body["max_tokens"] = min(body["max_tokens"], cap)
    return body


def fingerprint(body):
    data = json.dumps([PROFILE_SHA256, body], sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


def decode(body, response, prompt_tokens):
    """Reject incomplete or unaccounted completions before the player's action parser."""
    if (type(response) is not dict or response.get("model") != body["model"]
            or response.get("object") != "chat.completion" or response.get("error") is not None):
        raise ValueError("unexpected model or response")
    choices = response.get("choices")
    if type(choices) is not list or len(choices) != 1 or type(choices[0]) is not dict:
        raise ValueError("expected a single choice")
    choice = choices[0]
    msg = choice.get("message")
    if (choice.get("finish_reason") != "stop" or type(msg) is not dict
            or msg.get("role") != "assistant" or type(msg.get("content")) is not str
            or not msg["content"].strip() or msg.get("tool_calls") or msg.get("function_call")
            or msg.get("refusal") or msg.get("reasoning") or msg.get("reasoning_content")):
        raise ValueError("expected one finished text answer")
    usage = response.get("usage")
    fields = ("prompt_tokens", "completion_tokens", "total_tokens")
    if type(usage) is not dict or any(type(usage.get(f)) is not int for f in fields):
        raise ValueError("missing token accounting")
    before, generated, total = (usage[f] for f in fields)
    if (before != prompt_tokens or not 1 <= generated <= body["max_tokens"]
            or before + generated != total):
        raise ValueError("invalid token accounting")
    return msg["content"], total


class FrozenQwen:
    """player.Client backed exclusively by ordered, prompt-bound offline exchanges."""

    name = "qwen3-4b/synthetic-replay"

    def __init__(self, tape):
        if type(tape) is not list:
            raise TypeError("expected a list of saved exchanges")
        self._rows = iter(json.loads(json.dumps(tape, allow_nan=False)))
        self.receipts = []

    def reply(self, prompt, remaining_tokens):
        row = next(self._rows, None)
        if not row:
            raise ValueError("no saved response")
        before = row["prompt_tokens"]
        body = request(prompt, before, remaining_tokens)
        digest = fingerprint(body)
        if row["request_sha256"] != digest:
            raise ValueError("request differs from tape")
        raw, tokens = decode(body, row["response"], before)
        self.receipts.append(dict(request_sha256=digest, prompt_tokens=before,
                                  completion_tokens=tokens - before))
        return raw, tokens
