"""Link offline job declarations by exact artifact ID, without a caller list."""

import csv
from collections import defaultdict
from dataclasses import dataclass

from .discover import Record, Report, _check_name, discover


@dataclass(frozen=True)
class Job:
    reads: str | None
    writes: str | None  # None declares a terminal job in this model.
    before: bool | None = None
    after: bool | None = None


def trace_jobs(source: str, jobs: dict[str, Job], complete_outputs: frozenset[str]) -> Report:
    """Each output has one producer. Completeness is an external assertion."""
    if not isinstance(complete_outputs, frozenset):
        raise TypeError("expected a frozenset of artifact IDs")
    readers = defaultdict(list)
    outputs = set()
    for name, job in jobs.items():
        _check_name(name)
        if job.reads is not None:
            _check_name(job.reads)
            readers[job.reads].append(name)
        if job.writes is not None:
            _check_name(job.writes)
            if job.writes in outputs:
                raise ValueError("ambiguous producer for " + job.writes)
            outputs.add(job.writes)
    if not complete_outputs <= outputs:
        raise ValueError("completeness asserted for an unknown output")
    rows = {
        name: Record(tuple(readers.get(job.writes, ())),
                     job.writes is None or job.writes in complete_outputs,
                     job.before, job.after)
        for name, job in jobs.items()
    }
    return discover(source, rows)


def example() -> tuple[Report, Report]:
    old, new = "007,Ada", "Ada,007"
    jobs = {
        "export": Job(None, "customers.csv", True, True),
        "archive": Job("customers.csv", "monthly.csv", True, True),
    }
    closed = frozenset({"customers.csv"})
    initial = trace_jobs("export", jobs, closed)

    def imports_id(line):
        return next(csv.reader([line]))[0] == "007"

    # The job manifest names only its input. No upstream job names the reader.
    jobs["monthly import"] = Job("monthly.csv", None, imports_id(old), imports_id(new))
    return initial, trace_jobs("export", jobs, closed)


if __name__ == "__main__":
    for report in example():
        print(report)
