"""
04_build_dashboard.py
---------------------
Builds a standalone, interactive HTML executive dashboard (outputs/dashboard.html)
combining KPI cards, interactive Plotly visualizations, and analyst insights.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = ROOT / "data" / "processed"
TABLES_DIR = ROOT / "outputs" / "tables"
OUTPUT_HTML = ROOT / "outputs" / "dashboard.html"


def build_fig_udemy_subjects(df_subj: pd.DataFrame) -> str:
    df = df_subj.sort_values("subscriber_share_pct", ascending=True)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=df["subject"],
            x=df["catalog_share_pct"],
            name="Catalog Share (%)",
            orientation="h",
            marker_color="#94A3B8",
            hovertemplate="<b>%{y}</b><br>Catalog Share: %{x:.1f}%<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            y=df["subject"],
            x=df["subscriber_share_pct"],
            name="Subscriber Share (%)",
            orientation="h",
            marker_color="#0D9488",
            customdata=df[["total_subscribers", "median_subscribers"]],
            hovertemplate=(
                "<b>%{y}</b><br>Subscriber Share: %{x:.1f}%"
                "<br>Total Subscribers: %{customdata[0]:,.0f}"
                "<br>Median/Course: %{customdata[1]:,.0f}<extra></extra>"
            ),
        )
    )
    fig.add_trace(
        go.Bar(
            y=df["subject"],
            x=df["revenue_share_pct"],
            name="Est. Gross Revenue Share (%)",
            orientation="h",
            marker_color="#E11D48",
            customdata=df["total_est_gross_revenue_usd"] / 1e6,
            hovertemplate=(
                "<b>%{y}</b><br>Revenue Share: %{x:.1f}%"
                "<br>Gross Revenue Proxy: $%{customdata:.1f}M<extra></extra>"
            ),
        )
    )
    fig.update_layout(
        title="Udemy Supply vs. Demand & Revenue Share by Subject",
        barmode="group",
        template="plotly_white",
        height=390,
        margin=dict(l=20, r=20, t=55, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis_title="Share of Udemy Total (%)",
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def build_fig_udemy_pricing(df_price: pd.DataFrame) -> str:
    tier_order = ["Free ($0)", "Budget ($1-$50)", "Mid-Tier ($51-$120)", "Premium ($121-$200)"]
    df = df_price.copy()
    df["price_tier"] = pd.Categorical(df["price_tier"], categories=tier_order, ordered=True)
    df = df.sort_values("price_tier")

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(
            x=df["price_tier"].astype(str),
            y=df["median_subscribers"],
            name="Median Subscribers",
            marker_color=["#64748B", "#60A5FA", "#0D9488", "#1E3A8A"],
            customdata=df[["course_count", "total_est_gross_revenue_usd"]],
            hovertemplate=(
                "<b>%{x}</b><br>Median Subscribers: %{y:,.0f}"
                "<br>Courses: %{customdata[0]:,}"
                "<br>Gross Rev Proxy: $%{customdata[1]:,.0f}<extra></extra>"
            ),
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=df["price_tier"].astype(str),
            y=df["avg_review_conversion_pct"],
            name="Review Conversion (%)",
            mode="lines+markers",
            line=dict(color="#E11D48", width=3),
            marker=dict(size=9),
            hovertemplate="<b>%{x}</b><br>Avg Review Conversion: %{y:.2f}%<extra></extra>",
        ),
        secondary_y=True,
    )
    fig.update_layout(
        title="Udemy Pricing Tiers: Reach (Bars) vs. Buyer Engagement (Line)",
        template="plotly_white",
        height=390,
        margin=dict(l=20, r=20, t=55, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_yaxes(title_text="Median Subscribers", secondary_y=False)
    fig.update_yaxes(title_text="Avg Review Conversion (%)", secondary_y=True, range=[0, 9.5])
    return fig.to_html(full_html=False, include_plotlyjs=False)


def build_fig_coursera_partners(df_partners: pd.DataFrame) -> str:
    df = df_partners.head(12).sort_values("total_enrollments", ascending=True)
    industry = {"Google Cloud", "deeplearning.ai", "IBM", "Google", "Meta", "AWS"}
    colors = ["#E11D48" if p in industry else "#1E3A8A" for p in df["partner"]]

    fig = go.Figure(
        go.Bar(
            y=df["partner"],
            x=df["total_enrollments"] / 1e6,
            orientation="h",
            marker_color=colors,
            customdata=df[["program_count", "avg_rating", "median_enrollments"]],
            hovertemplate=(
                "<b>%{y}</b><br>Total Enrollments: %{x:.2f}M"
                "<br>Programs: %{customdata[0]}"
                "<br>Avg Rating: %{customdata[1]:.2f} ★"
                "<br>Median Enrollments: %{customdata[2]:,.0f}<extra></extra>"
            ),
        )
    )
    fig.update_layout(
        title="Top 12 Coursera Partners by Total Enrollments (Blue=Univ, Red=Industry)",
        template="plotly_white",
        height=430,
        margin=dict(l=20, r=20, t=55, b=40),
        xaxis_title="Total Enrollments (Millions)",
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def build_fig_coursera_skills(df_skills: pd.DataFrame) -> str:
    df = df_skills.head(15).sort_values("total_enrolled_reach", ascending=True)
    fig = go.Figure(
        go.Bar(
            y=df["skill"],
            x=df["total_enrolled_reach"] / 1e6,
            orientation="h",
            marker_color="#0D9488",
            customdata=df[["course_count", "avg_rating", "median_course_enrollment"]],
            hovertemplate=(
                "<b>%{y}</b><br>Cumulative Learner Reach: %{x:.2f}M"
                "<br>Courses Tagged: %{customdata[0]}"
                "<br>Avg Rating: %{customdata[1]:.2f} ★"
                "<br>Median Course Enrollment: %{customdata[2]:,.0f}<extra></extra>"
            ),
        )
    )
    fig.update_layout(
        title="Top 15 Coursera Skills by Cumulative Learner Reach (Millions)",
        template="plotly_white",
        height=430,
        margin=dict(l=20, r=20, t=55, b=40),
        xaxis_title="Cumulative Enrolled Learner Reach (Millions)",
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def main() -> None:
    df_plat = pd.read_csv(TABLES_DIR / "q1_platform_summary.csv")
    df_subj = pd.read_csv(TABLES_DIR / "q2_udemy_subject_performance.csv")
    df_price = pd.read_csv(TABLES_DIR / "q3_udemy_price_tiers.csv")
    df_partners = pd.read_csv(TABLES_DIR / "q6_coursera_top_partners.csv")
    df_skills = pd.read_csv(TABLES_DIR / "q7_coursera_top_skills.csv")

    total_courses = int(df_plat["total_courses"].sum())
    total_enrollments_m = df_plat["total_enrollments"].sum() / 1e6
    udemy_rev_m = df_subj["total_est_gross_revenue_usd"].sum() / 1e6
    coursera_rating = float(df_plat.loc[df_plat["platform"] == "Coursera", "avg_coursera_rating"].iloc[0])

    chart_subj = build_fig_udemy_subjects(df_subj)
    chart_price = build_fig_udemy_pricing(df_price)
    chart_partners = build_fig_coursera_partners(df_partners)
    chart_skills = build_fig_coursera_skills(df_skills)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Udemy &amp; Coursera Course Market Analysis Dashboard</title>
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root {{
      --bg: #F1F5F9;
      --card: #FFFFFF;
      --navy: #0F172A;
      --slate: #475569;
      --teal: #0D9488;
      --border: #E2E8F0;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--navy);
      line-height: 1.5;
    }}
    .container {{
      max-width: 1320px;
      margin: 0 auto;
      padding: 28px 24px 48px;
    }}
    header {{
      background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 100%);
      color: #FFFFFF;
      padding: 28px 32px;
      border-radius: 14px;
      margin-bottom: 22px;
      box-shadow: 0 8px 24px rgba(15, 23, 42, 0.14);
    }}
    header h1 {{
      margin: 0 0 6px;
      font-size: 1.75rem;
      letter-spacing: -0.02em;
    }}
    header p {{
      margin: 0;
      color: #CBD5E1;
      font-size: 0.98rem;
    }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 16px;
      margin-bottom: 22px;
    }}
    .kpi-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px 20px;
      box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }}
    .kpi-label {{
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--slate);
      font-weight: 600;
    }}
    .kpi-value {{
      font-size: 1.85rem;
      font-weight: 800;
      margin: 4px 0;
      color: var(--navy);
    }}
    .kpi-sub {{
      font-size: 0.84rem;
      color: var(--teal);
      font-weight: 600;
    }}
    .chart-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(560px, 1fr));
      gap: 18px;
      margin-bottom: 22px;
    }}
    .chart-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px 16px;
      box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
    }}
    .insights-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-left: 5px solid var(--teal);
      border-radius: 12px;
      padding: 22px 26px;
      box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
    }}
    .insights-card h2 {{
      margin-top: 0;
      font-size: 1.2rem;
    }}
    .insights-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 16px;
    }}
    .insight-item {{
      background: #F8FAFC;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 16px;
    }}
    .insight-item h3 {{
      margin: 0 0 6px;
      font-size: 0.98rem;
      color: #1E3A8A;
    }}
    .insight-item p {{
      margin: 0;
      font-size: 0.9rem;
      color: var(--slate);
    }}
    footer {{
      text-align: center;
      margin-top: 24px;
      font-size: 0.85rem;
      color: var(--slate);
    }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>Udemy &amp; Coursera Online Course Market Analysis</h1>
      <p>End-to-end Data Analyst Portfolio Dashboard &bull; Python (Pandas) + DuckDB SQL + Plotly</p>
    </header>

    <section class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">Unique Courses Analyzed</div>
        <div class="kpi-value">{total_courses:,}</div>
        <div class="kpi-sub">3,672 Udemy &bull; 1,000 Coursera</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Combined Learner Reach</div>
        <div class="kpi-value">{total_enrollments_m:.2f}M</div>
        <div class="kpi-sub">93.45M Coursera &bull; 11.72M Udemy</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Udemy Gross Revenue Proxy</div>
        <div class="kpi-value">${udemy_rev_m:.1f}M</div>
        <div class="kpi-sub">71.2% from Web Development</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Coursera Avg Course Rating</div>
        <div class="kpi-value">{coursera_rating:.2f} ★</div>
        <div class="kpi-sub">140k median reach for Prof. Certs</div>
      </div>
    </section>

    <section class="chart-grid">
      <div class="chart-card">{chart_subj}</div>
      <div class="chart-card">{chart_price}</div>
      <div class="chart-card">{chart_partners}</div>
      <div class="chart-card">{chart_skills}</div>
    </section>

    <section class="insights-card">
      <h2>Executive Takeaways &amp; Strategic Recommendations</h2>
      <div class="insights-grid">
        <div class="insight-item">
          <h3>1. Subject Concentration on Udemy</h3>
          <p>Web Development makes up 32.7% of Udemy courses yet captures 67.7% of subscribers (7.94M) and 71.2% of gross list-price revenue ($627.6M). Creators in saturated low-demand niches face 17x lower median enrollment (138 in Musical Instruments vs. 2,412 in Web Dev).</p>
        </div>
        <div class="insight-item">
          <h3>2. Free = Top-of-Funnel, Premium = Revenue</h3>
          <p>Free Udemy courses win on reach (4,870 median subscribers), but paid courses convert 2.3x more learners into reviewers (7.2% vs. 3.1%). Premium ($121-$200) drives 70.8% of paid list revenue despite only 17.7% catalog share.</p>
        </div>
        <div class="insight-item">
          <h3>3. Credential Depth &amp; Career Outcomes</h3>
          <p>Coursera Professional Certificates represent just 1.4% of the catalog yet deliver 140k median enrollments (3.2x standalone courses) and 34.9% reported pay increase/promotion rates, while Specializations average 51.6% new career starts.</p>
        </div>
        <div class="insight-item">
          <h3>4. High-ROI Skills Lead Demand</h3>
          <p>Python Programming (10.92M learner reach), Machine Learning (9.64M), Communication (7.65M), and Data Analysis (7.65M across 54 courses) dominate Coursera enrollments—confirming strong demand for applied data &amp; AI skills.</p>
        </div>
      </div>
    </section>

    <footer>
      Built with Python, DuckDB SQL, Matplotlib/Seaborn &amp; Plotly &bull; Note: Udemy revenue reflects list-price gross proxy (excluding promotional discounts).
    </footer>
  </div>
</body>
</html>
"""
    OUTPUT_HTML.write_text(html, encoding="utf-8")
    print(f"Interactive dashboard saved to {OUTPUT_HTML}")


if __name__ == "__main__":
    main()
