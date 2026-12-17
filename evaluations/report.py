"""Build a reviewable snapshot and chart from completed local checkpoints."""

from pathlib import Path

from evaluations.run import CASES, RESULTS, read, write

LABELS = ("baseline", "style")
HERE = Path(__file__).parent


def snapshot() -> list[dict]:
    rows = []
    for case in CASES:
        verdicts = read(RESULTS / f"{case.name}-judge.json")
        for label in LABELS:
            row = read(RESULTS / f"{case.name}-{label}.json")
            if row["inputs"] != case.inputs or row["expected"] != case.expected_output:
                raise ValueError("Checkpoint belongs to a different case version")
            verdict = verdicts[label]
            row["judge"] = verdict
            row["fields_pass"] = row["assertions"]["ExpectedFields"]
            row["description_pass"] = verdict["grounded"] and verdict["usable"]
            row["both_pass"] = row["fields_pass"] and row["description_pass"]
            rows.append(row)
    if len({r["model"] for r in rows}) != 1:
        raise ValueError("Mixed model versions")
    return rows


def chart(rows: list[dict]) -> str:
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 320">',
        '<rect width="620" height="320" fill="#f8fafc"/>',
        '<g font-family="sans-serif" fill="#132c41" font-size="15">',
        '<text x="20" y="30" font-weight="bold">EventFlow · Cases passing each check</text>',
    ]
    for i, metric in enumerate(("fields", "description", "both")):
        for j, label in enumerate(LABELS):
            group = [r for r in rows if r["condition"] == label]
            count = sum(r[metric + "_pass"] for r in group)
            y = 65 + 88 * i + 30 * j
            color = ("#234876", "#007b72")[j]
            width = 330 * count / len(group)
            parts.extend(
                [
                    f'<text x="20" y="{y}">{metric.title()} · {label}</text>',
                    f'<rect x="190" y="{y - 15}" width="{width}" height="18" fill="{color}"/>',
                    f'<text x="538" y="{y}">{count} / {len(group)}</text>',
                ]
            )
    return "\n".join(parts + ["</g></svg>"])


if __name__ == "__main__":
    rows = snapshot()
    write(HERE / "v1.json", rows)
    (HERE / "v1.svg").write_text(chart(rows), encoding="utf8")
    for row in rows:
        if not row["both_pass"]:
            print(row["name"], row["condition"], row["misses"], row["judge"])
