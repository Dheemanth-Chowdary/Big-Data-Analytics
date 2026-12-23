#!/bin/bash
# Module 4: calculate and rank the Pair Score with Hive.
source /project/scripts/common.sh
cd "$WORK"
hive --hivevar ROOT="$HDFS_ROOT" --hivevar MIN_REPORTS="$MIN_REPORTS" \
  --hivevar MIN_ALONE="$MIN_ALONE" -f "$PROJECT/src/pair_score.hql"
hdfs dfs -cat "$HDFS_ROOT/scores/*" > "$WORK/scores.tsv"
metric min_reports "$MIN_REPORTS"; metric min_alone "$MIN_ALONE"
metric max_medicines "$MAX_MEDICINES"; metric max_reactions "$MAX_REACTIONS"
metric scored_rows "$(wc -l < "$WORK/scores.tsv")"
# Raw counts of the known interactions, so that rare ones can be reported honestly.
hdfs dfs -cat "$HDFS_ROOT/counts/part-*" | python3 "$PROJECT/src/known_counts.py" > "$WORK/known_counts.tsv"
[ -s "$WORK/scores.tsv" ] || { echo "No scores were produced"; exit 1; }
