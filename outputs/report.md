# Skill gap report (2026-12-23)

Postings analyzed: **2,552** open company-board postings (689 data science, 1,556 software, 307 robotics) from 53 employers, after cleaning 3,159 open postings. Curriculum: 176 courses from the 2025-26 UCR catalog.

**How to read this.** *Demand* is the share of a role family's postings that mention a skill. *Exposure* is the chance a typical graduate took at least one course whose catalog description covers it. A **critical gap** is a concept in at least 10% of postings that fewer than half of graduates are likely to have studied. Tools and practices are reported as demand only, because catalog descriptions do not list the tools a course uses.

## Headline findings

- **M.S. Robotics:** readiness 40%, 10 critical gaps, led by Embedded systems (38% of postings, 8% exposure), Safety-critical systems (29% of postings, 0% exposure), Hardware testing and validation (21% of postings, 0% exposure).
- **M.S. CDS:** readiness 40%, 11 critical gaps, led by Experimentation and A/B testing (22% of postings, 0% exposure), Model evaluation (22% of postings, 0% exposure), APIs (18% of postings, 0% exposure).
- **M.S. CS:** readiness 23%, 9 critical gaps, led by Backend development (43% of postings, 11% exposure), Site reliability engineering (27% of postings, 0% exposure), APIs (32% of postings, 11% exposure).
- Across all three programs, readiness is highest for Data scientist roles in M.S. CDS (65%) and lowest for Full-stack / frontend roles in M.S. CS (14%).
- Over 46 days of daily collection, no skill's demand changed significantly after correcting for multiple tests.

## Readiness

![readiness](figures/readiness.png)

| Program | All postings | Entry and mid level |
|---|---|---|
| M.S. CDS | 40% | 40% |
| M.S. CS | 23% | 24% |
| M.S. Robotics | 40% | 39% |

## Critical gaps by program

![quadrants](figures/quadrants.png)

### M.S. CDS

![MS Computational Data Science](figures/gaps_cds.png)

**All postings**

| Skill | Demand | Exposure | Covering courses |
|---|---|---|---|
| Experimentation and A/B testing | 22% | 0% | none |
| Model evaluation | 22% | 0% | none |
| APIs | 18% | 0% | none |
| Large language models | 43% | 26% | EE 269 |
| ETL / data pipelines | 16% | 0% | none |
| Distributed systems | 14% | 0% | none |
| Generative AI | 14% | 0% | none |
| Backend development | 13% | 0% | none |

**Entry and mid level**

| Skill | Demand | Exposure | Covering courses |
|---|---|---|---|
| Experimentation and A/B testing | 19% | 0% | none |
| ETL / data pipelines | 19% | 0% | none |
| Model evaluation | 18% | 0% | none |
| APIs | 16% | 0% | none |
| Generative AI | 15% | 0% | none |
| Distributed systems | 14% | 0% | none |
| Large language models | 39% | 26% | EE 269 |
| Backend development | 13% | 0% | none |

Well covered: Machine learning, Deep learning, Reinforcement learning, Data analysis, Statistics.

**Taught but rarely requested** (exposure at least 50%, under 10% of postings)

| Skill | Demand | Exposure | Courses |
|---|---|---|---|
| Data mining | 2% | 100% | CS 252A, CS 235 |
| Data visualization | 4% | 100% | CS 252A |
| Time series and forecasting | 5% | 100% | CS 235 |
| Big data | 8% | 100% | CS 226, CS 279 |
| Causal inference | 9% | 100% | CS 212 |
| Classical ML methods | 10% | 100% | CS 235, CS 222, CS 229, EE 240, CS 234 |

### M.S. CS

![MS Computer Science](figures/gaps_cs.png)

**All postings**

| Skill | Demand | Exposure | Covering courses |
|---|---|---|---|
| Backend development | 43% | 11% | CS 110 |
| Site reliability engineering | 27% | 0% | none |
| APIs | 32% | 11% | CS 167 |
| Frontend development | 27% | 11% | CS 110 |
| Safety-critical systems | 16% | 0% | none |
| Performance optimization | 21% | 11% | CS 211 |
| Cloud computing | 18% | 11% | CS 208 |
| AI agents | 17% | 11% | CS 258 |

**Entry and mid level**

| Skill | Demand | Exposure | Covering courses |
|---|---|---|---|
| Backend development | 42% | 11% | CS 110 |
| APIs | 33% | 11% | CS 167 |
| Site reliability engineering | 22% | 0% | none |
| Frontend development | 32% | 11% | CS 110 |
| Safety-critical systems | 18% | 0% | none |
| Performance optimization | 19% | 11% | CS 211 |
| Cloud computing | 18% | 11% | CS 208 |
| AI agents | 13% | 11% | CS 258 |

Well covered: Machine learning, Operating systems, Robotics simulation.

**Taught but rarely requested** (exposure at least 50%, under 10% of postings)

| Skill | Demand | Exposure | Courses |
|---|---|---|---|
| Mathematical optimization | 1% | 72% | CS 218, CS 219, CS 248, CS 142, CS 145, MATH 120 |
| High-performance computing | 3% | 68% | CS 202, CS 223, CS 217, CS 211, CS 147 |
| Compilers and programming languages | 1% | 64% | CS 201, CS 223, CS 207, CS 249 |
| Statistics | 3% | 54% | CS 234, CS 248, CS 252A, CS 241, CS 212, CS 252B, CS 108 |
| Linear algebra | 1% | 50% | CS 218 |

### M.S. Robotics

![MS Robotics](figures/gaps_robotics.png)

**All postings**

| Skill | Demand | Exposure | Covering courses |
|---|---|---|---|
| Embedded systems | 38% | 8% | EE 128, ME 133 |
| Safety-critical systems | 29% | 0% | none |
| Hardware testing and validation | 21% | 0% | none |
| Electrical engineering | 41% | 23% | ME 133, EE 230, EE 286C, EE 221, EE 118, EE 135 |
| Robot sensors (LiDAR, radar, IMU) | 17% | 0% | none |
| Guidance, navigation and control | 12% | 0% | none |
| System design | 16% | 8% | EE 128, CS 255 |
| Real-time systems | 16% | 8% | EE 128, CS 251 |

**Entry and mid level**

| Skill | Demand | Exposure | Covering courses |
|---|---|---|---|
| Embedded systems | 39% | 8% | EE 128, ME 133 |
| Safety-critical systems | 22% | 0% | none |
| Hardware testing and validation | 20% | 0% | none |
| Electrical engineering | 42% | 23% | ME 133, EE 230, EE 286C, EE 221, EE 118, EE 135 |
| Robot sensors (LiDAR, radar, IMU) | 15% | 0% | none |
| Guidance, navigation and control | 14% | 0% | none |
| System design | 16% | 8% | EE 128, CS 255 |
| Sensor fusion | 11% | 4% | EE 247 |

Well covered: Robotics simulation, Mechatronics and actuators, Perception, Machine learning, Motion planning, State estimation.

**Taught but rarely requested** (exposure at least 50%, under 10% of postings)

| Skill | Demand | Exposure | Courses |
|---|---|---|---|
| Probability and Bayesian methods | 4% | 100% | CS 224, CS 228, CS 258, CS 227, EE 215, EE 150 |
| SLAM and localization | 6% | 100% | CS 265B, EE 144 |
| Kinematics and dynamics | 9% | 100% | CS 265A, ME 224, EE 144, ME 145, ME 221, ME 130 |

## Readiness by job role

![roles](figures/readiness_by_role.png)

![role mix](figures/roles.png)

| Program | Role | Postings | Readiness |
|---|---|---|---|
| M.S. CDS | AI platform engineer | 174 | 22% |
| M.S. CDS | AI / LLM engineer | 121 | 25% |
| M.S. CDS | Data engineer | 46 | 34% |
| M.S. CDS | ML engineer | 195 | 39% |
| M.S. CDS | Research scientist | 62 | 46% |
| M.S. CDS | Data analyst | 8 | 62% |
| M.S. CDS | Data scientist | 83 | 65% |
| M.S. CS | Full-stack / frontend | 156 | 14% |
| M.S. CS | Backend engineer | 113 | 18% |
| M.S. CS | Infrastructure / SRE | 418 | 22% |
| M.S. CS | Software engineer (general) | 809 | 24% |
| M.S. CS | Security engineer | 60 | 28% |
| M.S. Robotics | Embedded / firmware | 93 | 21% |
| M.S. Robotics | Perception / computer vision | 41 | 36% |
| M.S. Robotics | Controls / GNC | 68 | 37% |
| M.S. Robotics | Robotics software (general) | 46 | 49% |
| M.S. Robotics | Autonomy / planning | 59 | 55% |

## Trends

![trends](figures/trends.png)

History covers 40 collection dates over 46 days (3,767 cleaned postings ever seen).
**No skill's demand changed significantly.** Each of the 411 skill and role family pairs was tested with a two-proportion z-test, Benjamini-Hochberg corrected, and required to move at least 3 points. The largest raw moves were robotics Perception (34% to 24%, q = 1.00), robotics Autonomous vehicles (45% to 36%, q = 1.00), robotics Robotics simulation (44% to 36%, q = 1.00), all within noise.

## Recommendations

Derived mechanically from the scores above. They point at where the catalog and the job market disagree, not at a verdict on any course.

**M.S. CDS**

- **Machine learning and statistics:** no course description covers Experimentation and A/B testing. Candidates for a new course, a module in an existing core course, or an approved outside elective.
- **Generative AI and LLMs:** no course description covers Model evaluation, Generative AI. Candidates for a new course, a module in an existing core course, or an approved outside elective.
- **Software engineering:** no course description covers APIs, Distributed systems, Backend development, Site reliability engineering. Candidates for a new course, a module in an existing core course, or an approved outside elective.
- **Data engineering:** no course description covers ETL / data pipelines. Candidates for a new course, a module in an existing core course, or an approved outside elective.
- **Robotics and autonomy:** no course description covers Safety-critical systems. Candidates for a new course, a module in an existing core course, or an approved outside elective.
- **Raise exposure:** Large language models (43% of postings) is in EE 269 but reaches 26% of graduates, AI agents (32% of postings) is in CS 258 but reaches 26% of graduates. None of these is in a required course. Moving the content into a core course or a pick-one option raises exposure most.
- **Rarely requested:** Data mining, Data visualization, Time series and forecasting, Big data have high exposure but appear in under 10% of postings. Worth a look when electives are reviewed, though foundational topics are often prerequisites rather than job-posting keywords.
- **Weakest role fit:** AI platform engineer (22% readiness). Students targeting it should plan electives and projects around the role's gaps on the dashboard.

**M.S. CS**

- **Software engineering:** no course description covers Site reliability engineering. Candidates for a new course, a module in an existing core course, or an approved outside elective.
- **Robotics and autonomy:** no course description covers Safety-critical systems. Candidates for a new course, a module in an existing core course, or an approved outside elective.
- **Raise exposure:** Backend development (43% of postings) is in CS 110 but reaches 11% of graduates, APIs (32% of postings) is in CS 167 but reaches 11% of graduates, Frontend development (27% of postings) is in CS 110 but reaches 11% of graduates. None of these is in a required course. Moving the content into a core course or a pick-one option raises exposure most.
- **Rarely requested:** Mathematical optimization, High-performance computing, Compilers and programming languages, Statistics have high exposure but appear in under 10% of postings. Worth a look when electives are reviewed, though foundational topics are often prerequisites rather than job-posting keywords.
- **Weakest role fit:** Full-stack / frontend (14% readiness). Students targeting it should plan electives and projects around the role's gaps on the dashboard.

**M.S. Robotics**

- **Robotics and autonomy:** no course description covers Safety-critical systems, Hardware testing and validation, Robot sensors (LiDAR, radar, IMU), Guidance, navigation and control. Candidates for a new course, a module in an existing core course, or an approved outside elective.
- **Raise exposure:** Electrical engineering (41% of postings) is in ME 133 and EE 230 (+4 more) but reaches 23% of graduates, Embedded systems (38% of postings) is in EE 128 and ME 133 but reaches 8% of graduates, Control systems (26% of postings) is in ME 121 and EE 151 (+5 more) but reaches 26% of graduates. None of these is in a required course. Moving the content into a core course or a pick-one option raises exposure most.
- **Rarely requested:** Probability and Bayesian methods, SLAM and localization, Kinematics and dynamics have high exposure but appear in under 10% of postings. Worth a look when electives are reviewed, though foundational topics are often prerequisites rather than job-posting keywords.
- **Weakest role fit:** Embedded / firmware (21% readiness). Students targeting it should plan electives and projects around the role's gaps on the dashboard.

## Taxonomy review queue

Frequent terms (TF-IDF over 1 to 3 word phrases) that no taxonomy alias covers. Each run writes the full list to `taxonomy_review_queue.csv` to review for new skills.

- **Data science:** learning, research, infrastructure, model, production, training, business, machine, software, platform, engineers, evaluation
- **Robotics:** control, test, data, embedded, vehicle, electrical, robotics, autonomous, technical, system, controls, safety
- **Software:** platform, security, production, development, scale, performance, services, tools, reliability, code, distributed, system

## Tools and practices in demand

![tools](figures/tools_demand.png)

## Skill categories by role family

![categories](figures/category_heatmap.png)

## Collection over time

![time](figures/postings_over_time.png)

## Limitations

- Exposure comes from catalog descriptions, which are short. A course can teach a concept its description does not name, so exposure is a lower bound.
- Electives use a uniform-choice model (slots / pool size). Real students cluster in popular electives.
- Postings come from ~55 employers on Greenhouse, Lever, and Ashby, which over-represents tech companies and well-funded startups. Each employer is capped at 10% of a role family.
- Robotics has the smallest sample, so its percentages move more between collection days.
