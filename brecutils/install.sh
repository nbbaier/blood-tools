#!/bin/sh
# Builds the program and puts it, with a link for each tool, into a directory.
# usage: install.sh [DIR]   (default: ~/.local/bin)
set -e
dir=${1:-$HOME/.local/bin}
case $dir in /*) ;; *) dir=$PWD/$dir ;; esac
cd "$(dirname "$0")"
blood build brecutils.main -o ./bin/brecutils
mkdir -p "$dir"
for tool in recsel recins recdel recset recinf recfix recfmt csv2rec rec2csv; do
    # `recutils` is what this package was called at first.
    link=$(readlink "$dir/$tool" || true)
    if [ -e "$dir/$tool" ] && [ "$link" != brecutils ] && [ "$link" != recutils ]; then
        echo "install.sh: $dir/$tool is already there and is not from this package" >&2
        exit 1
    fi
done
cp bin/brecutils "$dir/brecutils.new"
mv "$dir/brecutils.new" "$dir/brecutils"
for tool in recsel recins recdel recset recinf recfix recfmt csv2rec rec2csv; do
    ln -sf brecutils "$dir/$tool"
done
echo "Installed in $dir"
