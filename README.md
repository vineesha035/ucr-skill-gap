# UCR Skill Gap

**Do UC Riverside's M.S. programs teach what employers are hiring for?**

This project collects real job postings every day, extracts the skills they ask for, and measures
them against the 2025-26 course catalogs of three UCR graduate programs.

| Program | Compared against |
|---|---|
| M.S. Computational Data Science | data scientist, ML, data, and AI engineer roles |
| M.S. Computer Science | software, backend, infrastructure, full-stack, and security roles |
| M.S. Robotics | embedded, controls, autonomy, perception, and robotics software roles |

**Live dashboard: [ucr-skill-gap.vercel.app](https://ucr-skill-gap.vercel.app)** (rebuilt every day
from the latest postings). Full written results: [`outputs/report.md`](outputs/report.md).

[![dashboard](docs/dashboard.png)](https://ucr-skill-gap.vercel.app)

> **Status:** complete, tested (62 tests), and refreshed daily by GitHub Actions. Each run collects
> postings, reruns the analysis, commits the results, and Vercel redeploys the dashboard.

**Extraction accuracy:** 91.5% precision, 94.2% recall (F1 92.8%) on a stratified sample of 141
extracted skill mentions from 12 postings. Labels were model-drafted and every disputed call
(12 false positives, 8 misses) was reviewed by hand.
Workbook: [`data/labels/2026-11-13-label-sheet.xlsx`](data/labels/2026-11-13-label-sheet.xlsx).

## Findings (Dec 23 2026: 2,552 postings from 53 employers, 40 daily collections)

![readiness](outputs/figures/readiness.png)

- **Readiness** (demand-weighted coverage of each program's top 20 concept skills): CDS 40%,
  Robotics 40%, CS 23%. CS is lowest because no course is required of every student, so every topic
  depends on electives.
- **M.S. CDS:** experimentation and A/B testing (22% of data science postings) and model evaluation
  (22%) appear in no course description. LLMs are in 43% of postings and only one elective (EE 269)
  covers them. Readiness is 65% for data scientist roles but 25% for AI/LLM engineer and 22% for AI
  platform engineer roles.
- **M.S. CS:** backend development (43% of software postings vs 11% exposure), APIs (32% vs 11%),
  and site reliability engineering (27% vs 0%) are the largest gaps. Readiness is lowest for
  full-stack and frontend roles (14%).
- **M.S. Robotics:** embedded systems (38% of robotics postings vs 8% exposure), safety-critical
  systems (29% vs 0%), and hardware testing and validation (21% vs 0%) are the largest gaps. Readiness
  is highest for autonomy and planning roles (55%) and lowest for embedded and firmware roles (21%).
- **Trends:** over 46 days no skill's demand changed significantly in any role family. The largest raw
  move (robotics perception, 34% to 24%) has a corrected q-value of 1.0. Skill demand in these roles is
  stable on a six-week horizon, so the gaps above are not artifacts of one week's postings.

![quadrants](outputs/figures/quadrants.png)
![roles](outputs/figures/readiness_by_role.png)

## Data

**Job postings, collected daily by GitHub Actions** ([`daily-collect`](.github/workflows/daily-collect.yml))
- **Company career boards** (Greenhouse, Lever, Ashby public APIs): full posting text from about 55
  employers including Waymo, Zoox, Nuro, Anduril, OpenAI, Anthropic, Databricks, and Stripe. Used for skills.
- **Adzuna API**: market-wide postings for 19 job titles. Adzuna returns only the first 500 characters of
  each description, so it is used for role volume and salary context, not for skills.
- Each posting is stored once, on the day it first appears. `last_seen` dates track when postings close.
  Browse what is open now in [`data/history/open_board_postings.csv`](data/history/open_board_postings.csv).

**Curriculum** ([`data/raw/2026-11-06-ucr-ms-curriculum.csv`](data/raw/2026-11-06-ucr-ms-curriculum.csv))
- 176 courses scraped from the 2025-26 UCR General Catalog with official descriptions, credits,
  core/elective status, and 2025-26 enrollment. A test checks that every course code named in each
  program's catalog requirements is present.

## Method

1. **Cleaning** ([`skillgap/clean.py`](skillgap/clean.py)). Removes non-engineering roles that matched on
   keywords (product managers, technical writers, operations), student and contract roles, and caps each
   employer at 10% of a role family. Deletes sentences repeated across one employer's postings, which
   removes company intros and policy text (43% of all text). Classifies each posting into one of 16 job
   roles and a seniority level.
2. **Skill taxonomy** ([`skillgap/taxonomy.py`](skillgap/taxonomy.py)). 137 skills in 10 categories with
   about 730 aliases, chosen by measuring candidate terms against the cleaned postings.
3. **Extraction** ([`skillgap/extract.py`](skillgap/extract.py)). Boundary-aware, longest-match-first
   matching with case-sensitive aliases for ambiguous words. Naive substring matching would report Rust in
   53% of postings (it matches "trust") and Scala in 42% ("scalable"). TF-IDF n-gram discovery writes a
   review queue of frequent terms the taxonomy misses, and a surface-form audit shows which alias drives
   each skill. Most remaining errors are skill words that name a team or coworkers.
4. **Gap scoring** ([`skillgap/gap.py`](skillgap/gap.py)). *Demand* is the share of a role family's
   postings that mention a skill. *Exposure* is the probability a graduate took at least one course whose
   catalog description covers it: core courses count 1.0, "pick one" courses 1/n, electives slots divided
   by pool size. Scored for all levels and for entry plus mid level, per program, per job role, and per
   skill category.
5. **Concepts vs tools.** Catalog descriptions name concepts ("relational data model"), not tools
   ("PostgreSQL"). Only concepts get a gap score. Tools (Python, PyTorch, AWS) and practices (debugging,
   code review) are reported as demand only, instead of being shown as false gaps.
6. **Trends.** Demand is recomputed for the postings open on every collection date. A skill is flagged
   emerging or declining only when a two-proportion z-test between the first and last date is significant
   after Benjamini-Hochberg correction across every skill tested (411 skill and role-family pairs, so about
   20 would pass an uncorrected 5% test by chance), the change is at least 3 points, and the history spans
   at least 14 days.
7. **Dashboard** ([`skillgap/site.py`](skillgap/site.py)). Each run writes a static page to
   `outputs/site/` with the results embedded as JSON and charts drawn by Vega-Lite (bundled, no CDN).
   Vercel serves that folder, so the page loads instantly and never sleeps.

## Run it

```bash
pip install -e ".[dashboard,dev]"
python -m pytest -q                 # 62 tests            (or: make test)
python -m skillgap run              # report, 16 tables, 11 charts, dashboard page   (or: make run)
streamlit run streamlit_app.py      # local interactive dashboard   (or: make dashboard)
python -m skillgap extract "Experience with ROS 2, Kalman filters and C/C++"
python -m skillgap discover --family robotics
```

Run it on other data: `python -m skillgap run --curriculum my_catalog.csv --history my_shards/ --out results/`,
and tune thresholds with `--high-demand`, `--well-taught`, and `--company-cap`.

| Output | Contents |
|---|---|
| `gap_scores_all_levels.csv`, `gap_scores_entry_mid.csv` | demand, exposure, gap, quadrant, covering courses per program and skill |
| `readiness.csv`, `readiness_by_role.csv` | readiness index per program and per job role |
| `role_gaps.csv`, `demand_by_role.csv`, `category_rollup.csv` | gaps by role and by skill category |
| `demand_over_time.csv`, `skill_trends.csv` | demand on each collection date, emerging and declining flags |
| `surface_form_audit.csv`, `taxonomy_review_queue.csv` | taxonomy audit and discovered terms to review |
| `analyzed_postings.csv`, `curriculum_annotated.csv` | every analyzed posting and course with its extracted skills |
| `summary.json` | headline numbers |
| `site/index.html` | the static dashboard deployed to Vercel |

## Limitations

- Exposure is a lower bound: a course can teach a concept its short catalog description does not name.
- Electives are modeled as a uniform choice. Real students cluster in popular electives.
- Career boards over-represent tech companies and funded startups. Robotics has the smallest sample (307).
- Six weeks is a short window for hiring trends. The significance test will flag real shifts as the
  history grows.
