set -eu
tmp=$(mktemp -d)
trap 'rm -f "$tmp"/case?; rmdir "$tmp"' EXIT
for delay in 0 1 2 3 4 5 6 7; do
 python3 -u test.py "$1" "$delay" >"$tmp/case$delay" 2>&1 &
done
wait
for log in "$tmp"/case?; do
 grep CASE "$log" || true
 grep -q 'ALL SAFE' "$log" || { tail -8 "$log"; exit 1; }
done
test "$(grep -h ^CASE "$tmp"/case? | sort -u | wc -l)" = 4
grep -h ^frames "$tmp"/case? | sort -nrk2 | head
