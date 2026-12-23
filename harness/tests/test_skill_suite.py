"""Run the cross-skill checks in the standard harness without optional dependencies."""

from pathlib import Path
import unittest


def load_tests(loader, tests, pattern):
    path = Path(__file__).resolve().parents[2] / "tools/ontology/tests"
    return unittest.TestLoader().discover(str(path), pattern="test_skill_flow.py")
