"""F-PL-14의 검사·변경 목록 사례. 값은 모두 합성이다."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools.plan import config


HERE = Path(__file__).resolve().parent
PLAN = HERE.parent / "plan.py"
A_FILE = HERE / "fixtures" / "a.toml"
B_FILE = HERE / "fixtures" / "b.toml"
A = A_FILE.read_text(encoding="utf-8")
B = B_FILE.read_text(encoding="utf-8")
CONFIRM = 'confirm = "합성 컨펌"\n'
DROP = 'dropped = "2032-01-18"\n'
PLAN_SETTING = """
[plan]
file = "docs/plan.toml"
[docs]
meetings = "docs/meetings"
[git]
host = "git.example.invalid"
group = "sample/group"
ledger_repo = "manual"
"""
FAKE_GLAB = """import json
import os
import sys

print(json.dumps({"args": sys.argv[1:], "token_set": "GITLAB_TOKEN" in os.environ}))
"""


def block(source: str, table: str, marker: str) -> str:
    for row in re.findall(rf"\[\[{table}\]\]\n.*?(?=\[\[|\Z)", source, re.DOTALL):
        if marker in row:
            return row
    raise AssertionError(f"test row missing: {table} {marker}")


def change(source: str, table: str, marker: str, old: str, new: str) -> str:
    row = block(source, table, marker)
    if old not in row:
        raise AssertionError(f"test field missing: {old}")
    return source.replace(row, row.replace(old, new, 1), 1)


def next_version(source: str, keys=(), *, confirm: str = CONFIRM, increment: int = 1) -> str:
    match = re.search(r"^version = (\d+)$", source, re.MULTILINE)
    version = int(match[1]) + increment
    source = source[:match.start()] + f"version = {version}" + source[match.end():]
    return (
        f"{source}\n[[history]]\nversion = {version}\ndate = \"2035-01-01\"\n"
        f"summary = \"합성 변경\"\nchanged = {json.dumps(list(keys))}\n{confirm}"
    )


def schedule_failure_cases():
    no_start = A.replace('start = "2032-01-01"\n', "")
    return (
        (A.replace("format = 1", "format = 2", 1), ["format: 형식 버전 2"]),
        (no_start, ["project.start: 없음"]),
        (A.replace('end = "2032-12-31"', "end = 2032-12-31"), ["project.end: 날짜 형식"]),
        (A.replace('kickoff = "2032-01-05"', 'kickoff = "2031-12-31"'), ["project.kickoff: 범위"]),
        (A.replace('planned = "2032-06-20"\n', ""), ["phases[2].planned: 없음"]),
        (A + "\n[\n", ["TOML 문법"]),
        (A + "# " + ("x" * (70 * 1024)), ["파일 크기"]),
        (A.replace('end = "2032-12-31"', 'end = "2031-12-31"'), ["project.end: 범위"]),
        (A.replace('start = "2032-01-01"', 'start = "2032-02-30"'), ["project.start: 날짜 형식"]),
        (A.replace('name = "북쪽 검토"', 'name = ""'), ["phases[1].name: 값"]),
        (no_start.replace("format = 1", "format = 2", 1), ["format: 형식 버전 2", "project.start: 없음"]),
        (A.replace("format = 1", 'format = "1"', 1), ["format: 형식"]),
        (re.sub(r"\[\[phases\]\].*?(?=\[\[work_packages\]\])", "[phases]\n",
                A, flags=re.DOTALL), ["phases: 형식"]),
    )


class PlanTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)

    def write(self, source: str, name: str = "plan.toml") -> Path:
        file = self.directory / name
        file.write_text(source, encoding="utf-8")
        return file

    def run_plan(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, str(PLAN), *map(str, args)], cwd=self.directory,
            capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, code, (result.stdout.decode(), result.stderr.decode()))
        self.assertEqual(result.stderr, b"")
        return result.stdout

    def check(self, source: str, *args, code=0):
        return self.run_plan("check", self.write(source), *args, code=code).decode().splitlines()

    def test_f_pl_14_ac1_both_fixtures(self):
        for path, version in ((A_FILE, 2), (B_FILE, 1)):
            with self.subTest(path=path.name):
                output = self.run_plan("check", path)
                self.assertEqual(output, f"계획 파일 판 {version}: 이상 없음\n".encode())

    def test_f_pl_14_ac2_rule_errors(self):
        duplicate = block(A, "work_packages", 'slug = "north-scan"')
        cases = (
            (A + "\n" + duplicate, "work_packages[north-scan].slug: 겹침"),
            (A.replace('slug = "east-notes"', 'slug = "East"'), "work_packages[East].slug: 값"),
            (A.replace('milestone = "EAST"', 'milestone = "FAIR"'),
             "work_packages[east-notes].milestone: 프로젝트 마일스톤 없음"),
            (A.replace('start = "2032-04-01"', 'start = "2032-06-07"'),
             "work_packages[east-notes].due: 시작일 앞"),
            (A.replace('due = "2032-06-06"', 'due = "2032-06-21"'),
             "work_packages[east-notes].due: 마일스톤 뒤"),
            (A.replace('id = "N-SEG"\nmilestone = "NORTH"', 'id = "N-SEG"\nmilestone = "NONE"'),
             "segments[N-SEG].milestone: 프로젝트 마일스톤 없음"),
            (A.replace('rows = ["north-scan"]', 'rows = ["nowhere"]'), "open[Q-1].rows: 행 없음 nowhere"),
            (A.replace('id = "NORTH"\n', ""), "phases[1].id: 없음"),
            (A.replace('kind = "external"', 'kind = "external"\npm_milestone_id = "sample"', 1),
             "phases[FAIR].pm_milestone_id: 외부 일정에 사용할 수 없음"),
            (A.replace('split_version = 2\n', ""), "work_packages[north-scan].split_version: 없음"),
        )
        for source, expected in cases:
            with self.subTest(expected=expected):
                self.assertIn(expected, self.check(source, code=1))

    def test_f_pl_14_ac2_dropped_excludes_only_delivery_checks(self):
        for target, due in (("NONE", "2032-04-01"), ("NORTH", "2032-04-26")):
            with self.subTest(target=target, due=due):
                source = change(A, "work_packages", "north-report", 'due = "2032-04-01"',
                                f'due = "{due}"\n{DROP.rstrip()}')
                source = change(source, "work_packages", "north-report", 'milestone = "NORTH"',
                                f'milestone = "{target}"')
                self.check(source)
                self.check(source.replace(DROP, ""), code=1)

    def test_f_pl_14_ac2_format_and_multiple_errors(self):
        cases = (
            (A.replace("plan_format = 1\n", ""), "plan_format: 없음"),
            (A.replace("plan_format = 1", "plan_format = 2"), "plan_format: 2"),
            ('surprise = "sample"\n' + A, "surprise: 모르는 키"),
            (A.replace('status = "confirmed"', 'status = "confirmed"\nsurprise = true'),
             "phases[NORTH].surprise: 모르는 키"),
            (A + "# " + ("x" * 65536), "파일 크기"),
        )
        for source, expected in cases:
            with self.subTest(expected=expected):
                self.assertEqual(self.check(source, code=2), [expected])
        self.assertEqual(self.run_plan("check", "missing.toml", code=2).decode(), "파일 없음\n")
        source = A.replace('status = "confirmed"\n', "")
        source = source.replace('due = "2032-06-06"', 'due = "2032-06-21"')
        source = source.replace('rows = ["north-scan"]', 'rows = ["nowhere"]')
        self.assertEqual(self.check(source, code=1), [
            "phases[NORTH].status: 없음",
            "work_packages[east-notes].due: 마일스톤 뒤",
            "open[Q-1].rows: 행 없음 nowhere",
        ])

    def test_f_pl_14_ac3_exact_changed_set(self):
        source = A.replace('adjusted = "2032-04-25"', 'adjusted = "2032-04-29"')
        source = source.replace('due = "2032-04-22"', 'due = "2032-04-23"')
        for keys, code, message in (
            (["NORTH", "north-scan"], 0, "계획 파일 판 3: 이상 없음"),
            (["NORTH"], 1, "history[3].changed: 빠짐 north-scan"),
            (["NORTH", "north-scan", "N-SEG"], 1, "history[3].changed: 더 적음 N-SEG"),
        ):
            with self.subTest(keys=keys):
                self.assertEqual(self.check(next_version(source, keys), "--base", A_FILE, code=code), [message])
        self.assertIn("history[4].version: 직전 판 다음이 아님",
                      self.check(next_version(A, increment=2), "--base", A_FILE, code=1))
        self.assertEqual(
            self.check(next_version(A), "--base", "missing.toml", code=2),
            ["missing.toml: 파일 없음"],
        )
        base = self.write(re.sub(r'^updated = .+\n', "", A, flags=re.MULTILINE), "base.toml")
        self.assertEqual(self.check(next_version(source, ["NORTH"]), "--base", base.name, code=1), [
            "base.toml: updated: 없음",
            "history[3].changed: 빠짐 north-scan",
        ])

    def test_f_pl_14_ac3_reports_plan_and_base_comparison_errors(self):
        source = A.replace('due = "2032-06-06"', 'due = "2032-06-21"')
        self.assertEqual(self.check(next_version(source), "--base", A_FILE, code=1), [
            "work_packages[east-notes].due: 마일스톤 뒤",
            "history[3].changed: 빠짐 east-notes",
        ])

    def test_f_pl_14_ac3_deletion_reordering_and_history(self):
        package = block(A, "work_packages", "east-notes")
        source = A.replace(package, "")
        self.assertEqual(self.check(next_version(source, ["east-notes"]), "--base", A_FILE, code=1),
                         ["work_packages[east-notes]: 행 삭제 금지"])
        north = block(A, "phases", 'id = "NORTH"')
        reordered = A.replace(north, "").replace("[[work_packages]]", north + "[[work_packages]]", 1)
        self.check(next_version(reordered), "--base", A_FILE)
        source = A.replace(block(A, "open", 'id = "Q-1"'), "")
        self.check(next_version(source), "--base", A_FILE)
        self.assertEqual(self.check(next_version(source, ["Q-1"]), "--base", A_FILE, code=1),
                         ["history[3].changed: 더 적음 Q-1"])
        first = block(A, "history", 'summary = "첫 계획"')
        for source in (A.replace(first, first.replace('"NORTH", ', "")), A.replace(first, "")):
            with self.subTest(prior_rows=source.count("[[history]]")):
                self.assertIn("history[1]: 지난 판 이력 바뀜",
                              self.check(next_version(source), "--base", A_FILE, code=1))

    def test_f_pl_14_ac3_split_review_and_dropped_are_preserved(self):
        source = A.replace('due = "2032-04-22"', 'due = "2032-04-23"')
        source = source.replace("split_version = 2", "split_version = 3")
        self.assertEqual(self.check(next_version(source, ["north-scan"]), "--base", A_FILE, code=1),
                         ["work_packages[north-scan].split_review: 새 기록 없음"])
        source = source.replace("2032-01-18-split-north", "2032-01-19-split-north")
        self.check(next_version(source, ["north-scan"]), "--base", A_FILE)
        source = change(A, "work_packages", "east-notes", 'milestone = "EAST"\n',
                        'milestone = "EAST"\nsplit_review = "meetings/summary.md"\nsplit_version = 2\n')
        self.assertEqual(self.check(next_version(source, ["east-notes"]), "--base", A_FILE, code=1),
                         ["work_packages[east-notes].split_version: 판 아님"])

        source = change(A, "work_packages", "north-report", 'milestone = "NORTH"\n',
                        'milestone = "NORTH"\n' + DROP)
        base = self.write(source, "dropped.toml")
        for value, reason in (("", "지울 수 없음"), (DROP.replace("18", "19"), "바꿀 수 없음")):
            with self.subTest(reason=reason):
                next_plan = next_version(source.replace(DROP, value), ["north-report"])
                self.assertEqual(self.check(next_plan, "--base", base, code=1),
                                 [f"work_packages[north-report].dropped: {reason}"])

    def test_f_pl_14_ac3_base_missing_split_review(self):
        base = self.write(A.replace('split_review = "meetings/2032-01-18-split-north/summary.md"\n', ""),
                          "base.toml")
        source = A.replace("split_version = 2", "split_version = 3")
        self.assertEqual(self.check(next_version(source, ["north-scan"]), "--base", base, code=1),
                         [f"{base}: work_packages[north-scan].split_review: 없음"])

    def test_f_pl_14_ac4_complete_ordered_list(self):
        south = block(A, "phases", 'id = "SOUTH"')
        added_phase = south.replace('"SOUTH"', '"WEST"').replace("남쪽", "서쪽")
        source = A.replace(south, added_phase)
        source = source.replace('adjusted = "2032-04-25"', 'adjusted = "2032-04-29"')
        source = source.replace('due = "2032-04-22"', 'due = "2032-04-23"')
        source = source.replace('name = "동쪽 검토"', 'name = "동쪽 검토 변경"')
        source = change(source, "work_packages", "south-model", 'milestone = "SOUTH"\n',
                        'milestone = "SOUTH"\n' + DROP)
        report = block(source, "work_packages", "north-report")
        source = source.replace(report, report.replace('milestone = "NORTH"', 'milestone = "EAST"')
                                + report.replace("north-report", "west-report").replace('"NORTH"', '"WEST"'))
        source = source.replace(block(source, "open", 'id = "Q-1"'), "")
        keys = ["SOUTH", "WEST", "NORTH", "EAST", "north-scan", "south-model", "north-report", "west-report"]
        path = self.write(next_version(source, keys))
        self.run_plan("check", path, "--base", A_FILE)
        output = self.run_plan("diff", A_FILE, path)
        self.assertEqual(output, self.run_plan("diff", A_FILE, path))
        self.assertEqual(output.decode().splitlines(), [
            "판 2 → 3",
            "마일스톤 더함 WEST 서쪽 검토 2032-08-20 assumed",
            "마일스톤 뺌 SOUTH (걸린 워크 패키지: south-model)",
            "마일스톤 날짜 NORTH 2032-04-25 → 2032-04-29 (공통 구간: N-SEG)",
            "워크 패키지 더함 west-report 2032-02-14~2032-04-01 WEST",
            "워크 패키지 날짜 north-scan 2032-02-01~2032-04-22 → 2032-02-01~2032-04-23",
            "워크 패키지 납품 north-report NORTH → EAST",
            "워크 패키지 뺌 south-model 2032-01-18",
            "열린 항목 닫음 Q-1",
            "칸 EAST.name 동쪽 검토 → 동쪽 검토 변경",
        ])

    def test_f_pl_14_ac4_only_one_delta(self):
        path = self.write(next_version(B.replace("2034-04-10", "2034-04-11", 1), ["HILL"]))
        self.assertEqual(self.run_plan("diff", B_FILE, path).decode().splitlines(), [
            "판 1 → 2", "마일스톤 날짜 HILL 2034-04-10 → 2034-04-11",
        ])
        cases = (
            ('rows = ["north-scan"]', 'rows = ["east-notes"]',
             "열린 항목 Q-1 대상 north-scan → east-notes"),
            ('rows = ["north-scan"]', 'rows = []',
             "열린 항목 Q-1 대상 north-scan → 계획 전체"),
            ('end = "2032-12-31"', 'end = "2033-01-10"',
             "칸 project.end 2032-12-31 → 2033-01-10"),
            ('question = "모형 색을 고를까"', 'question = "모형 크기를 고를까"',
             "열린 항목 Q-1 질문 바뀜 모형 색을 고를까 → 모형 크기를 고를까"),
        )
        for old, new, expected in cases:
            with self.subTest(expected=expected):
                path = self.write(next_version(A.replace(old, new)))
                self.run_plan("check", path, "--base", A_FILE)
                self.assertEqual(self.run_plan("diff", A_FILE, path).decode().splitlines(),
                                 ["판 2 → 3", expected])

    def test_f_pl_14_ac4_initial_and_format_error(self):
        self.assertEqual(self.run_plan("diff", B_FILE).decode().splitlines(), [
            "판 0 → 1",
            "마일스톤 더함 HILL 언덕 확인 2034-04-10 assumed",
            "마일스톤 더함 RIVER 강가 확인 2034-07-10 confirmed",
            "워크 패키지 더함 hill-sketch 2034-01-15~2034-02-15 HILL",
            "워크 패키지 더함 hill-paint 2034-02-16~2034-03-10 HILL",
            "워크 패키지 더함 river-sketch 2034-04-10~2034-06-01 RIVER",
        ])
        source = B.replace("plan_format = 1", "plan_format = 2")
        self.assertEqual(self.run_plan("diff", B_FILE, self.write(source), code=2), b"plan_format: 2\n")
        source = A.replace('status = "confirmed"\n', "")
        self.assertIn("칸 NORTH.status confirmed → -", self.run_plan("diff", A_FILE, self.write(source)).decode())

    def test_f_pl_14_ac4_missing_base_path(self):
        self.assertEqual(self.run_plan("diff", "missing.toml", A_FILE, code=2).decode(),
                         "missing.toml: 파일 없음\n")

    def test_f_pl_14_ac8_draft_diff_and_confirm(self):
        source = A.replace('adjusted = "2032-04-25"', 'adjusted = "2032-04-29"')
        draft = next_version(source, ["NORTH"], confirm="")
        path = self.write(draft)
        self.run_plan("check", "--draft", "--base", A_FILE, path)
        self.assertIn("마일스톤 날짜 NORTH", self.run_plan("diff", A_FILE, path).decode())
        self.assertEqual(self.run_plan("check", "--base", A_FILE, path, code=1).decode(),
                         "history[3].confirm: 없음\n")
        self.check(draft + CONFIRM, "--base", A_FILE)
        self.check(draft + 'confirm = ""\n', "--draft", "--base", A_FILE)
        source = draft.replace('confirm = "첫 계획 확인"\n', "")
        self.assertEqual(self.check(source, "--draft", code=1), ["history[1].confirm: 없음"])

    def test_f_pl_14_ac9_schedule_rejections(self):
        for number, (source, expected) in enumerate(schedule_failure_cases(), 1):
            with self.subTest(number=number):
                output = self.check(source, code=2)
                self.assertEqual([line for line in output if line in expected], expected, output)

    def test_project_config_precedence_and_doc_paths(self):
        source_repo = self.directory / "plugin-test"
        docs = self.directory / "docs"
        docs_worktree = self.directory / "docs-worktree"
        for repo in (source_repo, docs, docs_worktree):
            repo.mkdir()
            subprocess.run(["git", "init", "--quiet", str(repo)], check=True, capture_output=True)
        default = docs / "project.toml"
        configured = docs_worktree / "project.toml"
        for file in (default, configured):
            file.write_text(PLAN_SETTING, encoding="utf-8")
        self.assertEqual(config.find_config(cwd=source_repo), default.resolve())
        subprocess.run(["git", "-C", str(source_repo), "config", "project.config",
                        "../docs-worktree/project.toml"], check=True)
        settings = config.load(cwd=source_repo)
        self.assertEqual(settings.path, configured.resolve())
        self.assertEqual(settings.plan_path, docs_worktree.resolve() / "plan.toml")
        self.assertEqual(settings.docs_path("meetings"), docs_worktree.resolve() / "meetings")
        self.assertEqual(settings.ledger_project, "sample/group/manual")
        self.assertEqual(settings.group_header(), "그룹 sample/group")
        self.assertEqual(config.find_config(default, cwd=source_repo), default.resolve())
        self.run_plan("--config", configured, "check", A_FILE)

    def test_project_config_missing(self):
        unavailable = self.directory / "missing-project.toml"
        bad = self.write("[git]\nhost = 'git.example.invalid'\n", "project.toml")
        for file, expected in ((unavailable, "과제 설정 없음"), (bad, "계획 파일 설정 없음")):
            with self.subTest(file=file):
                self.assertEqual(self.run_plan("check", A_FILE, "--config", file, code=2).decode(),
                                 expected + "\n")

    def test_fake_glab_request_shape(self):
        subprocess.run(["git", "init", "--quiet", str(self.directory)], check=True, capture_output=True)
        settings = config.load(self.write(PLAN_SETTING, "project.toml"))
        fake = self.write(f"#!{sys.executable}\n" + FAKE_GLAB, "fake-glab")
        fake.chmod(0o700)
        env = {"PLAN_GLAB": str(fake)}
        requests = (
            ("groups/sample%2Fgroup/milestones", {}, ["--paginate"], False),
            ("groups/sample%2Fgroup/milestones", {"method": "POST", "fields": ("title=sample-work",)},
             ["-f", "title=sample-work"], True),
        )
        for path, options, flags, token_set in requests:
            with self.subTest(options=options):
                command_env = {**env, "GITLAB_TOKEN": "synthetic"} if token_set else env
                response = config.glab_api(settings, path, paginate=not options, env=command_env, **options)
                method = ["-X", "POST"] if options else []
                self.assertEqual(json.loads(response), {
                    "args": ["api", "--hostname", "git.example.invalid", *method, path, *flags],
                    "token_set": token_set,
                })


if __name__ == "__main__":
    unittest.main()
