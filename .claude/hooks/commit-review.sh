#!/bin/sh
# PreToolUse (Bash) — the commit record that replaced the commit checkpoint.
#
# Owner decision, 2026-09-22: `git add` no longer needs the owner, so the owner's
# look at what is going in moved to commit, and this hook is what let commit
# carry it — on any `git commit` it ASKED, with the staged set in the reason and
# every protected path and mode change marked.
#
# **Owner decision, 2026-12-26: it reports and no longer asks.** The dialog is
# gone; the staged set is still printed, protected paths and mode changes still
# marked. This is the H-10 conversion applied a fourth time, after
# `scope-guard.sh`, `spec-guard.sh` and `self-application-guard.sh` on
# 2026-11-29, and the same reasoning: a control the owner is not present to
# exercise is friction rather than a control.
#
# **What that costs, stated because four files used to cite this hook as the
# answer.** The 2026-09-22 decision permitted staging a protected path *because*
# the look moved here (`bash_guard.py`, the `git add` category). With no look,
# the remaining coverage of a protected path that changes without a Write or
# Edit is `pr-reviewer`, which refuses the commit on a finding, and the record
# this hook prints — which names a *tracked* file and shows nothing at all for an
# ignored one, `settings.local.json` among them. **`scripts/protected_snapshot.py`
# is not part of that answer and this comment said it was**: it compares a
# snapshot taken before a child command with one taken after, so a write made
# before it starts is its baseline rather than a change, whatever gate runs it.
# M7 item 45 carries the measurement. The record this hook prints is what a
# reader has instead of a decision.
#
# The logic lives in commit_review.py; this wrapper moves bytes, and every path
# that cannot complete exits 2 (H-1) — a commit whose contents could not be
# shown is the one case where "I did not check" must not read as "fine".

set -eu
INPUT=$(cat)

ROOT="${CLAUDE_PROJECT_DIR:-.}"
READER="$ROOT/.claude/hooks/lib/hook_input.py"
NOTE="$ROOT/.claude/hooks/lib/hook_note.py"
REVIEWER="$ROOT/.claude/hooks/commit_review.py"

SYSPY_LIB="$ROOT/.claude/hooks/lib/syspy.sh"
[ -f "$SYSPY_LIB" ] || {
    echo "commit-review: $SYSPY_LIB is missing — cannot check (H-1)." >&2
    exit 2
}
. "$SYSPY_LIB"
resolve_syspy commit-review

for required in "$READER" "$NOTE" "$REVIEWER"; do
    [ -f "$required" ] || {
        echo "commit-review: $required is missing — cannot check (H-1)." >&2
        exit 2
    }
done

# `-I -S` for the reason bash-guard.sh records: a module planted beside a hook
# must not be what the hook imports.
command=$(printf '%s' "$INPUT" | "$SYSPY" -I -S "$READER" command) || {
    echo "commit-review: unreadable hook payload — refusing (H-1)." >&2
    exit 2
}

# `if reason=$(...)` so a failure is caught here rather than by `set -e`, which
# would exit with the reviewer's status unexamined (the async-check lesson).
# Every failure is exit 2 here, whatever the status was: this checkpoint cannot
# show what a commit records, so it refuses rather than waving it through.
cd "$ROOT"
if reason=$(printf '%s' "$command" | "$SYSPY" -I -S "$REVIEWER"); then
    :
else
    exit 2
fi

# Not a commit: no opinion, no output.
[ -n "$reason" ] || exit 0

# `systemMessage`, not stderr: a PreToolUse hook that exits 0 has its stderr
# discarded by the protocol, which is why hook_note.py exists and why this
# conversion is not a one-character change from `ask` to `exit 0`. A note that
# cannot be emitted exits 2 — a commit recorded with nobody shown what it
# contains is H-1's collapse with nothing left to notice it.
printf '%s\n\n%s\n' "$reason" \
"Nothing is blocked — this hook reports and no longer asks (owner, 2026-12-26).
What remains against a protected path changed without a Write or Edit, here at
the commit, is pr-reviewer's refusal, and the set above — which lists a tracked
file by name and shows nothing for an ignored one such as settings.local.json.
protected_snapshot.py does not cover this: it compares a before and after around
pytest, so a write made earlier is its baseline (M7 item 45)." \
  | "$SYSPY" -I -S "$NOTE" || {
    echo "commit-review: could not print the staged set — refusing rather than" >&2
    echo "recording a commit nobody was shown (H-1, H-9)." >&2
    exit 2
}
