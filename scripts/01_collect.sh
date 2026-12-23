#!/bin/bash
# Module 1: download FAERS, load it into HDFS, and move the medicine list MySQL -> Sqoop -> Hadoop.
source /project/scripts/common.sh
say "Download FDA files"
python3 "$PROJECT/src/download_faers.py" $QUARTERS

say "Load raw files into HDFS"
hdfs dfs -rm -r -f -skipTrash "$HDFS_ROOT/raw"
for t in demo drug reac outc deleted; do
  hdfs dfs -mkdir -p "$HDFS_ROOT/raw/$t"
  hdfs dfs -put "$WORK/faers/$t"/*.txt "$HDFS_ROOT/raw/$t/"
done
hdfs dfs -du -h "$HDFS_ROOT/raw"
for t in demo drug reac outc; do
  metric "raw_${t}_rows" "$(tail -q -n +2 "$WORK/faers/$t"/*.txt | wc -l)"
done
metric raw_hdfs_mb "$(hdfs dfs -du -s "$HDFS_ROOT/raw" | awk '{printf "%.1f", $1/1048576}')"

say "Build the medicine list and load it into MySQL"
python3 "$PROJECT/src/build_medicine_list.py"
sql -e "DROP TABLE IF EXISTS medicine_master, medicine_names;
CREATE TABLE medicine_master (
  medicine_id INT PRIMARY KEY, generic_name VARCHAR(300) NOT NULL, report_count INT NOT NULL);
CREATE TABLE medicine_names (
  name_id INT PRIMARY KEY, raw_name VARCHAR(600) NOT NULL, generic_name VARCHAR(300) NOT NULL);"
for t in medicine_master medicine_names; do
  sql -e "LOAD DATA LOCAL INFILE '$WORK/$t.tsv' INTO TABLE $t CHARACTER SET utf8mb4
    FIELDS TERMINATED BY '\t' ESCAPED BY '';"
done
sql -e "SELECT * FROM medicine_master ORDER BY report_count DESC LIMIT 10;"

say "Sqoop import: MySQL to HDFS"
URL="jdbc:mysql://127.0.0.1:3306/$DB?useSSL=false&characterEncoding=UTF-8"
cd "$WORK"
hdfs dfs -rm -r -f -skipTrash "$HDFS_ROOT/medicine_names"
sqoop import --connect "$URL" --username "$DB_USER" --password "$DB_PASS" \
  --table medicine_names --target-dir "$HDFS_ROOT/medicine_names" \
  --fields-terminated-by '\t' -m 1

say "Sqoop import: MySQL to HBase"
echo "disable 'medicine_master'; drop 'medicine_master'" | hbase shell -n >/dev/null 2>&1 || true
echo "create 'medicine_master', 'info'" | hbase shell -n
sqoop import --connect "$URL" --username "$DB_USER" --password "$DB_PASS" \
  --table medicine_master --hbase-table medicine_master --column-family info \
  --hbase-row-key medicine_id -m 1

IN_MYSQL=$(sql -N -e "SELECT COUNT(*) FROM medicine_names")
IN_HDFS=$(hdfs dfs -cat "$HDFS_ROOT/medicine_names/part-*" | wc -l)
echo "Sqoop check: MySQL rows=$IN_MYSQL, HDFS rows=$IN_HDFS"
[ "$IN_MYSQL" = "$IN_HDFS" ] || { echo "Row counts differ"; exit 1; }
metric medicine_name_rows "$IN_HDFS"
metric medicines_studied "$(sql -N -e 'SELECT COUNT(*) FROM medicine_master')"
