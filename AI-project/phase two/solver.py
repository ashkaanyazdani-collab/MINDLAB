"""PRISM reference search. No model calls, test outputs or puzzle IDs in search."""

from collections import Counter, deque
from itertools import product
from time import perf_counter_ns


def turn(a):
    return [list(row) for row in zip(*a[::-1])]


def mirror(a):
    return [row[::-1] for row in a]


def fall(a):
    columns = []
    for col in zip(*a):
        items = [n for n in col if n]
        columns.append([0] * (len(col) - len(items)) + items)
    return list(map(list, zip(*columns)))


def crop(a):
    points = [(y, x) for y, row in enumerate(a) for x, v in enumerate(row) if v]
    if not points:
        return [[0]]
    ys, xs = zip(*points)
    return [r[min(xs) : max(xs) + 1] for r in a[min(ys) : max(ys) + 1]]


def regions(a, empty):
    # Four-way connectivity. Foreground regions are monochrome.
    used = set()
    for y, row in enumerate(a):
        for x, v in enumerate(row):
            if (v == 0) != empty or (y, x) in used:
                continue
            q = deque([(y, x)])
            used.add((y, x))
            region = []
            while q:
                r, c = q.popleft()
                region.append((r, c))
                for i, j in [(r + 1, c), (r - 1, c), (r, c - 1), (r, c + 1)]:
                    if (
                        0 <= i < len(a)
                        and 0 <= j < len(row)
                        and a[i][j] == v
                        and (i, j) not in used
                    ):
                        used.add((i, j))
                        q.append((i, j))
            yield region


def largest(a):
    mask = set(max(regions(a, False), key=len, default=[]))
    return [
        [v if (y, x) in mask else 0 for x, v in enumerate(row)]
        for y, row in enumerate(a)
    ]


def fill(a, color=None):
    b = [r[:] for r in a]
    if color is None:
        counts = Counter(v for row in a for v in row if v)
        color = counts.most_common(1)[0][0] if counts else 1
    for part in regions(a, True):
        if all(0 < y < len(a) - 1 and 0 < x < len(a[0]) - 1 for y, x in part):
            for y, x in part:
                b[y][x] = color
    return b


def connect(a):
    b = [r[:] for r in a]
    for row in b:
        for c in sorted(set(row) - {0}):
            left, right = row.index(c), len(row) - row[::-1].index(c)
            for x in range(left, right):
                if not row[x]:
                    row[x] = c
    return b


def frequency(a):
    return [[min(9, sum(bool(n) for n in row)) if v else 0 for v in row] for row in a]


def slide(a):
    return [[0] * r.count(0) + [v for v in r if v] for r in a]


RULES = {
    "Identity": lambda a: a,
    "Mirror left-right": mirror,
    "Mirror up-down": lambda a: a[::-1],
    "Rotate 90": turn,
    "Rotate 180": lambda a: turn(turn(a)),
    "Rotate 270": lambda a: turn(turn(turn(a))),
    "Transpose": lambda a: list(map(list, zip(*a))),
    "Gravity": fall,
    "Slide right": slide,
    "Crop": crop,
    "Largest object": largest,
    "Fill holes": fill,
    "Join rows": connect,
    "Count per row": frequency,
    "Binary mask": lambda a: [[int(bool(v)) for v in r] for r in a],
    "Duplicate across": lambda a: [r + r for r in a],
    "Duplicate down": lambda a: a + a,
}


def infer_colors(examples):
    """Fit one simultaneous palette change or an enclosure fill from visible pairs.

    Shape must stay fixed. A palette rule preserves the zero mask, while a fill
    leaves every original foreground cell unchanged. Neither reads the test grid.
    """
    palette = {}
    fill_values = set()
    for pair in examples:
        a, b = pair["input"], pair["output"]
        if len(a) != len(b) or len(a[0]) != len(b[0]):
            return {}
        for src, dst in zip(a, b):
            for old, new in zip(src, dst):
                if old == 0:
                    if new:
                        fill_values.add(new)
                elif new == 0 or palette.setdefault(old, new) != new:
                    return {}

    changes = {a: b for a, b in sorted(palette.items()) if a != b}
    if changes and not fill_values:
        label = "Recolor " + ", ".join(f"{a} to {b}" for a, b in changes.items())

        def recolor(grid):
            # Simultaneous substitution supports swaps and leaves unseen colors alone.
            return [[changes.get(v, v) for v in row] for row in grid]

        return {label: recolor}
    if len(fill_values) == 1 and not changes:
        color = next(iter(fill_values))
        # Verify the full interior mask. Filling exterior space is not supported.
        if all(fill(p["input"], color) == p["output"] for p in examples):
            return {f"Fill holes with {color}": lambda grid: fill(grid, color)}
    return {}


def rules_for(examples, enhanced=True):
    return RULES | infer_colors(examples) if enhanced else RULES


def programs(rules=RULES):
    for length in (1, 2):
        yield from product(sorted(rules), repeat=length)


def apply(grid, chain, rules=RULES):
    for name in chain:
        grid = rules[name](grid)
    return grid


def search(examples, test_input, rules=None):
    if rules is None:
        rules = rules_for(examples)
    matches = []
    for chain in programs(rules):
        if all(apply(e["input"], chain, rules) == e["output"] for e in examples):
            matches.append(
                {
                    "rule": " → ".join(chain),
                    "prediction": apply(test_input, chain, rules),
                }
            )
    return matches


def solve(examples, test_input, *, enhanced=True):
    t = perf_counter_ns()
    frames = []
    for n in range(1, len(examples) + 1):
        visible = examples[:n]
        rules = rules_for(visible, enhanced)
        found = search(visible, test_input, rules)
        distinct = len({str(m["prediction"]) for m in found})
        frames.append(
            dict(
                seen=n,
                matches=found,
                distinct=distinct,
                programs=len(rules) * (len(rules) + 1),
                inferred=sorted(rules.keys() - RULES.keys()),
            )
        )
        if distinct == 1:
            break
    ms = round((perf_counter_ns() - t) / 1e6, 4)
    return dict(
        solver="adaptive-v2" if enhanced else "fixed-v1",
        examples=n,
        elapsed_ms=ms,
        answer=found[0]["prediction"] if found else None,
        frames=frames,
    )
