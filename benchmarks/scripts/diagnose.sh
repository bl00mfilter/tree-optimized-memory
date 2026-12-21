#!/bin/bash
set -eu
v=$1
d=benchmarks/$2
export LC_ALL=C TZ=UTC
root=${TREE_WIDE:-/dev/shm/tree-lab}/w10000
valgrind --tool=massif --time-unit=ms --peak-inaccuracy=0 --massif-out-file="$d/massif.out" "$v/tree" "$root" >/dev/null
valgrind --leak-check=full --show-leak-kinds=all --log-file="$d/memcheck.log" "$v/tree" "$root" >/dev/null
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -r "$v" "$tmp/src"
make -C "$tmp/src" clean >/dev/null
CFLAGS="-O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer" LDFLAGS="-fsanitize=address,undefined -no-pie" make -C "$tmp/src" -j2 >"$d/sanitize.log"
export ASAN_OPTIONS=detect_leaks=0 UBSAN_OPTIONS=halt_on_error=1
for mode in '' '-J' '--du' '--prune' '-U'; do
 "$tmp/src/tree" $mode "$root" >/dev/null 2>>"$d/sanitize.log"
 echo "OK $mode w10000" >>"$d/sanitize.log"
done
extra=()
if [[ $v == optimized ]]; then extra=(-DFULL); fi
gcc -I"$v" "${extra[@]}" profiling/layout.c -o "$tmp/layout"
"$tmp/layout" > "$d/layout.txt"
if [[ -x /usr/bin/time ]]; then
 /usr/bin/time -v "$v/tree" "${TREE_WIDE:-/dev/shm/tree-lab}/w100000" >/dev/null 2>"$d/time.log"
fi
