# Skill gap report (2026-12-23)

Postings analyzed: **2,552** open company-board postings (689 data science, 1,556 software, 307 robotics) from 53 employers, after cleaning 3,159 open postings. Curriculum: 176 courses from the 2025-26 UCR catalog.

**How to read this.** *Demand* is the share of a role family's postings that mention a skill. *Exposure* is the chance a typical graduate took at least one course whose catalog description covers it. A **critical gap** is a concept in at least 10% of postings that fewer than half of graduates are likely to have studied. Tools and practices are reported as demand only, because catalog descriptions do not list the tools a course uses.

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

History covers 40 collection dates over 46 days (3,767 cleaned postings ever seen). Skills with demand up or down at least 25% since the first date:

| Family | Skill | First | Latest | Trend |
|---|---|---|---|---|
| Robotics | Hardware interfaces | 17% | 22% | emerging |
| Robotics | Frontend development | 5% | 7% | emerging |
| Robotics | Concurrency | 5% | 7% | emerging |
| Data science | Probability and Bayesian methods | 4% | 6% | emerging |
| Data science | Linux | 5% | 4% | declining |
| Software | Ruby | 5% | 4% | declining |
| Data science | Transformers | 6% | 4% | declining |
| Data science | Data visualization | 6% | 4% | declining |
| Robotics | PyTorch | 8% | 6% | declining |
| Data science | Databricks and lakehouse | 8% | 6% | declining |
| Data science | Infrastructure as code | 8% | 5% | declining |
| Robotics | Multimodal models | 8% | 5% | declining |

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
