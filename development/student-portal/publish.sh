#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
git fetch origin refs/heads/gh-pages:refs/remotes/origin/gh-pages
parent="$(git rev-parse refs/remotes/origin/gh-pages)"
if [[ -z ${PORTAL_API+x} ]]; then
  PORTAL_API="$(git show "$parent:config.json" | python3 -c 'import json,sys;print(json.load(sys.stdin)["api"])')"
  export PORTAL_API
fi
python3 build.py
index_dir="$(mktemp -d)"
trap 'rm -f "$index_dir/index"; rmdir "$index_dir"' EXIT
export GIT_INDEX_FILE="$index_dir/index"
gitdir="$(git rev-parse --absolute-git-dir)"
cd dist
export GIT_DIR="$gitdir" GIT_WORK_TREE="$PWD"
git read-tree --empty
git add -f -- .nojekyll assets config.json index.html portal.css portal.js ja.json ru.json uz.json
tree="$(git write-tree)"
if [[ $tree == "$(git rev-parse "$parent^{tree}")" ]]; then
  echo "No changes."
  exit 0
fi
commit="$(git commit-tree "$tree" -p "$parent" -m "Update the public OS and Linux textbook")"
git push origin "$commit:refs/heads/gh-pages"
