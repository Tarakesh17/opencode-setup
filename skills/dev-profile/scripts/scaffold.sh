#!/usr/bin/env bash
# Copy the repo scaffolding into a project without overwriting anything.
# Usage: scaffold.sh <dir> [python|node|none]   (default: none)
set -euo pipefail

DIR="${1:?usage: scaffold.sh <dir> [python|node|none]}"
STACK="${2:-none}"
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/../assets" && pwd)"
[[ -d "$DIR" ]] || { echo "no such directory: $DIR" >&2; exit 1; }

put() { # put <source> <dest>
  local s="$1" d="$2"
  if [[ -e "$d" ]]; then
    echo "  skip  ${d#"$DIR"/} (exists)"
  else
    mkdir -p "$(dirname "$d")"
    cp "$s" "$d"
    echo "  add   ${d#"$DIR"/}"
  fi
}

put "$SRC/.github/ISSUE_TEMPLATE/bug_report.yml" "$DIR/.github/ISSUE_TEMPLATE/bug_report.yml"
put "$SRC/.github/ISSUE_TEMPLATE/config.yml"     "$DIR/.github/ISSUE_TEMPLATE/config.yml"
put "$SRC/.github/pull_request_template.md"     "$DIR/.github/pull_request_template.md"
put "$SRC/.github/dependabot.yml"               "$DIR/.github/dependabot.yml"

case "$STACK" in
  python) put "$SRC/.github/workflows/ci-python.yml" "$DIR/.github/workflows/ci.yml" ;;
  node)   put "$SRC/.github/workflows/ci-node.yml"   "$DIR/.github/workflows/ci.yml" ;;
  none)   echo "  (no CI workflow — pass python or node to add one)" ;;
  *)      echo "unknown stack: $STACK (use python, node or none)" >&2; exit 1 ;;
esac

if [[ ! -e "$DIR/README.md" ]]; then
  echo "  note  no README.md — copy assets/repo-readme.md and fill it in"
fi

echo
echo "Next:"
echo "  1. Replace OWNER/REPO in .github/ISSUE_TEMPLATE/config.yml"
echo "  2. gh repo edit OWNER/REPO --description \"...\" --add-topic a,b,c"
echo "  3. Confirm the CI job name before requiring it in a ruleset"
