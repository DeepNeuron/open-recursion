"""Create two small Inspect logs offline using fixed checkout responses."""

import json
from pathlib import Path

from inspect_ai import Task, eval
from inspect_ai.dataset import Sample
from inspect_ai.model import ModelOutput, get_model
from inspect_ai.scorer import match


def generate(directory, *, corrected=False, log_format="eval"):
    cases = json.loads(Path(__file__).with_name("shipping.json").read_text())["cases"]
    key = {"A": "charge", "B": "free" if corrected else "charge", "C": "free"}
    samples = [Sample(id=c["id"], input=c["input"], target=key[c["id"]]) for c in cases]
    paths = []
    for name, threshold in (("baseline", 50), ("candidate", 51)):

        def respond(input, tools, tool_choice, config):
            total = int(input[-1].text.split("$")[-1])
            answer = "free" if total >= threshold else "charge"
            return ModelOutput.from_content(model=name, content=answer)

        model = get_model(f"mockllm/{name}", custom_outputs=respond)
        task = Task(name="shipping", dataset=samples, scorer=match(location="exact"))
        (log,) = eval(
            task,
            model=model,
            log_dir=str(directory),
            log_format=log_format,
            display="none",
            log_samples=True,
        )
        if log.status != "success":
            raise RuntimeError(f"Inspect demo failed for {name}")
        paths.append(Path(log.location))
    return paths


if __name__ == "__main__":
    from tempfile import TemporaryDirectory

    from .audit import audit, read_log

    review = json.loads(Path(__file__).with_name("shipping.json").read_text())
    with TemporaryDirectory() as directory:
        for corrected in (False, True):
            a, b = generate(directory, corrected=corrected)
            report = audit(read_log(a), read_log(b), review)
            print("Corrected key" if corrected else "Seeded error")
            if report["blockers"]:
                raise SystemExit(", ".join(report["blockers"]))
            conflicts = [r["id"] for r in report["cases"] if r["reference_disagrees"]]
            print("  Orders in dispute:", ", ".join(conflicts) or "none")
            n = report["planned_per_run"]
            for key, label in (("logged", "Test key"), ("reference", "Policy")):
                result = report["comparison"][key]
                scores = result["correct"]
                print(
                    f"  {label}: baseline {scores['baseline']}/{n}, "
                    f"candidate {scores['candidate']}/{n}. Winner: {result['winner']}"
                )
