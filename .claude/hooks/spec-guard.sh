#!/bin/sh
# PreToolUse (Write|Edit) on the three binding documents.
#
# Precedence is PRD > STACK.md > brief, and a conflict between a brief and the
# PRD usually means the PRD needs a correction — resolving it quietly destroys
# that signal (BRIEF_M1.md §8). An edit to any of the three is therefore a
# decision.
#
# **It reports; it does not ask** (owner decision, 2026-11-29; STACK.md §8
# H-10). This returned `ask` on every Write and every Edit, and working through
# a brief is thirty edits to one document. Thirty dialogs do not make a decision
# thirty times more considered — they make the dialog something to dismiss, and
# then the one question that mattered arrives looking like the twenty-ninth.
#
# Nothing here is a question the *tool* can answer anyway. Precedence between
# the three documents is a judgment about the content of an edit, which a reader
# makes from the diff — and the diff is what `commit-review.sh` prints at every
# commit, with the whole staged set at once. One record of thirty hunks rather
# than thirty questions about one hunk each. Since 2026-12-26 that record is no
# longer an approval (owner decision), so the reader it addresses is whoever
# reads the transcript or the commit afterwards, not someone being asked now.
#
# **What this is not is silent.** The note goes out as a `systemMessage`, the
# one field the protocol shows a user on a permitted call; a PreToolUse hook
# that exits 0 has its stderr discarded, so `echo … >&2` here would reach
# nobody. A note that cannot be emitted exits 2 — that is "the harness is
# broken" rather than a judgment about the write, and it is the only refusal
# left in this file.

set -eu
INPUT=$(cat)

ROOT="${CLAUDE_PROJECT_DIR:-.}"
READER="$ROOT/.claude/hooks/lib/hook_input.py"
NOTE="$ROOT/.claude/hooks/lib/hook_note.py"

# JSON is read by lib/hook_input.py, not jq (STACK.md §2). Every path that
# cannot complete the check exits 2, never 0 (H-1).
SYSPY_LIB="$ROOT/.claude/hooks/lib/syspy.sh"
[ -f "$SYSPY_LIB" ] || {
    echo "spec-guard: $SYSPY_LIB is missing — cannot check (H-1)." >&2
    exit 2
}
. "$SYSPY_LIB"
resolve_syspy spec-guard
[ -f "$READER" ] || {
    echo "spec-guard: $READER is missing — cannot check (H-1)." >&2
    exit 2
}
[ -f "$NOTE" ] || {
    echo "spec-guard: $NOTE is missing — cannot report (H-1)." >&2
    exit 2
}

read_field() {
    printf '%s' "$INPUT" | "$SYSPY" -I -S "$READER" "$1" || {
        echo "spec-guard: unreadable hook payload — refusing (H-1)." >&2
        exit 2
    }
}
path=$(read_field file_path)

case "$path" in
  *REQUIREMENTS_security-review-skill.md) doc="the PRD — authoritative on intent (P1–P11, FRs, guardrails, decisions)" ;;
  *STACK.md)   doc="STACK.md — binding on mechanism for every milestone" ;;
  *BRIEF_M1.md|*BRIEF_M*.md) doc="a milestone brief — the narrowest of the three, and it loses to both" ;;
  *) exit 0 ;;
esac

note="SPEC — ${path##*/}: ${doc}.

Precedence: a brief loses to STACK.md; STACK.md loses to the PRD on intent and wins on mechanism.
Which of these is this edit?
  · recording a decision already taken elsewhere  → fine
  · resolving a conflict between two documents    → raise it instead; the conflict is the signal
  · relaxing an invariant to make code compile    → the code is wrong, not the document

Adding a runtime dependency, changing an exit code, or weakening a determinism rule are all
STACK.md amendments with a written reason, never local exceptions.

Nothing is blocked. The whole staged diff is reviewed in one look at commit."

printf '%s\n' "$note" | "$SYSPY" -I -S "$NOTE" || {
    echo "spec-guard: could not emit the note — the harness is broken, and an" >&2
    echo "edit to a binding document that is neither reported nor questioned" >&2
    echo "is worse than a refusal (H-1)." >&2
    exit 2
}
exit 0
