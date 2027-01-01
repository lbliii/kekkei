#!/bin/sh
# Run from any directory. Only the end-to-end examples use the filesystem.
set -eu
cd "$(dirname "$0")/.."
export BLOOD_OFFLINE=1
blood check
blood lint
blood test

tmp=$(mktemp -d)
trap 'rm -f "$tmp/docs" "$tmp/contract" "$tmp/report" "$tmp/reverse" "$tmp/rename" "$tmp/unknown"; rmdir "$tmp"' EXIT
key='source:examples/docs/tutorial/step6/server.blood#handlers'
blood run docsmap.main > "$tmp/docs"
blood run inspect.main -- "$tmp/docs" impact "$key" > "$tmp/report"
test "$(grep -c '^text:' "$tmp/report")" -eq 3
for output in tutorial.md sync.md llms.txt; do
    grep -Fq "handlers/inside  text:$output  changed" "$tmp/report"
    grep -Fq "handlers/outside  text:$output  unchanged" "$tmp/report"
done
blood run inspect.main -- "$tmp/docs" origins text:llms.txt --json > "$tmp/reverse"
grep -Fq "\"input\":\"$key\"" "$tmp/reverse"
blood run contracts.main > "$tmp/contract"
blood run inspect.main -- "$tmp/contract" impact option:search.term > "$tmp/rename"
grep -Fq 'rename  cli:search  changed' "$tmp/rename"
grep -Fq 'rename  tool:search  changed' "$tmp/rename"
grep -Fq 'rename  form:search  unknown' "$tmp/rename"
blood run inspect.main -- "$tmp/contract" origins other --json > "$tmp/unknown"
grep -Fq '"matches":[]' "$tmp/unknown"
if blood run inspect.main -- examples/docsmap/origins.json origins other >/dev/null 2>&1; then
    echo 'Expected raw producer input to be refused as a Kekkei bundle.' >&2
    exit 1
fi
