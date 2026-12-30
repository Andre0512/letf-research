#!/bin/bash
# Run the oracle cases of this report: made-up prices, expected values from closed formulas (plan.md section 8).
#
# Requires Linux, Python 3.12 (standard library only) and bubblewrap. A calculator sees only its own code and its
# input: no network, no expected values, no output of another calculator. The price data is not included, so the
# runs of the report itself cannot be repeated here without data of your own (formats: comparison/INTERFACE.md).
#
# Usage: bash reproduce.sh        Output goes to out/repro/.
set -euo pipefail
STUDY=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "$STUDY"
OUT=out/repro
declare -A CODE=([analyst]=analysis [codex]=replication/codex [gemini]=replication/gemini)

calc() {  # code-folder script input run output
  mkdir -p "$5"
  bwrap --unshare-all --die-with-parent --clearenv --setenv PATH /usr/bin --setenv LC_ALL C.UTF-8 \
    --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
    --dev /dev --proc /proc --tmpfs /tmp --ro-bind "$STUDY/$1" /code --ro-bind "$STUDY/$3" /input \
    --bind "$STUDY/$5" /output --chdir /tmp python3 -I "/code/$2" /input "$4" /output \
    || { echo "$1/$2 $4 $3: failed" >&2; return 1; }
}

oracle() {
  rm -rf "$OUT/oracle_in" "$OUT/oracle"
  python3 -I comparison/oracle_inputs.py "$OUT/oracle_in"
  local name n run
  for name in analyst codex gemini; do
    for n in $(seq 1 20); do
      run=main
      if [ "$n" = 19 ]; then run=rate_indexed; elif [ "$n" = 20 ]; then run=tax; fi
      # The third calculator covers the core only: main run, no variants.
      if [ "$name" = gemini ] && [ "$run" != main ]; then continue; fi
      calc "${CODE[$name]}" run.py "$OUT/oracle_in/o$n" "$run" "$OUT/oracle/$name/o$n"
    done
    python3 -I comparison/compare.py oracle "$OUT/oracle/$name"
  done
}

oracle
