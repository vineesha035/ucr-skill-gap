"""Gap scoring: market demand for each skill vs the chance a program's graduate studied it.

demand(skill, family)   share of analyzed postings in the role family that mention the skill
                        (optionally restricted to entry and mid level postings)
exposure(skill, prog)   probability a typical student takes at least one course whose catalog
                        description covers the skill:  1 - prod(1 - p_course)
                        p_course by requirement type:
                          core, capstone   1.0
                          core_choice      1 / number of courses in that choice group
                          elective         elective slots / size of the program's elective pool
                          elective_open    same pool rule (broad pools have many courses, so p is small)
gap = demand - exposure (positive = market asks for it more than the program reliably teaches it)

Only concept skills get a gap. Tools (languages, frameworks, products) and practices (debugging,
code review, testing) are reported as demand only, because catalog descriptions name concepts,
not the tools used or the practices built through project work.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from .extract import SkillMatcher
from .taxonomy import SKILLS, kind

PROGRAM_FAMILY = {
    "MS Computational Data Science": "data_science",
    "MS Computer Science": "software",
    "MS Robotics": "robotics",
}
# Elective courses a student takes, from the 2025-26 catalog requirements.
ELECTIVE_SLOTS = {
    "MS Computational Data Science": 6,     # six electives from Lists A/B
    "MS Computer Science": 10,              # 2 breadth + 32 elective units (8 courses)
    "MS Robotics": 5,                       # 3 focus-area courses + 2 electives
}
EARLY_CAREER = {"entry", "mid"}


@dataclass(frozen=True)
class GapConfig:
    high_demand: float = 0.10        # skill in >= 10% of the family's postings
    well_taught: float = 0.50        # graduate has >= 50% chance of a course covering it


def course_probabilities(cur: pd.DataFrame) -> pd.Series:
    p = pd.Series(0.0, index=cur.index)
    for prog, g in cur.groupby("program"):
        p[g.index[g.requirement.isin(["core", "capstone"])]] = 1.0
        choice = g[g.requirement == "core_choice"]
        p[choice.index] = 1.0 / choice.groupby("req_group")["course_code"].transform("count")
        pool = g[g.requirement.isin(["elective", "elective_open"])]
        if len(pool):
            p[pool.index] = min(1.0, ELECTIVE_SLOTS[prog] / len(pool))
    return p


def curriculum_skills(cur: pd.DataFrame, matcher: SkillMatcher | None = None) -> pd.DataFrame:
    matcher = matcher or SkillMatcher()
    cur = cur.copy()
    cur["skills"] = [matcher.skills_in(f"{t}. {d}") for t, d in zip(cur.title, cur.description)]
    cur["p_take"] = course_probabilities(cur)
    return cur


def exposure(cur: pd.DataFrame) -> pd.DataFrame:
    """program x skill table of the probability a student meets the skill in coursework."""
    rows = []
    for prog, g in cur.groupby("program"):
        for s in SKILLS:
            covering = g[g.skills.map(lambda x: s.name in x)]
            miss = (1 - covering.p_take).prod() if len(covering) else 1.0
            rows.append({"program": prog, "skill": s.name, "exposure": 1 - miss,
                         "courses": ", ".join(covering.course_code)})
    return pd.DataFrame(rows)


def demand(postings: pd.DataFrame, early_career: bool = False) -> pd.DataFrame:
    """family x skill table of the share of postings that mention the skill."""
    df = postings[postings.level.isin(EARLY_CAREER)] if early_career else postings
    rows: list[dict] = []
    for fam, g in df.groupby("role_family"):
        n = len(g)
        for s in SKILLS:
            rows.append({"role_family": fam, "skill": s.name, "category": s.category,
                         "kind": kind(s),
                         "demand": g.skills.map(lambda x: s.name in x).sum() / n, "n_postings": n})
    return pd.DataFrame(rows, columns=["role_family", "skill", "category", "kind", "demand", "n_postings"])


def quadrant(row, cfg: GapConfig) -> str:
    if row.kind != "concept":
        return f"{row.kind} (demand only)"
    hi_d, hi_e = row.demand >= cfg.high_demand, row.exposure >= cfg.well_taught
    if hi_d and not hi_e:
        return "critical gap" if row.demand > row.exposure else "partially covered"
    if hi_d and hi_e:
        return "well covered"
    if not hi_d and hi_e:
        return "taught, low demand"
    return "low priority"


def score(postings: pd.DataFrame, cur: pd.DataFrame, early_career: bool = False,
          cfg: GapConfig = GapConfig()) -> pd.DataFrame:
    """One row per program x skill with demand, exposure, gap, quadrant, and covering courses."""
    d = demand(postings, early_career)
    e = exposure(cur)
    e["role_family"] = e.program.map(PROGRAM_FAMILY)
    out = e.merge(d, on=["role_family", "skill"])
    out["gap"] = out.demand - out.exposure
    out["quadrant"] = out.apply(quadrant, axis=1, cfg=cfg)
    return out.sort_values(["program", "gap"], ascending=[True, False]).reset_index(drop=True)


def readiness(scores: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    """Demand-weighted coverage of each program's top-N most demanded concept skills."""
    rows = []
    for prog, g in scores[scores.kind == "concept"].groupby("program"):
        top = g.nlargest(top_n, "demand")
        rows.append({"program": prog, "readiness": (top.demand * top.exposure).sum() / top.demand.sum(),
                     "top_skills_considered": top_n})
    return pd.DataFrame(rows)


def category_rollup(scores: pd.DataFrame) -> pd.DataFrame:
    """Per program and skill category: mean demand, mean exposure, count of critical gaps."""
    c = scores[scores.kind == "concept"]
    g = c.groupby(["program", "category"]).agg(
        skills=("skill", "count"), avg_demand=("demand", "mean"), avg_exposure=("exposure", "mean"),
        critical_gaps=("quadrant", lambda q: int((q == "critical gap").sum())),
        taught_low_demand=("quadrant", lambda q: int((q == "taught, low demand").sum())),
    ).reset_index()
    g["avg_gap"] = g.avg_demand - g.avg_exposure
    return g.sort_values(["program", "avg_gap"], ascending=[True, False]).reset_index(drop=True)


def role_demand(postings: pd.DataFrame) -> pd.DataFrame:
    """Share of each job role's postings that mention each skill."""
    rows = []
    for (fam, role), g in postings.groupby(["role_family", "role"]):
        for s in SKILLS:
            rows.append({"role_family": fam, "role": role, "skill": s.name, "kind": kind(s),
                         "demand": g.skills.map(lambda x: s.name in x).mean(), "n_postings": len(g)})
    return pd.DataFrame(rows)


def role_gaps(postings: pd.DataFrame, scores: pd.DataFrame, top_k: int = 5) -> pd.DataFrame:
    """For each role, the top_k concept skills its postings want most beyond what its program teaches."""
    rd = role_demand(postings)
    rd = rd[rd.kind == "concept"]
    exp = scores[["program", "role_family", "skill", "exposure", "courses"]]
    m = rd.merge(exp, on=["role_family", "skill"])
    m["role_gap"] = m.demand - m.exposure
    m = m[(m.role_gap > 0) & (m.demand >= 0.10)]
    return (m.sort_values(["role_family", "role", "role_gap"], ascending=[True, True, False])
            .groupby(["role_family", "role"]).head(top_k).reset_index(drop=True))


def readiness_by_role(postings: pd.DataFrame, scores: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    """Readiness index computed separately for each job role within its program."""
    rd = role_demand(postings)
    rd = rd[rd.kind == "concept"]
    exp = scores[["program", "role_family", "skill", "exposure"]]
    m = rd.merge(exp, on=["role_family", "skill"])
    rows = []
    for (prog, role), g in m.groupby(["program", "role"]):
        top = g.nlargest(top_n, "demand")
        if top.demand.sum() == 0:
            continue
        rows.append({"program": prog, "role": role, "n_postings": int(g.n_postings.iloc[0]),
                     "readiness": (top.demand * top.exposure).sum() / top.demand.sum()})
    return pd.DataFrame(rows).sort_values(["program", "readiness"]).reset_index(drop=True)


def demand_over_time(postings: pd.DataFrame, dates: list[str]) -> pd.DataFrame:
    """Skill demand among postings open on each collection date.

    A posting counts as open on date d if first_seen <= d <= last_seen.
    """
    rows = []
    for d in sorted(dates):
        open_d = postings[(postings.first_seen <= d) & (postings.last_seen >= d)]
        for fam, g in open_d.groupby("role_family"):
            for s in SKILLS:
                rows.append({"date": d, "role_family": fam, "skill": s.name, "kind": kind(s),
                             "demand": g.skills.map(lambda x: s.name in x).mean(), "n_postings": len(g)})
    return pd.DataFrame(rows)


def _two_proportion_p(p1: float, n1: int, p2: float, n2: int) -> float:
    """Two-sided p-value of a two-proportion z-test (pooled)."""
    import math
    if n1 == 0 or n2 == 0:
        return 1.0
    pooled = (p1 * n1 + p2 * n2) / (n1 + n2)
    se = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    if se == 0:
        return 1.0
    z = (p2 - p1) / se
    return math.erfc(abs(z) / math.sqrt(2))


def _benjamini_hochberg(p: pd.Series) -> pd.Series:
    """False-discovery-rate adjusted p-values (q-values)."""
    n = len(p)
    order = p.sort_values().index
    ranked = p.loc[order] * n / pd.Series(range(1, n + 1), index=order)
    q = ranked[::-1].cummin()[::-1].clip(upper=1.0)
    return q.reindex(p.index)


def trend_table(over_time: pd.DataFrame, min_days: int = 14, min_change: float = 0.03,
                alpha: float = 0.05) -> pd.DataFrame:
    """First vs latest collection date per family and skill, with emerging / declining flags.

    A skill is flagged only when all three hold:
      * the history spans at least min_days
      * demand moved by at least min_change (3 percentage points by default)
      * the move is statistically significant: two-proportion z-test, with Benjamini-Hochberg
      correction across every skill and family tested (q < alpha), because testing ~400
      combinations at p < 0.05 would produce ~20 "trends" from chance alone
    This keeps small samples (robotics has ~300 postings) and low bases (5% -> 7%) from being
    reported as trends.
    """
    if over_time.empty:
        return over_time
    first, last = over_time.date.min(), over_time.date.max()
    span = (pd.Timestamp(last) - pd.Timestamp(first)).days
    key = ["role_family", "skill"]
    a = over_time[over_time.date == first].set_index(key)[["demand", "n_postings"]].add_suffix("_first")
    b = over_time[over_time.date == last].set_index(key)[["demand", "n_postings"]].add_suffix("_last")
    t = a.join(b, how="outer").fillna(0).reset_index().rename(
        columns={"n_postings_first": "n_first", "n_postings_last": "n_last"})
    t["change"] = t.demand_last - t.demand_first
    t["growth"] = t.change / t.demand_first.where(t.demand_first > 0)
    t["p_value"] = [_two_proportion_p(r.demand_first, int(r.n_first), r.demand_last, int(r.n_last))
                    for r in t.itertuples()]
    t["q_value"] = _benjamini_hochberg(t.p_value)
    t["trend"] = "insufficient history"
    if span >= min_days:
        sig = (t.q_value < alpha) & (t.change.abs() >= min_change)
        t["trend"] = "stable"
        t.loc[sig & (t.change > 0), "trend"] = "emerging"
        t.loc[sig & (t.change < 0), "trend"] = "declining"
    t["first_date"], t["last_date"], t["span_days"] = first, last, span
    return t.sort_values("change", ascending=False).reset_index(drop=True)
