"""병합된 계획과 GitLab 읽기로 워크 패키지 받아 쓰기를 판정한다."""

from __future__ import annotations

import argparse

if __package__:
    from . import config, gitlab_cmd, planfile
else:
    import config
    import gitlab_cmd
    import planfile


def _split_reason(
    settings: config.ProjectConfig, plan: gitlab_cmd.MergedPlan, package: dict,
) -> str:
    path = package.get("split_review")
    if path is None:
        return "분리 검토 기록 없음"
    raw = gitlab_cmd.merged_file(settings, plan.sha, path)
    if raw is None:
        return f"기록 파일 없음 {path}"
    version = package["split_version"]
    try:
        lines = raw.decode("utf-8").splitlines()
    except UnicodeError:
        lines = []
    prefix = "워크 패키지: "
    named = any(
        package["slug"] in [slug.strip() for slug in line[len(prefix):].split(",")]
        for line in lines if line.startswith(prefix)
    )
    if f"판 {version}" not in lines or not named:
        return f"기록에 판 {version}·slug 없음 {path}"
    return ""


def _open_items(plan: gitlab_cmd.MergedPlan, package: dict, kind: str) -> list[str]:
    targets = {package["slug"], package["milestone"]}
    return [
        row["id"] for row in plan.data.get("open", ())
        if row["kind"] == kind and (not row["rows"] or targets.intersection(row["rows"]))
    ]


def _package_conditions(
    settings: config.ProjectConfig, plan: gitlab_cmd.MergedPlan, package: dict | None,
) -> list[str | None]:
    if package is None:
        return ["계획 파일에 행 없음", None, None, None, None]
    decisions = _open_items(plan, package, "결정")
    unconfirmed = _open_items(plan, package, "확인")
    versions = [
        str(row["version"]) for row in plan.data["history"]
        if "split_version" in package and row["version"] > package["split_version"]
        and package["slug"] in row["changed"]
    ]
    return [
        "뺀 행" if "dropped" in package else "",
        _split_reason(settings, plan, package),
        f"열린 결정 {', '.join(decisions)}" if decisions else "",
        f"분리 뒤 바뀜 판 {', '.join(versions)}" if versions else "",
        f"미확인 {', '.join(unconfirmed)}" if unconfirmed else "",
    ]


def _gitlab_condition(
    state: gitlab_cmd.GitLabState, slug: str, package: dict | None, ledger_repo: str,
) -> str:
    # 같은 제목의 마일스톤이 여러 개면 어느 작업을 인계할지 확정할 수 없다. 첫 항목으로 추측하지 않는다.
    matches = state.milestones.get(slug, [])
    if len(matches) > 1:
        return f"같은 제목 {len(matches)}개"
    if not matches:
        return "GitLab 짝 없음"
    milestone = matches[0]
    if milestone.get("state") == "closed":
        return "닫힘"
    ledgers = state.ledgers.get(milestone["id"], [])
    if ledgers:
        return f"이미 당김 {ledger_repo}#{ledgers[0]['iid']}"
    if package is not None:
        old = gitlab_cmd.period(milestone, "start_date", "due_date")
        new = gitlab_cmd.period(package)
        if old != new:
            return f"GitLab 날짜 다름 {old} ≠ {new}"
    return ""


def _takeover(
    settings: config.ProjectConfig, plan: gitlab_cmd.MergedPlan,
    state: gitlab_cmd.GitLabState, slug: str,
) -> int:
    # CP-23: 받아 쓰기 조건 1~6과 L1 판정.
    package = planfile.indexed_rows(plan.data, "work_packages").get(slug)
    reasons = _package_conditions(settings, plan, package)
    repo = settings.ledger_project.rsplit("/", 1)[1]
    reasons.append(_gitlab_condition(state, slug, package, repo))
    failed = []
    for number, reason in enumerate(reasons, 1):
        if reason is None:
            print(f"조건 {number} 판정 안 함(행 없음)")
        elif reason:
            failed.append(str(number))
            print(f"조건 {number} 아니오 {reason}")
        else:
            print(f"조건 {number} 예")
    if failed:
        print(f"받아 쓰기: 아니오 (조건 {', '.join(failed)})")
        return 1
    print("받아 쓰기: 예 (L1 + 착수안 컨펌)")
    return 0


def run(argv: list[str], *, config_path: str | None = None) -> int:
    parser = argparse.ArgumentParser(prog="plan.py takeover")
    parser.add_argument("--config", default=config_path)
    parser.add_argument("slug")
    args = parser.parse_args(argv)
    settings = config.load(args.config)
    print(settings.group_header())
    try:
        plan = gitlab_cmd.read_merged_plan(settings)
        state = gitlab_cmd.read_state(settings)
    except gitlab_cmd.GitLabReadError as error:
        print(error)
        return 3
    return _takeover(settings, plan, state, args.slug)
