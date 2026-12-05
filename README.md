# Udemy & Coursera Online Course Market Analysis

**[View Live Interactive Dashboard](https://poornimakumbar.github.io/udemy-coursera-course-analysis/outputs/dashboard.html)** | **[Explore EDA Notebook](notebooks/Udemy_Coursera_EDA.ipynb)** | **[SQL Queries](sql/analysis_queries.sql)**

An end-to-end **Data Analyst Portfolio Project** analyzing course supply, learner demand, pricing dynamics, partner ecosystems, and high-demand skills across **4,672 courses** (**3,672 Udemy** + **1,000 Coursera**) totaling **105.17M+ enrollments/subscribers**.

Designed to showcase practical data analytics skills for **Data Analyst Intern** roles:
- **Data Cleaning & Feature Engineering (Python / Pandas):** Deduplication, string-encoded `'Missing'` detection, mixed-unit duration normalization (`hours` vs. `months`), list parsing, and relational skill normalization (`coursera_skills.csv`).
- **Analytical SQL (DuckDB):** Multi-table `JOIN`s, CTEs, window functions (`RANK()`, `ROW_NUMBER()`, `LAG()`, share-of-total `OVER ()`), and median/percentile aggregations.
- **Data Visualization & Storytelling (Matplotlib / Seaborn / Plotly):** 5 publication-grade charts (`outputs/charts/`) + a standalone interactive HTML executive dashboard (`outputs/dashboard.html`) + an executed EDA Jupyter Notebook (`notebooks/Udemy_Coursera_EDA.ipynb`).

---

## Executive Summary & Key Findings

| Metric | Udemy (`n = 3,672`) | Coursera (`n = 1,000`) |
| :--- | :---: | :---: |
| **Total Enrollments / Subscribers** | 11,715,835 | 93,453,800 |
| **Median Enrollments per Course** | 912 | 44,000 |
| **Median Course Duration** | 2.0 hours | 21.0 est. hours |
| **Average Rating** | — *(not in raw schema)* | 4.68 / 5.00 |
| **Pricing Model** | 91.6% Paid / 8.4% Free | Subscription / Audit |

### 1. Udemy Supply vs. Demand Concentration
- **Web Development** represents only **32.7%** of Udemy's catalog (`1,199` courses), yet captures **67.7% of all subscribers** (`7.94M`) and **71.2% of estimated gross list-price revenue** (`$627.6M`).
- **Musical Instruments** accounts for **18.5%** of courses (`680`) but just **7.2%** of subscribers (`138` median subscribers per course — **17.5x lower** than Web Development's `2,412` median).

![Udemy Supply vs Demand](outputs/charts/01_udemy_subject_share_vs_demand.png)

### 2. The Udemy Pricing Paradox: Reach vs. Engagement vs. Revenue
- **Free courses (`$0`, 8.4% of catalog)** achieve the highest median reach (**4,870 subscribers**, vs. **387** for Budget `$1–$50` courses).
- **Paid courses convert 2.3x better on learner engagement:** average review conversion rises from **3.10%** (Free) to **7.18%–7.28%** across Paid tiers.
- **Premium (`$121–$200`, 17.7% of catalog)** generates **70.8% (`$624.4M`)** of Udemy's gross list-price revenue proxy, whereas **Budget (`$1–$50`, 55.3% of catalog)** generates only **10.4% (`$91.7M`)**.
  > *Analytical Caveat:* Udemy frequently runs platform-wide promotional discounts; `price * num_subscribers` is explicitly modeled as a **gross list-price revenue proxy**, not net realized cash revenue.

![Udemy Pricing Tier Dynamics](outputs/charts/02_udemy_pricing_tier_dynamics.png)

### 3. Marketplace Saturation Over Time (2011–2017)
- Course launches grew sharply from **5** (2011) to **1,014** (2015) and **1,204** (2016), while median subscribers per course compressed (**1,224** in 2015 → **887** in 2016 → **375** in partial-year 2017, reflecting both crowding and shorter tenure on platform).

![Udemy Marketplace Growth](outputs/charts/03_udemy_yearly_growth_saturation.png)

### 4. Coursera Formats, Partners & Career Outcomes
- **Professional Certificates** make up just **1.4%** of the Coursera catalog (`14` programs) yet achieve **140,000 median enrollments** (**3.2x** standalone courses at `43,000`) and **34.9%** average pay increase or promotion outcomes.
- **Specializations** (`320` programs, **32.0%**) average **51.6% new career starts** and **30.6% pay increase/promotion** across the `236` programs with reported learner outcome surveys.
- **Top Partners by Enrollment:** University of Michigan (`7.58M` across 44 programs), University of Pennsylvania (`6.04M`, 64 programs), and Stanford University (`5.67M`, 20 programs), alongside industry leaders Google Cloud (`3.69M`), deeplearning.ai (`3.08M`), and IBM (`2.89M`).

![Coursera Ecosystem](outputs/charts/04_coursera_product_types_and_partners.png)

### 5. Top High-Demand Skills on Coursera
- Using a normalized `coursera_skills` relational table (`4,380` skill mappings across `729` tagged courses), **Python Programming** leads cumulative learner reach (**10.92M** across 49 courses), followed by **Machine Learning** (**9.64M**, 45 courses), **Communication** (**7.65M**, 48 courses), and **Data Analysis** (**7.65M** across the highest breadth of **54** courses).

![Coursera Top Skills](outputs/charts/05_coursera_top_skills_demand.png)

---

## Strategic Recommendations
1. **For Course Creators (Udemy):** Position free mini-courses as top-of-funnel lead magnets (high reach, low review commitment) to funnel learners into `$121–$200` flagship Web Development / technical courses where buyer engagement and revenue yield peak.
2. **For EdTech Platforms (Coursera):** Expand multi-course **Professional Certificates** co-branded with industry partners (Google Cloud, IBM, deeplearning.ai) targeting high-reach technical skills (`Python`, `ML`, `Data Analysis`, `SQL`) paired with career-outcome tracking.

---

## Repository Structure

```text
UdemyCoursera Course Analysis/
├── data/
│   ├── raw/
│   │   ├── udemy_courses.csv          # Raw Udemy dataset (3,678 rows)
│   │   └── coursera_courses.csv       # Raw Coursera dataset (1,000 rows)
│   └── processed/
│       ├── udemy_clean.csv            # Deduplicated & feature-engineered Udemy data (3,672 rows)
│       ├── coursera_clean.csv         # Cleaned Coursera catalog (1,000 rows)
│       ├── coursera_skills.csv        # Normalized 1-to-many course-skill table (4,380 rows)
│       ├── combined_courses.csv       # Harmonized cross-platform table (4,672 rows)
│       └── courses.duckdb             # DuckDB database for SQL querying
├── sql/
│   └── analysis_queries.sql           # 8 business SQL queries (CTEs, window functions, JOINs)
├── src/
│   ├── 01_clean_data.py               # Cleaning, standardization & DuckDB builder
│   ├── 02_run_sql_analysis.py         # Executes SQL queries & exports summary CSVs
│   ├── 03_generate_charts.py          # Generates 5 publication-grade PNG charts
│   ├── 04_build_dashboard.py          # Builds interactive Plotly HTML dashboard
│   └── 05_build_notebook.py           # Generates & executes Jupyter EDA notebook
├── notebooks/
│   └── Udemy_Coursera_EDA.ipynb       # Executed walkthrough notebook
├── outputs/
│   ├── dashboard.html                 # Interactive Plotly executive dashboard
│   ├── charts/                        # 5 high-res (300 DPI) PNG charts
│   └── tables/                        # 8 CSV summary tables exported from DuckDB
├── requirements.txt
└── README.md
```

---

## Data Cleaning Log (Real-World Issues Handled)
- **Exact & Key Duplicates:** Removed `6` duplicate `course_id` records in `udemy_courses.csv` (`3,678 → 3,672`).
- **String-Encoded Nulls:** Detected and converted literal `'Missing'` strings in Coursera's `estimated_time_to_complete` (`2` rows) and `skills` (`271` rows) into proper nulls / empty lists.
- **Mixed-Unit Duration Parsing:** Normalized Coursera's `hours` and `months` estimates into a unified `duration_hours_est` metric (documenting a `16 hours/month` assumption, ~4 hrs/week).
- **Anomaly Flagging:** Flagged `1` Udemy listing with `0` lectures/duration (`is_zero_content`) and `65` zero-subscriber listings (`is_zero_subscribers`), and created `has_career_outcomes` to analyze the `244` Coursera programs with career survey data without discarding the remaining `756` records.

---

## How to Reproduce

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the end-to-end pipeline
python src/01_clean_data.py
python src/02_run_sql_analysis.py
python src/03_generate_charts.py
python src/04_build_dashboard.py
python src/05_build_notebook.py
```

Open `outputs/dashboard.html` in any web browser to explore the interactive charts, or view `notebooks/Udemy_Coursera_EDA.ipynb`.
