"""End-to-end run: load -> clean -> extract -> score -> report."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from . import gap, report, site
from .clean import clean_postings
from .extract import SkillMatcher, discover_terms, surface_form_counts
from .io import CURRICULUM, HISTORY, ROOT, load_curriculum, load_postings, raw_dir

OUTPUTS = ROOT / "outputs"
# Extraction accuracy from the reviewed labeling sample (data/labels/2026-11-13-label-sheet.xlsx).
ACCURACY = {"precision": 0.915, "recall": 0.942, "n": 141}


def run(out_dir: Path = OUTPUTS, cfg: gap.GapConfig = gap.GapConfig(), max_share: float = 0.10,
        shards: Path | None = None, seen_path: Path = HISTORY / "seen.csv.gz",
        counts_path: Path = HISTORY / "daily_counts.csv", curriculum_path: Path = CURRICULUM,
        discover: bool = True) -> dict:
    out_dir = Path(out_dir)
    figs = out_dir / "figures"
    figs.mkdir(parents=True, exist_ok=True)
    matcher = SkillMatcher()

    # every posting ever collected, cleaned once (company cap applies over the full history)
    history = clean_postings(load_postings(open_only=False, shards=shards or raw_dir(), seen_path=seen_path),
                             max_share=max_share)
    kept = history[history.excluded == ""].copy()
    kept["skills"] = [matcher.skills_in(d) for d in kept.description]
    latest = history.last_seen.max()
    postings = history[history.last_seen == latest]
    analyzed = kept[kept.last_seen == latest].copy()

    cur = gap.curriculum_skills(load_curriculum(curriculum_path), matcher)
    scores_all = gap.score(analyzed, cur, early_career=False, cfg=cfg)
    scores_early = gap.score(analyzed, cur, early_career=True, cfg=cfg)
    ready_all, ready_early = gap.readiness(scores_all), gap.readiness(scores_early)
    ready_role = gap.readiness_by_role(analyzed, scores_all)
    counts = pd.read_csv(counts_path)
    dates = sorted(counts.loc[counts.source == "boards", "date"].unique())
    over_time = gap.demand_over_time(kept, dates)
    trends = gap.trend_table(over_time)

    # tables
    scores_all.to_csv(out_dir / "gap_scores_all_levels.csv", index=False)
    scores_early.to_csv(out_dir / "gap_scores_entry_mid.csv", index=False)
    ready_all.merge(ready_early, on="program", suffixes=("_all", "_entry_mid")).to_csv(
        out_dir / "readiness.csv", index=False)
    ready_role.to_csv(out_dir / "readiness_by_role.csv", index=False)
    role_gap_table = gap.role_gaps(analyzed, scores_all)
    role_gap_table.to_csv(out_dir / "role_gaps.csv", index=False)
    gap.role_demand(analyzed).to_csv(out_dir / "demand_by_role.csv", index=False)
    gap.category_rollup(scores_all).to_csv(out_dir / "category_rollup.csv", index=False)
    over_time.to_csv(out_dir / "demand_over_time.csv", index=False)
    trends.to_csv(out_dir / "skill_trends.csv", index=False)
    surface_form_counts(analyzed.description.tolist(), matcher).to_csv(out_dir / "surface_form_audit.csv", index=False)
    queue_df = None
    if discover:
        queue = []
        for fam, g in analyzed.groupby("role_family"):
            queue += [{"role_family": fam, "term": t, "tfidf_weight": w}
                      for t, w in discover_terms(g.description.tolist(), matcher, top=40, min_df=0.03)]
        queue_df = pd.DataFrame(queue)
        queue_df.to_csv(out_dir / "taxonomy_review_queue.csv", index=False)
    cols = ["first_seen", "role_family", "role", "level", "company", "title", "location", "url"]
    export = analyzed[cols].copy()
    export["skills"] = analyzed.skills.map(lambda x: "; ".join(sorted(x)))
    export.sort_values(["first_seen", "company"], ascending=[False, True]).to_csv(
        out_dir / "analyzed_postings.csv", index=False)
    cur_out = cur.drop(columns="skills").assign(skills=cur.skills.map(lambda x: "; ".join(sorted(x))))
    cur_out.to_csv(out_dir / "curriculum_annotated.csv", index=False)
    (postings.excluded.replace("", "analyzed").groupby(postings.role_family).value_counts()
     .rename("postings").reset_index().to_csv(out_dir / "cleaning_summary.csv", index=False))

    # charts
    for prog, short in report.SHORT.items():
        report.gap_dumbbell(scores_all, prog, figs / f"gaps_{short.split()[-1].lower()}.png")
    report.quadrant_grid(scores_all, figs / "quadrants.png", cfg.high_demand, cfg.well_taught)
    report.readiness_bars(ready_all, ready_early, figs / "readiness.png")
    report.readiness_role_bars(ready_role, figs / "readiness_by_role.png")
    report.role_mix(analyzed, figs / "roles.png")
    report.demand_only_bars(scores_all, figs / "tools_demand.png")
    report.category_heatmap(analyzed, figs / "category_heatmap.png")
    report.trend_lines(over_time, figs / "trends.png")
    report.postings_over_time(counts, figs / "postings_over_time.png")

    fam = analyzed.role_family.value_counts()
    meta = {"as_of": latest, "n_open": int(len(postings)), "n_analyzed": int(len(analyzed)),
            "n_ds": int(fam.get("data_science", 0)), "n_sw": int(fam.get("software", 0)),
            "n_rob": int(fam.get("robotics", 0)), "n_companies": int(analyzed.company.nunique()),
            "n_courses": int(cur.course_code.nunique()), "collection_dates": len(dates),
            "history_postings": int(len(kept)), "trend_span_days": int(trends.span_days.iloc[0]) if len(trends) else 0}
    report.write_markdown(out_dir / "report.md", scores_all, scores_early, ready_all, ready_early, meta,
                          ready_role=ready_role, trends=trends, queue=queue_df)
    summary = {**meta,
               "readiness": {r.program: {"all_levels": round(r.readiness_all, 4), "entry_mid": round(r.readiness_early, 4)}
                             for r in ready_all.merge(ready_early, on="program", suffixes=("_all", "_early")).itertuples()},
               "critical_gaps": {p: g[g.quadrant == "critical gap"].skill.head(10).tolist()
                                 for p, g in scores_all.groupby("program")}}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    site.build(out_dir, scores_all, scores_early, ready_all, ready_early, ready_role, role_gap_table, export,
               over_time, trends, counts, meta, accuracy=ACCURACY)
    return meta
