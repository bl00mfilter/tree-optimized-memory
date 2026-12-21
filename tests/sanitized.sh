#!/bin/bash
set -eu
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
cp -r optimized "$dir/src"
make -C "$dir/src" clean >/dev/null
CFLAGS="-O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer" LDFLAGS="-fsanitize=address,undefined -no-pie" make -C "$dir/src" -j2 >"$dir/log"
DIFF_OUT=tests/sanitized.csv python3 tests/differential_tests.py original/tree "$dir/src/tree"
