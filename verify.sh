#!/bin/bash
set -eu
tmp=$(mktemp -d)
trap 'rm -f "$tmp"/{host,snes,first,second}; rmdir "$tmp"' EXIT
bash check.sh >"$tmp/host"
python3 test.py "$1" model >"$tmp/snes"
grep '^TEXT ' "$tmp/host" >"$tmp/first"
grep '^TEXT ' "$tmp/snes" >"$tmp/second"
test "$(wc -l <"$tmp/first")" = 7
diff -u "$tmp/first" "$tmp/second"
cat "$tmp/second"
echo 'All seven generated replies match.'
PROBE=1 bash check.sh <neural-prompts.txt >"$tmp/host"
python3 test.py "$1" chat >"$tmp/snes"
sed -n 's/^.* | //p' "$tmp/host" >"$tmp/first"
sed -n 's/^CHAT //p' "$tmp/snes" >"$tmp/second"
test "$(wc -l <"$tmp/first")" = 12
diff -u "$tmp/first" "$tmp/second"
grep -E '^frames|^CHAT' "$tmp/snes"
