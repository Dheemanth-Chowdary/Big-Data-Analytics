#!/bin/bash
# Module 3: count medicine pairs and reactions with Hadoop Streaming.
source /project/scripts/common.sh
hdfs dfs -rm -r -f -skipTrash "$HDFS_ROOT/counts"
JAR=$(ls "$HADOOP_HOME"/share/hadoop/tools/lib/hadoop-streaming-*.jar)
hadoop jar "$JAR" \
  -D mapreduce.job.name="MediAlert pair count" \
  -D mapreduce.job.reduces=2 \
  -files "$PROJECT/src/mapper.py,$PROJECT/src/reducer.py,$PROJECT/config/ignored_reactions.txt" \
  -mapper "python3 mapper.py" \
  -combiner "python3 reducer.py combine" \
  -reducer "python3 reducer.py" \
  -input "$HDFS_ROOT/clean" -output "$HDFS_ROOT/counts"
ROWS=$(hdfs dfs -cat "$HDFS_ROOT/counts/part-*" | wc -l)
metric count_rows "$ROWS"
[ "$ROWS" -gt 0 ] || { echo "MapReduce produced no rows"; exit 1; }
say "Sample of MapReduce output"
hdfs dfs -cat "$HDFS_ROOT/counts/part-*" 2>/dev/null | grep '^P' | head -n 5 || true
