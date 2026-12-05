"""
01_clean_data.py
----------------
Data cleaning, standardization, and feature engineering pipeline for the
Udemy & Coursera Course Analysis portfolio project.

Outputs:
    - data/processed/udemy_clean.csv
    - data/processed/coursera_clean.csv
    - data/processed/coursera_skills.csv   (normalized 1-to-many skills table)
    - data/processed/combined_courses.csv  (harmonized cross-platform table)
    - data/processed/courses.duckdb        (DuckDB database for SQL analysis)
"""

from __future__ import annotations

import ast
import os
import re
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

# Coursera month-to-hour conversion assumption (~4 hours/week * 4 weeks/month)
HOURS_PER_COURSERA_MONTH = 16.0


def standardize_level(level: str) -> str:
    """Map platform-specific difficulty labels to a consistent taxonomy."""
    if pd.isna(level):
        return "Unknown"
    val = str(level).strip().lower()
    if "beginner" in val:
        return "Beginner"
    if "intermediate" in val:
        return "Intermediate"
    if "expert" in val or "advanced" in val:
        return "Advanced / Expert"
    if "all" in val or "mixed" in val:
        return "All Levels / Mixed"
    return str(level).strip()


def assign_price_tier(price: float, is_paid: bool) -> str:
    """Bucket Udemy course list prices into interpretable pricing tiers."""
    if not is_paid or price == 0:
        return "Free ($0)"
    if price <= 50:
        return "Budget ($1-$50)"
    if price <= 120:
        return "Mid-Tier ($51-$120)"
    return "Premium ($121-$200)"


def parse_coursera_duration(raw_val: str) -> tuple[float | None, str | None, float | None]:
    """
    Parse strings such as '10 months', '19 hours', or 'Missing'.
    Returns (numeric_value, unit, estimated_hours).
    """
    if pd.isna(raw_val):
        return None, None, None
    text = str(raw_val).strip()
    if text.lower() in {"missing", "", "nan"}:
        return None, None, None

    match = re.match(r"^(\d+(?:\.\d+)?)\s+(hour|hours|month|months)$", text, re.IGNORECASE)
    if not match:
        return None, None, None

    value = float(match.group(1))
    unit_raw = match.group(2).lower()
    unit = "hours" if unit_raw.startswith("hour") else "months"
    est_hours = value if unit == "hours" else round(value * HOURS_PER_COURSERA_MONTH, 1)
    return value, unit, est_hours


def parse_python_list_string(raw_val: str, drop_missing: bool = True) -> list[str]:
    """Safely parse stringified Python lists and strip placeholder 'Missing' tokens."""
    if pd.isna(raw_val):
        return []
    try:
        parsed = ast.literal_eval(str(raw_val))
        if not isinstance(parsed, list):
            return []
        cleaned = [str(item).strip() for item in parsed if str(item).strip()]
        if drop_missing:
            cleaned = [item for item in cleaned if item.lower() != "missing"]
        return cleaned
    except (ValueError, SyntaxError):
        return []


def clean_udemy(raw_path: Path) -> tuple[pd.DataFrame, dict]:
    """Load, deduplicate, and engineer features for the Udemy course dataset."""
    df_raw = pd.read_csv(raw_path)
    raw_rows = len(df_raw)

    # Remove exact duplicate rows and duplicate course_id records
    df = df_raw.drop_duplicates().drop_duplicates(subset=["course_id"], keep="first").copy()
    dedup_removed = raw_rows - len(df)

    # Parse timestamps and derive calendar fields
    ts = pd.to_datetime(df["published_timestamp"], utc=True, errors="coerce")
    df["published_date"] = ts.dt.strftime("%Y-%m-%d")
    df["published_year"] = ts.dt.year.astype("Int64")
    df["published_quarter"] = ts.dt.tz_localize(None).dt.to_period("Q").astype(str)

    # Standardize text & levels
    df["course_title"] = df["course_title"].astype(str).str.strip()
    df["subject"] = df["subject"].astype(str).str.strip()
    df["level"] = df["level"].astype(str).str.strip()
    df["level_std"] = df["level"].apply(standardize_level)

    # Quality flags & business KPIs
    df["is_zero_content"] = (df["num_lectures"] <= 0) | (df["content_duration"] <= 0)
    df["is_zero_subscribers"] = df["num_subscribers"] <= 0
    df["price_tier"] = [assign_price_tier(p, paid) for p, paid in zip(df["price"], df["is_paid"])]

    # List-price gross revenue proxy (caveat: excludes Udemy promotional discounts)
    df["est_gross_revenue_usd"] = (df["price"] * df["num_subscribers"]).astype(float)
    df["review_conversion_pct"] = np.where(
        df["num_subscribers"] > 0,
        np.round((df["num_reviews"] / df["num_subscribers"]) * 100.0, 2),
        np.nan,
    )
    df["avg_lecture_minutes"] = np.where(
        df["num_lectures"] > 0,
        np.round((df["content_duration"] * 60.0) / df["num_lectures"], 1),
        np.nan,
    )

    stats = {
        "raw_rows": raw_rows,
        "clean_rows": len(df),
        "duplicates_removed": dedup_removed,
        "zero_content_flagged": int(df["is_zero_content"].sum()),
        "zero_subscriber_courses": int(df["is_zero_subscribers"].sum()),
    }
    return df, stats


def clean_coursera(raw_path: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Load, clean, and normalize skills for the Coursera course dataset."""
    df_raw = pd.read_csv(raw_path)
    raw_rows = len(df_raw)
    df = df_raw.drop_duplicates(subset=["course_url"], keep="first").copy()

    # Create deterministic surrogate key for relational joins
    df.insert(0, "coursera_id", [f"CRS-{i:04d}" for i in range(1, len(df) + 1)])

    df["course_name"] = df["course_name"].astype(str).str.strip()
    df["learning_product_type"] = df["learning_product_type"].astype(str).str.strip().str.title()
    df["course_provided_by"] = df["course_provided_by"].astype(str).str.strip()
    df["course_difficulty"] = df["course_difficulty"].astype(str).str.strip()
    df["level_std"] = df["course_difficulty"].apply(standardize_level)

    # Parse durations into numeric hours estimate
    parsed_dur = df["estimated_time_to_complete"].apply(parse_coursera_duration)
    df["duration_value"] = [x[0] for x in parsed_dur]
    df["duration_unit"] = [x[1] for x in parsed_dur]
    df["duration_hours_est"] = [x[2] for x in parsed_dur]

    # Parse stringified skills & instructors
    skills_list = df["skills"].apply(lambda s: parse_python_list_string(s, drop_missing=True))
    instructors_list = df["instructors"].apply(lambda s: parse_python_list_string(s, drop_missing=True))

    df["skill_count"] = skills_list.apply(len)
    df["instructor_count"] = instructors_list.apply(len)
    df["skills_clean"] = skills_list.apply(lambda lst: ", ".join(lst) if lst else None)
    df["instructors_clean"] = instructors_list.apply(lambda lst: ", ".join(lst) if lst else None)

    # Career outcome flags & engagement ratios
    df["has_career_outcomes"] = (
        df["percentage_of_new_career_starts"].notna()
        | df["percentage_of_pay_increase_or_promotion"].notna()
    )
    df["rating_participation_pct"] = np.where(
        df["enrolled_student_count"].notna() & (df["enrolled_student_count"] > 0),
        np.round((df["course_rated_by"] / df["enrolled_student_count"]) * 100.0, 2),
        np.nan,
    )

    # Build normalized 1-to-many skills table for SQL JOIN analysis
    skill_rows = []
    for cid, cname, ptype, enrolled, rating, slist in zip(
        df["coursera_id"],
        df["course_name"],
        df["learning_product_type"],
        df["enrolled_student_count"],
        df["course_rating"],
        skills_list,
    ):
        for skill in slist:
            skill_rows.append(
                {
                    "coursera_id": cid,
                    "course_name": cname,
                    "learning_product_type": ptype,
                    "skill": skill,
                }
            )
    df_skills = pd.DataFrame(skill_rows).drop_duplicates()

    # Drop verbose raw multiline description & raw list strings from clean analytics CSV
    # (keep description_char_len as a lightweight feature)
    df["description_word_count"] = (
        df["description"].fillna("").astype(str).apply(lambda t: len(t.split()))
    )
    df_clean = df.drop(columns=["skills", "instructors", "description"])

    stats = {
        "raw_rows": raw_rows,
        "clean_rows": len(df_clean),
        "missing_duration_converted": int(df_clean["duration_hours_est"].isna().sum()),
        "courses_with_skills": int((df_clean["skill_count"] > 0).sum()),
        "courses_with_missing_skills": int((df_clean["skill_count"] == 0).sum()),
        "total_skill_mappings": len(df_skills),
        "unique_skills": int(df_skills["skill"].nunique()),
        "courses_with_career_outcomes": int(df_clean["has_career_outcomes"].sum()),
        "null_enrollments": int(df_clean["enrolled_student_count"].isna().sum()),
        "null_ratings": int(df_clean["course_rating"].isna().sum()),
    }
    return df_clean, df_skills, stats


def build_combined_table(udemy_df: pd.DataFrame, coursera_df: pd.DataFrame) -> pd.DataFrame:
    """Create a harmonized cross-platform dataset for direct platform comparisons."""
    u_part = pd.DataFrame(
        {
            "platform": "Udemy",
            "platform_course_id": udemy_df["course_id"].astype(str),
            "course_title": udemy_df["course_title"],
            "category_or_product_type": udemy_df["subject"],
            "provider_or_subject": udemy_df["subject"],
            "level_std": udemy_df["level_std"],
            "enrollments": udemy_df["num_subscribers"].astype(float),
            "review_or_rating_count": udemy_df["num_reviews"].astype(float),
            "rating": np.nan,
            "duration_hours_est": udemy_df["content_duration"].astype(float),
            "pricing_model": np.where(udemy_df["is_paid"], "Paid (One-Time)", "Free"),
            "price_usd": udemy_df["price"].astype(float),
            "course_url": udemy_df["url"],
        }
    )

    c_part = pd.DataFrame(
        {
            "platform": "Coursera",
            "platform_course_id": coursera_df["coursera_id"],
            "course_title": coursera_df["course_name"],
            "category_or_product_type": coursera_df["learning_product_type"],
            "provider_or_subject": coursera_df["course_provided_by"],
            "level_std": coursera_df["level_std"],
            "enrollments": coursera_df["enrolled_student_count"].astype(float),
            "review_or_rating_count": coursera_df["course_rated_by"].astype(float),
            "rating": coursera_df["course_rating"].astype(float),
            "duration_hours_est": coursera_df["duration_hours_est"].astype(float),
            "pricing_model": "Subscription / Audit",
            "price_usd": np.nan,
            "course_url": coursera_df["course_url"],
        }
    )

    return pd.concat([u_part, c_part], ignore_index=True)


def save_to_duckdb(
    db_path: Path,
    udemy_df: pd.DataFrame,
    coursera_df: pd.DataFrame,
    skills_df: pd.DataFrame,
    combined_df: pd.DataFrame,
) -> None:
    """Persist cleaned tables into a local DuckDB database for SQL analysis."""
    if db_path.exists():
        db_path.unlink()
    con = duckdb.connect(str(db_path))
    con.register("udemy_df", udemy_df)
    con.register("coursera_df", coursera_df)
    con.register("skills_df", skills_df)
    con.register("combined_df", combined_df)

    con.execute("CREATE TABLE udemy_courses AS SELECT * FROM udemy_df")
    con.execute("CREATE TABLE coursera_courses AS SELECT * FROM coursera_df")
    con.execute("CREATE TABLE coursera_skills AS SELECT * FROM skills_df")
    con.execute("CREATE TABLE combined_courses AS SELECT * FROM combined_df")
    con.close()


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    udemy_clean, udemy_stats = clean_udemy(RAW_DIR / "udemy_courses.csv")
    coursera_clean, coursera_skills, coursera_stats = clean_coursera(RAW_DIR / "coursera_courses.csv")
    combined = build_combined_table(udemy_clean, coursera_clean)

    udemy_clean.to_csv(PROCESSED_DIR / "udemy_clean.csv", index=False)
    coursera_clean.to_csv(PROCESSED_DIR / "coursera_clean.csv", index=False)
    coursera_skills.to_csv(PROCESSED_DIR / "coursera_skills.csv", index=False)
    combined.to_csv(PROCESSED_DIR / "combined_courses.csv", index=False)

    db_path = PROCESSED_DIR / "courses.duckdb"
    save_to_duckdb(db_path, udemy_clean, coursera_clean, coursera_skills, combined)

    print("=== DATA CLEANING SUMMARY ===")
    print("Udemy:", udemy_stats)
    print("Coursera:", coursera_stats)
    print(f"Combined cross-platform rows: {len(combined)}")
    print(f"Saved processed CSVs and DuckDB database to: {PROCESSED_DIR}")


if __name__ == "__main__":
    main()
