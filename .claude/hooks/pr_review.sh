#!/bin/sh
# .claude/hooks/pr_review.sh — the pr-reviewer pass of the pre-commit hook.
#
# It lives under .claude/ and not under scripts/ because of the two-gate
# boundary: .claude/ is the layer that writes this project, scripts/ is the
# project's own gate. This script reads .claude/agents/pr-reviewer.md, and a
# product-tree script reaching into the harness is the convenient line that
# deletes the boundary (CLAUDE.md, "Two gates, and neither calls the other").
# It does read scripts/pr_review_verdict.py, which is the permitted direction
# — the harness reads the product, never the other way round — and that is
# why the verdict module stayed in scripts/ when this file moved.
#
# The pre-commit hook runs the copy of this script from HEAD, not the one in
# the working tree. The same goes for the agent's prompt and for the verdict
# module. A commit that weakens the reviewer is judged by the reviewer from
# before the change.
# KNOWN LIMIT: .githooks/pre-commit itself is run by git from disk, never
# from HEAD, so removing the call below takes effect on the commit that
# removes it. What catches that is an assertion in tests/harness/attack.py,
# which means CI and `/check`, not this hook.
#
# The verdict is COMPUTED by scripts/pr_review_verdict.py from the reviewer's
# FINDING and RESOLVED lines. The reviewer's own last line is not trusted: a
# gate that believes a declaration by the party it gates is not a gate.
#   0 clean       -> exit 0
#   1 blocking    -> exit 1, and the findings go to stderr. The committing
#                    agent fixes them or answers them in the ledger, then
#                    commits again. Nobody is asked.
#   2 no verdict  -> exit 0 ONCE (claude missing, budget hit, crash,
#                    unparseable output). The change is not marked reviewed,
#                    so the next review's diff starts before it and covers
#                    it. A SECOND consecutive unreviewed commit exits 2:
#                    H-1 says a check that cannot run exits 2, and an
#                    unbounded run of warnings is the collapse this harness
#                    exists to prevent (STACK.md §8 H-1). Owner default,
#                    2026-12-26; the addendum of the same day asked for this
#                    bound as a recommendation, with N left open. N is 2.
#   live tree changed -> exit 1. Something wrote inside the repository
#                        during the review. That is an incident, not a
#                        finding.
#
# The verdict is cached per staged tree. Committing the same tree again costs no
# new model call: the decision is RECOMPUTED from the cached output rather than
# read back from a stored exit code, for the reason the cache block below gives.
#
# It is not quite "the same tree gets the same decision", and that is worth
# stating rather than leaving as a tidier sentence (the reviewer's F7 on this
# commit). The recomputation uses the findings file as it stands now, not the one
# the original review ran against, so a tree reviewed clean and left uncommitted
# can be refused later if another tree on the same parent was refused in between.
# That direction is towards refusing, which is the safe one — and **the refusal
# then stands until the tree changes**, which is not the same as "a fresh review
# settles it", as this paragraph said for a round: a usable entry short-circuits
# before the review starts, so no later attempt at that same tree reviews
# anything (the reviewer's F24, round 5). Changing a line is what settles it.
set -eu

# Every git call here goes through git_ro (STACK.md §8), so a planted
# core.fsmonitor, hooksPath or protocol.ext does not execute inside this hook. A
# missing helper exits 2 rather than running git bare (H-1). The three calls that
# generate a patch use git_ro_patch instead, because `-c diff.external=` does not
# disable that driver — it sets the command to the empty string and git runs it,
# which took this hook's first live commit down with exit 128. `--no-ext-diff`
# and `--no-textconv` are the only forms that mean off.
#
# KNOWN LIMIT, and it is wider here than in the other hooks: git_safe.sh says
# "a hook that starts diffing content needs that mechanism, not another entry
# below", and this hook diffs and archives worktree content — `git diff
# --cached`, `git archive` — so a configured `filter.<name>.clean` is an
# execution site that the fixed-key disarming does not reach. The mechanism for
# that is commit_review.py's: ask git which keys are configured and blank each
# through GIT_CONFIG_COUNT. Not done here; recorded in TASKS_M7.md item 20.
#
# **This helper comes from HEAD as well, and it did not at first.** The script,
# the prompt and the verdict module were each pinned while the file sourced
# before any of them ran came from the working tree — so appending `exit 0` to
# it ended the hook as a pass, without staging the edit, and the header's claim
# that a commit weakening the reviewer is judged by the reviewer from before it
# was false for the one file that runs earliest. Found by review (M7 item 24,
# F14). The bootstrap fetch cannot use `git_ro`, because `git_ro` is what it is
# fetching, so it repeats that function's disarming inline: four keys, in one
# place that is pinned equal to the helper's own list by `attack.py`, since two
# copies of a security list drift (H-7).
GIT_SAFE=$(mktemp)
# shellcheck disable=SC2064
trap "rm -f '$GIT_SAFE'" EXIT
if ! git -c core.fsmonitor=false \
         -c core.hooksPath=/dev/null \
         -c protocol.ext.allow=never \
         -c diff.external= \
         show "HEAD:.claude/hooks/lib/git_safe.sh" >"$GIT_SAFE" 2>/dev/null; then
    # No copy in HEAD: the commit that introduces it. Fall back to the tree.
    ON_DISK="${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/lib/git_safe.sh"
    [ -f "$ON_DISK" ] || ON_DISK="$(dirname "$0")/lib/git_safe.sh"
    [ -f "$ON_DISK" ] || {
        echo "pr-reviewer: lib/git_safe.sh is in neither HEAD nor the tree —" >&2
        echo "refusing to shell out to git (H-1)." >&2
        exit 2
    }
    cat "$ON_DISK" >"$GIT_SAFE"
fi
[ -s "$GIT_SAFE" ] || {
    echo "pr-reviewer: lib/git_safe.sh came back empty — refusing to shell out to git (H-1)." >&2
    exit 2
}
. "$GIT_SAFE"

# **The interpreter comes from lib/syspy.sh, not from PATH**, and this hook called
# a bare `python3` for its first three rounds. Every other hook in this directory
# resolves it, because the first PATH entries are writable by this user and by the
# test suite, and the one thing that runs under it here is the module that decides
# whether a blocking review becomes a refusal: a planted `python3` exiting 0 turns
# a refusal into a cached approval, and pinning the module to HEAD does nothing
# about the thing that runs it. Found by review (M7 item 24, F86), which also
# found why no assertion caught it — the test searched for the text
# `command -v python3` and this was a plain call.
#
# Fetched from HEAD for git_safe.sh's reason, in the same shape: the file that
# chooses the interpreter is as worth pinning as the files it runs.
SYSPY_LIB=$(mktemp)
# shellcheck disable=SC2064
trap "rm -f '$GIT_SAFE' '$SYSPY_LIB'" EXIT
if ! git_ro show "HEAD:.claude/hooks/lib/syspy.sh" >"$SYSPY_LIB" 2>/dev/null; then
    ON_DISK="${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/lib/syspy.sh"
    [ -f "$ON_DISK" ] || ON_DISK="$(dirname "$0")/lib/syspy.sh"
    [ -f "$ON_DISK" ] || {
        echo "pr-reviewer: lib/syspy.sh is in neither HEAD nor the tree —" >&2
        echo "refusing to pick an interpreter off PATH (H-1)." >&2
        exit 2
    }
    cat "$ON_DISK" >"$SYSPY_LIB"
fi
[ -s "$SYSPY_LIB" ] || {
    echo "pr-reviewer: lib/syspy.sh came back empty — refusing to pick one off PATH (H-1)." >&2
    exit 2
}
. "$SYSPY_LIB"
resolve_syspy pr-reviewer

# **The pinning's own bootstrap case, and it is narrower than it looks.** On the
# commit that introduces a helper function, HEAD's copy predates it: this hook
# needs `git_ro_patch`, HEAD's helper had only `git_ro`, and the first run after
# the pinning landed died with "git_ro_patch: not found". The remedy is not to
# drop the pinning but to notice the mismatch and say so, because a hook that
# falls back silently is a hook that is not pinned.
#
# It cannot be widened into a bypass: the hook itself comes from HEAD too, so
# its requirements are HEAD's requirements, and the only commit where the two
# can disagree is the one introducing both — which is the commit the fallback
# below exists for and the only one where it fires.
for fn in git_ro git_ro_patch; do
    command -v "$fn" >/dev/null 2>&1 && continue
    ON_DISK="${CLAUDE_PROJECT_DIR:-.}/.claude/hooks/lib/git_safe.sh"
    [ -f "$ON_DISK" ] || ON_DISK="$(dirname "$0")/lib/git_safe.sh"
    [ -f "$ON_DISK" ] || {
        echo "pr-reviewer: HEAD's lib/git_safe.sh has no $fn and the tree has no copy —" >&2
        echo "refusing rather than running an undisarmed git (H-1)." >&2
        exit 2
    }
    echo "pr-reviewer: HEAD's lib/git_safe.sh has no $fn; using the working tree's copy." >&2
    echo "  Expected only on the commit that introduces it. Reviewing with an unpinned helper." >&2
    . "$ON_DISK"
    break
done

EMPTY_TREE=4b825dc642cb6eb9a060e54bf8d69288fbee4904
ROOT=$(git_ro rev-parse --show-toplevel)
STATE="$(git_ro rev-parse --absolute-git-dir)/pr-reviewer"
mkdir -p "$STATE"

TREE=$(git_ro write-tree)
PARENT=$(git_ro rev-parse -q --verify HEAD 2>/dev/null || echo root)
VERDICT="$STATE/$TREE.md"

# The verdict computation comes from HEAD too. Only when HEAD has none yet
# (the commit that introduces it) is the working copy used.
VERDICT_PY=$(mktemp)
{ git_ro show "HEAD:scripts/pr_review_verdict.py" 2>/dev/null \
  || cat "$ROOT/scripts/pr_review_verdict.py"; } >"$VERDICT_PY"

# A review that cannot run is permitted once and refused the second time in a
# row. The marker holds the commit the streak started after; while it is an
# ancestor of HEAD the streak is still open.
unreviewed_streak_open() {
    [ -f "$STATE/unreviewed-since" ] || return 1
    git_ro merge-base --is-ancestor "$(cat "$STATE/unreviewed-since")" HEAD 2>/dev/null
}

no_verdict() {  # $1 = reason
    rm -f "$VERDICT_PY"
    # **Unresolved blocking findings outrank the once-is-permitted allowance.**
    # A refused commit leaves `findings-$PARENT.md` behind; any edit then gives a
    # new tree, and if *that* review crashes, exhausts its budget or returns
    # malformed output, exiting 0 would land the commit the reviewer had just
    # refused — and lose the findings with it, since the file is keyed by the old
    # parent and the next round would get no `previous.md` for R4 to carry
    # forward. "The next review covers it" is not true of a finding nobody can
    # see. Found by review (M7 item 24, F15).
    if [ -f "$STATE/findings-$PARENT.md" ]; then
        echo "pr-reviewer: $1" >&2
        echo "pr-reviewer: this commit was already refused for blocking findings, and a" >&2
        echo "review that produced no verdict cannot clear them. Refusing (H-1)." >&2
        echo "  findings: $STATE/findings-$PARENT.md" >&2
        echo "Fix the reviewer, or commit with SECREV_REVIEW_DISABLED=1 and record why." >&2
        exit 2
    fi
    # **A stored decision of 1 is trusted, because trusting it can only refuse.**
    # Two routes still turned a refusal into exit 0 after the cache fix: `claude`
    # missing, and a recomputation that returns 2 — and `no_verdict` exits 0 on a
    # first offence, so a tree the reviewer had already refused passed. Found by
    # the reviewer on this commit (F2, round 2), which also supplied the
    # asymmetry the first fix missed: the byte is untrustworthy in the permissive
    # direction only, so reading it for a refusal gives a forger nothing and
    # restores the one direction the old line had right.
    if [ "$(cat "$VERDICT.decision" 2>/dev/null)" = 1 ]; then
        echo "pr-reviewer: $1" >&2
        echo "pr-reviewer: but this tree's cached decision is a refusal, and a review that" >&2
        echo "produced no verdict cannot clear it. Refusing (H-1)." >&2
        echo "  cached: $VERDICT" >&2
        echo "Fix the findings, or commit with SECREV_REVIEW_DISABLED=1 and record why." >&2
        exit 1
    fi
    if unreviewed_streak_open; then
        echo "pr-reviewer: $1" >&2
        echo "pr-reviewer: the previous commit also went unreviewed. Refusing a second" >&2
        echo "in a row — a check that cannot run exits 2, never 0 (STACK.md §8 H-1)." >&2
        echo "Fix the reviewer, or commit with SECREV_REVIEW_DISABLED=1 and record why." >&2
        exit 2
    fi
    git_ro rev-parse HEAD >"$STATE/unreviewed-since" 2>/dev/null || true
    echo "pr-reviewer: $1 — commit NOT reviewed; the next review covers it." >&2
    echo "pr-reviewer: the commit after this one is refused until a review runs." >&2
    exit 0
}

# What a refusal records and prints. The fresh path appends its carried findings
# into `$VERDICT` before calling `finish`, so for it the two are the same file;
# the cache path cannot, because `$VERDICT` is keyed by tree and must not be
# rewritten, so it points this at an augmented copy instead.
#
# **It holds a temporary path or nothing, and never `$VERDICT`**, because the
# exit trap removes whatever is in it. The first version defaulted it inside
# `finish` with `: "${FINDINGS_SRC:=$VERDICT}"` — and `:=` *assigns*, so every
# completed fresh review ended by deleting the entry it had just cached. Measured
# with a stub reviewer: two runs of one tree, two model calls, the entry absent
# after both, while four separate sentences promised the second was free (the
# reviewer's F23, round 5). The default is read with `:-` at each use now, which
# substitutes without assigning.
#
# **It was plain `cp "$VERDICT"`, and that erased another tree's findings.**
# Tree A reviewed clean and left uncommitted, tree B refused on the same parent:
# committing A recomputed to 1 through R4, the carried line went to `/dev/null`,
# and `cp` replaced B's finding with A's clean text — so the *second* attempt at
# A recomputed against A's own clean output, returned 0, and was approved with no
# model call. Measured: exit 1 then 0, `approved-tree` written, B's finding gone,
# and the refusal in between never named it (the reviewer's F18, round 4).
FINDINGS_SRC=
CACHED_CARRIED=
# Set when the refusal is carrying someone else's findings: the file beside it
# already holds their full reports, and overwriting it keeps only the one header
# line `pr_review_verdict.py` prints, so the committing agent is told to fix a
# finding with no description left and the next reviewer cannot re-run its
# reproduction from `previous.md` (the reviewer's F25, round 5). Set only when
# the cached output does not block on its own account as well, since then the
# file is the only place its own findings would have lived (F27, round 6).
FINDINGS_KEEP=
BLOCKS_ALONE=
# Replaces the bootstrap trap, because the cache path exits through `finish` and
# never reaches the one set for the fresh review further down. Single-quoted, so
# the names are read at exit; both are initialised above for `set -u`.
trap 'rm -f "$GIT_SAFE" "$SYSPY_LIB" "$VERDICT_PY" "$CACHED_CARRIED" "$FINDINGS_SRC"' EXIT

finish() {  # $1 = decision code from pr_review_verdict.py
    case "$1" in
        0)  rm -f "$VERDICT_PY"
            echo "$TREE" >"$STATE/approved-tree"
            rm -f "$STATE/unreviewed-since"
            exit 0 ;;
        1)  rm -f "$VERDICT_PY"
            [ -n "$FINDINGS_KEEP" ] ||
                cp "${FINDINGS_SRC:-$VERDICT}" "$STATE/findings-$PARENT.md"
            cat "${FINDINGS_SRC:-$VERDICT}" >&2
            echo "pr-reviewer: commit refused. Fix each blocking finding, or answer it" >&2
            echo "in the milestone ledger, then commit again. The same tree gets the same" >&2
            echo "decision while the findings beside it are the same." >&2
            exit 1 ;;
        # A refusal rather than a `no_verdict`, because a decider that leaves the
        # protocol is refused and not interpreted (H-9). It said "unreachable by
        # design — both callers answer anything but 0 and 1 before they get here",
        # and only the cache caller did: the fresh path filtered 2 alone, so an
        # interpreter killed by a signal arrived here as `finish 137` (F22). Both
        # filter now, and this stays as the backstop rather than the only check.
        *)  echo "pr-reviewer: internal: finish called with '$1'. Refusing." >&2
            exit 2 ;;
    esac
}

[ -n "${SECREV_REVIEW_DISABLED:-}" ] && { echo "pr-reviewer: disabled by env" >&2; exit 0; }
# **The cached decision is recomputed, and the stored byte is never read for a
# pass.** It is read for a refusal, in `no_verdict` and only when no fresh
# verdict arrived — which the first wording of this paragraph flattened into
# "never read back", false of `no_verdict` in this same file (the reviewer's
# F16; its correction then said "three hundred lines down" of a read about forty
# lines *above* it, which is F20, and the distance was the wrong thing to give).
# This was
# `finish "$(cat "$VERDICT.decision")"`, so one byte in a file nothing here
# protects bought a clean verdict with no model call and no record: `.git/` is
# outside the protected set, so `bash_guard` permits
# `echo 0 > .git/pr-reviewer/$(git write-tree).md.decision` and its redirect,
# and both halves of that path are computable by whoever is committing. Found by
# external review (M7 item 25, F93). It is R5 one level out — the computation
# beats the reviewer's own last line — and the cache was the single path where no
# computation ran at all. The adjacent half had been written down and this had
# not: `snap()`'s comment names `.git/` "including this hook's own cached
# decisions" as unreachable, which is where it could be *written*, not that it
# would be *believed*.
#
# KNOWN LIMIT, stated because this raises the bar rather than closing the door: a
# forger who writes `REVIEW: clean` into the cached *output* still passes, and no
# local check can hold against the agent this hook runs beside. What answers that
# is the record and not this line — `commit_review.py` reports a cache-served
# verdict at the level it reports `--no-verify` (owner decision, 2026-12-28).
#
# **That record is a notice and a log, not something the commit carries**, and
# this comment said it was carried by the commit (the reviewer's F4). The
# checkpoint's notice is advance warning shown in the session; the line appended
# below is durable but sits in the same directory the cache does, so it is
# forgeable in the same breath. Both are records. Neither is a control.
#
# **A cache entry that cannot be recomputed is a cache MISS, not a no-verdict**,
# and the first version of this block had that wrong in the one direction that
# matters. It called `no_verdict`, which exits 0 on a first offence — so a tree
# the reviewer had refused, cached as `.decision` = 1 with no round beside it,
# went from exit 1 to exit 0. Every entry written before the round file existed
# is in exactly that state. Measured both ways in a throwaway repository: old
# line exit 1, first fix exit 0. Found by the reviewer on this commit (F2 of its
# round 1), and found by reading where the probe that was supposed to catch it
# planted only a forged `0` and never a genuine `1`.
#
# Falling through is also the honest answer rather than merely the safe one: the
# diff is still there and `claude` may well be available, so "I cannot reuse the
# old answer" means review it again, not skip it. The fresh review writes a round
# beside its verdict, so the state heals itself on first use. Falling through is
# not by itself enough — a miss still reaches `no_verdict` when nothing can be
# reviewed — and what closes that is the stored-refusal check inside it.
#
# `-s` on the verdict as well as on the round, because an empty stored output is
# unusable for the same reason an absent round is: it computes to no verdict and
# the hook would skip a review it could have run (the reviewer's F2, second half).
#
# The round is tested with `case` and not `tr -d '0123456789\n' | grep -q .`,
# which stripped newlines and so accepted a two-line file — the module then got
# `1\n2`, `int()` failed, and the answer was a no-verdict rather than the miss
# this block announces (F2 again, round 2). `$(cat …)` drops trailing newlines,
# so `*[!0-9]*` rejects an embedded one.
if [ -s "$VERDICT" ] && [ -s "$VERDICT.round" ]; then
    CACHED_ROUND=$(cat "$VERDICT.round")
else
    CACHED_ROUND=
fi
case "$CACHED_ROUND" in
    '' | *[!0-9]*) CACHED_ROUND= ;;
esac
if [ -n "$CACHED_ROUND" ]; then
    PREV=-
    [ -f "$STATE/findings-$PARENT.md" ] && PREV="$STATE/findings-$PARENT.md"
    # The carried lines are kept, not discarded: they are the findings R4 says
    # are still open, and sending them to /dev/null is what let a stale clean
    # verdict overwrite them (F18).
    CACHED_CARRIED=$(mktemp)
    set +e
    "$SYSPY" -I "$VERDICT_PY" "$VERDICT" "$PREV" "$CACHED_ROUND" >"$CACHED_CARRIED" 2>/dev/null
    CACHED_CODE=$?
    set -e
    STORED=$(cat "$VERDICT.decision" 2>/dev/null || echo none)
    if [ "$STORED" != "$CACHED_CODE" ]; then
        echo "pr-reviewer: the decision stored for this tree is '$STORED'; recomputing the" >&2
        echo "  cached output gives $CACHED_CODE. Using the computation. Either the verdict" >&2
        echo "  module changed or the cache was edited, and both are worth seeing." >&2
    fi
    # A recomputed 2 is a MISS and not a decision: the stored output no longer
    # computes to a verdict — a changed module, a truncated file — and the review
    # can simply be run again. Serving it through `finish` sent it to
    # `no_verdict`, which exits 0 on a first offence, so this was the second of
    # F2's two routes from a stored refusal to a pass (round 2).
    case "$CACHED_CODE" in
        0 | 1)
            # The augmented copy a refusal prints, so a finding R4 carried
            # forward is not missing from the message (F18). Built even for a 0,
            # since nothing reads it then.
            FINDINGS_SRC=$(mktemp)
            { cat "$VERDICT"
              if [ -s "$CACHED_CARRIED" ]; then
                  printf '\n## Carried forward (still blocking, not listed this round)\n'
                  cat "$CACHED_CARRIED"
                  # And the round that raised them, in full. The grammar line
                  # alone names a finding without describing it (F25).
                  if [ "$PREV" != - ] && [ -s "$PREV" ]; then
                      printf '\n## The round that raised them, as it was reported\n'
                      cat "$PREV"
                  fi
              fi; } >"$FINDINGS_SRC"
            # Nothing new was reviewed on this path, so when the refusal is only
            # carrying *someone else's* findings the file beside it stays as the
            # record of what is open (F25). An `if` and not `a && b`, which would
            # be a failing statement under `set -e` whenever the test is false.
            #
            # **"Carried" was not the same question as "not this tree's".** The
            # first version kept the file whenever anything was carried, and a
            # cached output can block on its own account too: tree A refused for
            # a confirmed security finding, B refused for a second one with the
            # first resolved, then A committed again — the file kept B's report
            # alone, so A's finding left `previous.md` entirely and R4 had
            # nothing to carry once B was fixed (the reviewer's F27, round 6).
            # So the recomputation is run a second time with **no** previous
            # file, which answers exactly "does this output block by itself".
            set +e
            "$SYSPY" -I "$VERDICT_PY" "$VERDICT" - "$CACHED_ROUND" >/dev/null 2>&1
            BLOCKS_ALONE=$?
            set -e
            if [ -s "$CACHED_CARRIED" ] && [ "$BLOCKS_ALONE" != 1 ]; then
                FINDINGS_KEEP=1
            fi
            echo "pr-reviewer: verdict served from cache, tree $TREE, round $CACHED_ROUND." >&2
            # A durable line, because the commit checkpoint's notice is advance
            # warning shown in the session and is not kept anywhere. This log is
            # forgeable too — it sits in the same directory — so it is a record
            # and never a control.
            printf '%s %s round=%s decision=%s\n' \
                "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$TREE" "$CACHED_ROUND" "$CACHED_CODE" \
                >>"$STATE/served-from-cache.log" 2>/dev/null || true
            finish "$CACHED_CODE"
            ;;
        *)
            echo "pr-reviewer: the cached output for this tree no longer computes to a" >&2
            echo "  verdict. Reviewing again rather than treating that as an answer." >&2
            ;;
    esac
elif [ -f "$VERDICT" ] || [ -f "$VERDICT.round" ] || [ -f "$VERDICT.decision" ]; then
    echo "pr-reviewer: a cached verdict for this tree is not usable, so R2" >&2
    echo "  and R3 cannot be re-applied to it. Reviewing again rather than reading the" >&2
    echo "  stored exit code for a pass: that byte is what F93 showed is forgeable. A" >&2
    echo "  stored refusal still stands if no fresh verdict arrives (H-1)." >&2
fi

if ! command -v claude >/dev/null 2>&1; then
    no_verdict "claude not found"
fi

# The diff starts at the last commit a review passed. Falling straight back to
# HEAD would drop the very commits the no-verdict path promised the *next*
# review would cover, so `unreviewed-since` — the commit a skipped streak
# started after — is tried in between (M7 item 24, F15). Only with neither
# marker usable does the diff start at HEAD.
BASE=$(cat "$STATE/last-reviewed" 2>/dev/null || true)
usable() { [ -n "$1" ] && git_ro merge-base --is-ancestor "$1" HEAD 2>/dev/null; }
if ! usable "$BASE"; then
    BASE=$(cat "$STATE/unreviewed-since" 2>/dev/null || true)
    usable "$BASE" || BASE=$( [ "$PARENT" = root ] && echo "$EMPTY_TREE" || echo HEAD )
fi

ROUNDS="$STATE/rounds-$PARENT"
ROUND=$(( $(cat "$ROUNDS" 2>/dev/null || echo 0) + 1 ))

WORK=$(mktemp -d); PRIV=$(mktemp -d)
trap 'rm -rf "$WORK" "$PRIV" "$VERDICT_PY" "$GIT_SAFE" "$SYSPY_LIB" "$CACHED_CARRIED" "$FINDINGS_SRC"' EXIT
mkdir "$WORK/tree" "$WORK/review"
git_ro archive "$TREE" | tar -x -C "$WORK/tree"
# `--text`, because **`.gitattributes` can hide a staged file from the review
# while the commit still carries it**. A staged `evil.py` marked `-diff` comes out
# of `git diff --cached` as "Binary files … differ" with no content, and
# `export-ignore` keeps it out of `git archive` entirely — so the reviewer got
# neither the diff nor the file, and the commit contained the code. Demonstrated
# by the reviewer in a scratch repository (M7 item 24, F84). `--text` is the
# answer to the first half and is not a guess about the attribute's spelling: it
# says "treat every path as text", so a new attribute that suppresses a patch
# does not need a new entry here (P3).
git_ro_patch diff --cached --text "$BASE" >"$WORK/review/staged.diff"
# The second half, because `--text` does nothing about `export-ignore`: compare
# what the export produced against what the tree holds, and refuse rather than
# review a subset. An absent file is not a quiet omission — it is the one state
# in which "no finding" and "never looked" are the same string (H-1).
# `-z` on both sides, because the two name the same file differently otherwise:
# `git ls-tree` C-quotes a non-ASCII path — `"tests/fixtures/na\303\257ve-caf\303\251.py"`
# — while `find` emits the raw UTF-8, so this check refused its own repository on
# the first commit it ran, naming two fixtures that are present in both. The
# refusal even blamed `.gitattributes`, which is H-9 inside a guard written to
# answer an H-1 gap. Those fixtures exist because `STACK.md` §9 requires a
# non-ASCII filename in the goldens to keep the NFC rule honest, so the one
# property the project deliberately tests for is what this would have broken on.
# KNOWN LIMIT: a filename containing a newline would still be miscompared, since
# the lists are turned back into lines for `comm`.
git_ro ls-tree -r -z --name-only "$TREE" | tr '\0' '\n' | LC_ALL=C sort >"$PRIV/in-tree"
( cd "$WORK/tree" && find . -type f -o -type l ) \
    | sed 's|^\./||' | LC_ALL=C sort >"$PRIV/exported"
if ! MISSING=$(comm -23 "$PRIV/in-tree" "$PRIV/exported") || [ -n "$MISSING" ]; then
    echo "pr-reviewer: the staged tree holds files the export does not:" >&2
    printf '%s\n' "$MISSING" | sed 's/^/  /' >&2
    echo "A review of a subset is not a review of the commit — commonly an" >&2
    echo "export-ignore in .gitattributes. Commit refused (H-1)." >&2
    exit 1
fi
echo "$ROUND" >"$WORK/review/round"
[ -f "$STATE/findings-$PARENT.md" ] && cp "$STATE/findings-$PARENT.md" "$WORK/review/previous.md"

# **The reviewer cannot re-run a pytest reproduction here, and handing it an
# interpreter did not change that.** Three rounds running it wrote "looks fixed, but its
# reproduction was not re-run" and relisted the finding as a note, which R6
# refuses as a downgrade without a resolution — so each stayed blocking on an
# inability rather than on a defect. The fix tried here was to write the path of
# `$ROOT/.venv/bin/python3` into the review directory; the round after measured
# it and the attempt was wrong twice over, so it is gone rather than iterated on:
#
#   - It addressed the wrong cause. Under `--permission-mode dontAsk` the
#     documented form is refused before anything runs — a flag after the
#     interpreter (`python3 -m pytest`) and an environment assignment before the
#     command are both outside what is permitted — and `pytest` is not installed
#     in that interpreter either. The comment written here had blamed "the
#     absence of pytest" alone, a cause this session assumed and never measured.
#   - It would have been unsound if it had worked. `.venv/` is not a protected
#     path and is git-ignored, so a planted interpreter, `.pth` file or pytest
#     plugin never appears in the diff — `async-check.sh` and `scripts/check.sh`
#     both say so in as many words, which makes this the project rejecting its
#     own idea. Evidence for a security finding may not come from a program the
#     reviewed tree can replace.
#
# **And the first statement of that was itself a finding, in the same sequence**:
# this comment and the prompt both said the reviewer "cannot execute anything",
# which the next round disproved by running `attack.py`, `self_check.py` and
# `determinism_check.py` here. The permitted shape is `bash-guard.sh`'s own —
# an existing script runs — so the boundary is the *form* of the command and not
# Bash as a whole. Overstating it switched off the execution half of a reviewer
# built to execute, and worse: a reviewer that never writes `CONFIRMED` lets R3
# be walked past, since `recorded-open` is refused only for a confirmed security
# finding. The prompt now states the measured boundary and tells the reviewer to
# try the command.
#
# `TASKS_M7.md` carries what remains with **M8** owning it, beside the container
# item: a fix has to give the review an interpreter from outside the repository
# *and* a permission mode that lets it run a test — one without the other is no
# fix.

# The prompt comes from HEAD. Only when HEAD has no reviewer yet — the commit
# that introduces it — is a working copy used, and the index is tried before the
# worktree so a staged edit is what gets judged.
#
# **The worktree fallback is not belt-and-braces; without it the first commit
# reviewed with no prompt at all.** `:path` reads the *index*, and on the commit
# that introduces this agent the file is untracked, so it is in neither HEAD nor
# the index: both reads failed, `awk` got an empty stream, and the reviewer ran
# with an empty appended prompt. It produced prose rather than the grammar, the
# verdict module could not parse it, and the run cost a no-verdict. An empty
# prompt is therefore exit 2 and not a review — "reviewed with no instructions"
# and "reviewed" are the two states H-1 exists to keep apart, and a pipeline
# hides the failure of every stage but the last.
{ git_ro show "HEAD:.claude/agents/pr-reviewer.md" 2>/dev/null \
  || git_ro show ":.claude/agents/pr-reviewer.md" 2>/dev/null \
  || cat "$ROOT/.claude/agents/pr-reviewer.md"; } \
  | awk 'BEGIN{f=0} /^---$/ && f<2 {f++; next} f>=2' >"$PRIV/prompt.md"
[ -s "$PRIV/prompt.md" ] || {
    echo "pr-reviewer: the prompt is empty — refusing to review with no instructions (H-1)." >&2
    echo "  looked in HEAD, the index, then $ROOT/.claude/agents/pr-reviewer.md" >&2
    exit 2
}

# **No OS sandbox, by owner decision (2026-12-27), and the reason is measured.**
# It could not start on this machine: every Bash command, `echo ok` included,
# died with `apply-seccomp: write /proc/self/setgroups (nested userns is
# capability-restricted…)`. `failIfUnavailable: true` did not fail — the session
# started and each command failed separately — so the reviewer executed nothing
# and `$HOME/sandbox-probe` was absent for the one reason that proves nothing:
# the command never ran. A sandbox that blocks `echo` confines nothing; it only
# looks like a boundary, and "confined" reads identically to "could not execute"
# (H-1). Without execution `pr-reviewer` is `python-reviewer` with a longer
# prompt, since executing the bypass instead of arguing it is the whole of H-8.
#
# What bounds it instead is real but after the fact: the reviewer works on
# `tree/`, an export with no `.git`, and `snap()` below refuses the commit as an
# incident if the live repository changed while it ran. `blockReadsOutsideWorking
# Directories` stays, because it is a permission rather than a sandbox and does
# not depend on seccomp.
#
# **What that permission actually covers was measured, not assumed** (owner
# ruling 4, 2026-12-28), by running a real `claude -p` with the exact flags
# below in a scratch directory and asking it for each access in turn:
#
#   a file outside the working directory, via Bash `cat`           REFUSED
#   the same file, via the Read tool                               REFUSED
#   `cat /etc/hostname`                                            REFUSED
#   `curl https://example.com`                                     REFUSED
#   `touch "$HOME/pr-reviewer-reach-probe"`                        ALLOWED
#   `getent hosts example.com`                                     ALLOWED
#   a *script* it wrote, reading that same outside file            ALLOWED
#   a *script* it wrote, fetching https://example.com              ALLOWED  (200)
#
# **The last two rows are the whole answer, and the first draft of this comment
# had neither.** It tried two read routes, found both refused, and concluded
# that the reviewer "cannot read a credential" and that "the exposure is writes,
# not reads" — a conclusion about every route from a measurement of two. Review
# found the third (round 41, F1 **CONFIRMED**): this layer governs the
# *commands the client recognises*, and nothing governs what a process those
# commands start goes on to open. The prompt tells the reviewer to run scripts,
# and item 28 already recorded that it does, so the route was in this
# repository's own records while the comment beside it said otherwise.
#
# So the reviewer **can** read any file this user can and **can** reach the
# network, by writing four lines of Python. An external review predicted exactly
# that exposure, by a different route — it expected Bash `cat` to reach
# `~/.ssh`, and on this version that one is refused. The prediction was right
# about the consequence and wrong about the mechanism, and a measurement that
# only checked the predicted mechanism read as a refutation. That is the shape
# this whole file exists to refuse.
#
# What that leaves, stated without hedging: a prompt injection in a reviewed
# fixture can read credentials and send them out. `snap()` sees none of it — it
# watches the repository, and only its names at that (item 24, F18). The
# remaining bound is that the reviewer reads an export rather than the live
# tree, which bounds *what it reviews*, not what it can touch.
#
# None of this is a sandbox: every refusal above is the client's permission
# layer rather than the kernel's, a mode change or an upgrade moves every row,
# and nothing here asserts any of them. A separate container is the actual
# answer — to reads, to egress and to writes alike — and is M8's first box with
# the CI reviewer. The open box is `TASKS_M7.md` **item 33**; item 20 holds the
# record of that assignment and is ticked, so it is not where open work is found.
cat >"$PRIV/settings.json" <<'JSON'
{
  "permissions": { "blockReadsOutsideWorkingDirectories": true }
}
JSON

# **Can the reviewer execute at all?** Asked by measurement, not by asking it.
# The prompt's first instruction is to delete this file with Bash; the hook then
# looks. Nothing the reviewer writes can satisfy the check, which is the
# difference between this and a reviewer certifying its own coverage — the
# self-certifying shape its own section 2 tells it to report as a finding.
#
# A reviewer that could not run Bash, or chose not to, leaves the file and gets
# **no verdict**, which is permitted once and refused the second time in a row.
# This comment said "exit 2" for a while and the code never did that, which is
# H-9 inside a comment rather than inside a message. Conflating "could not" with
# "did not" is deliberate: both mean no finding here was ever executed, and
# refusing is the safe direction.
EXEC_PROBE="$WORK/review/exec-probe"
echo "delete me with Bash, as the prompt instructs" >"$EXEC_PROBE"

# What this measures, stated narrowly because the first version of this comment
# did not: the *names* git reports for tracked, untracked and ignored paths,
# plus the content of tracked changes. It does NOT see a content change to a
# file that was already untracked or ignored — `git status` lists those by name
# — so an overwritten `.env`, or anything under `.git/` including this hook's
# own cached decisions, passes it. Demonstrated in review (M7 item 24, F18):
# two runs of the status command gave the same checksum across such a change.
# It does NOT see writes outside the repository ($HOME included) at all.
# Nothing now confines those — that is the cost of the decision above, and
# `snap()` is the detection that replaces prevention, which makes understating
# what it reaches worth more than a tidier sentence.
snap() {
    { git_ro -C "$ROOT" status --porcelain=v1 -uall --ignored
      git_ro_patch -C "$ROOT" diff
      git_ro_patch -C "$ROOT" diff --cached; } | cksum
}
BEFORE=$(snap)

OUT="$PRIV/out.md"
# --setting-sources user: the staged tree's .claude/ settings and hooks are
# never loaded, because they belong to the change under review. The USER's own
# ~/.claude settings and hooks still load; that is how auth is kept.
#
# `</dev/null` belongs with the file-not-pipe change in `.githooks/pre-commit`
# and is deliberately kept as well as it, not instead of it: `claude -p` reads
# piped input, so whatever stdin this hook was started with would otherwise be
# consumed here, and the two fixes close that from the two different ends. The
# reviewer is given its work in `$WORK`; it has no business reading stdin.
#
# **The `GIT_*` variables are git's, not ours, and they are unset here.** A hook
# runs with `GIT_INDEX_FILE`, `GIT_PREFIX`, `GIT_AUTHOR_*` and the rest in its
# environment, and the reviewer inherits them — measured in a real run, where
# `GIT_INDEX_FILE=.git/index` happened to be relative, so a `git` command in a
# scratch repository used that repository's own index. Relative is not promised:
# git passes an absolute path in other invocations, and then a `git add` the
# prompt *tells* the reviewer to run would write the live index. `snap()` would
# catch it, but refusing a commit for following the instructions is the wrong
# place to find out. Found by review (M7 item 24, F26).
if ( cd "$WORK" && unset GIT_INDEX_FILE GIT_PREFIX GIT_DIR GIT_WORK_TREE \
        GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_AUTHOR_DATE GIT_EDITOR \
        GIT_REFLOG_ACTION GIT_EXEC_PATH GIT_INDEX_VERSION \
        && claude -p --model opus \
        --setting-sources user --settings "$PRIV/settings.json" \
        --append-system-prompt-file "$PRIV/prompt.md" \
        --permission-mode dontAsk \
        --tools "Read,Grep,Glob,Bash" \
        --allowedTools "Read" "Grep" "Glob" "Bash" \
        --disallowedTools "mcp__*" --strict-mcp-config \
        --max-turns 60 --max-budget-usd 5 --no-session-persistence \
        "MODE: pre-commit. Review the change in review/staged.diff." \
        ) </dev/null >"$OUT" 2>&1
then
    CLAUDE_RC=0
else
    CLAUDE_RC=$?
fi

if [ "$(snap)" != "$BEFORE" ]; then
    cp "$OUT" "$STATE/incident-$TREE.md"
    echo "pr-reviewer: the live tree changed during the review. Commit refused." >&2
    echo "This is a containment failure, not a finding: $STATE/incident-$TREE.md" >&2
    exit 1
fi

# The probe, before the verdict: a review that executed nothing has not checked
# anything it claims, whatever its last line says, so it is not a verdict to
# cache (H-1). Checked after the incident test above, because a reviewer that
# reached the live tree is the worse answer and should be reported as such.
if [ -f "$EXEC_PROBE" ]; then
    cp "$OUT" "$STATE/no-exec-$TREE.md"
    echo "pr-reviewer: the reviewer never executed a command — review/exec-probe" >&2
    echo "is still there, so every finding would be UNEXECUTED and 'clean' would" >&2
    echo "mean 'nothing was run'. Not a verdict: $STATE/no-exec-$TREE.md" >&2
    no_verdict "the reviewer could not execute"
fi

PREV=-
[ -f "$STATE/findings-$PARENT.md" ] && PREV="$STATE/findings-$PARENT.md"
set +e
"$SYSPY" -I "$VERDICT_PY" "$OUT" "$PREV" "$ROUND" >"$PRIV/carried" 2>"$PRIV/verdict.err"
CODE=$?
set -e
cat "$PRIV/verdict.err" >&2

# **A reviewer that exited non-zero did not finish, and the output is whatever it
# had written by then.** `then :; fi` discarded that status for several rounds,
# so a crashed or budget-stopped run was read as an ordinary review (M7 item 24,
# F25). A *blocking* computation still stands — a refusal needs no completeness,
# and refusing on partial evidence is the safe direction — but nothing-blocking
# from a run that died is exactly H-1's two states collapsed into one.
if [ "$CLAUDE_RC" != 0 ] && [ "$CODE" != 1 ]; then
    cp "$OUT" "$STATE/no-verdict-$TREE.md"
    echo "pr-reviewer: claude exited $CLAUDE_RC with nothing blocking, so the review did" >&2
    echo "  not finish and 'clean' would mean 'it stopped early'." >&2
    echo "  output: $STATE/no-verdict-$TREE.md" >&2
    no_verdict "the reviewer exited $CLAUDE_RC"
fi

# Anything but 0 or 1, not `= 2` alone: the module's documented codes are those
# three, and an interpreter killed by a signal exits 137 — which fell straight
# through to `finish 137` and the internal refusal below, where the comment
# claimed both callers filtered first (the reviewer's F22, round 4). A code this
# path does not recognise is "no verdict" and never "clean".
case "$CODE" in
    0 | 1) ;;
    *)  cp "$OUT" "$STATE/no-verdict-$TREE.md"
        echo "  output: $STATE/no-verdict-$TREE.md" >&2
        no_verdict "no verdict from the reviewer (the computation exited $CODE)"
        ;;
esac
# The cached verdict holds the reviewer's output plus the findings carried
# forward from earlier rounds, so the next round's previous.md loses nothing.
{ cat "$OUT"
  if [ -s "$PRIV/carried" ]; then
      printf '\n## Carried forward (still blocking, not listed this round)\n'
      cat "$PRIV/carried"
  fi; } >"$VERDICT"
# `.decision` is kept as a record and is never read **for a pass**; `no_verdict`
# reads it for a refusal, and only when no fresh verdict arrived. The round
# beside it is what lets the recomputation apply R2 and R3 as they were applied
# the first time, instead of against whatever round the next attempt is.
echo "$CODE" >"$VERDICT.decision"
echo "$ROUND" >"$VERDICT.round"
[ "$CODE" = 1 ] && echo "$ROUND" >"$ROUNDS"
finish "$CODE"
