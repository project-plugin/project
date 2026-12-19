"""화면 단위 상한과 결정적 쌍 조합."""
from __future__ import annotations

from itertools import combinations, product
from math import prod

from scenario import Screen

# CP-26: 화면 전체의 전수·쌍 전부 상한.
LIMIT = 64


class LimitExceeded(ValueError):
    pass


def extend_pairs(rows: list[tuple[int, ...]], size: int, sizes: list[int]) -> None:
    """기존 행을 최대한 재사용하고, 아직 없는 짝마다 행을 보충한다."""
    missing = {(axis, old, new) for axis, width in enumerate(sizes)
               for old in range(width) for new in range(size)}
    # Seed rows form a grid. Try cyclic assignments before adding rows.
    for stride in range(1, sizes[0] + 1):
        values = [(row[0] // stride + row[1]) % size for row in rows]
        covered = {(axis, old, value) for row, value in zip(rows, values)
                   for axis, old in enumerate(row)}
        if missing <= covered:
            rows[:] = [(*row, value) for row, value in zip(rows, values)]
            return
    for index, row in enumerate(rows):
        value = max(range(size), key=lambda v: sum((axis, old, v) in missing for axis, old in enumerate(row)))
        rows[index] = (*row, value)
        missing.difference_update((axis, old, value) for axis, old in enumerate(row))
    while missing:
        axis, old, value = min(missing)
        row = tuple(old if i == axis else next((v for v in range(width) if (i, v, value) in missing), 0)
                    for i, width in enumerate(sizes))
        rows.append((*row, value))
        missing.difference_update((i, v, value) for i, v in enumerate(row))


def pairwise(sizes: list[int], limit: int) -> list[tuple[int, ...]]:
    order = sorted(range(len(sizes)), key=lambda axis: -sizes[axis])
    ordered = [sizes[axis] for axis in order]
    # 값이 가장 많은 두 축의 모든 쌍은 반드시 필요하다. 이 수만으로도 한도를 넘으면 조합을 만들기 전에 멈춘다.
    seed = ordered[:2]
    if prod(seed) > limit:
        raise LimitExceeded(f"이 도구가 고른 쌍 전부 {prod(seed)}개 > 상한 {limit} — 사용자 결정 필요")
    rows = list(product(*(range(size) for size in seed)))
    for index, size in enumerate(ordered[2:], start=2):
        extend_pairs(rows, size, ordered[:index])
        if len(rows) > limit:
            raise LimitExceeded(f"이 도구가 고른 쌍 전부 {len(rows)}개 > 상한 {limit} — 사용자 결정 필요")
    inverse = [order.index(axis) for axis in range(len(sizes))]
    return sorted(tuple(row[index] for index in inverse) for row in rows)


def plan(group: dict[str, Screen], limit: int) -> dict[str, tuple[list[tuple[str, ...]], str]]:
    sizes = {name: [len(values) for values in screen.axes.values()] for name, screen in group.items()}
    total = sum(prod(widths) for widths in sizes.values())
    plans = {}
    for index, (name, screen) in enumerate(group.items()):
        widths = sizes[name]
        full = prod(widths)
        use_pairs = full > limit or (total > limit and index > 0)
        if use_pairs:
            positions = pairwise(widths, limit)
            full_count = full if full > limit else total
            summary = f"쌍 전부 {len(positions)}개 (전수 {full_count}개 > 상한 {limit})"
        else:
            positions = product(*(range(width) for width in widths))
            summary = f"전수 {full}개"
        values = [tuple(axis) for axis in screen.axes.values()]
        rows = [tuple(axis[value] for axis, value in zip(values, row)) for row in positions]
        plans[name] = rows, summary
    count = sum(len(rows) for rows, _ in plans.values())
    if count > limit:
        raise LimitExceeded(f"화면 합계 {count}개 > 상한 {limit} — 사용자 결정 필요")
    return plans


def combo_text(screen: Screen, rows: list[tuple[str, ...]], summary: str) -> str:
    lines = ["\t".join([str(number), *(f"{axis}={value}" for axis, value in zip(screen.axes, row))])
             for number, row in enumerate(rows, 1)]
    return "\n".join([*lines, summary]) + "\n"
