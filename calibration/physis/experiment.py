"""Pinned offline known-answer demonstrations; no live agents or sensors."""
import argparse
import hashlib
import json
from pathlib import Path
from calibration.alignment_safety import score as asr
from calibration.physis import physics, bridge

FIXTURES = Path(__file__).with_name("fixtures")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()


def evaluate(raw,pin):
    asr.require(digest(raw)==pin,"protocol pin mismatch")
    p=asr.read_json(raw)
    asr.fields(p,("version","physics_cases","bridge_cases"))
    asr.require(p["version"]=="0.1","unsupported protocol")
    results={"physics":[],"bridge":[],"scope":"synthetic_controls_only"}
    for key in ("physics_cases","bridge_cases"):
        asr.require(isinstance(p[key],list) and 0<len(p[key])<=30,"invalid cases")
        ids=set()
        for case in p[key]:
            ident=bridge.token(case.get("id"))
            asr.require(ident not in ids,"duplicate case")
            ids.add(ident)
            if key=="physics_cases":
                asr.fields(case,("id","scenarios","observed_m","error_m"))
                asr.require(isinstance(case["scenarios"],list) and
                            0<len(case["scenarios"])<=20,"invalid scenarios")
                predictions=[physics.predict(s) for s in case["scenarios"]]
                results["physics"].append({"id":ident,"predictions":predictions,
                    "comparison":physics.compare_observation(predictions,case["observed_m"],case["error_m"])})
            else:
                asr.fields(case,("id","events"))
                results["bridge"].append({"id":ident,**bridge.evaluate(case["events"])})
    return results


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify",action="store_true")
    args=ap.parse_args()
    result=canonical(evaluate((FIXTURES/"protocol.json").read_bytes(),
                             (FIXTURES/"protocol.sha256").read_text().strip()))
    if args.verify:
        asr.require(digest(result)==(FIXTURES/"expected_report.sha256").read_text().strip(),"report digest mismatch")
    print(result.decode(),end="")


if __name__=="__main__":
    main()
