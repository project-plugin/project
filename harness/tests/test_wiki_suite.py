"""Include the plug-in's Markdown tests in normal discovery when wiki dependencies are installed."""

import importlib.util
from pathlib import Path
import unittest


def load_tests(loader, tests, pattern):
    # 다른 하네스 검사는 표준 라이브러리만 필요하다. 라이브러리가 빠져도 위키 검증 누락을 표시한다.
    if any(importlib.util.find_spec(name) is None for name in ("yaml", "jsonschema")):
        raise unittest.SkipTest("위키 미확인. PyYAML과 jsonschema를 설치해 다시 검사하세요")
    path = Path(__file__).resolve().parents[2] / "tools/ontology/tests"
    return unittest.TestLoader().discover(str(path), pattern="test_wiki.py")
