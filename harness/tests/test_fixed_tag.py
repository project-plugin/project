"""fixed_tag.sh 판 고정 대조 테스트 (F-PL-11 3.7). 실행: python -m unittest discover -s harness/tests -v

임시 workspace(`docs/project.toml`), 그 밖의 임시 Plugin clone(git 저장소, 스크립트 사본 포함), 임시 HOME으로 돌린다(#69: Plugin은 workspace 옆이 아니어도 됨). 실제 설치판·설정은 읽지 않는다. 값은 모두 합성이다.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1]
KEY = '[plugin]\nfixed_tag = "plugin-fixed-1"\n'


class FixedTagTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.ws = root / "ws"
        self.ws.mkdir()
        self.home = root / "home"
        self.project = root / "plugin-clone"
        (self.project / "skills" / "a").mkdir(parents=True)
        (self.project / "harness" / "checks").mkdir(parents=True)
        shutil.copy2(HARNESS / "checks" / "fixed_tag.sh", self.project / "harness" / "checks" / "fixed_tag.sh")
        shutil.copy2(HARNESS / "py", self.project / "harness" / "py")
        (self.project / "agents").mkdir()
        self.home.mkdir()
        (self.ws / "docs").mkdir()
        self.git("init", "-q")
        (self.project / "skills" / "a" / "SKILL.md").write_text("x\n", encoding="utf-8")
        (self.project / "agents" / "r.md").write_text("y\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "a")
        self.git("tag", "plugin-fixed-1")
        self.config(KEY)

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.project), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                        "-c", "commit.gpgsign=false", *args], check=True, capture_output=True,
                       env=os.environ | {"HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1"})

    def config(self, text: str) -> None:
        (self.ws / "docs" / "project.toml").write_text(text, encoding="utf-8")

    def installed(self, text: str | None = None) -> Path:
        plugins = self.home / ".claude" / "plugins"
        plugins.mkdir(parents=True, exist_ok=True)
        inst = self.ws / "inst"
        if not inst.exists():
            shutil.copytree(self.project / "skills", inst / "skills")
            shutil.copytree(self.project / "agents", inst / "agents")
        if text is None:
            text = json.dumps({"plugins": {"project@project": [{"scope": "user", "installPath": str(inst)}]}})
        (plugins / "installed_plugins.json").write_text(text, encoding="utf-8")
        return inst

    def run_script(self) -> tuple[int, str]:
        result = subprocess.run(["bash", str(self.project / "harness" / "checks" / "fixed_tag.sh")], cwd=self.ws, capture_output=True, text=True,
                                env=os.environ | {"HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1"})
        return result.returncode, result.stdout + result.stderr

    def assert_run(self, code: int, text: str) -> None:
        got, out = self.run_script()
        self.assertEqual(got, code, out)
        self.assertIn(text, out)

    def test_f_pl_11_ac9_six_cases(self) -> None:
        self.assert_run(0, "판 고정: 같음 plugin-fixed-1 (설치판 확인 안 함)")
        inst = self.installed()
        self.assert_run(0, "판 고정: 같음 plugin-fixed-1 (설치판 같음)")
        (inst / "agents" / "r.md").write_text("z\n", encoding="utf-8")
        self.assert_run(1, "판 고정: 설치판 어긋남 plugin-fixed-1")
        (inst / "agents" / "r.md").write_text("y\n", encoding="utf-8")
        self.git("commit", "-q", "--allow-empty", "-m", "b")
        self.assert_run(1, "판 고정: 다름 plugin-fixed-1")
        self.config("[project]\n")
        self.assert_run(0, "판 고정: 없음")
        self.config('[plugin]\nfixed_tag = "plugin-fixed-9"\n')
        self.assert_run(1, "판 고정: 태그 없음 plugin-fixed-9")

    def test_fixed_tag_unreadable_installed_file_stops(self) -> None:
        inst = self.installed()
        cases = {
            "빈 객체": "{}",
            "깨진 JSON": "{",
            "installPath 없음": json.dumps({"plugins": {"project@project": [{"scope": "user"}]}}),
            "installPath 빈 값": json.dumps({"plugins": {"project@project": [{"scope": "user", "installPath": ""}]}}),
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                self.installed(text)
                self.assert_run(1, "판 고정: 설정 못 읽음")
        self.installed(json.dumps({"plugins": {"other@x": [{"scope": "user", "installPath": str(inst)}]}}))
        self.assert_run(0, "(설치판 확인 안 함)")  # 대조: 읽히는데 project 항목이 없으면 확인 안 함


if __name__ == "__main__":
    unittest.main()
