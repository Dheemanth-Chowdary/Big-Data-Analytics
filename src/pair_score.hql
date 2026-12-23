-- Module 4: Pair Score = reaction rate with A + B / higher rate with A or B alone.
-- "A alone" means reports that list A but not B.
CREATE DATABASE IF NOT EXISTS medialert;
USE medialert;

-- External table: Hive reads the MapReduce output where it is.
DROP TABLE IF EXISTS counts;
CREATE EXTERNAL TABLE counts (rec_type STRING, med_a STRING, med_b STRING, reaction STRING, n BIGINT)
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
LOCATION '${hivevar:ROOT}/counts';

-- Internal table: Hive owns this data.
DROP TABLE IF EXISTS pair_scores;
CREATE TABLE pair_scores STORED AS ORC AS
SELECT med_a, med_b, reaction, n_pair_reaction, n_pair,
       rate_pair, rate_a, rate_b,
       CASE WHEN GREATEST(rate_a, rate_b) > 0 THEN rate_pair / GREATEST(rate_a, rate_b) END AS pair_score
FROM (
  SELECT p.med_a, p.med_b, p.reaction, p.n AS n_pair_reaction, pt.n AS n_pair,
         p.n / pt.n AS rate_pair,
         (sa.n - p.n) / (ta.n - pt.n) AS rate_a,
         (sb.n - p.n) / (tb.n - pt.n) AS rate_b
  FROM (SELECT * FROM counts WHERE rec_type = 'P' AND reaction <> '*ALL*' AND n >= ${hivevar:MIN_REPORTS}) p
  JOIN (SELECT * FROM counts WHERE rec_type = 'P' AND reaction = '*ALL*') pt
    ON p.med_a = pt.med_a AND p.med_b = pt.med_b
  JOIN (SELECT * FROM counts WHERE rec_type = 'S' AND reaction <> '*ALL*') sa
    ON p.med_a = sa.med_a AND p.reaction = sa.reaction
  JOIN (SELECT * FROM counts WHERE rec_type = 'S' AND reaction <> '*ALL*') sb
    ON p.med_b = sb.med_a AND p.reaction = sb.reaction
  JOIN (SELECT * FROM counts WHERE rec_type = 'S' AND reaction = '*ALL*') ta
    ON p.med_a = ta.med_a
  JOIN (SELECT * FROM counts WHERE rec_type = 'S' AND reaction = '*ALL*') tb
    ON p.med_b = tb.med_a
  WHERE ta.n > pt.n AND tb.n > pt.n
    -- The comparison rate needs enough reports too, or the score becomes huge by chance.
    AND GREATEST(sa.n - p.n, sb.n - p.n) >= ${hivevar:MIN_ALONE}
) rates;

INSERT OVERWRITE DIRECTORY '${hivevar:ROOT}/scores'
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
SELECT * FROM pair_scores;

SELECT med_a, med_b, reaction, n_pair_reaction, ROUND(pair_score, 2) AS score
FROM pair_scores WHERE pair_score IS NOT NULL
ORDER BY score DESC, n_pair_reaction DESC LIMIT 10;
