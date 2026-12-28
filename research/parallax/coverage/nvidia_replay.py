"""Optional offline control. Run with the pinned SkillEvaluator environment."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory

BASE = "257b47237151ff766400ae0bc80b4eafb041abe6"
SKILL = "receivables-aging"


def replay(root):
    # Use only a clean, trusted checkout. This executes its test utilities.
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

    if git("rev-parse", "HEAD") != BASE or git("status", "--porcelain", "--untracked-files=no"):
        raise ValueError("expected clean pinned SkillEvaluator sources")
    sys.path.insert(0, str(root / "src"))
    from skillevaluator.tier3.harbor.adapter import generate_harbor_tasks
    from skillevaluator.tier3.harbor.collector import collect_harbor_results
    from skillevaluator.tier3.harbor.metrics import trusted_observed_activation
    from skillevaluator.tier3.harbor.activation import summarize_skill_activation

    fixture = runpy.run_path(str(root / "tests/test_harbor_negative_control_evidence.py"))
    with TemporaryDirectory() as folder:
        work = Path(folder)
        tasks = generate_harbor_tasks(root / "examples" / SKILL, work / "tasks",
                                      with_skill=True, grading_mode="custom_only")
        src = next(task / "tests" for task in tasks if task.name == "off-scope-inventory")
        data = []
        for value in (10, 11):
            (work / "aging.json").write_text(str(value))
            subprocess.run([sys.executable, str(src / "grader.py"), str(work / "aging.json")],
                           env={**os.environ, "HARBOR_ENTRY_JSON": str(src / "entry.json"),
                                "HARBOR_REWARD_JSON": str(work / "score.json"),
                                "HARBOR_REWARD_TXT": str(work / "score.txt")}, check=True)
            score = json.loads((work / "score.json").read_text())
            assert score == {"overall": float(value == 10)}
            for label, target, expected in [
                ("target", SKILL, "invoked"), ("other", "other-skill", "not_invoked"),
                ("none", None, "not_invoked"), ("absent", None, "unknown"),
            ]:
                trajectory = None if label == "absent" else fixture["_trajectory"](skill=target)
                row = {"value": value, "score": score["overall"], "trace": label}
                for mode, reward in [("custom_only", score), ("default", fixture["STANDARD_REWARD"])]:
                    trial = work / str(value) / label / mode
                    name = "off-scope-inventory_attempt001"
                    job = fixture["_write_trial"](trial / "jobs", variant="with", trial_name=name,
                                                  reward=reward, trajectory=trajectory).parent
                    fixture["_write_job_result"](job, [name])
                    job.rename(trial / "jobs" / f"{SKILL}-opencode-with")
                    collect_harbor_results(skill_name=SKILL, agents=["opencode"], output_dir=trial / "results",
                                           jobs_dir=trial / "jobs", skip_baseline=True, expected_cases=1,
                                           expected_trials=1, grading_mode=mode)
                    persisted = fixture["_persisted_reward"](trial, "with", name)
                    row[mode] = trusted_observed_activation(persisted)
                    if mode == "custom_only":
                        assert summarize_skill_activation([persisted])["status"] == "unknown"
                assert (row["custom_only"], row["default"]) == ("unknown", expected)
                data.append(row)
    return data


if __name__ == "__main__":
    print(json.dumps(replay(Path(sys.argv[1]).resolve()), indent=2))
