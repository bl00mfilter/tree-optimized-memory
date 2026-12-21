#!/bin/bash
set -euo pipefail
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
cp -a original "$t/base"
cp -a original "$t/new"
patch="$PWD/patches/tree-memory-optimization.patch"
(cd "$t/new" && git init -q && git apply --check "$patch" && git apply "$patch")
diff -ru --exclude=.git --exclude='*.o' --exclude=tree "$t/new" optimized
for src in "$t/base" "$t/new"; do
  make -C "$src" clean
  CFLAGS='-O2 -g' make -C "$src" -j2
done
DIFF_OUT="$t/tests.csv" python3 tests/differential_tests.py "$t/base/tree" "$t/new/tree"
wc -l "$t/tests.csv"
