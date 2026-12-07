-- Review-weighted satisfaction, not active-player retention.
SELECT game, count(*) AS review_count, avg(positive) AS positive_rate,
       median(playtime_hours) AS median_hours_at_review
FROM reviews GROUP BY game ORDER BY review_count DESC;

SELECT game, date_trunc('week', timestamp) AS week,
       count(*) AS reviews, avg(positive) AS positive_rate
FROM reviews GROUP BY game, week ORDER BY game, week;
