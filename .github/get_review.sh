#!/usr/bin/env bash
# Task: Save unresolved review threads for the current branch's open pull request.
# Arguments: None
# Last edited: 2026-12-26
# Script version: 1.1.0

set -euo pipefail

if ! command -v gh >/dev/null 2>&1; then
  echo "Error: required tool 'gh' is not installed." >&2
  exit 1
fi

if ! command -v jq >/dev/null 2>&1; then
  echo "Error: required tool 'jq' is not installed." >&2
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "Error: you are not signed in to gh. Run: gh auth login" >&2
  exit 1
fi

BRANCH="$(git rev-parse --abbrev-ref HEAD)"
REPO_FULL="$(gh repo view --json nameWithOwner -q .nameWithOwner)"
OWNER="${REPO_FULL%/*}"
REPO="${REPO_FULL#*/}"

OUTPUT_DIR=".tmp/code-reviews"
mkdir -p "$OUTPUT_DIR"

BRANCH_SAFE="$(echo "$BRANCH" | sed -E 's/[^A-Za-z0-9._-]+/-/g')"
if [[ -z "$BRANCH_SAFE" ]]; then
  BRANCH_SAFE="unknown-branch"
fi

FETCH_DATE="$(date '+%Y%m%d-%H%M%S')"
FETCH_DAY="${FETCH_DATE%%-*}"
EXISTING_COUNT="$({
  find "$OUTPUT_DIR" -maxdepth 1 -type f \
    -name "pr-code-review-${BRANCH_SAFE}-${FETCH_DAY}-*.md"
} | wc -l | tr -d '[:space:]')"
ORDER_NUMBER="$(printf '%02d' "$((EXISTING_COUNT + 1))")"
OUTPUT_FILE="${OUTPUT_DIR}/pr-code-review-${BRANCH_SAFE}-${FETCH_DATE}-${ORDER_NUMBER}.md"

if ! PRS_JSON="$(gh pr list --state open --head "$BRANCH" --json number,title,url,headRefName,author)"; then
  echo "Error: failed to list open pull requests for branch: $BRANCH." >&2
  exit 1
fi

if [[ "$PRS_JSON" == "[]" ]]; then
  {
    echo "# Review tasks"
    echo
    echo "No open PR found for branch: $BRANCH."
  } >"$OUTPUT_FILE"
  echo "Saved: $OUTPUT_FILE"
  exit 0
fi

PR_NUMBERS="$(echo "$PRS_JSON" | jq -r '.[].number')"
FIRST_PR_NUMBER="$(echo "$PR_NUMBERS" | head -n1)"

# GraphQL variables must remain literal for the API.
# shellcheck disable=SC2016
GRAPHQL_QUERY='query($owner:String!, $repo:String!, $number:Int!, $endCursor:String) {
  repository(owner:$owner, name:$repo) {
    pullRequest(number:$number) {
      number
      title
      url
      headRefName
      reviewThreads(first: 100, after: $endCursor) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id
          isResolved
          isOutdated
          path
          line
          startLine
        }
      }
    }
  }
}'

# shellcheck disable=SC2016
COMMENTS_QUERY='query($id:ID!, $endCursor:String) {
  node(id:$id) {
    ... on PullRequestReviewThread {
      comments(first: 100, after: $endCursor) {
        pageInfo { hasNextPage endCursor }
        nodes { author { login } body url createdAt }
      }
    }
  }
}'

fetch_page() {
  local query="$1" cursor="$2"
  shift 2
  local args=(-f query="$query" "$@")
  if [[ -n "$cursor" ]]; then
    args+=(-f endCursor="$cursor")
  fi
  gh api graphql "${args[@]}"
}

next_cursor() {
  local page_info="$1"
  jq -er '
    if (.hasNextPage | type) != "boolean" then error("missing pagination status")
    elif .hasNextPage and ((.endCursor | type) != "string" or .endCursor == "")
      then error("missing pagination cursor")
    elif .hasNextPage then .endCursor
    else "" end
  ' <<<"$page_info"
}

THREADS='[]'
CURSOR=""
while :; do
  PR_JSON="$(fetch_page "$GRAPHQL_QUERY" "$CURSOR" \
    -F owner="$OWNER" -F repo="$REPO" -F number="$FIRST_PR_NUMBER")"
  PAGE="$(jq -ce '.data.repository.pullRequest.reviewThreads |
    if (.nodes | type) == "array" and (.pageInfo | type) == "object" and
       all(.nodes[]; (.isResolved | type) == "boolean")
    then . else error("invalid review threads response") end' <<<"$PR_JSON")"
  THREADS="$(jq -cn --argjson all "$THREADS" --argjson page "$PAGE" \
    '$all + [$page.nodes[] | select(.isResolved == false)]')"
  NEXT="$(next_cursor "$(jq -c '.pageInfo' <<<"$PAGE")")"
  [[ -n "$NEXT" ]] || break
  [[ "$NEXT" != "$CURSOR" ]] || { echo "Error: repeated thread pagination cursor." >&2; exit 1; }
  CURSOR="$NEXT"
done

COMPLETE_THREADS='[]'
while IFS= read -r THREAD; do
  THREAD_ID="$(jq -er '.id | select(type == "string" and length > 0)' <<<"$THREAD")"
  COMMENTS='[]'
  CURSOR=""
  while :; do
    RESPONSE="$(fetch_page "$COMMENTS_QUERY" "$CURSOR" -f id="$THREAD_ID")"
    PAGE="$(jq -ce '.data.node.comments |
      if (.nodes | type) == "array" and (.pageInfo | type) == "object"
      then . else error("invalid review comments response") end' <<<"$RESPONSE")"
    COMMENTS="$(jq -cn --argjson all "$COMMENTS" --argjson page "$PAGE" '$all + $page.nodes')"
    NEXT="$(next_cursor "$(jq -c '.pageInfo' <<<"$PAGE")")"
    [[ -n "$NEXT" ]] || break
    [[ "$NEXT" != "$CURSOR" ]] || { echo "Error: repeated comment pagination cursor." >&2; exit 1; }
    CURSOR="$NEXT"
  done
  COMPLETE_THREADS="$(jq -cn --argjson all "$COMPLETE_THREADS" --argjson thread "$THREAD" \
    --argjson comments "$COMMENTS" '$all + [$thread + {comments: $comments}]')"
done < <(jq -c '.[]' <<<"$THREADS")

UNRESOLVED_COUNT="$(jq 'length' <<<"$COMPLETE_THREADS")"

{
  echo "# Review tasks"
  echo
  echo "Repository: \`$REPO_FULL\`  "
  echo "Branch: \`$BRANCH\`  "
  echo "PR: [#${FIRST_PR_NUMBER}]($(echo "$PR_JSON" | jq -r '.data.repository.pullRequest.url')) - $(echo "$PR_JSON" | jq -r '.data.repository.pullRequest.title')"
  echo
  echo "## Unresolved threads"
  echo

  if [[ "$UNRESOLVED_COUNT" -eq 0 ]]; then
    echo "No unresolved threads ✅"
  else
    echo "$COMPLETE_THREADS" | jq -r '
      to_entries[]
      | .value as $t
      | "- [ ] "
        + "[" + ($t.path // "(no file)")
        + (if ($t.line // $t.startLine) then ":L" + (($t.line // $t.startLine)|tostring) else "" end)
        + "](" + ($t.comments[0].url // "") + ")"
        + (if $t.isOutdated then " *(outdated)*" else "" end)
        + ([$t.comments[] |
            "\n  - @" + (.author.login // "unknown") + " [" + (.createdAt // "") + "](" +
            (.url // "") + "):\n    > " + ((.body // "") | gsub("\r"; "") | gsub("\n"; "\n    > "))
          ] | join(""))
    '
  fi
} >"$OUTPUT_FILE"

echo "Saved: $OUTPUT_FILE"