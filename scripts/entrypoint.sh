#!/bin/bash
# Starts all services and keeps the container alive.
/project/scripts/start_services.sh || echo "A service failed to start. Read the messages above."
stop_all() {
  echo "Stopping services safely"
  pkill -f streamlit || true
  hbase-daemon.sh stop rest || true
  hbase-daemon.sh stop master || true
  mr-jobhistory-daemon.sh stop historyserver || true
  yarn-daemon.sh stop nodemanager || true
  yarn-daemon.sh stop resourcemanager || true
  hadoop-daemon.sh stop datanode || true
  hadoop-daemon.sh stop namenode || true
  mysqladmin shutdown || true
  exit 0
}
trap stop_all TERM INT
while true; do sleep 5 & wait $!; done
