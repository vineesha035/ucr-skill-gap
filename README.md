# UCR Skill Gap

**Do UC Riverside's M.S. programs teach what employers are hiring for?**

This project collects real job postings every day, extracts the skills they ask for, and measures
them against the 2025-26 course catalogs of three UCR graduate programs.

| Program | Compared against |
|---|---|
| M.S. Computational Data Science | data scientist, ML, data, and AI engineer roles |
| M.S. Computer Science | software, backend, infrastructure, full-stack, and security roles |
| M.S. Robotics | embedded, controls, autonomy, perception, and robotics software roles |

> **Status:** complete, tested (60 tests), and refreshed daily by GitHub Actions.
> Full results: [`outputs/report.md`](outputs/report.md).

**Extraction accuracy:** 91.5% precision, 94.2% recall (F1 92.8%) on a stratified sample of 141
extracted skill mentions from 12 postings. Labels were model-drafted and every disputed call
(12 false positives, 8 misses) was reviewed by hand.
Workbook: [`data/labels/2026-11-13-label-sheet.xlsx`](data/labels/2026-11-13-label-sheet.xlsx).

## Findings (Nov 13 2026: 2,695 postings from 54 employers)

![readiness](outputs/figures/readiness.png)

- **Readiness** (demand-weighted coverage of each program's top 20 concept skills): Robotics 41%,
  CDS 37%, CS 22%. CS is lowest because no course is required of every student, so every topic
  depends on electives.
- **M.S. CDS:** experimentation and A/B testing (23% of data science postings) and model evaluation
  (22%) appear in no course description. LLMs are in 46% of postings and only one elective (EE 269)
  covers them. Readiness is 66% for data scientist roles but 24% for AI/LLM engineer and 20% for AI
  platform engineer roles.
- **M.S. CS:** backend development (42% of software postings), APIs (31%), and site reliability
  engineering (24%) are the largest gaps.
- **M.S. Robotics:** safety-critical systems (31% of robotics postings), embedded systems (38% vs 8%
  exposure), and hardware testing and validation (20%) are the largest gaps. Readiness is highest for
  autonomy and planning roles (57%) and lowest for embedded and firmware roles (21%).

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
6. **Trends.** Demand is recomputed for the postings open on every collection date. Emerging and
   declining flags switch on once the history spans 14 days, so a few days of noise is never called a trend.

## Run it

```bash
pip install -e ".[dashboard,dev]"
make test         # 60 tests
make run          # writes outputs/report.md, 16 CSV/JSON tables, and 11 charts
make dashboard    # local Streamlit dashboard
python -m skillgap extract "Experience with ROS 2, Kalman filters and C/C++"
python -m skillgap discover --family robotics
```

| Output | Contents |
|---|---|
| `gap_scores_all_levels.csv`, `gap_scores_entry_mid.csv` | demand, exposure, gap, quadrant, covering courses per program and skill |
| `readiness.csv`, `readiness_by_role.csv` | readiness index per program and per job role |
| `role_gaps.csv`, `demand_by_role.csv`, `category_rollup.csv` | gaps by role and by skill category |
| `demand_over_time.csv`, `skill_trends.csv` | demand on each collection date, emerging and declining flags |
| `surface_form_audit.csv`, `taxonomy_review_queue.csv` | taxonomy audit and discovered terms to review |
| `analyzed_postings.csv`, `curriculum_annotated.csv` | every analyzed posting and course with its extracted skills |
| `summary.json` | headline numbers |

## Limitations

- Exposure is a lower bound: a course can teach a concept its short catalog description does not name.
- Electives are modeled as a uniform choice. Real students cluster in popular electives.
- Career boards over-represent tech companies and funded startups. Robotics has the smallest sample (302).
- Trends need a few more weeks of daily collection before they mean anything.
