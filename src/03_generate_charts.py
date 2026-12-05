"""
03_generate_charts.py
---------------------
Generates 5 publication-quality Matplotlib/Seaborn charts for the
Udemy & Coursera Course Analysis portfolio project under outputs/charts/.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parent.parent
TABLES_DIR = ROOT / "outputs" / "tables"
CHARTS_DIR = ROOT / "outputs" / "charts"

# Clean, modern, colorblind-safe palette
NAVY = "#1B365D"
TEAL = "#008080"
CORAL = "#E05A47"
AMBER = "#E69F00"
SLATE = "#64748B"
LIGHT_BG = "#F8FAFC"


def configure_style() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#CBD5E1",
            "grid.color": "#E2E8F0",
            "grid.linestyle": "--",
            "grid.linewidth": 0.7,
            "font.family": "sans-serif",
            "axes.titleweight": "bold",
            "axes.titlesize": 13,
            "axes.labelsize": 10.5,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
        }
    )


def chart_1_udemy_subject_dominance() -> None:
    df = pd.read_csv(TABLES_DIR / "q2_udemy_subject_performance.csv")
    df = df.sort_values("subscriber_share_pct", ascending=True)

    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    y = np.arange(len(df))
    height = 0.25

    bars1 = ax.barh(y + height, df["catalog_share_pct"], height, label="Catalog Share (%)", color=SLATE)
    bars2 = ax.barh(y, df["subscriber_share_pct"], height, label="Subscriber Share (%)", color=TEAL)
    bars3 = ax.barh(
        y - height,
        df["revenue_share_pct"],
        height,
        label="Est. Gross Revenue Share (%)",
        color=CORAL,
    )

    for bars in (bars1, bars2, bars3):
        for bar in bars:
            w = bar.get_width()
            ax.text(
                w + 0.9,
                bar.get_y() + bar.get_height() / 2,
                f"{w:.1f}%",
                va="center",
                fontsize=8.5,
                color="#1E293B",
            )

    ax.set_yticks(y)
    ax.set_yticklabels(df["subject"], fontweight="bold")
    ax.set_xlim(0, 82)
    ax.set_xlabel("Share of Udemy Total (%)")
    ax.set_title(
        "Udemy Supply vs. Demand by Subject: Web Development Captures 67.7% of Subscribers",
        pad=14,
        loc="left",
    )
    ax.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", loc="lower right")
    sns.despine(left=True, bottom=False)

    fig.text(
        0.01,
        0.01,
        "Source: Udemy Courses Dataset (n = 3,672 unique courses) | Gross revenue proxy = list price x subscribers.",
        fontsize=8,
        color=SLATE,
    )
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(CHARTS_DIR / "01_udemy_subject_share_vs_demand.png", dpi=300)
    plt.close(fig)


def chart_2_udemy_pricing_tiers() -> None:
    df = pd.read_csv(TABLES_DIR / "q3_udemy_price_tiers.csv")
    tier_order = ["Free ($0)", "Budget ($1-$50)", "Mid-Tier ($51-$120)", "Premium ($121-$200)"]
    df["price_tier"] = pd.Categorical(df["price_tier"], categories=tier_order, ordered=True)
    df = df.sort_values("price_tier")

    # Disable Matplotlib mathtext parsing so '$' in tier labels renders literally
    plt.rcParams["text.parse_math"] = False
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.5))

    # Left panel: Median Subscribers & Review Conversion %
    colors = [SLATE, "#60A5FA", TEAL, NAVY]
    bars = ax1.bar(df["price_tier"], df["median_subscribers"], color=colors, width=0.55)
    for bar, val in zip(bars, df["median_subscribers"]):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            val + 140,
            f"{int(val):,}",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#1E293B",
        )
    ax1.set_title("Median Subscribers vs. Review Conversion Rate", loc="left", pad=12)
    ax1.set_ylabel("Median Subscribers per Course", color=NAVY)
    ax1.set_ylim(0, 5700)
    ax1.tick_params(axis="x", rotation=15)

    ax1_twin = ax1.twinx()
    ax1_twin.plot(
        df["price_tier"],
        df["avg_review_conversion_pct"],
        color=CORAL,
        marker="o",
        linewidth=2.4,
        markersize=7,
        label="Avg Review Conversion (%)",
    )
    for x_idx, pct in enumerate(df["avg_review_conversion_pct"]):
        ax1_twin.text(
            x_idx,
            pct + 0.42,
            f"{pct:.2f}%",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color=CORAL,
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.88),
        )
    ax1_twin.set_ylabel("Avg Review Conversion (%)", color=CORAL)
    ax1_twin.set_ylim(0, 9.2)
    ax1_twin.grid(False)

    # Right panel: Catalog Share vs Est Gross Revenue Share
    paid_df = df[df["price_tier"] != "Free ($0)"].copy()
    total_rev = paid_df["total_est_gross_revenue_usd"].sum()
    paid_df["rev_share_pct"] = paid_df["total_est_gross_revenue_usd"] / total_rev * 100.0
    paid_df["rev_millions"] = paid_df["total_est_gross_revenue_usd"] / 1e6

    bars_r = ax2.barh(paid_df["price_tier"], paid_df["rev_millions"], color=["#60A5FA", TEAL, NAVY], height=0.5)
    for bar, rev_m, share in zip(bars_r, paid_df["rev_millions"], paid_df["rev_share_pct"]):
        ax2.text(
            rev_m + 10,
            bar.get_y() + bar.get_height() / 2,
            f"${rev_m:.1f}M ({share:.1f}%)",
            va="center",
            fontsize=9,
            fontweight="bold",
            color="#1E293B",
        )
    ax2.set_xlim(0, 810)
    ax2.set_xlabel("Estimated Gross List Revenue ($ Millions)")
    ax2.set_title("Premium ($121-$200): 70.8% of Paid Revenue", loc="left", pad=12)

    sns.despine(ax=ax1, right=False)
    sns.despine(ax=ax2)

    fig.suptitle(
        "Udemy Pricing Paradox: Free Leads Reach, Paid Leads Engagement, Premium Leads Revenue",
        fontsize=14,
        fontweight="bold",
        y=0.99,
    )
    fig.text(
        0.01,
        0.01,
        "Note: Budget ($1-$50) accounts for 55.3% of all courses yet only 10.4% of gross list-price revenue.",
        fontsize=8,
        color=SLATE,
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    fig.savefig(CHARTS_DIR / "02_udemy_pricing_tier_dynamics.png", dpi=300)
    plt.close(fig)


def chart_3_udemy_yearly_trends() -> None:
    df = pd.read_csv(TABLES_DIR / "q4_udemy_yearly_trends.csv")
    df = df.sort_values("published_year")

    fig, ax1 = plt.subplots(figsize=(10.5, 5.3))
    years = df["published_year"].astype(str)

    bars = ax1.bar(
        years,
        df["courses_published"],
        color="#93C5FD",
        edgecolor=NAVY,
        linewidth=0.8,
        width=0.55,
        label="New Courses Published",
    )
    for bar, val in zip(bars, df["courses_published"]):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            val + 25,
            f"{int(val):,}",
            ha="center",
            va="bottom",
            fontsize=9,
            color=NAVY,
            fontweight="bold",
        )
    ax1.set_ylabel("New Courses Published", color=NAVY, fontweight="bold")
    ax1.set_ylim(0, 1420)
    ax1.set_xlabel("Published Year")

    ax2 = ax1.twinx()
    ax2.plot(
        years,
        df["median_subscribers"],
        color=CORAL,
        marker="s",
        linewidth=2.5,
        markersize=6.5,
        label="Median Subscribers / Course",
    )
    for idx, med in enumerate(df["median_subscribers"]):
        offset = 580 if idx != 0 else 650
        ax2.text(
            idx,
            med + offset,
            f"{int(med):,}",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color=CORAL,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.88),
        )
    ax2.set_ylabel("Median Subscribers per Course", color=CORAL, fontweight="bold")
    ax2.set_ylim(0, 14800)
    ax2.grid(False)

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper center", frameon=True, facecolor="white", edgecolor="#CBD5E1")

    ax1.set_title(
        "Udemy Marketplace Growth (2011-2017): Supply Surge vs. Median Enrollment Dilution",
        loc="left",
        pad=14,
    )
    fig.text(
        0.01,
        0.01,
        "Note: 2017 reflects partial-year data in the source scrape and shorter course tenure on the platform.",
        fontsize=8,
        color=SLATE,
    )
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(CHARTS_DIR / "03_udemy_yearly_growth_saturation.png", dpi=300)
    plt.close(fig)


def chart_4_coursera_partners_and_types() -> None:
    pt_df = pd.read_csv(TABLES_DIR / "q5_coursera_product_types.csv")
    partner_df = pd.read_csv(TABLES_DIR / "q6_coursera_top_partners.csv").head(10)
    partner_df = partner_df.sort_values("total_enrollments", ascending=True)

    industry_partners = {"Google Cloud", "deeplearning.ai", "IBM", "Google", "Meta", "AWS"}
    partner_colors = [
        CORAL if p in industry_partners else NAVY for p in partner_df["partner"]
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.8), gridspec_kw={"width_ratios": [1, 1.35]})

    # Left: Product type median enrollments
    pt_df = pt_df.sort_values("median_enrollments", ascending=True)
    pt_colors = [SLATE, TEAL, AMBER]
    bars1 = ax1.barh(pt_df["learning_product_type"], pt_df["median_enrollments"] / 1000.0, color=pt_colors, height=0.5)
    for bar, med_k, rating, cnt in zip(
        bars1,
        pt_df["median_enrollments"] / 1000.0,
        pt_df["avg_rating"],
        pt_df["program_count"],
    ):
        ax1.text(
            med_k + 3,
            bar.get_y() + bar.get_height() / 2,
            f"{med_k:.0f}k  (n={int(cnt)}, {rating:.2f}/5)",
            va="center",
            fontsize=8.5,
            fontweight="bold",
            color="#1E293B",
        )
    ax1.set_xlim(0, 225)
    ax1.set_xlabel("Median Enrollments (Thousands)")
    ax1.set_title("Professional Certificates Achieve 3.2x Median Reach", loc="left", pad=12)

    # Right: Top 10 Partners
    bars2 = ax2.barh(partner_df["partner"], partner_df["total_enrollments"] / 1e6, color=partner_colors, height=0.6)
    for bar, val_m, cnt in zip(bars2, partner_df["total_enrollments"] / 1e6, partner_df["program_count"]):
        ax2.text(
            val_m + 0.12,
            bar.get_y() + bar.get_height() / 2,
            f"{val_m:.2f}M ({int(cnt)} progs)",
            va="center",
            fontsize=8.5,
            color="#1E293B",
        )
    ax2.set_xlim(0, 9.5)
    ax2.set_xlabel("Total Enrollments (Millions)")
    ax2.set_title("Top 10 Coursera Partners by Total Enrollment", loc="left", pad=12)

    # Custom legend for University vs Industry
    from matplotlib.patches import Patch

    legend_handles = [
        Patch(facecolor=NAVY, label="University Partner"),
        Patch(facecolor=CORAL, label="Industry Partner"),
    ]
    ax2.legend(handles=legend_handles, loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1")

    sns.despine(ax=ax1)
    sns.despine(ax=ax2)

    fig.suptitle(
        "Coursera Ecosystem: Credential Format Scale & University vs. Industry Partners",
        fontsize=14,
        fontweight="bold",
        y=0.99,
    )
    fig.text(
        0.01,
        0.01,
        "Source: Coursera Catalog Dataset (n = 1,000 programs). Partners filtered to >= 10 programs in catalog.",
        fontsize=8,
        color=SLATE,
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.94])
    fig.savefig(CHARTS_DIR / "04_coursera_product_types_and_partners.png", dpi=300)
    plt.close(fig)


def chart_5_coursera_top_skills() -> None:
    df = pd.read_csv(TABLES_DIR / "q7_coursera_top_skills.csv").head(15)
    df = df.sort_values("total_enrolled_reach", ascending=True)

    fig, ax = plt.subplots(figsize=(11, 6.2))
    reach_m = df["total_enrolled_reach"] / 1e6

    # Highlight Data & Tech skills in Teal, others in Slate
    data_tech_keywords = {
        "Python",
        "Machine Learning",
        "Data",
        "SQL",
        "R Programming",
        "Artificial Neural",
        "Computer Programming",
        "Debugging",
    }
    colors = [
        TEAL if any(k in s for k in data_tech_keywords) else "#94A3B8"
        for s in df["skill"]
    ]

    bars = ax.barh(df["skill"], reach_m, color=colors, height=0.62)
    for bar, m_val, c_cnt, rating in zip(bars, reach_m, df["course_count"], df["avg_rating"]):
        ax.text(
            m_val + 0.16,
            bar.get_y() + bar.get_height() / 2,
            f"{m_val:.2f}M  |  {int(c_cnt)} courses ({rating:.2f}/5)",
            va="center",
            fontsize=8.5,
            color="#1E293B",
        )

    ax.set_xlim(0, 13.8)
    ax.set_xlabel("Cumulative Enrolled Learner Reach (Millions)")
    ax.set_title(
        "Top 15 Coursera Skills by Learner Reach: Python, ML & Data Analysis Lead Demand",
        loc="left",
        pad=14,
    )
    sns.despine(left=True)

    from matplotlib.patches import Patch

    ax.legend(
        handles=[
            Patch(facecolor=TEAL, label="Data, Programming & AI Skills"),
            Patch(facecolor="#94A3B8", label="Communication & Business Skills"),
        ],
        loc="lower right",
        frameon=True,
        facecolor="white",
        edgecolor="#CBD5E1",
    )
    fig.text(
        0.01,
        0.01,
        "Source: Normalized Coursera skills mapping (n = 729 courses with tagged skills, min >= 5 courses per skill).",
        fontsize=8,
        color=SLATE,
    )
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(CHARTS_DIR / "05_coursera_top_skills_demand.png", dpi=300)
    plt.close(fig)


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    configure_style()
    chart_1_udemy_subject_dominance()
    chart_2_udemy_pricing_tiers()
    chart_3_udemy_yearly_trends()
    chart_4_coursera_partners_and_types()
    chart_5_coursera_top_skills()
    print(f"Generated 5 publication-grade PNG charts in {CHARTS_DIR}")


if __name__ == "__main__":
    main()
