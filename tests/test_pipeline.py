"""End-to-end run on a tiny synthetic history: two collection dates, three role families."""

import gzip
import json
from pathlib import Path

import pandas as pd

from skillgap.pipeline import run

DESC = {
    "data_science": "Build models with Python, SQL and machine learning. Run A/B testing and causal inference. " * 4,
    "software": "Design distributed systems and backend APIs in Go on Kubernetes with AWS. " * 4,
    "robotics": "Develop motion planning and state estimation with Kalman filters in C++ and ROS 2. " * 4,
}
TITLE = {"data_science": "Data Scientist", "software": "Backend Engineer", "robotics": "Robotics Engineer"}


def _unique(text: str, tag: str) -> str:
    """Give every sentence posting-specific wording so boilerplate removal keeps it."""
    sents = [x.strip() for x in text.split(". ") if x.strip()]
    return " ".join(f"{x.rstrip('.')} for project {tag}-{j}." for j, x in enumerate(sents))


def _history(tmp: Path):
    shards, rows, seen = tmp / "new", [], []
    shards.mkdir()
    for fam in DESC:
        for i in range(12):
            hid = f"{fam}-{i}"
            first = "2026-01-01" if i < 8 else "2026-01-02"
            last = "2026-01-02" if i != 0 else "2026-01-01"          # one posting closes
            rows.append((first, {"id": hid, "history_id": hid, "title": TITLE[fam], "company": f"co{i % 4}",
                                 "location": "CA", "role_family": fam, "url": "", "first_seen": first,
                                 "description": _unique(DESC[fam], hid)}))
            seen.append({"id": hid, "source": "boards", "role_family": fam, "company": f"co{i % 4}",
                         "first_seen": first, "last_seen": last})
    for day in ("2026-01-01", "2026-01-02"):
        with gzip.open(shards / f"{day}-boards.jsonl.gz", "wt") as f:
            f.writelines(json.dumps(r) + "\n" for d, r in rows if d == day)
    pd.DataFrame(seen).to_csv(tmp / "seen.csv.gz", index=False)
    pd.DataFrame({"date": ["2026-01-01", "2026-01-02"], "source": "boards", "fetched": [24, 35], "new": [24, 12],
                  "still_open": [24, 35]}).to_csv(tmp / "counts.csv", index=False)
    cur = pd.DataFrame([
        ("MS Computational Data Science", "D1", "Stats", 4, "core", "Core", "", None, "Statistics and machine learning."),
        ("MS Computer Science", "C1", "Systems", 4, "core_choice", "Core: a", "", None, "Distributed systems."),
        ("MS Computer Science", "C2", "Theory", 4, "core_choice", "Core: a", "", None, "Algorithms."),
        ("MS Robotics", "R1", "Planning", 4, "core", "Core", "", None, "Motion planning and state estimation."),
    ], columns=["program", "course_code", "title", "credits", "requirement", "req_group", "cross_listed",
                "enrollment_2025_26", "description"])
    cur.to_csv(tmp / "cur.csv", index=False)
    return shards


def test_end_to_end(tmp_path: Path):
    shards = _history(tmp_path)
    out = tmp_path / "out"
    meta = run(out, shards=shards, seen_path=tmp_path / "seen.csv.gz", counts_path=tmp_path / "counts.csv",
               curriculum_path=tmp_path / "cur.csv", max_share=1.0, discover=False)
    assert meta["as_of"] == "2026-01-02"
    assert meta["n_analyzed"] == 33                       # 36 postings, 3 closed before the latest date
    assert meta["collection_dates"] == 2
    for f in ["report.md", "gap_scores_all_levels.csv", "readiness_by_role.csv", "category_rollup.csv",
              "skill_trends.csv", "surface_form_audit.csv", "summary.json", "curriculum_annotated.csv",
              "site/index.html"]:
        assert (out / f).exists(), f
    assert len(list((out / "figures").glob("*.png"))) == 11
    scores = pd.read_csv(out / "gap_scores_all_levels.csv")
    rob = scores[(scores.program == "MS Robotics")].set_index("skill")
    assert rob.loc["Motion planning", "quadrant"] == "well covered"
    ds = scores[(scores.program == "MS Computational Data Science")].set_index("skill")
    assert ds.loc["Experimentation and A/B testing", "quadrant"] == "critical gap"
    trends = pd.read_csv(out / "skill_trends.csv")
    assert set(trends.trend) == {"insufficient history"}   # one day of history is never called a trend


def test_report_has_original_sections(tmp_path):
    """The report keeps the sections a skill-gap report needs: headline, over-taught, recommendations, review queue."""
    import pandas as pd
    from skillgap import report
    scores = pd.DataFrame([
        {"program": "MS Robotics", "skill": "Embedded systems", "category": "Robotics and autonomy", "kind": "concept",
         "demand": 0.38, "exposure": 0.0, "gap": 0.38, "quadrant": "critical gap", "courses": ""},
        {"program": "MS Robotics", "skill": "Control systems", "category": "Robotics and autonomy", "kind": "concept",
         "demand": 0.26, "exposure": 0.2, "gap": 0.06, "quadrant": "critical gap", "courses": "EE 151, ME 121, ME 220"},
        {"program": "MS Robotics", "skill": "Kinematics and dynamics", "category": "Robotics and autonomy",
         "kind": "concept", "demand": 0.04, "exposure": 0.9, "gap": -0.86, "quadrant": "taught, low demand",
         "courses": "ME 220"}])
    lines = report.recommendations(scores, None, "MS Robotics")
    text = "\n".join(lines)
    assert "no course description covers Embedded systems" in text
    assert "EE 151 and ME 121 (+1 more)" in text
    assert "Kinematics and dynamics" in text
    ready = pd.DataFrame({"program": ["MS Robotics"], "readiness": [0.4]})
    assert "2 critical gaps" in report.headline(scores, ready, None, None)[0]
