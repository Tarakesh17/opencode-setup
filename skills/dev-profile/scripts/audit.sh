#!/usr/bin/env bash
# Read-only audit of a GitHub account's presentation layer.
# Usage: audit.sh [username]   (defaults to the authenticated user)
# Requires: gh (authenticated), jq
set -euo pipefail

U="${1:-$(gh api user --jq .login)}"
export GH_PAGER=cat

say() { printf '\n\033[1m%s\033[0m\n' "$1"; }

# Count a JSON array endpoint, tolerating 404 (gh prints the error body to stdout).
count_json() {
  local n
  n=$(gh api "$1" 2>/dev/null | jq 'if type == "array" then length else 0 end' 2>/dev/null) || n=0
  printf '%s' "${n:-0}"
}
now=$(date +%s)
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT

say "PROFILE  github.com/$U"
gh api "users/$U" --jq '
  "  name            \(.name // "—")",
  "  bio             \(.bio // "—")  [\(.bio // "" | length)/160 chars]",
  "  company         \(.company // "—")",
  "  location        \(.location // "—")",
  "  website         \(.blog // "—")",
  "  twitter         \(.twitter_username // "—")",
  "  hireable        \(.hireable // false)",
  "  public repos    \(.public_repos)   followers \(.followers)   following \(.following)",
  "  joined          \(.created_at[0:10])"'

say "REPOS"
printf '  %-40s %-10s %-9s %-6s %-4s %-4s %-2s %s\n' REPO LANG LICENCE TOPICS RM REL WF PUSHED

names=$(gh api "users/$U/repos?per_page=100&sort=pushed" --jq '.[].name')
count=0
while IFS= read -r r; do
  [[ -z "$r" ]] && continue
  count=$((count + 1))
  line=$(gh api "repos/$U/$r" -H "Accept: application/vnd.github+json" --jq '
      [.name, (.language // "-"), (.license.spdx_id // "none"),
       ((.topics // []) | length), (if .archived then 1 else 0 end),
       (if .fork then 1 else 0 end), .size, .default_branch, .pushed_at[0:10],
       ((.description // "") | gsub("[\t\n]"; " "))] | @tsv' 2>/dev/null) || line=""
  IFS=$'\t' read -r name lang lic topics arch fork size branch pushed desc <<<"$line"
  readme=$(gh api "repos/$U/$name/readme" >/dev/null 2>&1 && echo yes || echo no)
  wf=$(count_json "repos/$U/$name/contents/.github/workflows")
  rels=$(count_json "repos/$U/$name/releases")
  printf '  %-40s %-10s %-9s %-6s %-4s %-4s %-2s %s\n' \
    "$name" "$lang" "$lic" "$topics" "$readme" "$rels" "$wf" "$pushed"

  if [[ "$arch" == 1 ]]; then continue; fi
  if [[ "$fork" == 1 ]]; then echo "FORK: $name is a fork — keep only if it has real changes" >>"$tmp"; continue; fi
  if [[ "$readme" == no ]]; then echo "$name: no README" >>"$tmp"; fi
  # The profile README repo is plumbing: it needs a README, nothing else.
  if [[ "$name" == "$U" ]]; then continue; fi
  if [[ -z "$desc" ]]; then echo "$name: no description" >>"$tmp"; fi
  if [[ "$topics" -lt 4 ]]; then echo "$name: $topics topics (want 6–10)" >>"$tmp"; fi
  if [[ "$lic" == none ]]; then echo "$name: no licence" >>"$tmp"; fi
  if [[ "$branch" != main && "$branch" != master ]]; then echo "$name: default branch is '$branch'" >>"$tmp"; fi
  if [[ "$size" -gt 51200 ]]; then echo "$name: $((size / 1024)) MB history — move binaries to releases" >>"$tmp"; fi
  if [[ "$name" == *"_"* || "$name" == *[[:upper:]]* || "$name" == *- ]]; then echo "$name: rename to lowercase-hyphenated" >>"$tmp"; fi
  age=$(( (now - $(date -j -f "%Y-%m-%d" "$pushed" +%s 2>/dev/null || echo "$now")) / 86400 ))
  if [[ "$age" -gt 365 ]]; then echo "$name: last push ${age}d ago — archive it or update it" >>"$tmp"; fi
done <<<"$names"

if [[ "$count" -eq 0 ]]; then echo "  (no public repos)"; fi

say "PINNED"
gh api graphql -f query="{ user(login:\"$U\"){ pinnedItems(first:6, types:REPOSITORY){ totalCount nodes{ ... on Repository { name stargazerCount } } } } }" \
  --jq '.data.user.pinnedItems | "  \(.totalCount)/6 slots", (.nodes[]? | "    \(.name)  ★\(.stargazerCount)")' 2>/dev/null \
  || echo "  (GraphQL unavailable)"

say "FLAGS"
if [[ -s "$tmp" ]]; then
  sort -u "$tmp" | sed 's/^/  - /'
else
  echo "  none"
fi

say "NEXT"
echo "  Pinned repos and social preview are UI-only. Everything else is scriptable:"
echo "    gh repo edit $U/REPO --description \"...\" --add-topic a,b,c --homepage URL"
echo "    gh repo rename NEWNAME -R $U/REPO"
echo "    gh release create v1.0.0 -R $U/REPO --generate-notes"
