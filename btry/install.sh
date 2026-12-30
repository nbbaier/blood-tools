#!/bin/sh
# Builds btry and puts it into a directory.
# usage: install.sh [DIR]   (default: ~/.local/bin)
set -e
dir=${1:-$HOME/.local/bin}
case $dir in /*) ;; *) dir=$PWD/$dir ;; esac
cd "$(dirname "$0")"
blood build btry.main -o ./bin/btry
mkdir -p "$dir"
cp bin/btry "$dir/btry.new"
mv "$dir/btry.new" "$dir/btry"
echo "Installed $dir/btry"
echo "To use it as 'try' in this shell only:"
echo "  bash, zsh:  eval \"\$('$dir/btry' init)\""
echo "  fish:       '$dir/btry' init | source"
