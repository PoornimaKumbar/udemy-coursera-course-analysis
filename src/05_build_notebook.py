"""
05_build_notebook.py
--------------------
Programmatically builds notebooks/Udemy_Coursera_EDA.ipynb and executes it
so all code cells, tables, and charts are populated for GitHub/portfolio viewing.
"""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor


ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS_DIR = ROOT / "notebooks"
NB_PATH = NOTEBOOKS_DIR / "Udemy_Coursera_EDA.ipynb"


def build_notebook() -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# Udemy & Coursera Online Course Market Analysis\n\n"
            "**Goal:** Analyze course supply, learner demand, pricing dynamics, partner ecosystems, "
            "and high-demand career skills across **Udemy (n = 3,672)** and **Coursera (n = 1,000)**.\n\n"
            "### Business Questions\n"
            "1. How do Udemy and Coursera differ in catalog scale, course length, and enrollment distribution?\n"
            "2. Which Udemy subjects drive the highest subscriber share and estimated gross list-price revenue?\n"
            "3. How does Udemy pricing (Free vs. Budget vs. Mid-Tier vs. Premium) affect reach and review engagement?\n"
            "4. How did Udemy's course supply growth (2011–2017) affect per-course enrollment?\n"
            "5. Which Coursera formats, partner institutions, and skills deliver the greatest learner reach and career outcomes?"
        ),
        nbf.v4.new_code_cell(
            "from pathlib import Path\n"
            "import duckdb\n"
            "import pandas as pd\n"
            "import matplotlib.pyplot as plt\n"
            "import seaborn as sns\n\n"
            "sns.set_theme(style='whitegrid')\n"
            "ROOT = Path('..').resolve()\n"
            "PROCESSED = ROOT / 'data' / 'processed'\n\n"
            "udemy = pd.read_csv(PROCESSED / 'udemy_clean.csv')\n"
            "coursera = pd.read_csv(PROCESSED / 'coursera_clean.csv')\n"
            "skills = pd.read_csv(PROCESSED / 'coursera_skills.csv')\n"
            "con = duckdb.connect(str(PROCESSED / 'courses.duckdb'), read_only=True)\n\n"
            "print(f'Udemy shape: {udemy.shape} | Coursera shape: {coursera.shape} | Skill links: {skills.shape}')"
        ),
        nbf.v4.new_markdown_cell("## 1. Cross-Platform Executive Summary (DuckDB SQL)"),
        nbf.v4.new_code_cell(
            "q1 = '''\n"
            "SELECT\n"
            "    platform,\n"
            "    COUNT(*) AS total_courses,\n"
            "    ROUND(SUM(enrollments), 0) AS total_enrollments,\n"
            "    ROUND(AVG(enrollments), 1) AS avg_enrollments,\n"
            "    ROUND(MEDIAN(enrollments), 1) AS median_enrollments,\n"
            "    ROUND(MEDIAN(duration_hours_est), 1) AS median_duration_hours\n"
            "FROM combined_courses\n"
            "GROUP BY platform\n"
            "ORDER BY total_enrollments DESC\n"
            "'''\n"
            "con.execute(q1).fetchdf()"
        ),
        nbf.v4.new_markdown_cell("## 2. Udemy Subject Concentration & Pricing Tier Dynamics"),
        nbf.v4.new_code_cell(
            "q2 = '''\n"
            "SELECT\n"
            "    subject,\n"
            "    COUNT(*) AS course_count,\n"
            "    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS catalog_share_pct,\n"
            "    SUM(num_subscribers) AS total_subscribers,\n"
            "    ROUND(100.0 * SUM(num_subscribers) / SUM(SUM(num_subscribers)) OVER (), 1) AS subscriber_share_pct,\n"
            "    ROUND(MEDIAN(num_subscribers), 0) AS median_subscribers,\n"
            "    ROUND(SUM(est_gross_revenue_usd) / 1e6, 2) AS est_gross_rev_millions\n"
            "FROM udemy_courses\n"
            "GROUP BY subject\n"
            "ORDER BY total_subscribers DESC\n"
            "'''\n"
            "con.execute(q2).fetchdf()"
        ),
        nbf.v4.new_code_cell(
            "tier_order = ['Free ($0)', 'Budget ($1-$50)', 'Mid-Tier ($51-$120)', 'Premium ($121-$200)']\n"
            "price_summary = udemy.groupby('price_tier').agg(\n"
            "    courses=('course_id', 'count'),\n"
            "    median_subscribers=('num_subscribers', 'median'),\n"
            "    avg_review_conversion_pct=('review_conversion_pct', 'mean'),\n"
            "    est_gross_rev_millions=('est_gross_revenue_usd', lambda s: round(s.sum() / 1e6, 2))\n"
            ").reindex(tier_order)\n"
            "price_summary"
        ),
        nbf.v4.new_code_cell(
            "fig, ax = plt.subplots(figsize=(8.5, 4.2))\n"
            "sns.barplot(x=price_summary.index, y=price_summary['median_subscribers'], palette='viridis', ax=ax)\n"
            "ax.set_title('Udemy Median Subscribers by Price Tier')\n"
            "ax.set_xlabel('Price Tier')\n"
            "ax.set_ylabel('Median Subscribers')\n"
            "plt.tight_layout()\n"
            "plt.show()"
        ),
        nbf.v4.new_markdown_cell("## 3. Coursera Credential Formats, Top Partners & In-Demand Skills"),
        nbf.v4.new_code_cell(
            "q5 = '''\n"
            "SELECT\n"
            "    learning_product_type,\n"
            "    COUNT(*) AS programs,\n"
            "    ROUND(MEDIAN(enrolled_student_count), 0) AS median_enrollments,\n"
            "    ROUND(AVG(course_rating), 2) AS avg_rating,\n"
            "    ROUND(AVG(percentage_of_new_career_starts), 1) AS avg_new_career_pct,\n"
            "    ROUND(AVG(percentage_of_pay_increase_or_promotion), 1) AS avg_pay_or_promo_pct\n"
            "FROM coursera_courses\n"
            "GROUP BY learning_product_type\n"
            "ORDER BY median_enrollments DESC\n"
            "'''\n"
            "con.execute(q5).fetchdf()"
        ),
        nbf.v4.new_code_cell(
            "q7 = '''\n"
            "SELECT\n"
            "    s.skill,\n"
            "    COUNT(DISTINCT s.coursera_id) AS course_count,\n"
            "    ROUND(SUM(c.enrolled_student_count) / 1e6, 2) AS total_reach_millions,\n"
            "    ROUND(AVG(c.course_rating), 2) AS avg_rating\n"
            "FROM coursera_skills AS s\n"
            "JOIN coursera_courses AS c ON s.coursera_id = c.coursera_id\n"
            "GROUP BY s.skill\n"
            "HAVING COUNT(DISTINCT s.coursera_id) >= 5\n"
            "ORDER BY total_reach_millions DESC\n"
            "LIMIT 12\n"
            "'''\n"
            "top_skills = con.execute(q7).fetchdf()\n"
            "con.close()\n"
            "top_skills"
        ),
        nbf.v4.new_markdown_cell(
            "## 4. Key Takeaways\n"
            "- **Web Development dominates Udemy:** 32.7% of catalog produces 67.7% of subscribers and 71.2% of gross list-price revenue.\n"
            "- **Free = Reach, Paid = Engagement, Premium = Revenue:** Free courses draw 4,870 median subscribers (vs. 387 for Budget), while Paid tiers convert 2.3x more subscribers into reviewers.\n"
            "- **Coursera Professional Certificates scale deepest:** Only 1.4% of catalog, yet 140k median enrollments and 34.9% pay-increase/promotion outcomes.\n"
            "- **Data & AI skills lead Coursera:** Python Programming (10.92M reach), Machine Learning (9.64M), and Data Analysis (7.65M across 54 courses)."
        ),
    ]
    nb["cells"] = cells
    return nb


def main() -> None:
    NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)
    nb = build_notebook()
    ep = ExecutePreprocessor(timeout=120, kernel_name="python3")
    ep.preprocess(nb, {"metadata": {"path": str(NOTEBOOKS_DIR)}})
    with open(NB_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Executed and saved notebook to {NB_PATH}")


if __name__ == "__main__":
    main()
