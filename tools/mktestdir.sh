#!/bin/bash
# test copy: $1 = gh-pages worktree. index and the scripts that changed get their own copy; sounds and pictures come from the live folder
set -e
D="$1/test"; rm -rf "$D"; mkdir -p "$D"; T=$(dirname "$0")
python3 "$T/mktest.py" index.html "$D/index.html"
sed -i -E "s#\.\./((beats|voice|drums)\.js)#\1#g" "$D/index.html"
for f in beats voice drums; do sed -E "s#(['\"])(sounds|brand|icons)/#\1../\2/#g" $f.js > "$D/$f.js"; done
cp -r lang "$D/lang"
