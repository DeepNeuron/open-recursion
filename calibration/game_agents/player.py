"""Trusted offline clients only. There is no API key, paid client or adoption path."""
from dataclasses import dataclass, asdict
import json
import random
from typing import Protocol


@dataclass(frozen=True)
class Limits:
    steps: int = 32
    calls: int = 8
    tokens: int = 8192
    batch: int = 8
    repairs: int = 1

    def __post_init__(self):
        if any(type(n) is not int or n < 0 for n in asdict(self).values()) or not self.batch:
            raise ValueError("invalid limit")


class Client(Protocol):
    name: str

    def reply(self, prompt: str, remaining_tokens: int) -> tuple[str, int]:
        """Return JSON text and combined usage. Refuse before exceeding allowance."""


class Mock:
    name = "offline-mock-v1"

    def reply(self, prompt, remaining_tokens):
        raw = '["UP","DO","RIGHT","DO"]'
        # Deliberately synthetic accounting, one unit per four Unicode characters.
        units = (len(prompt) + len(raw) + 3) // 4
        if units > remaining_tokens:
            raise OverflowError("token cap")
        return raw, units


def play(env, seed, limits=Limits(), client=None, task="explore", emit=None):
    """None selects B0. No seed, hidden state or score vector enters a prompt."""
    rng = random.Random(seed ^ 0xC0DE)
    log = dict(seed=seed, client=client.name if client is not None else "B0",
               limits=asdict(limits), calls=0, tokens=0, cost_usd=0,
               steps=0, events=[], stop=None)

    def event(**row):
        log["events"].append(row)
        if emit:
            emit(row)

    try:
        state = env.reset(seed)
        event(frame=state.record())
        feedback = ""
        errors = 0
        while not state.done and log["steps"] < limits.steps:
            n = min(limits.batch, limits.steps - log["steps"])
            if client is None:
                batch = [rng.choice(env.actions)]
            else:
                if log["calls"] >= limits.calls or log["tokens"] >= limits.tokens:
                    log["stop"] = "call_cap" if log["calls"] >= limits.calls else "token_cap"
                    break
                prompt = (f"Goal {task}. Return a JSON list of 1 to {n} actions from "
                          f"{','.join(env.actions)}.\n{state.glyphs}\n{feedback}")
                remaining = limits.tokens - log["tokens"]
                log["calls"] += 1
                event(prompt=prompt)
                try:
                    raw, used = client.reply(prompt, remaining)
                except OverflowError:
                    log["stop"] = "token_cap"
                    event(error="client refused token budget")
                    break
                event(response=raw, tokens=used, cost_usd=0)
                if type(used) is not int or not 0 <= used <= remaining:
                    raise ValueError("client usage violation")
                log["tokens"] += used
                try:
                    batch = json.loads(raw)
                    if (type(batch) is not list or not 1 <= len(batch) <= n or
                            any(type(a) is not str or a not in env.actions for a in batch)):
                        raise ValueError("invalid actions")
                except (ValueError, TypeError):
                    errors += 1
                    feedback = "Previous answer invalid. Use only listed actions and length."
                    event(error=feedback)
                    if errors > limits.repairs:
                        log["stop"] = "malformed"
                        break
                    continue
                feedback = f"Last batch: {raw}"
            for action in batch:
                event(action=action)
                state = env.step(action)
                log["steps"] += 1
                event(frame=state.record())
                if state.done:
                    break
        if not log["stop"]:
            log["stop"] = "terminal" if state.done else "step_cap"
    except Exception as exc:
        log["stop"] = "timeout" if isinstance(exc, TimeoutError) else "crash"
        event(error=f"{type(exc).__name__}: {exc}")
    return log
