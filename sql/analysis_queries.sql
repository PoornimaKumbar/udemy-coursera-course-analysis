-- =============================================================================
-- Udemy & Coursera Course Analysis - Business SQL Queries (DuckDB)
-- Author: Data Analyst Portfolio Project
-- Tables: udemy_courses, coursera_courses, coursera_skills, combined_courses
-- =============================================================================

-- Q1: Cross-Platform Executive Summary
-- name: q1_platform_summary
SELECT
    platform,
    COUNT(*) AS total_courses,
    ROUND(SUM(enrollments), 0) AS total_enrollments,
    ROUND(AVG(enrollments), 1) AS avg_enrollments,
    ROUND(MEDIAN(enrollments), 1) AS median_enrollments,
    ROUND(MEDIAN(duration_hours_est), 1) AS median_duration_hours,
    ROUND(AVG(review_or_rating_count), 1) AS avg_reviews_or_ratings,
    ROUND(AVG(rating), 2) AS avg_coursera_rating
FROM combined_courses
GROUP BY platform
ORDER BY total_enrollments DESC;


-- Q2: Udemy Subject Performance & Gross List-Price Revenue Proxy
-- name: q2_udemy_subject_performance
WITH subject_stats AS (
    SELECT
        subject,
        COUNT(*) AS course_count,
        SUM(CASE WHEN NOT is_paid THEN 1 ELSE 0 END) AS free_courses,
        ROUND(AVG(CASE WHEN is_paid THEN price END), 2) AS avg_paid_price_usd,
        SUM(num_subscribers) AS total_subscribers,
        ROUND(MEDIAN(num_subscribers), 0) AS median_subscribers,
        SUM(est_gross_revenue_usd) AS total_est_gross_revenue_usd,
        ROUND(AVG(content_duration), 2) AS avg_duration_hours,
        ROUND(AVG(review_conversion_pct), 2) AS avg_review_conversion_pct
    FROM udemy_courses
    GROUP BY subject
)
SELECT
    subject,
    course_count,
    ROUND(100.0 * course_count / SUM(course_count) OVER (), 1) AS catalog_share_pct,
    free_courses,
    avg_paid_price_usd,
    total_subscribers,
    ROUND(100.0 * total_subscribers / SUM(total_subscribers) OVER (), 1) AS subscriber_share_pct,
    median_subscribers,
    total_est_gross_revenue_usd,
    ROUND(100.0 * total_est_gross_revenue_usd / SUM(total_est_gross_revenue_usd) OVER (), 1) AS revenue_share_pct,
    avg_duration_hours,
    avg_review_conversion_pct
FROM subject_stats
ORDER BY total_subscribers DESC;


-- Q3: Udemy Pricing Tier & Free vs Paid Engagement Comparison
-- name: q3_udemy_price_tiers
SELECT
    price_tier,
    COUNT(*) AS course_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS course_share_pct,
    SUM(num_subscribers) AS total_subscribers,
    ROUND(AVG(num_subscribers), 0) AS avg_subscribers,
    ROUND(MEDIAN(num_subscribers), 0) AS median_subscribers,
    ROUND(MEDIAN(num_reviews), 0) AS median_reviews,
    ROUND(AVG(review_conversion_pct), 2) AS avg_review_conversion_pct,
    ROUND(SUM(est_gross_revenue_usd), 0) AS total_est_gross_revenue_usd
FROM udemy_courses
GROUP BY price_tier
ORDER BY median_subscribers DESC;


-- Q4: Udemy Yearly Publishing Growth & Cohort Engagement
-- name: q4_udemy_yearly_trends
WITH yearly AS (
    SELECT
        published_year,
        COUNT(*) AS courses_published,
        SUM(num_subscribers) AS total_subscribers,
        ROUND(MEDIAN(num_subscribers), 0) AS median_subscribers,
        ROUND(AVG(CASE WHEN is_paid THEN price END), 2) AS avg_paid_price_usd
    FROM udemy_courses
    GROUP BY published_year
)
SELECT
    published_year,
    courses_published,
    LAG(courses_published) OVER (ORDER BY published_year) AS prev_year_courses,
    ROUND(
        100.0 * (courses_published - LAG(courses_published) OVER (ORDER BY published_year))
        / NULLIF(LAG(courses_published) OVER (ORDER BY published_year), 0),
        1
    ) AS yoy_course_growth_pct,
    total_subscribers,
    median_subscribers,
    avg_paid_price_usd
FROM yearly
ORDER BY published_year;


-- Q5: Coursera Learning Product Types & Career Outcome Metrics
-- name: q5_coursera_product_types
SELECT
    learning_product_type,
    COUNT(*) AS program_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS catalog_share_pct,
    ROUND(SUM(enrolled_student_count), 0) AS total_enrollments,
    ROUND(MEDIAN(enrolled_student_count), 0) AS median_enrollments,
    ROUND(AVG(course_rating), 2) AS avg_rating,
    ROUND(MEDIAN(duration_hours_est), 1) AS median_est_hours,
    SUM(CASE WHEN has_career_outcomes THEN 1 ELSE 0 END) AS programs_with_outcome_data,
    ROUND(AVG(percentage_of_new_career_starts), 1) AS avg_new_career_starts_pct,
    ROUND(AVG(percentage_of_pay_increase_or_promotion), 1) AS avg_pay_or_promo_pct
FROM coursera_courses
GROUP BY learning_product_type
ORDER BY total_enrollments DESC;


-- Q6: Top Coursera Partner Institutions (>= 10 Programs) Ranked by Total Enrollment
-- name: q6_coursera_top_partners
WITH partner_metrics AS (
    SELECT
        course_provided_by AS partner,
        COUNT(*) AS program_count,
        ROUND(SUM(enrolled_student_count), 0) AS total_enrollments,
        ROUND(MEDIAN(enrolled_student_count), 0) AS median_enrollments,
        ROUND(AVG(course_rating), 2) AS avg_rating,
        ROUND(AVG(percentage_of_new_career_starts), 1) AS avg_new_career_starts_pct
    FROM coursera_courses
    GROUP BY course_provided_by
    HAVING COUNT(*) >= 10
)
SELECT
    RANK() OVER (ORDER BY total_enrollments DESC) AS enrollment_rank,
    partner,
    program_count,
    total_enrollments,
    median_enrollments,
    avg_rating,
    avg_new_career_starts_pct
FROM partner_metrics
ORDER BY enrollment_rank
LIMIT 15;


-- Q7: Top 20 High-Demand Skills on Coursera (Normalized Relational JOIN)
-- name: q7_coursera_top_skills
SELECT
    s.skill,
    COUNT(DISTINCT s.coursera_id) AS course_count,
    ROUND(SUM(c.enrolled_student_count), 0) AS total_enrolled_reach,
    ROUND(MEDIAN(c.enrolled_student_count), 0) AS median_course_enrollment,
    ROUND(AVG(c.course_rating), 2) AS avg_rating,
    ROUND(AVG(c.percentage_of_new_career_starts), 1) AS avg_new_career_starts_pct
FROM coursera_skills AS s
INNER JOIN coursera_courses AS c
    ON s.coursera_id = c.coursera_id
GROUP BY s.skill
HAVING COUNT(DISTINCT s.coursera_id) >= 5
ORDER BY total_enrolled_reach DESC
LIMIT 20;


-- Q8: Top 3 Most-Subscribed Courses per Subject on Udemy (Window Function)
-- name: q8_udemy_top3_by_subject
WITH ranked_courses AS (
    SELECT
        subject,
        course_title,
        is_paid,
        price,
        num_subscribers,
        num_reviews,
        est_gross_revenue_usd,
        ROW_NUMBER() OVER (
            PARTITION BY subject
            ORDER BY num_subscribers DESC, num_reviews DESC
        ) AS rank_in_subject
    FROM udemy_courses
)
SELECT
    subject,
    rank_in_subject,
    course_title,
    is_paid,
    price,
    num_subscribers,
    num_reviews,
    est_gross_revenue_usd
FROM ranked_courses
WHERE rank_in_subject <= 3
ORDER BY subject, rank_in_subject;
