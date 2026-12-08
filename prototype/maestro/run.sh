#!/bin/zsh
# PROTOTYPE: chạy một flow N lần trên bản M up hiện tại, ghi log + thời gian + ảnh vào evidence.
# Dùng: ./run.sh <flow.yaml> [N=2]
set -u
ROOT=${0:A:h:h:h}
RUN=$(python3 -c "import json;print(json.load(open('$ROOT/runs/current.json'))['runDir'])")
SERIAL=$(python3 -c "import json;s=json.load(open('$RUN/state.json'));m=s.get('mobile',s);print(m.get('serial',''))")
METRO=$(python3 -c "import json;s=json.load(open('$RUN/state.json'));m=s.get('mobile',s);print(m.get('metroPort',m.get('metro','')))")
export JAVA_HOME=/opt/homebrew/opt/openjdk@17 MAESTRO_CLI_NO_ANALYTICS=1 MAESTRO_CLI_ANALYSIS_NOTIFICATION_DISABLED=true
FLOW=$1; N=${2:-2}; NAME=${FLOW:t:r}
for i in $(seq 1 $N); do
  OUT=$RUN/evidence/mobile/maestro/$NAME/lan$i; mkdir -p $OUT
  s=$(date +%s)
  ~/.maestro/bin/maestro --device $SERIAL test -e METRO=$METRO -e OUT=$OUT --test-output-dir $OUT $FLOW > $OUT/maestro.txt 2>&1
  rc=$?
  echo "$NAME lan$i exit=$rc $(( $(date +%s)-s ))s  ($OUT)"
  [[ $rc -ne 0 ]] && grep -E "FAILED|not found|Assertion" $OUT/maestro.txt | head -4
done
