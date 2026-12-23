#!/bin/bash
# Runs the five modules in order. Stops at the first error.
source /project/scripts/common.sh
rm -f "$WORK/metrics.txt"; metric quarters "$QUARTERS"
rm -f "$PROJECT"/outputs/*.csv "$PROJECT"/outputs/*.png "$PROJECT"/outputs/*.md
START=$(date +%s)
for step in 01_collect 02_clean 03_mapreduce 04_pair_score 05_publish; do
  say "RUNNING $step"
  t=$(date +%s)
  if bash "$PROJECT/scripts/$step.sh" 2>&1 | tee "$PROJECT/outputs/logs/$step.log"; then
    metric "seconds_$step" $(( $(date +%s) - t ))
  else
    echo "FAILED at $step. Read outputs/logs/$step.log"; exit 1
  fi
done
metric seconds_total $(( $(date +%s) - START ))
python3 "$PROJECT/src/report.py"
say "PIPELINE COMPLETE. Results are in the outputs folder. Dashboard: http://localhost:8501"
