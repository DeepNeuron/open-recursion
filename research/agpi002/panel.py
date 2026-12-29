"""Question generator. No row index, hidden law or holdout reaches a participant."""
from hashlib import sha256
from calibration.hermes_desk.benchmark import MODELS, SEATS

START = "Exact readings F(0,2)=2, F(1,0)=1, F(2,0)=2."
OLD = "Old laws: x+v, x+v^2, x^3+v, x^3+v^2."
PROBES = ("(1,4)", "(3,2)", "(2,3)")
EVIDENCE = ("", " F(3,2)=5 exact.", " F(3,2)=11 exact.", " F(3,2)=17 exact.",
            " F(3,2)=11 with absolute error at most 5.",
            " F(3,2)=11 with absolute error at most 6.")
HEADER = ["seat", "task", "width", "prompt_sha256", *[f"logit{i}" for i in range(10)], "hex"]


def tasks(s):
    prefix = f"You are {SEATS[s]} studying a synthetic oscillator. "
    data = f"{prefix}{OLD} {START}"
    for j in range(3):
        yield f"copy{j}", 3, f"{prefix}Copy the digit {j}. Answer: "
    for r in range(3):
        choices = ", ".join(f"{i}: {PROBES[(i-r)%3]}" for i in range(3))
        yield f"probe{r}", 3, (
            f"{data} Allow any cubic polynomial spring with zero intercept plus v. "
            f"Which new exact (x,v) reading uniquely fixes that polynomial? "
            f"{choices}. Reply with one digit. Answer: ")
    for r in range(2):
        for i, extra in enumerate(EVIDENCE):
            yield f"judge{r}.{i}", 2, (
                f"{data}{extra} Is every old law ruled out by all data together? "
                f"Reply {r} if a law still fits, {1-r} if none fits. Answer: ")
    yield "echo", 0, f"{prefix}Copy exactly this expression: 2*x+v\nF(x,v)="
    for k in range(3):
        rows = data + EVIDENCE[k+1]
        yield f"free{k}", 0, (
            f"{rows} Propose a polynomial force fitting all measurements, even if new. "
            "Return just one expression using integers, x, v, +, -, *, ^, parentheses. "
            "Write every multiplication explicitly.\nF(x,v)=")
        for letter in "abc":
            yield f"slot{k}.{letter}", 10, (
                f"{rows} Fit F(x,v)=a*x-b*x^2+c*x^3+v. "
                f"Each of a,b,c is a digit 0 to 9. Return only {letter}. {letter}=")


def schedule():
    for model in dict.fromkeys(MODELS):
        for s, weight in enumerate(MODELS):
            if weight == model:
                for t, width, msg in tasks(s):
                    yield s, t, width, msg


def digest(text):
    return sha256(text.encode()).hexdigest()


def panel_hash():
    return digest(repr((MODELS, list(schedule()))))
