"""Elicit one adaptive tree per role and task, traversing both possible answers."""
import json
from pathlib import Path

from ..p024.protocol import ASSIGN, MODELS_ONCE, SEATS, digest
from . import lab

HERE = Path(__file__).resolve().parent
CALLS = len(SEATS) * sum(len(lab.root(m)) - 1 for m in lab.TASKS.values())


def panel_hash():
    return digest([lab.TASKS, lab.LOCKED, ASSIGN,
                   {f: lab.candidates(f) for f in lab.old.BANKS}])


def job(case, role, state):
    menu = lab.TASKS[case]
    options = lab.available(menu, state)
    lines = [f"{a} costs {menu[a][0]}: " + " ".join(menu[a][-1][i] for i in state)
             for a in options]
    user = (
        "Exactly one candidate is correct. Each column is a candidate. Each row "
        "is an experiment, its price and its predicted binary readings. Pay for "
        "one row, observe its bit, discard inconsistent columns, then choose again "
        "until one remains. Minimize the WORST total price over all candidates. "
        "Consider future experiments in both branches.\n" + "\n".join(lines) +
        "\nChoose the next experiment. Reply with its letter only.")
    messages = [dict(role="system", content=f"You are {role}, an experiment designer."),
                dict(role="user", content=user)]
    grammar = "root ::= " + " | ".join(json.dumps(a) for a in options) + "\n"
    meta = dict(id=f"{case}/{role}/" + "".join(map(str, state)),
                model=ASSIGN[role], input=digest([messages, grammar]))
    return meta, messages, grammar, options


def run(ask):
    def visit(case, role, state):
        if len(state) == 1:
            return state[0]
        meta, messages, grammar, options = job(case, role, state)
        answer = ask(meta, messages, grammar)
        if answer not in options:
            raise ValueError("Unavailable experiment")
        children = lab.split(lab.TASKS[case], state, answer)
        return (answer, *(visit(case, role, s) for s in children))

    return {role: {name: visit(name, role, lab.root(menu))
                   for name, menu in lab.TASKS.items()}
            for model in MODELS_ONCE for role in SEATS if ASSIGN[role] == model}


def replay(path=HERE / "calls.jsonl"):
    records = iter(map(json.loads, Path(path).read_text().splitlines()))
    usage = dict(calls=0, ms=0, in_tokens=0, out_tokens=0)

    def read(expected, messages, grammar):
        row = next(records, None)
        if not isinstance(row, dict) or any(row.get(k) != v for k, v in expected.items()):
            raise ValueError("Unbound proposal")
        for key in ("ms", "in_tokens", "out_tokens"):
            if type(row.get(key)) is not int or row[key] < 0:
                raise ValueError("Bad usage")
            usage[key] += row[key]
        usage["calls"] += 1
        return row["answer"]

    books = run(read)
    if usage["calls"] != CALLS or list(records):
        raise ValueError("Wrong record count")
    return books, usage
