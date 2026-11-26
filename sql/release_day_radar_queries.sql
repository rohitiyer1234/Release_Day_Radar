SELECT title, day1to3_total_cr
FROM films
ORDER BY day1to3_total_cr DESC;

SELECT
    f.title,
    t.view_count,
    t.like_count,
    t.views_per_day
FROM films f
JOIN trailers t ON f.film_id = t.film_id
ORDER BY t.view_count DESC;

SELECT
    f.title,
    c.sentiment,
    COUNT(*) AS comment_count
FROM films f
JOIN youtube_comments c
    ON f.film_id = c.film_id
GROUP BY f.title, c.sentiment
ORDER BY f.title, comment_count DESC;

SELECT
    f.title,
    f.day1to3_total_cr,
    t.view_count,
    t.likes_per_1000_views,
    t.views_per_day
FROM films f
JOIN trailers t
    ON f.film_id = t.film_id
ORDER BY f.day1to3_total_cr DESC;

SELECT
    f.title,
    COUNT(c.comment_id) AS total_comments,
    SUM(c.sentiment = 'Positive') AS positive_comments,
    ROUND(
        100.0 * SUM(c.sentiment = 'Positive')
        / COUNT(c.comment_id), 2
    ) AS positive_percentage
FROM films f
JOIN youtube_comments c
    ON f.film_id = c.film_id
GROUP BY f.film_id, f.title
ORDER BY positive_percentage DESC;