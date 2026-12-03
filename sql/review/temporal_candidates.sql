-- The 16 feature columns come from the same strictly historical view as inference.
WITH outcomes AS (
    SELECT user_id, item_id, min(CAST(event_time AS DATE)) AS first_purchase
    FROM all_keys WHERE behavior_type = 4 AND event_time >= $anchor AND event_time < $end
    GROUP BY user_id, item_id
)
SELECT p.user_id, p.item_id, p.category_id, p.latest, o.first_purchase,
       (o.first_purchase IS NOT NULL)::TINYINT AS target,
       p.* EXCLUDE (user_id, item_id, category_id, latest)
FROM prior_candidates p LEFT JOIN outcomes o USING (user_id, item_id)
ORDER BY p.user_id, p.item_id
