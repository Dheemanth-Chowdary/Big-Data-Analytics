#!/bin/bash
# Module 2: clean and join the reports with Apache Pig.
source /project/scripts/common.sh
hdfs dfs -rm -r -f -skipTrash "$HDFS_ROOT/clean" "$HDFS_ROOT/clean_stats"
cd "$WORK"
pig -x mapreduce -param ROOT="$HDFS_ROOT" \
  -param MAX_MEDICINES="$MAX_MEDICINES" -param MAX_REACTIONS="$MAX_REACTIONS" -f "$PROJECT/src/clean.pig"
while IFS=$'\t' read -r name value; do metric "$name" "$value"; done \
  < <(hdfs dfs -cat "$HDFS_ROOT/clean_stats/*/part-*")
CLEAN=$(grep '^clean_reports=' "$WORK/metrics.txt" | tail -1 | cut -d= -f2)
[ "${CLEAN:-0}" -gt 1000 ] ||
  { echo "Only ${CLEAN:-0} clean reports. Something is wrong with the input."; exit 1; }
say "Sample of clean data: report, medicines, reactions"
hdfs dfs -cat "$HDFS_ROOT/clean/part-*" 2>/dev/null | head -n 5 | cut -c1-200 || true
