"""Optional local CPU/allocated-memory observation, excluded from frozen digest."""
import argparse
import json
import platform
import statistics
import time
import tracemalloc

from calibration.representability import experiment as e


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repetitions",type=int,default=5,choices=range(1,11))
    args=ap.parse_args()
    raw=(e.FIXTURES/"protocol.json").read_bytes()
    # Validate the same frozen protocol before using it.
    e.evaluate(raw,(e.FIXTURES/"protocol.sha256").read_text().strip())
    p=json.loads(raw)
    out=[]
    for name in e.ENCODERS:
        def run():
            return e.profile(name,p["schedules"],p["prices"][0],p["budgets"])
        run()
        times=[]
        for _ in range(args.repetitions):
            t=time.process_time_ns()
            run()
            times.append(time.process_time_ns()-t)
        tracemalloc.start()
        try:
            run()
            _,peak=tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        out.append({"encoder":name,"raw_cpu_time_ns":times,
                    "median_cpu_time_ns":int(statistics.median(times)),
                    "one_instrumented_peak_python_bytes":peak})
    print(json.dumps({"python":platform.python_version(),"machine":platform.machine(),
                      "scope":"full_profile_generation_not_per_query_or_measured_energy",
                      "profiles":out},indent=2))


if __name__=="__main__":
    main()
