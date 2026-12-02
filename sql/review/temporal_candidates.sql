-- week_history and user_funnel contain only events strictly before the cutoff.
WITH pair AS (
    SELECT user_id, item_id, category_id, count(*) AS keys, sum(raw_count) AS records,
           sum(CASE WHEN behavior_type = 4 THEN raw_count ELSE 0 END) AS buys,
           bool_or(behavior_type = 1) AS viewed, count(DISTINCT event_date) AS days,
           max(event_time) AS latest
    FROM week_history GROUP BY user_id, item_id, category_id
), users AS (
    SELECT user_id, count(*) AS keys, sum(raw_count) AS records,
           sum(CASE WHEN behavior_type = 4 THEN raw_count ELSE 0 END) AS buys,
           count(DISTINCT event_date) AS days
    FROM week_history GROUP BY user_id
), items AS (
    SELECT item_id, count(DISTINCT event_date) AS days
    FROM week_history GROUP BY item_id
), item_totals AS (
    SELECT item_id, sum(buys)/sum(records) AS buy_share,
           count(*) FILTER (WHERE viewed AND buys > 0)::DOUBLE
               / nullif(count(*) FILTER (WHERE viewed), 0) AS coverage
    FROM pair GROUP BY item_id
), user_cat AS (
    SELECT user_id, category_id, sum(keys) AS keys, sum(buys) AS buys,
           sum(records) AS records, max(sum(keys)) OVER (PARTITION BY user_id) AS top_keys
    FROM pair GROUP BY user_id, category_id
), categories AS (
    SELECT category_id, sum(buys)/sum(records) AS buy_share
    FROM user_cat GROUP BY category_id
), outcomes AS (
    SELECT user_id, item_id, min(CAST(event_time AS DATE)) AS first_purchase
    FROM all_keys WHERE behavior_type = 4 AND event_time >= $anchor AND event_time < $end
    GROUP BY user_id, item_id
)
SELECT p.user_id, p.item_id, p.category_id, p.latest, o.first_purchase,
       (o.first_purchase IS NOT NULL)::TINYINT AS target,
       u.buys/u.records AS user_purchase_record_share_7d,
       it.buy_share AS item_purchase_record_share_7d,
       c.buy_share AS category_purchase_record_share_7d,
       p.buys/p.records AS pair_purchase_record_share_7d,
       uc.buys/uc.records AS user_category_purchase_record_share_7d,
       (u.records-u.keys)/u.records AS user_extra_same_key_share_7d,
       (p.records-p.keys)/p.records AS pair_extra_same_key_share_7d,
       u.days/7.0 AS user_active_day_share_7d,
       i.days/7.0 AS item_active_day_share_7d,
       p.days/7.0 AS pair_active_day_share_7d,
       uc.top_keys/u.keys AS user_top_category_key_share_7d,
       uc.keys/u.keys AS user_category_key_share_7d,
       p.keys/u.keys AS pair_user_key_share_7d,
       it.coverage AS item_same_window_purchase_coverage_7d,
       f.user_funnel_pv_to_cart_rate_7d, f.user_funnel_fav_to_buy_rate_7d
FROM pair p
JOIN users u USING (user_id)
JOIN user_cat uc USING (user_id, category_id)
JOIN items i USING (item_id)
JOIN item_totals it USING (item_id)
JOIN categories c USING (category_id)
JOIN user_funnel f USING (user_id)
LEFT JOIN outcomes o USING (user_id, item_id)
ORDER BY p.user_id, p.item_id
