"""F-PL-21 짧은 경로. GitLab 모양의 합성 응답만 쓴다."""

import hashlib
import json
import re
import tempfile
import unittest

from test_draft_gate import (
    DOC, HEAD, OTHER, PROJECT, REPO, FakeWorld, enc, ledger, md_table, raw_mr, responses, work,
)

EARLY = "2030-01-02T09:00:00.000+09:00"
MIDDLE = "2030-01-02T09:01:00.000+09:00"
LATE = "2030-01-02T09:02:00.000+09:00"
LATER = "2030-01-02T09:03:00.000+09:00"
BRANCH = "bugfix/5-synthetic"
HEADING = "## merge 전 QA (짧은 경로)"
HOTFIX = "## merge 뒤 QA (hotfix)"
BLOCK = (
    f"{HEADING}\n\n"
    f"- 판정 head: {HEAD}\n"
    "- 시나리오: https://gitlab.example/grp/repo-a/-/issues/5#note_31\n"
    "- 실행: `run.md` https://gitlab.example/results/1\n"
    f"- 코드 리뷰: 끝남 — {HEAD}, synthetic-reviewer, 격리, r1, #note_41\n"
    "- QA 판정: 통과 — #note_42\n"
)
PROJECT_API = f"projects/{enc(PROJECT)}"
MR_API = f"{PROJECT_API}/merge_requests/6"
LEDGERS = f"projects/{enc(DOC)}/issues?labels=ledger&state=all&per_page=100"
ISSUE_NOTES = f"{PROJECT_API}/issues/5/notes?sort=asc&per_page=100"
MR_NOTES = f"{MR_API}/notes?sort=asc&per_page=100"
COMMITS = f"{MR_API}/commits?per_page=100"
EVENTS = f"{PROJECT_API}/events?action=pushed&sort=asc&per_page=100&page="
FAILURE = re.compile(r"\((S[1-5])\)$", re.MULTILINE)


def note(iid, note_type, identifier, when=EARLY, **fields):
    return {"id": identifier, "noteable_iid": iid, "noteable_type": note_type, "system": False,
            "created_at": when, "updated_at": when, "body": "합성 댓글"} | fields


def commit(when, sha=HEAD):
    return {"id": sha, "committed_date": when, "created_at": when}


def push(when, ref=BRANCH, ref_type="branch"):
    return {"action_name": "pushed new", "created_at": when,
            "push_data": {"ref": ref, "ref_type": ref_type, "action": "created"}}


def page(events, next_page=""):
    return {"__raw__": f"HTTP/2.0 200 OK\nContent-Type: application/json\nX-Next-Page: {next_page}\n\n"
                       + json.dumps(events)}


def live_data(block=BLOCK, **mr_fields):
    mr = raw_mr() | {"source_branch": BRANCH, "labels": ["bugfix"], "merge_commit_sha": None, "milestone": None,
                     "description": f"Closes #5\n\n{block}"} | mr_fields
    return responses(ledgers=[], mrs={6: mr}) | {
        LEDGERS: [],
        ISSUE_NOTES: [note(5, "Issue", 31)],
        MR_NOTES: [note(6, "MergeRequest", 41, body=f"리뷰 head: {HEAD}\n합성 원문"),
                   note(6, "MergeRequest", 42)],
        COMMITS: [commit(LATE)],
        EVENTS + "1": page([push(LATER)]),
    }


class ShortPathTest(unittest.TestCase):
    def fetch(self, data, expected, failures=(), mr_ref=f"{PROJECT}!6"):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        world = FakeWorld(folder.name)
        result = world.fetch("--short-path", data=data, mr_ref=mr_ref)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        self.assertCountEqual(FAILURE.findall(result.stdout), failures, result.stdout)
        return world, result

    def test_f_pl_21_ac2_valid_block_and_null_pipeline(self):
        self.fetch(live_data(), 0, mr_ref=f"{REPO}!6")
        self.fetch(live_data(head_pipeline=None), 0)

    def test_f_pl_21_ac2_unrelated_legacy_and_unreadable_ledgers(self):
        old_work = md_table(["저장소", "MR"], [["repo-b", "!6"]])
        ledgers = [
            {"iid": 7, "description": f"## 저장소별 일감\n\n{old_work}\n"},
            {"iid": 8, "description": ""},
            {"iid": 9, "description": "원장 형식: 2\n\n## 일감\n\n표 없음\n"},
            {"iid": 10, "description": {"body": "문자열 형식 아님"}},
        ]
        self.fetch(live_data() | {LEDGERS: ledgers}, 0)

    def test_f_pl_21_ac2_block_fields_and_verdict(self):
        changes = [
            ("", "S1"),
            (BLOCK.replace(" https://gitlab.example/results/1", ""), "S1"),
            (BLOCK.replace("`run.md` https://gitlab.example/results/1", "`https://gitlab.example/results/1`"), "S1"),
            (BLOCK.replace("QA 판정: 통과", "QA 판정: 실패"), "S2"),
            (BLOCK.replace("QA 판정: 통과", "QA 판정: 미확인") + "- 면제: 사용자 문구\n", "S2"),
            (BLOCK.replace("— #note_42", "— https://gitlab.example/review"), "S1"),
            (re.sub(r"^- 코드 리뷰: .*\n", "", BLOCK, flags=re.MULTILINE), "S5"),
            (BLOCK.replace(f"끝남 — {HEAD}", f"끝남 — {OTHER}"), "S5"),
            (BLOCK.replace("r1, #note_41", "r1, #note_31"), "S5"),
            (BLOCK.replace("r1, #note_41", "r1, https://gitlab.example/review"), "S5"),
            (BLOCK.replace("r1, #note_41", "r1, https://gitlab.example/review#note_41"), "S5"),
        ]
        for block, check in changes:
            with self.subTest(block=block):
                self.fetch(live_data(block), 1, [check])

    def test_f_pl_21_ac2_scenario_notes_and_times(self):
        cases = [
            (ISSUE_NOTES, [note(5, "Issue", 31, LATER)]),
            (ISSUE_NOTES, [note(5, "Issue", 31, updated_at=LATER)]),
            (ISSUE_NOTES, [note(5, "Issue", 31, updated_at=LATE)]),
            (ISSUE_NOTES, [note(9, "Issue", 31)]),
            (ISSUE_NOTES, [note(5, "Issue", 31, system=True)]),
            (COMMITS, [commit(LATE), commit(EARLY, OTHER)]),
        ]
        for key, value in cases:
            with self.subTest(key=key, value=value):
                self.fetch(live_data() | {key: value}, 1, ["S3"])
        self.fetch(live_data() | {ISSUE_NOTES: [note(5, "Issue", 31, MIDDLE)],
                                 EVENTS + "1": page([push(EARLY), push(LATER)])}, 1, ["S3"])

    def test_f_pl_21_ac2_all_push_pages_and_exact_branch(self):
        data = live_data() | {
            ISSUE_NOTES: [note(5, "Issue", 31, MIDDLE)],
            EVENTS + "1": page([push(LATER)], "2"),
            EVENTS + "2": page([push(EARLY), push(EARLY, BRANCH, "tag")]),
        }
        world, _ = self.fetch(data, 1, ["S3"])
        snap = json.loads(world.snapshots()[0].read_text(encoding="utf-8"))
        self.assertEqual(snap["short_path"]["push_pages"], 2)
        self.assertEqual([call[-1] for call in world.calls() if "/events?" in call[-1]],
                         [EVENTS + "1", EVENTS + "2"])
        for events in ([], [push(EARLY, f"refs/heads/{BRANCH}")], [push(EARLY, BRANCH, "tag")]):
            with self.subTest(events=events):
                _, result = self.fetch(live_data() | {EVENTS + "1": page(events)}, 2)
                self.assertIn("push 이벤트가 없습니다", result.stdout)

    def test_f_pl_21_ac2_head_pipeline_and_review_note(self):
        _, head = self.fetch(live_data(sha=OTHER), 1, ["S4"])
        self.assertIn("판정 head가 MR의 판정 기준 SHA와 일치하지 않습니다 (S4)", head.stdout)
        _, pipeline = self.fetch(live_data(head_pipeline={"sha": HEAD, "status": "failed"}), 1, ["S4"])
        self.assertIn("MR head 파이프라인 상태가 success가 아닙니다 (S4)", pipeline.stdout)
        _, review_head = self.fetch(live_data(BLOCK.replace(f"끝남 — {HEAD}", f"끝남 — {OTHER}")), 1, ["S5"])
        self.assertIn("코드 리뷰 줄의 리뷰 head가 판정 head와 일치하지 않습니다 (S5)", review_head.stdout)
        cases = [
            ({"body": f"리뷰 head: {OTHER}"}, "리뷰 MR 댓글의 리뷰 head가 코드 리뷰 줄의 head와 일치하지 않습니다"),
            ({"system": True}, "리뷰 링크가 가리키는 MR 일반 댓글이 없습니다"),
            ({"body": "리뷰 head 없음"}, "리뷰 MR 댓글에 유효한 리뷰 head 줄이 없습니다"),
        ]
        for replacement, reason in cases:
            with self.subTest(replacement=replacement):
                review = note(6, "MergeRequest", 41, body=f"리뷰 head: {HEAD}") | replacement
                _, result = self.fetch(live_data() | {MR_NOTES: [review]}, 1, ["S5"])
                self.assertIn(f"{reason} (S5)", result.stdout)

    def test_f_pl_21_ac3_ledger_or_missing_closes_and_api_error(self):
        linked = {"iid": 7, "description": ledger(works=[work(mr="-")], mrs=[])}
        _, result = self.fetch(live_data() | {LEDGERS: [linked]}, 2)
        self.assertIn("워크 패키지 MR — --short-path를 쓰지 않습니다", result.stdout)
        _, result = self.fetch(live_data(description=BLOCK), 2)
        self.assertIn("닫는 issue 없음", result.stdout)
        world, result = self.fetch(live_data() | {MR_NOTES: {"__exit__": 1}}, 2)
        self.assertIn("glab 호출 실패", result.stdout)
        self.assertEqual(world.snapshots(), [])
        self.fetch(live_data() | {EVENTS + "1": page([], "1")}, 2)

    def test_f_pl_21_ac3_replay_is_identical_and_notes_are_projected(self):
        cases = [
            (live_data(), 0, []),
            (live_data() | {COMMITS: [commit(EARLY)]}, 1, ["S3"]),
            (live_data() | {MR_NOTES: []}, 1, ["S5"]),
            (live_data() | {MR_NOTES: [note(6, "MergeRequest", 41, body=f"리뷰 head: {OTHER}\n합성 원문")]},
             1, ["S5"]),
        ]
        allowed_flags = {"api", "--hostname", "gitlab.example", "--paginate", "-i"}
        for data, code, failures in cases:
            with self.subTest(code=code, notes=data[MR_NOTES]):
                world, live = self.fetch(data, code, failures)
                path, = world.snapshots()
                stored = path.read_text(encoding="utf-8")
                self.assertNotIn("합성 원문", stored)
                self.assertNotIn("합성 댓글", stored)
                snap = json.loads(stored)
                self.assertEqual((snap["snapshot_version"], snap["mode"]), (2, "short-path"))
                self.assertEqual((snap["ledgers"], snap["doc_mrs"]), ([], []))
                reads = world.calls()
                self.assertTrue(all(call == ["--version"] or
                                    (call[0] == "api" and set(call[:-1]) <= allowed_flags) for call in reads))
                replay = world.run("--from-snapshot", str(path), "--short-path", data={})
                self.assertEqual((replay.returncode, replay.stdout), (code, live.stdout))
                wrong_mode = world.run("--from-snapshot", str(path), data={})
                self.assertEqual(wrong_mode.returncode, 2)
                self.assertEqual(world.calls(), reads)

    def test_f_pl_21_ac3_no_ledger_without_flag_retains_verdict(self):
        with tempfile.TemporaryDirectory() as folder:
            world = FakeWorld(folder)
            result = world.fetch(data=live_data(milestone=raw_mr()["milestone"]))
            path, = world.snapshots()
            stored = path.read_bytes()
            snap = json.loads(stored)
            expected = (
                f"[draft-gate] MR {PROJECT}!6 head {HEAD} 대상 dev (기본 dev) 상태 opened draft true 파이프라인 success\n"
                f"[draft-gate] 스냅숏 sha256 {hashlib.sha256(stored).hexdigest()} 받은 시각 {snap['fetched_at']} "
                f"받을 때 harness {snap['harness']}\n"
                f"[draft-gate] glab {world.glab.resolve()} (glab 0.0.0-fake (synthetic)) "
                f"/ 원장 저장소 {DOC} (설정 [git] ledger_repo)\n"
                f"[draft-gate] 닫는 issue {REPO}#5 유형 -, 판정 AC 1개\n"
                "  - 이 MR이 걸린 원장이 없습니다\n"
                "  - `F-AB-01-AC1`: 판정 행이 없습니다\n"
                "[draft-gate] 결과: 실패 2건\n"
                "[draft-gate] 이 검사는 형식과 head 일치만 본다. 증거 내용·링크, 사용자 문구의 진위는 보지 않는다.\n"
            )
            self.assertEqual((result.returncode, result.stdout), (1, expected))

    def test_f_pl_21_ac4_merged_hotfix_uses_merge_commit_and_skips_scenario_time(self):
        block = BLOCK.replace(HEADING, HOTFIX).replace(HEAD, OTHER)
        merged = {"state": "merged", "merge_commit_sha": OTHER, "labels": ["hotfix"], "draft": False}
        review = note(6, "MergeRequest", 41, body=f"리뷰 head: {OTHER}")
        data = live_data(block, **merged) | {ISSUE_NOTES: [], COMMITS: [], MR_NOTES: [review]}
        del data[EVENTS + "1"]
        world, _ = self.fetch(data, 0)
        self.assertFalse(any("/events?" in call[-1] for call in world.calls()))
        self.fetch(live_data(BLOCK.replace(HEADING, HOTFIX), **merged), 1, ["S4"])
        self.fetch(live_data(BLOCK, **merged), 1, ["S1"])
        _, result = self.fetch(live_data(block, **(merged | {"labels": ["bugfix"]})), 2)
        self.assertEqual(result.stdout.count("hotfix가 아니면"), 1)
