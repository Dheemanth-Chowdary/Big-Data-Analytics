#!/bin/bash
# Starts MySQL (MariaDB), HDFS, YARN, HBase and the dashboard.
source /project/scripts/common.sh
wait_for() { # wait_for NAME COMMAND...
  local name=$1; shift
  for _ in $(seq 1 90); do
    if "$@" >/dev/null 2>&1; then echo "READY  $name"; return 0; fi; sleep 2
  done
  echo "FAILED $name did not start"; return 1
}
quiet() { "$@" >>/state/services.log 2>&1; }  # details are kept in this file
running() { jps | grep -qw "$1"; }

say "MySQL (MariaDB)"
mkdir -p /state/mysql /run/mysqld && chown -R mysql:mysql /state/mysql /run/mysqld
[ -d /state/mysql/mysql ] || mysql_install_db --user=mysql --datadir=/state/mysql >/dev/null
pgrep -x mariadbd >/dev/null || \
  (nohup mysqld_safe --datadir=/state/mysql --bind-address=127.0.0.1 \
    --local-infile=1 >/state/mysql.log 2>&1 &)
wait_for MySQL mysqladmin ping
mysql -e "CREATE DATABASE IF NOT EXISTS $DB CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
  CREATE USER IF NOT EXISTS '$DB_USER'@'127.0.0.1' IDENTIFIED BY '$DB_PASS';
  CREATE USER IF NOT EXISTS '$DB_USER'@'localhost' IDENTIFIED BY '$DB_PASS';
  GRANT ALL ON $DB.* TO '$DB_USER'@'127.0.0.1'; GRANT ALL ON $DB.* TO '$DB_USER'@'localhost';"

say "HDFS"
[ -d /state/hdfs/name/current ] || hdfs namenode -format -nonInteractive >/state/format.log 2>&1
running NameNode || quiet hadoop-daemon.sh start namenode
running DataNode || quiet hadoop-daemon.sh start datanode
wait_for NameNode hdfs dfs -ls /
hdfs dfsadmin -safemode wait
wait_for DataNode bash -c "hdfs dfsadmin -report | grep -q 'Live datanodes (1)'"
hdfs dfs -mkdir -p /tmp /user/root "$HDFS_ROOT"

say "YARN"
running ResourceManager || quiet yarn-daemon.sh start resourcemanager
running NodeManager || quiet yarn-daemon.sh start nodemanager
wait_for YARN bash -c "yarn node -list 2>/dev/null | grep -q RUNNING"
running JobHistoryServer || \
  HADOOP_JOB_HISTORYSERVER_HEAPSIZE=256 quiet mr-jobhistory-daemon.sh start historyserver
wait_for "Job history" bash -c "exec 3<>/dev/tcp/medialert/10020"

say "Hive metadata"
if [ ! -f /state/metastore_ready ]; then
  rm -rf /state/metastore
  schematool -dbType derby -initSchema >>/state/services.log 2>&1 && touch /state/metastore_ready
fi
[ -f /state/metastore_ready ] && echo "READY  Hive"

say "HBase"
export HBASE_HEAPSIZE=768
running HMaster || quiet hbase-daemon.sh start master
wait_for HBase bash -c "echo 'status' | hbase shell -n 2>/dev/null | grep -q '1 servers'"
export HBASE_HEAPSIZE=256
running RESTServer || quiet hbase-daemon.sh start rest
wait_for "HBase REST" curl -fs http://127.0.0.1:8080/version

say "Dashboard"
pgrep -f "streamlit run" >/dev/null || (nohup streamlit run /project/src/dashboard.py \
  --server.port 8501 --server.address 0.0.0.0 --server.headless true \
  --browser.gatherUsageStats false >/state/dashboard.log 2>&1 &)
wait_for Dashboard curl -fs http://127.0.0.1:8501/_stcore/health
say "All services are ready"
jps
touch /state/ready
