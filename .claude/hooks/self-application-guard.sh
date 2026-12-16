#!/bin/sh
# PreToolUse (Write|Edit) — STACK.md §2.1 and NFR-4, enforced at the keystroke.
#
# The constructs below are exactly what `secrev` exists to flag in other
# people's code, and AC-10 is not a release-time checkbox: it is a property the
# codebase has to keep continuously.
#
# **It reports; it does not block** (owner decision, 2026-11-29; STACK.md §8
# H-10). It blocked until then, and it was the weakest case for blocking in the
# harness rather than the strongest: it fires on a short list of constructs
# rather than on a path, so it almost never fired during ordinary work. What
# makes it report anyway is that "the harness reports and the gate enforces" is
# a rule a reader can verify in one pass, and "the harness reports except in
# this one file" is a rule that needs a reason remembered per file.
#
# **What still stops it is `scripts/check.sh`**, which `.githooks/pre-commit`
# runs as `--fast` — the self-application stage is in that half deliberately, so
# an `eval` is caught at the commit that would have introduced it rather than
# after it is history. The loss is the keystroke-level stop, and the window is
# one commit's worth of work.
#
# JSON is read by lib/hook_input.py, not jq (STACK.md §2). Every path that
# cannot complete the check still exits 2, never 0 (H-1): a missing interpreter
# and an unreadable payload are both "I did not check", and that is the one
# refusal class left here — the harness reporting that it cannot speak, which
# `exit 2` is the only way to be heard about (hook_note.py has why).

set -eu
INPUT=$(cat)

ROOT="${CLAUDE_PROJECT_DIR:-.}"
READER="$ROOT/.claude/hooks/lib/hook_input.py"
NOTE="$ROOT/.claude/hooks/lib/hook_note.py"

SYSPY_LIB="$ROOT/.claude/hooks/lib/syspy.sh"
[ -f "$SYSPY_LIB" ] || {
    echo "self-application-guard: $SYSPY_LIB is missing — cannot check (H-1)." >&2
    exit 2
}
. "$SYSPY_LIB"
resolve_syspy self-application-guard

[ -f "$READER" ] || {
    echo "self-application-guard: $READER is missing — cannot check (H-1)." >&2
    exit 2
}

[ -f "$NOTE" ] || {
    echo "self-application-guard: $NOTE is missing — cannot report (H-1)." >&2
    exit 2
}

PATHS="$ROOT/.claude/hooks/lib/paths.sh"
[ -f "$PATHS" ] || {
    echo "self-application-guard: $PATHS is missing — cannot check (H-1)." >&2
    exit 2
}
. "$PATHS"

read_field() {
    printf '%s' "$INPUT" | "$SYSPY" -I -S "$READER" "$1" || {
        echo "self-application-guard: unreadable hook payload — refusing (H-1)." >&2
        exit 2
    }
}

# Two statements; see scope-guard.sh for why nesting these loses the refusal.
path=$(read_field file_path)
path=$(normalise_path "$path")
is_self_application_path "$path" || exit 0

body=$(read_field body)
[ -n "$body" ] || exit 0

violation=""
flag() { violation="${violation}  - $1\n"; }

printf '%s' "$body" | grep -qE '(^|[^a-zA-Z_.])eval[[:space:]]*\('     && flag "eval( — STACK.md §2.1"
printf '%s' "$body" | grep -qE '(^|[^a-zA-Z_.])exec[[:space:]]*\('     && flag "exec( — STACK.md §2.1"
printf '%s' "$body" | grep -qE '\bpickle\.|\bimport pickle\b'          && flag "pickle — STACK.md §2.1"
printf '%s' "$body" | grep -qE '\bmarshal\.loads?\b'                   && flag "marshal — STACK.md §2.1"
printf '%s' "$body" | grep -qE 'yaml\.(load|unsafe_load|full_load)[[:space:]]*\(' \
  && flag "yaml.load — STACK.md §2.1 requires yaml.safe_load, and forbids Loader= entirely"
printf '%s' "$body" | grep -qE 'Loader[[:space:]]*='                   && flag "Loader= — STACK.md §2.1"
printf '%s' "$body" | grep -qE 'shell[[:space:]]*=[[:space:]]*True'    && flag "shell=True — STACK.md §2.1"
printf '%s' "$body" | grep -qE '\b(requests|httpx|aiohttp)\b|urllib\.request|http\.client' \
  && flag "network client — NFR-4 forbids runtime egress; everything works on a local copy"

[ -z "$violation" ] && exit 0

{
  echo "SELF-APPLICATION — this write puts into ${path##*/} a construct that secrev flags in others."
  echo
  printf '%b' "$violation"
  echo "A scanner that flags yaml.load and then calls it is not credible (STACK.md §2.1)."
  echo "If one of these is genuinely required, that is a STACK.md amendment, not a local exception."
  echo
  echo "Nothing is blocked here, but scripts/check.sh will fail on it — and .githooks/pre-commit"
  echo "runs that stage, so this does not reach history without someone typing --no-verify."
} | "$SYSPY" -I -S "$NOTE" || {
    echo "self-application-guard: could not emit the note — the harness is broken," >&2
    echo "and a §2.1 violation that is neither reported nor blocked is worse than a" >&2
    echo "refusal (H-1)." >&2
    exit 2
}
exit 0
