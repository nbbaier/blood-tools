#!/bin/sh
# Builds the program and puts it, with a link for each tool, into a directory.
# usage: install.sh [DIR]   (default: ~/.local/bin)
set -e
dir=${1:-$HOME/.local/bin}
case $dir in /*) ;; *) dir=$PWD/$dir ;; esac
cd "$(dirname "$0")"
blood build recutils.main -o ./bin/recutils
mkdir -p "$dir"
for tool in recsel recins recdel recset recinf recfix recfmt csv2rec rec2csv; do
    if [ -e "$dir/$tool" ] && [ "$(readlink "$dir/$tool")" != recutils ]; then
        echo "install.sh: $dir/$tool is already there and is not from this package" >&2
        exit 1
    fi
done
cp bin/recutils "$dir/recutils.new"
mv "$dir/recutils.new" "$dir/recutils"
for tool in recsel recins recdel recset recinf recfix recfmt csv2rec rec2csv; do
    ln -sf recutils "$dir/$tool"
done
echo "Installed in $dir"
