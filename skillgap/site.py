"""Static dashboard: one self-contained HTML page written to outputs/site/index.html.

No server is needed, so it can be hosted on Vercel (or any static host) and loads instantly.
The data is embedded as JSON and the charts are drawn in the browser with Vega-Lite.
The daily GitHub Actions run rebuilds this page, and the host redeploys on each commit.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pandas as pd

from .report import FAMILY, SHORT

REPO = "https://github.com/vineesha035/ucr-skill-gap"
STATIC = Path(__file__).resolve().parent / "static"


def _records(df: pd.DataFrame, cols: list[str], digits: int = 4) -> list[dict]:
    out = df[cols].copy()
    for c in out.select_dtypes("float").columns:
        out[c] = out[c].round(digits)
    return json.loads(out.to_json(orient="records"))


def build(out_dir: Path, scores_all: pd.DataFrame, scores_early: pd.DataFrame, ready_all: pd.DataFrame,
          ready_early: pd.DataFrame, ready_role: pd.DataFrame, role_gaps: pd.DataFrame,
          postings: pd.DataFrame, over_time: pd.DataFrame, trends: pd.DataFrame, counts: pd.DataFrame,
          meta: dict, accuracy: dict | None = None) -> Path:
    site = Path(out_dir) / "site"
    site.mkdir(parents=True, exist_ok=True)
    score_cols = ["program", "role_family", "skill", "category", "kind", "demand", "exposure", "gap", "quadrant",
                  "courses"]
    ready = ready_all.merge(ready_early, on="program", suffixes=("_all", "_early"))
    concept_ot = over_time[over_time.kind == "concept"]
    top_skills = set()
    for fam, g in concept_ot[concept_ot.date == concept_ot.date.max()].groupby("role_family"):
        top_skills |= set(g.nlargest(6, "demand").skill)
    post = postings.copy()
    post["skills"] = post["skills"].fillna("").map(lambda x: "; ".join(x.split("; ")[:12]))
    post["url"] = post["url"].fillna("").str.replace(r"[?&](gh_src|utm_[a-z]+|source|lever-source)=[^&]*", "", regex=True)
    data = {
        "meta": meta,
        "programs": {p: {"short": s, "family": FAMILY_KEY[p]} for p, s in SHORT.items()},
        "families": FAMILY,
        "scores_all": _records(scores_all, score_cols),
        "scores_early": _records(scores_early, score_cols),
        "ready": _records(ready, ["program", "readiness_all", "readiness_early"]),
        "ready_role": _records(ready_role, ["program", "role", "n_postings", "readiness"]),
        "role_gaps": _records(role_gaps, ["program", "role", "skill", "demand", "exposure", "role_gap", "courses"]),
        "over_time": _records(concept_ot[concept_ot.skill.isin(top_skills)],
                              ["date", "role_family", "skill", "kind", "demand"], digits=3),
        "top_skills": sorted(top_skills),
        "trends": _records(trends, ["role_family", "skill", "demand_first", "demand_last", "change", "q_value",
                                    "trend"]) if len(trends) else [],
        "counts": _records(counts[counts.source == "boards"], ["date", "still_open", "new"]),
        "postings": _records(post, ["first_seen", "role_family", "role", "level", "company", "title", "location",
                                    "url", "skills"]),
        "accuracy": accuracy or {},
        "repo": REPO,
    }
    vendor = site / "vendor"
    vendor.mkdir(exist_ok=True)
    for f in STATIC.glob("*"):           # Vega, Vega-Lite, Vega-Embed (BSD-3) bundled: no CDN dependency
        shutil.copy2(f, vendor / f.name)
    html = TEMPLATE.replace("__DATA__", json.dumps(data, separators=(",", ":")).replace("</", "<\\/"))
    path = site / "index.html"
    path.write_text(html, encoding="utf-8")
    return path


FAMILY_KEY = {"MS Computational Data Science": "data_science", "MS Computer Science": "software",
              "MS Robotics": "robotics"}

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>UCR Skill Gap: do UCR's M.S. programs teach what employers hire for?</title>
<meta name="description" content="Daily-updated analysis of real job postings against UC Riverside M.S. curricula in Computational Data Science, Computer Science, and Robotics.">
<script src="vendor/vega.min.js"></script>
<script src="vendor/vega-lite.min.js"></script>
<script src="vendor/vega-embed.min.js"></script>
<style>
  :root { --ink:#0b0b0b; --ink2:#52514e; --muted:#8a8984; --line:#e6e5e1; --surface:#fcfcfb; --card:#ffffff;
          --blue:#2a78d6; --orange:#eb6834; --aqua:#1baf7a; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--surface); color:var(--ink); font: 15px/1.5 -apple-system, BlinkMacSystemFont,
         "Segoe UI", Inter, Roboto, Helvetica, Arial, sans-serif; }
  header { padding: 40px 24px 8px; max-width: 1180px; margin: 0 auto; }
  h1 { font-size: 30px; line-height: 1.2; margin: 0 0 8px; letter-spacing: -0.01em; }
  h2 { font-size: 19px; margin: 0 0 4px; }
  .sub { color: var(--ink2); margin: 0 0 4px; max-width: 760px; }
  .meta { color: var(--muted); font-size: 13px; }
  .meta a { color: var(--blue); }
  main { max-width: 1180px; margin: 0 auto; padding: 8px 24px 60px; }
  .controls { position: sticky; top: 0; z-index: 5; background: var(--surface); padding: 12px 0;
              display: flex; gap: 16px; flex-wrap: wrap; align-items: center; border-bottom: 1px solid var(--line); }
  .seg { display: inline-flex; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; background: var(--card); }
  .seg button { border: 0; background: transparent; padding: 8px 14px; font: inherit; color: var(--ink2); cursor: pointer; }
  .seg button + button { border-left: 1px solid var(--line); }
  .seg button.on { background: var(--ink); color: #fff; }
  .tiles { display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 12px; margin: 20px 0; }
  .tile { background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; }
  .tile .k { color: var(--ink2); font-size: 13px; }
  .tile .v { font-size: 28px; font-weight: 650; margin-top: 2px; }
  .card { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 20px; margin: 16px 0; }
  .card p.note { color: var(--ink2); font-size: 13px; margin: 4px 0 12px; }
  .grid2 { display: grid; grid-template-columns: 3fr 2fr; gap: 16px; }
  table { width: 100%; border-collapse: collapse; font-size: 14px; }
  th { text-align: left; color: var(--ink2); font-weight: 600; border-bottom: 1px solid var(--line); padding: 6px 8px; }
  td { border-bottom: 1px solid var(--line); padding: 6px 8px; vertical-align: top; }
  td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
  .bar { position: relative; height: 8px; background: #eef4fc; border-radius: 4px; min-width: 80px; margin-top: 7px; }
  .bar > span { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 4px; }
  .filters { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 10px; }
  input[type=search], select { font: inherit; padding: 8px 10px; border: 1px solid var(--line); border-radius: 8px; background: #fff; }
  input[type=search] { flex: 1; min-width: 220px; }
  .muted { color: var(--muted); }
  a { color: var(--blue); }
  .pill { display: inline-block; font-size: 12px; padding: 1px 8px; border-radius: 999px; background: #f1f0ec; color: var(--ink2); }
  .vega-embed { display: block !important; width: 100%; }
  .vega-embed summary { display: none; }
  footer { color: var(--muted); font-size: 13px; max-width: 1180px; margin: 0 auto; padding: 0 24px 40px; }
  @media (max-width: 860px) { .grid2 { grid-template-columns: 1fr; } .tiles { grid-template-columns: repeat(2, 1fr); } }
</style>
</head>
<body>
<header>
  <h1>Do UC Riverside's M.S. programs teach what employers hire for?</h1>
  <p class="sub">Real job postings are collected every day from company career boards, their skills are extracted,
  and each skill is compared with what a typical graduate of three UCR M.S. programs studied.</p>
  <div class="meta" id="meta"></div>
</header>
<main>
  <div class="controls">
    <div class="seg" id="progSeg"></div>
    <div class="seg" id="levelSeg">
      <button data-v="all" class="on">All levels</button><button data-v="early">Entry and mid level</button>
    </div>
  </div>

  <div class="tiles" id="tiles"></div>

  <div class="grid2">
    <section class="card">
      <h2>Market demand vs curriculum exposure</h2>
      <p class="note">Each dot is a concept skill. Demand is the share of postings that mention it. Exposure is the
      chance a graduate took at least one course whose catalog description covers it. Hover for covering courses.</p>
      <div id="scatter"></div>
    </section>
    <section class="card">
      <h2>Critical gaps</h2>
      <p class="note">Concepts in at least 10% of postings that fewer than half of graduates are likely to have studied.</p>
      <div id="gaps"></div>
      <p class="note" id="overTaught" style="margin-top:12px"></p>
    </section>
  </div>

  <div class="grid2">
    <section class="card">
      <h2>Readiness by job role</h2>
      <p class="note">Demand-weighted coverage of each role's 20 most requested concept skills.</p>
      <div id="roles"></div>
    </section>
    <section class="card">
      <h2>Biggest gaps for a role</h2>
      <p class="note"><select id="roleSel"></select></p>
      <div id="roleGaps"></div>
    </section>
  </div>

  <section class="card">
    <h2>Tools and practices employers ask for</h2>
    <p class="note">Reported as demand only. Catalog descriptions name concepts, not the tools a course uses or the
    practices built through projects, so absence from the catalog is not evidence a tool is untaught.</p>
    <div id="tools"></div>
  </section>

  <section class="card">
    <h2>Demand over time</h2>
    <p class="note" id="trendNote"></p>
    <div id="trend"></div>
  </section>

  <section class="card">
    <h2>Browse analyzed postings</h2>
    <div class="filters">
      <select id="famSel"></select>
      <input type="search" id="q" placeholder="Search title, employer, or skill (e.g. state estimation, LLM, Kubernetes)">
    </div>
    <p class="note" id="postCount"></p>
    <div id="posts"></div>
  </section>

  <section class="card" id="method"></section>
</main>
<footer id="foot"></footer>

<script>
const D = __DATA__;
const C = { blue:"#2a78d6", orange:"#eb6834", aqua:"#1baf7a", ink2:"#52514e", muted:"#8a8984", line:"#e6e5e1" };
const QUAD = ["critical gap","partially covered","well covered","taught, low demand","low priority"];
const QCOL = [C.orange, C.aqua, C.blue, "#9fc3ef", "#bdbcb7"];
const pct = v => (v == null || isNaN(v)) ? "" : Math.round(v * 100) + "%";
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const progs = Object.keys(D.programs);
let state = { prog: progs[0], level: "all" };
const cfg = { config: { view:{stroke:null}, axis:{labelColor:C.ink2, titleColor:C.ink2, gridColor:C.line,
  domainColor:C.line, tickColor:C.line, labelFont:"Inter, Segoe UI, sans-serif", titleFont:"Inter, Segoe UI, sans-serif"},
  legend:{labelColor:C.ink2, titleColor:C.ink2}, font:"Inter, Segoe UI, sans-serif" }, background:"transparent" };
const embed = (el, spec) => vegaEmbed(el, Object.assign({ $schema:"https://vega.github.io/schema/vega-lite/v5.json",
  width:"container" }, cfg, spec), { actions:false, renderer:"svg" });

function bar(v, color) { return `<div class="bar"><span style="width:${Math.max(0, Math.min(1, v)) * 100}%;background:${color}"></span></div>`; }

function header() {
  const m = D.meta;
  document.getElementById("meta").innerHTML =
    `Data as of <b>${m.as_of}</b> · ${m.n_analyzed.toLocaleString()} postings from ${m.n_companies} employers ·
     ${m.collection_dates} daily collections · <a href="${D.repo}">code and method on GitHub</a>`;
  const seg = document.getElementById("progSeg");
  seg.innerHTML = progs.map(p => `<button data-v="${p}" class="${p===state.prog?'on':''}">${D.programs[p].short}</button>`).join("");
  seg.onclick = e => { if (e.target.dataset.v) { state.prog = e.target.dataset.v; render(); } };
  document.getElementById("levelSeg").onclick = e => { if (e.target.dataset.v) { state.level = e.target.dataset.v; render(); } };
}

function render() {
  for (const b of document.querySelectorAll("#progSeg button")) b.classList.toggle("on", b.dataset.v === state.prog);
  for (const b of document.querySelectorAll("#levelSeg button")) b.classList.toggle("on", b.dataset.v === state.level);
  const fam = D.programs[state.prog].family, famName = D.families[fam];
  const scores = (state.level === "all" ? D.scores_all : D.scores_early).filter(r => r.program === state.prog);
  const concepts = scores.filter(r => r.kind === "concept");
  const crit = concepts.filter(r => r.quadrant === "critical gap").sort((a, b) => b.gap - a.gap);
  const r = D.ready.find(x => x.program === state.prog);
  const famPosts = D.postings.filter(p => p.role_family === fam);
  document.getElementById("tiles").innerHTML = [
    ["Readiness", pct(state.level === "all" ? r.readiness_all : r.readiness_early)],
    ["Critical gaps", crit.length],
    [`${famName} postings`, famPosts.length.toLocaleString()],
    ["Employers", new Set(famPosts.map(p => p.company)).size]
  ].map(([k, v]) => `<div class="tile"><div class="k">${k}</div><div class="v">${v}</div></div>`).join("");

  embed("#scatter", { height: 380, data:{values:concepts},
    layer: [
      { mark:{type:"rule", strokeDash:[4,4], color:C.muted}, encoding:{x:{datum:0.10}} },
      { mark:{type:"rule", strokeDash:[4,4], color:C.muted}, encoding:{y:{datum:0.5}} },
      { mark:{type:"circle", size:90, opacity:0.9, stroke:"#fff", strokeWidth:1},
        encoding:{ x:{field:"demand", type:"quantitative", title:"Market demand (share of postings)", axis:{format:"%", tickCount:8}},
          y:{field:"exposure", type:"quantitative", title:"Curriculum exposure", axis:{format:"%"}, scale:{domain:[0,1]}},
          color:{field:"quadrant", type:"nominal", title:null, scale:{domain:QUAD, range:QCOL}, legend:{orient:"bottom", columns:3}},
          tooltip:[{field:"skill",title:"Skill"},{field:"demand",format:".0%",title:"Demand"},
                   {field:"exposure",format:".0%",title:"Exposure"},{field:"courses",title:"Covering courses"}] } } ] });

  document.getElementById("gaps").innerHTML = crit.length ? `<table><tr><th>Skill</th><th class="num">Demand</th><th class="num">Exposure</th></tr>` +
    crit.slice(0, 12).map(x => `<tr><td>${esc(x.skill)}</td><td class="num">${pct(x.demand)}${bar(x.demand, C.blue)}</td>
      <td class="num">${pct(x.exposure)}${bar(x.exposure, C.orange)}</td></tr>`).join("") + `</table>` : `<p class="muted">None.</p>`;

  const ot2 = concepts.filter(r => r.quadrant === "taught, low demand").sort((a, b) => b.exposure - a.exposure || a.demand - b.demand).slice(0, 5);
  document.getElementById("overTaught").innerHTML = ot2.length
    ? `<b>Taught but rarely requested:</b> ` + ot2.map(x => `${esc(x.skill)} (${pct(x.demand)} of postings)`).join(", ") : "";
  const rr = D.ready_role.filter(x => x.program === state.prog).sort((a, b) => b.readiness - a.readiness);
  embed("#roles", { height: 34 * rr.length, data:{values:rr},
    mark:{type:"bar", color:C.blue, cornerRadiusEnd:3, height:{band:0.6}},
    encoding:{ y:{field:"role", type:"nominal", sort:"-x", title:null},
      x:{field:"readiness", type:"quantitative", title:"Readiness", axis:{format:"%"}, scale:{domain:[0,1]}},
      tooltip:[{field:"role",title:"Role"},{field:"readiness",format:".0%",title:"Readiness"},{field:"n_postings",title:"Postings"}] } });
  const sel = document.getElementById("roleSel");
  sel.innerHTML = rr.map(x => `<option>${esc(x.role)}</option>`).join("");
  const drawRole = () => {
    const g = D.role_gaps.filter(x => x.program === state.prog && x.role === sel.value);
    document.getElementById("roleGaps").innerHTML = g.length ? `<table><tr><th>Skill</th><th class="num">Demand</th><th class="num">Exposure</th></tr>` +
      g.map(x => `<tr><td>${esc(x.skill)}</td><td class="num">${pct(x.demand)}</td><td class="num">${pct(x.exposure)}</td></tr>`).join("") + `</table>`
      : `<p class="muted">No concept in at least 10% of this role's postings exceeds what the program covers.</p>`;
  };
  sel.onchange = drawRole; drawRole();

  const tools = scores.filter(x => x.kind !== "concept").sort((a, b) => b.demand - a.demand).slice(0, 18);
  embed("#tools", { height: 22 * tools.length, data:{values:tools},
    mark:{type:"bar", color:C.aqua, cornerRadiusEnd:3, height:{band:0.65}},
    encoding:{ y:{field:"skill", type:"nominal", sort:"-x", title:null},
      x:{field:"demand", type:"quantitative", title:`Share of ${famName.toLowerCase()} postings`, axis:{format:"%", tickCount:6}},
      tooltip:[{field:"skill"},{field:"demand",format:".0%",title:"Demand"},{field:"kind",title:"Type"}] } });

  const ot = D.over_time.filter(x => x.role_family === fam && x.kind === "concept");
  const last = ot.reduce((m, x) => x.date > m ? x.date : m, "");
  const top = ot.filter(x => x.date === last).sort((a, b) => b.demand - a.demand).slice(0, 5).map(x => x.skill);
  embed("#trend", { height: 300, data:{values: ot.filter(x => top.includes(x.skill))},
    mark:{type:"line", strokeWidth:2, point:{size:30}},
    encoding:{ x:{field:"date", type:"temporal", title:null, axis:{format:"%b %d", tickCount:8}},
      y:{field:"demand", type:"quantitative", title:"Share of open postings", axis:{format:"%"}, scale:{domain:[0,1]}},
      color:{field:"skill", type:"nominal", title:null, scale:{range:[C.blue,C.orange,C.aqua,"#9b59c9","#c7a20a"]}, legend:{orient:"bottom", columns:3}},
      tooltip:[{field:"skill"},{field:"date",type:"temporal"},{field:"demand",format:".0%"}] } });
  const tr = D.trends.filter(x => x.role_family === fam);
  const flagged = tr.filter(x => x.trend === "emerging" || x.trend === "declining");
  const span = D.meta.trend_span_days;
  document.getElementById("trendNote").innerHTML = span < 14
    ? `History covers ${span} days. Trend tests start once it reaches 14 days.`
    : flagged.length
      ? `Significant changes since ${tr[0]?.first_date ?? "the first date"} (two-proportion z-test, Benjamini-Hochberg corrected, at least 3 points): ` +
        flagged.map(x => `${esc(x.skill)} ${pct(x.demand_first)} → ${pct(x.demand_last)}`).join(", ")
      : `Over ${span} days no skill's demand in ${famName.toLowerCase()} postings changed significantly (two-proportion z-test,
         Benjamini-Hochberg corrected across all skills, at least 3 points). The lines below show the five most requested concepts.`;
  drawPosts();
}

function drawPosts() {
  const fs = document.getElementById("famSel");
  if (!fs.options.length) {
    fs.innerHTML = `<option value="">All role families</option>` + Object.entries(D.families).map(([k, v]) => `<option value="${k}">${v}</option>`).join("");
    fs.onchange = drawPosts; document.getElementById("q").oninput = drawPosts;
  }
  const fam = fs.value, q = document.getElementById("q").value.trim().toLowerCase();
  let rows = D.postings.filter(p => !fam || p.role_family === fam);
  if (q) rows = rows.filter(p => (p.title + " " + p.company + " " + p.skills).toLowerCase().includes(q));
  document.getElementById("postCount").textContent = `${rows.length.toLocaleString()} postings${rows.length > 100 ? ", showing the 100 newest" : ""}`;
  document.getElementById("posts").innerHTML = `<table><tr><th>First seen</th><th>Title</th><th>Employer</th><th>Role</th><th>Skills found</th></tr>` +
    rows.slice(0, 100).map(p => `<tr><td class="muted">${esc(p.first_seen)}</td>
      <td>${p.url ? `<a href="${esc(p.url)}" target="_blank" rel="noopener">${esc(p.title)}</a>` : esc(p.title)}</td>
      <td>${esc(p.company)}</td><td><span class="pill">${esc(p.role)}</span></td>
      <td class="muted">${esc(p.skills.split("; ").slice(0, 8).join(", "))}${p.skills.split("; ").length > 8 ? " …" : ""}</td></tr>`).join("") + `</table>`;
}

function method() {
  const a = D.accuracy, m = D.meta;
  document.getElementById("method").innerHTML = `<h2>Method</h2>
  <p><b>Postings.</b> Full-text postings from the public Greenhouse, Lever, and Ashby job-board APIs of
  ${m.n_companies} employers, collected daily by GitHub Actions. Non-engineering titles, student and contract roles,
  and region-scoped roles are removed, each employer is capped at 10% of a role family, and sentences repeated across
  one employer's postings (intros, policies) are removed before extraction.</p>
  <p><b>Skills.</b> A 137-skill taxonomy with about 730 aliases, matched with word-boundary-aware, longest-match-first rules.
  ${a.precision ? `Validated on ${a.n} extracted mentions: <b>${pct(a.precision)} precision, ${pct(a.recall)} recall</b> (model-drafted labels, disputed calls reviewed by hand).` : ""}</p>
  <p><b>Curriculum.</b> ${m.n_courses} courses from the 2025-26 UCR catalog. Exposure counts core courses as 1, "pick one" courses as 1/n,
  and electives as elective slots divided by the size of the elective pool. Only concepts get a gap score: tools and practices are
  reported as demand only because catalog descriptions do not list them.</p>
  <p><b>Limitations.</b> Exposure is a lower bound, since short catalog descriptions do not name everything a course teaches.
  Electives are modeled as a uniform choice. Career boards over-represent tech companies and funded startups.</p>`;
  document.getElementById("foot").innerHTML = `Built by Vineesha Avasarala · <a href="${D.repo}">github.com/vineesha035/ucr-skill-gap</a> · rebuilt automatically every day`;
}

header(); render(); method();
</script>
</body>
</html>
"""
