#!/bin/bash
# Module 5: copy the scores into HBase through Hive, then check a lookup.
source /project/scripts/common.sh
cd "$WORK"
echo "disable 'pair_index'; drop 'pair_index'" | hbase shell -n >/dev/null 2>&1 || true
echo "create 'pair_index', 's'" | hbase shell -n
hive -f "$PROJECT/src/publish_hbase.hql"
python3 "$PROJECT/src/check_hbase.py"
