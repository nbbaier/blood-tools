#!/bin/sh
# Runs GNU recutils' own tests (tests/gnu, unchanged) against the port. Exits 1 if any fails.
cd "$(dirname "$0")" || exit 1
work=$(mktemp -d) || exit 1
trap 'rm -rf "$work"' EXIT
../install.sh "$work/bin" > /dev/null || exit 1
builddir=$PWD/gnu srcdir=$PWD/gnu PATH=$work/bin:$PATH
export builddir srcdir PATH
cd "$work" || exit 1
for tool in recinf recsel recins recdel recset recfix recfmt csv2rec rec2csv; do
    sh "$srcdir/$tool.sh" 2>&1
done > log
passed=$(grep -cE '^  .* (ok|xfail)$' log)
failed=$(grep -E '^  ' log | grep -vE ' (ok|xfail)$')
echo "$passed passed"
[ -z "$failed" ] && [ "$passed" -gt 0 ] || { echo "$failed"; exit 1; }
