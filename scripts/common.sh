# Shared settings. Every other script loads this file.
set -euo pipefail
export PROJECT=/project
export WORK=/state/work
export HDFS_ROOT=/medialert
export DB=medialert DB_USER=medialert DB_PASS=medialert_local_only
export QUARTERS="${QUARTERS:-2026q2 2026q3}"
# Rules that keep the scores reliable. Section "Method" of the guide explains them.
export MAX_MEDICINES="${MAX_MEDICINES:-5}" MAX_REACTIONS="${MAX_REACTIONS:-20}"
export MIN_REPORTS="${MIN_REPORTS:-20}" MIN_ALONE="${MIN_ALONE:-10}"
export HADOOP_ROOT_LOGGER="${HADOOP_ROOT_LOGGER:-INFO,console}"
mkdir -p "$WORK" "$PROJECT/outputs/logs"
say() { echo; echo "==== $* ===="; }
sql() { mysql -h 127.0.0.1 -u"$DB_USER" -p"$DB_PASS" --local-infile=1 "$DB" "$@"; }
metric() { echo "$1=$2" >> "$WORK/metrics.txt"; echo "METRIC $1 = $2"; }
