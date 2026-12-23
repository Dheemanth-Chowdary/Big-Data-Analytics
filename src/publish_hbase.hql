-- Module 5: a Hive table that is stored in HBase. Writing to it fills HBase.
-- The row key starts with the pair, so one short scan finds every reaction of that pair.
USE medialert;
DROP TABLE IF EXISTS pair_index;
CREATE EXTERNAL TABLE pair_index (rowkey STRING, reaction STRING, reports STRING, pair_reports STRING,
  rate_pair STRING, rate_a STRING, rate_b STRING, score STRING)
STORED BY 'org.apache.hadoop.hive.hbase.HBaseStorageHandler'
WITH SERDEPROPERTIES ('hbase.columns.mapping' =
  ':key,s:reaction,s:reports,s:pair_reports,s:rate_pair,s:rate_a,s:rate_b,s:score')
TBLPROPERTIES ('hbase.table.name' = 'pair_index');

INSERT INTO TABLE pair_index
SELECT CONCAT(med_a, '|', med_b, '|', LPAD(CAST(rn AS STRING), 5, '0')), reaction,
       CAST(n_pair_reaction AS STRING), CAST(n_pair AS STRING),
       CAST(ROUND(rate_pair, 6) AS STRING), CAST(ROUND(rate_a, 6) AS STRING),
       CAST(ROUND(rate_b, 6) AS STRING), COALESCE(CAST(ROUND(pair_score, 3) AS STRING), '')
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY med_a, med_b
             ORDER BY pair_score DESC, n_pair_reaction DESC, reaction) AS rn
      FROM pair_scores) ranked;
