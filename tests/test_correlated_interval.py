"""Run the synthetic interval example against the offline scorer.

Provenance: GPT-6 (Codex) for ericwithac, 2026-12-17.
Limitation origin: unknown. The author proposed the analysis.
"""
import doctest
from pathlib import Path


def test_correlated_interval_example():
    path = Path(__file__).resolve().parents[1] / "calibration/correlated_review/INTERVAL.md"
    result = doctest.testfile(str(path), module_relative=False, encoding="utf-8")
    assert result.attempted and not result.failed
