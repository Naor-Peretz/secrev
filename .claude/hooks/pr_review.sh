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

# --- The sandbox, and the two things it needs ------------------------------
#
# Owner decision, 2026-12-29: the reviewer runs confined by `bwrap`, with its own
# API key, and **there is no unconfined fallback**. The 2026-12-27 decision had
# dropped confinement after Claude's own sandbox could not start here; that
# diagnosis was wrong in an instructive way. It read as nesting, and it is not:
# `/proc/self/uid_map` is the init map and the same failure reproduces with this
# session's own sandbox disabled. The cause is
# `kernel.apparmor_restrict_unprivileged_userns=1`, which Ubuntu 23.10 and newer
# set. An unprofiled binary still *gets* a user namespace and is stripped of
# capabilities inside it, so Claude's helper cannot write `/proc/self/setgroups`
# and every command dies in its seccomp step — including `echo ok`. Measured:
# a copy of `/usr/bin/unshare` at another path fails identically, while `bwrap`
# succeeds, because Ubuntu ships it the `bwrap-userns-restrict` profile. So the
# remedy is not to re-try Claude's sandbox, nor to weaken the kernel setting for
# a 326 MB binary; it is to use the one program on this machine that the distro
# has already vouched for.
#
# A missing `bwrap` is therefore no verdict, not an unconfined review (H-1).
if ! command -v bwrap >/dev/null 2>&1; then
    no_verdict "bwrap not found — the reviewer does not run unconfined (owner decision, 2026-12-29)"
fi

# **Where `claude` lives has to be bound back in**, because the two tmpfs mounts
# that hide the credentials also hide it: the installed one is under `/home`, and
# the stub the harness assertions use is under `/tmp`. Both are bound at their
# own path rather than at some `/opt` alias, which keeps one code path for the
# real layout and the test one — and a test that exercised a different path from
# the real invocation would be the self-certifying shape this hook refuses.
#
# `CLAUDE_LAUNCHER` is what PATH resolves; `CLAUDE_REAL` is what it points at
# after symlinks. For an `nvm` install those are in different trees — the
# launcher in `…/bin`, the 326 MB binary in `…/lib/node_modules/…` — so the bind
# has to cover both, and their common ancestor is the node root. For a plain file
# the two are equal and the ancestor is its own directory. Derived rather than
# written down, so a node upgrade cannot leave a stale path here.
CLAUDE_LAUNCHER=$(command -v claude)
CLAUDE_REAL=$CLAUDE_LAUNCHER
hops=0
while [ -L "$CLAUDE_REAL" ] && [ "$hops" -lt 40 ]; do
    link=$(readlink "$CLAUDE_REAL")
    case "$link" in
        /*) CLAUDE_REAL=$link ;;
        *)  CLAUDE_REAL=$(dirname "$CLAUDE_REAL")/$link ;;
    esac
    hops=$((hops + 1))
done
# `pwd -P` and never plain `pwd` (round 5, F14 again). `pwd` keeps the symlinks
# it was reached through, so a `claude` found through a directory that is a
# symlink to `$HOME` compares as a different string, passes the test below, and
# `bwrap` then binds the real `$HOME` at that path — the defeat the test exists
# to prevent, through the one route string comparison cannot see. Every path this
# block compares is physical, which is the only form two of them can be compared
# in at all.
CLAUDE_REAL=$(cd "$(dirname "$CLAUDE_REAL")" 2>/dev/null && pwd -P)/$(basename "$CLAUDE_REAL")
CLAUDE_LAUNCHER=$(cd "$(dirname "$CLAUDE_LAUNCHER")" 2>/dev/null && pwd -P)/$(basename \
    "$CLAUDE_LAUNCHER")

# **Files, not their directories** (owner ruling 2, 2026-12-31). `bwrap` binds a
# file as readily as a directory, and binding the directory was a denylist
# remnant inside the allowlist: on this machine the launcher's directory is
# nvm's `bin`, so `node`, `npm`, `npx`, `corepack`, `pnpm`, `pnpx` and **`gemini`
# — another agent's CLI** — were all readable inside, none of them anything the
# reviewer needs.
#
# Measured rather than argued, with a file planted beside each: with the two
# directories bound, both planted files read back; with the two files bound, both
# are ENOENT and `claude --version` still answers `2.1.358`. A third case settles
# why the launcher is bound at all — with only the target file bound, the launcher
# path is `not found`, because the launcher is what gets executed.
#
# A target that is a **script** needs the modules beside it, so for that layout
# the package root is bound instead: the nearest enclosing directory holding a
# `package.json`. This install's target is an ELF, so the file bind is what runs
# here and the script branch is the one no local layout exercises — stated as
# such rather than claimed as measured.
CLAUDE_BINDS=$CLAUDE_LAUNCHER
if [ "$CLAUDE_REAL" != "$CLAUDE_LAUNCHER" ]; then
    CLAUDE_BINDS="$CLAUDE_BINDS
$CLAUDE_REAL"
fi
case "$CLAUDE_REAL" in
    */node_modules/*)
        # Only inside a `node_modules` tree, and only for a script. An ELF needs
        # nothing beside it — measured on this install — while an npm wrapper
        # needs the package's modules, and the `node_modules` test is what keeps
        # the walk from binding some unrelated project that happens to sit above
        # a `claude` installed inside it.
        #
        # **Not a refusal when no root is found.** The first draft refused, which
        # would have turned every plain-script install into a no-verdict — and
        # measured it at once: the harness's own stub `claude` is `#!/bin/sh` with
        # no `package.json` anywhere above it, so the refusal fired on the test
        # suite before it could ever fire on a user. Binding only the file is the
        # narrower answer, and an install that then cannot start says so as a
        # launch failure naming itself rather than as a silent widening.
        if [ "$(head -c 2 "$CLAUDE_REAL" 2>/dev/null)" = "#!" ]; then
            pkg=$(dirname "$CLAUDE_REAL")
            hops=0
            while [ ! -f "$pkg/package.json" ] && [ "$hops" -lt 40 ]; do
                case "$pkg" in */node_modules/*) ;; *) break ;; esac
                pkg=$(dirname "$pkg")
                hops=$((hops + 1))
            done
            if [ -f "$pkg/package.json" ]; then
                CLAUDE_BINDS="$CLAUDE_BINDS
$pkg"
            fi
        fi
        ;;
esac

# **The launcher's directory and the target's directory are bound separately, and
# never their common ancestor** (round 4, F14 **CONFIRMED security**). Binding the
# ancestor and refusing only `/` was defeated by the ordinary native layout: with
# `~/.local/bin/claude` pointing into `~/.local/share/`, the ancestor is
# `~/.local`, which puts `~/.local/share/keyrings/login.keyring` back over the
# tmpfs; with a launcher in `~/bin2` and a target under `~/.npm`, the ancestor is
# `$HOME` itself and `~/.ssh` comes back. Both were measured with planted files.
# The `nvm` layout this machine uses binds only the node root and was unaffected,
# which is exactly why the ancestor rule survived: it is correct for the layout in
# front of it and silently wrong for a reinstall.
#
# Two directories cost nothing and remove the arithmetic. What is refused is a
# bind at or above **either masked path**, by either directory, and a layout that
# needs one gets no verdict rather than a quiet hole.
#
# **It compared `$HOME` alone for one round** (round 6, F23 **CONFIRMED
# security**). The repository is the other path the tmpfs hides, the `claude`
# binds are applied *after* the tmpfs mounts, and so a `claude` installed in the
# repository's parent directory uncovered the live tree whole — index, `.git/`,
# an untracked `.env` — with `$HOME` still correctly hidden. That is F14's defect
# applied to the second path, written one round after F19 made both paths derived
# and in the same block of edits: the loop was given one comparison because one
# was the finding in front of it. Measured: with `claude` beside the repository a
# planted untracked file reads as `PLANTED-IN-REPO` and `.git/` lists in full;
# from a sibling directory the same read is ENOENT.
#
# The test was over `$MASKED`, the list the mounts were built from, rather than
# over a name — the two could not come apart, and a path added to that list was
# refused as an install location by being added. **Under the allowlist that list
# is gone** (ruling 2): the two paths below are the whole of what `/home` exposes,
# so the comparison is against them directly and the property the list bought is
# had by there being nothing else to compare.

# **Only two paths under `/home` are bound back in, and they must not be above
# anything.** `/home` is a tmpfs and the repository is absent, so the question the
# old `$MASKED` list answered — which of `$HOME`, the root, each git directory and
# each worktree to mask — has no subject left. What remains is the mirror of it:
# a `--ro-bind` of claude's own directory re-exposes whatever is under it, so if
# that directory is `/`, `$HOME`, or an ancestor of the repository, binding it
# would undo the tmpfs. Measured here: the launcher is `~/.nvm/versions/node/
# <v>/bin` and the binary `~/.nvm/.../claude-code/bin`, each a directory of its
# own, so the ordinary install pays nothing.
#
# This replaces a test over a list that no longer exists. It keeps round 9's F31
# lesson — the comparison is against whole paths and an ancestor test is spelled
# `${x#"$d"/}`, never a prefix match, because `/data/dev2` begins `/data/dev` —
# and drops the newline-separated plumbing that lesson needed, since two paths do
# not need a list.
HOME_REAL=$(cd "$HOME" 2>/dev/null && pwd -P) || HOME_REAL=$HOME
ROOT_REAL=$(cd "$ROOT" 2>/dev/null && pwd -P) || ROOT_REAL=$ROOT

# **The allowlist is stronger everywhere except under a bound prefix, and that
# exception needs saying** (ruling 2). The denylist masked `$HOME` and the
# repository *by their own resolved paths*, so they were hidden wherever they
# were — that was round 5's F19 and round 7's F28, and both were right. The
# allowlist hides them by not binding them, which is stronger for every ordinary
# layout: absent rather than present-and-read-only. But `/usr` is bound whole, so
# a `$HOME` or a repository **under a bound prefix** would be readable, and the
# inversion would have been a quiet widening for exactly that layout.
#
# Found by taking F19's and F28's assertions seriously instead of rewriting them
# to match the new mounts: with `HOME=/usr/share/doc` those tests read the host's
# files through `--ro-bind /usr /usr`. Refusing is the safe direction and costs
# nothing real — a home or a checkout under `/usr` is not a layout anybody has —
# while binding less of `/usr` would mean naming which parts, which is the
# polarity again.
for _p in "$HOME_REAL" "$ROOT_REAL"; do
    case "$_p/" in
        /usr/* | /bin/* | /sbin/* | /lib/* | /lib64/*)
            printf 'pr-reviewer: %s sits under a path the sandbox binds read-only.\n' "$_p" >&2
            echo "  The mounts are an allowlist, and /usr and the four top-level links" >&2
            echo "  are bound whole — so this path would be readable inside, which is" >&2
            echo "  what hiding it is for. The reviewer does not run." >&2
            no_verdict "$_p is under a bound prefix and would be readable inside" ;;
    esac
done
# **The refusal runs over what is actually bound**, which since ruling 2 is a list
# of files and, for a script target, one package root. A file bind cannot be above
# anything, so for the ordinary layout this loop now has nothing to refuse — and it
# stays, because the package-root branch can still name a directory, and because a
# future layout that needs a directory must meet the same test rather than inherit
# a loop that was quietly left behind. Reading the binds themselves is the point: a
# test over separately derived variables is a test of the derivation, not of the
# mount, and those two came apart once already (round 9, F31).
#
# **Fed by a heredoc and never by a pipe.** `printf … | while` puts the loop in a
# subshell, and `no_verdict` exits **0** on a first offence — so a refusal there
# would end the subshell, leave `$?` zero, and the hook would carry on into
# `bwrap` having decided not to run. A heredoc redirection forks nothing, so the
# exit is the hook's. Measured both ways rather than reasoned about, because the
# pipe version looks identical and reads as correct.
while IFS= read -r d; do
    [ -n "$d" ] || continue
    case "$d" in
        /) no_verdict "claude resolves to / ($CLAUDE_LAUNCHER -> $CLAUDE_REAL)" ;;
    esac
    for m in "$HOME_REAL" "$ROOT_REAL"; do
        if [ "$d" = "$m" ] || [ "${m#"$d"/}" != "$m" ]; then
            printf 'pr-reviewer: claude is installed at %s, which is %s or above it.\n' \
                "$d" "$m" >&2
            echo "  That path is bound in read-only, and /home is otherwise a" >&2
            echo "  tmpfs — so binding it would uncover what the tmpfs exists to hide:" >&2
            echo "  ~/.ssh and the credentials, or the live repository with its index" >&2
            echo "  and .git/. The reviewer does not run. Install it under a directory" >&2
            echo "  of its own, such as the nvm or /opt layout." >&2
            no_verdict "claude's bind ($d) is at or above $m"
        fi
    done
done <<EOF
$CLAUDE_BINDS
EOF

# **What the derivation was for, kept as a record rather than as code** (ruling 2).
# Five rounds taught this hook which paths a denylist has to name, each one a
# layout the last version had been true of and the next was not: `/home` by its
# literal name while `$HOME` could be `/root` or `/var/home/<user>` (round 5,
# F19); the repository by its root while the git directory sits elsewhere under
# `--separate-git-dir` (round 8, F26); the main worktree as well as its `.git/`
# (round 9, F26 again); every worktree git lists rather than the first (round 10,
# F33); the install location compared against that same list so the two could not
# come apart (round 6, F23); whitespace tested per path before they were joined,
# because the test that read `for d in $MASKED` could never fire (round 8, F27);
# and the de-duplication anchored on a closing newline, because a prefix match
# dropped `/data/dev` for `/data/dev2` (round 9, F31).
#
# Every one of those was a correct fix to a real exposure, and together they are
# the argument for the polarity rather than against it: seven corrections to the
# question "what must be hidden", none to "what must be present". The answer to
# the second is five mounts and has not changed.

# **Not the owner's credentials** (owner decision, 2026-12-29, condition 2). The
# reviewer reads untrusted diffs, so it gets a key of its own with its own spend
# limit, and it arrives as an environment variable rather than as a file under
# `/home` — which the sandbox hides anyway, so `~/.claude/.credentials.json` is
# not reachable from inside and auth could not work any other way.
#
# `secret-tool` is the fallback because an exported variable only exists in the
# shell that exported it: most commits in this project are made by an agent's
# tool calls, each a fresh process, and a keyless reviewer is a review that did
# not happen. The login keyring keeps nothing in plaintext on disk.
REVIEWER_KEY="${SECREV_REVIEWER_API_KEY:-}"
if [ -z "$REVIEWER_KEY" ] && command -v secret-tool >/dev/null 2>&1; then
    REVIEWER_KEY=$(secret-tool lookup service secrev key reviewer 2>/dev/null || true)
fi
if [ -z "$REVIEWER_KEY" ]; then
    echo "pr-reviewer: no reviewer API key. Set SECREV_REVIEWER_API_KEY, or store it with" >&2
    echo "  secret-tool store --label='secrev pr-reviewer API key' service secrev key reviewer" >&2
    echo "The owner's own credentials are deliberately NOT used: the sandbox hides them," >&2
    echo "and a reviewer reading untrusted diffs gets a key with its own spend limit." >&2
    no_verdict "no reviewer API key (owner decision, 2026-12-29)"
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

WORK=$(mktemp -d); PRIV=$(mktemp -d); CA=$(mktemp -d)
trap 'rm -rf "$WORK" "$PRIV" "$CA" "$VERDICT_PY" "$GIT_SAFE" "$SYSPY_LIB" "$CACHED_CARRIED" "$FINDINGS_SRC"' EXIT
# **An `EXIT` trap alone does not run when a signal kills the shell** (F3, and
# F2 with it). `/bin/sh` here is dash, which runs `EXIT` on a normal exit and not
# on `INT`, `TERM` or `HUP` — measured, with `$PRIV` left on disk for every one.
# `$PRIV` comes to hold the **API key**: `bwrap.args` carries it as a `--setenv`
# argument, at 0600 inside a 0700 directory, and the comment beside it has said
# since the key moved there that the file "is removed on exit". That was true of
# an exit and false of a signal, and Ctrl-C during a slow commit is ordinary use.
#
# **`$CA` is a third directory and not a corner of `$PRIV`** (owner ruling 1,
# 2026-12-31). `$PRIV` is bound into the sandbox whole, so anything in it is
# readable there; the CA's **private key** must not be, since it signs the
# certificate the reviewer is told to trust. Only `$CA/ca.crt` is bound, as a file
# — ruling 2's idiom, one day later, and a file bind cannot carry a directory's
# other contents with it.
#
# Set here rather than beside the proxy, where it was first written: the
# directories exist from this line, so anywhere later leaves a window. Each
# handler exits with the conventional 128+n, which runs whichever `EXIT` trap is
# current — including the one the proxy installs below, which also kills it.
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP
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

# **The network namespace, and the one destination that reaches out of it**
# (owner ruling 1, 2026-12-30). Until this commit the sandbox ran `--share-net`,
# and the comment below the args block said why: `--unshare-net` closes the API
# the reviewer exists to call. That was true, and it is what left both halves of
# the network open — an abstract socket belongs to the network namespace, so
# sharing the namespace shares every abstract listener on the machine, and
# `/run/docker.sock`'s abstract peers are on that list. The ruling's answer is to
# unshare and then hand back exactly one destination.
#
# The proxy runs on the **host** side, outside the sandbox, and speaks only
# `CONNECT api.anthropic.com:443`. Everything else gets 403 and is **recorded with
# the destination it asked for**, which is the only artefact that says what the
# reviewer tried to reach.
#
# **It opens the TLS** since ruling 1 of 2026-12-31, and these three lines said the
# opposite until then: "it never opens the TLS … this process cannot read either",
# written as a privacy property and true of the code. One host is not enough,
# because the route runs *through* that host — a request can ask Anthropic's
# servers to fetch a destination it names. So each session is terminated here with a
# certificate built for this review, the request is checked against an allowlist,
# and a new fully verified connection carries it upstream. The key and the review
# are now readable by *this process*, which is the owner's own machine and the
# trade the ruling made deliberately; they are still unreadable to the network and
# to the sandbox.
#
# It is reached through a **Unix socket in `$PRIV`**, which is already
# `--ro-bind`-ed into the sandbox — and a read-only bind does not stop
# `connect()`, measured in round 4 as the F13 escape and measured again here as
# the property this depends on. The same fact is a hole in one direction and the
# mechanism in the other.
#
# `pr_review_proxy.py` comes from HEAD for the reason the prompt and the verdict
# module do: a commit that widens the allowlist is judged by the proxy from
# before it.
PROXY_PY="$PRIV/proxy.py"
# **`|| true`, because `set -e` otherwise ends the hook before the check below
# runs** (F6). With the proxy in neither HEAD, the index nor the tree, the last
# `cat` fails, the brace group fails with it, and the hook exits 1 — which in
# this protocol means *blocking findings*, with no explanation printed and the
# `no_verdict` line never reached. It failed closed, so nothing was permitted;
# but the review log and four fixture comments all stated the `no_verdict`
# behaviour as fact, and "exits 1 with a `cat` error" is not that. The size
# check is what decides, and it says what happened.
{ git_ro show "HEAD:.claude/hooks/pr_review_proxy.py" 2>/dev/null \
  || git_ro show ":.claude/hooks/pr_review_proxy.py" 2>/dev/null \
  || cat "$ROOT/.claude/hooks/pr_review_proxy.py" 2>/dev/null \
  || true; } >"$PROXY_PY"
[ -s "$PROXY_PY" ] || no_verdict "the egress proxy is missing — refusing to review with the network open (H-1)."

# **The forwarder's interpreter is named absolutely, not left to PATH.** The
# sandbox's PATH begins with claude's own directory, so a bare `python3` lets
# whatever is first there be the forwarder — and `attack.py` holds that no hook
# resolves its own interpreter through PATH, which caught this line as written.
#
# `$SYSPY` is already absolute and prefers `/usr/bin/python3`, which `--ro-bind /
# /` makes present inside at the same path and which this user cannot replace.
# **The forwarder's readiness file goes in `/tmp`, not in `$HOME`.** `$HOME` was
# the first choice and `attack.py` caught it: one assertion confirms the tmpfs
# over `/home` is in force by checking `ls -A "$HOME"` is empty, so a file *we*
# put there defeats the check without defeating the property — and relaxing the
# assertion to ignore this one name would make it ignore the next one too.
# `/tmp` is a tmpfs inside the sandbox and holds nothing we hide.
#
# But `syspy_find`'s last candidate is `command -v python3`, which on another
# machine is a venv under `$HOME` — a path the sandbox does not bind, so the
# forwarder would fail inside with a message about a missing interpreter.
#
# **This test inverted with the mounts** (ruling 2). It asked twice whether the
# interpreter sat under something *hidden*: first against a list of five fixed
# mounts, which missed `$HOME` and the repository because those were masked by
# their own derived paths (F7), then against `$MASKED` itself so the two could not
# come apart. Both are denylist questions, and the second needed the derivation
# that ruling 2 deleted. The question now is the allowlist's own: **is the
# interpreter under a path that is bound in?** Anything else is not there,
# whatever this machine's layout, and no derivation answers it.
#
# The prefixes are the mount list, so the two can still come apart by someone
# adding a mount and not this line. That coupling is held by an assertion in
# `attack.py` rather than by a comment, which is what F7 asked for and what the
# `$MASKED` version achieved by sharing a variable there is no longer any reason
# to build.
SANDBOX_PY="$SYSPY"
case "$SYSPY" in
    /usr/* | /bin/* | /sbin/* | /lib/* | /lib64/*) ;;
    *) SANDBOX_PY=/usr/bin/python3 ;;
esac
[ -x "$SANDBOX_PY" ] || no_verdict "no interpreter the sandbox can see ($SANDBOX_PY) — refusing to review."

# **A certificate authority for this review and no other** (owner ruling 1,
# 2026-12-31). The proxy has to read each request to check it, which means
# terminating the TLS, which means presenting a certificate for
# `api.anthropic.com` that the reviewer's client will accept. Nothing is installed
# anywhere: the CA exists for the length of one review, in `$CA`, and goes with the
# trap.
#
# Measured rather than assumed, which this ruling asked for twice over:
#
#   * `NODE_EXTRA_CA_CERTS` **is honoured** by this build. The launcher is an ELF
#     binary with node bundled into it, not a script, so the variable could easily
#     have been inert — it appears 52 times in the binary, and a string in a binary
#     is not a behaviour. A probe pointed one `claude -p` at a proxy holding a leaf
#     signed by a throwaway CA: the handshake completed and the request was
#     readable. `SSL_CERT_FILE` is the ruling's fallback and was not needed.
#   * **ALPN downgrades.** The client offers `h2` and `http/1.1`; the proxy offers
#     only `http/1.1` and the client accepted it, so there is no HTTP/2 framing to
#     parse.
#   * **No early bytes and no connection reuse.** Five requests over five separate
#     CONNECTs, every one with nothing after the head. The client waits for the
#     200, so refusing a head that carries early bytes costs nothing here — and it
#     has to be refused, because those bytes are the start of a handshake and
#     cannot be replayed into one.
#
# RSA rather than an EC key: `openssl req -newkey ec` needs `-pkeyopt`, and one
# flag that an older `openssl` spells differently is a review that does not run.
# A day of validity, because the files outlive the review by nothing.
#
# `-nodes` rather than `-noenc` (round 1 of the owed review, F9): the sentence
# above states the rule and the next line broke it. `-noenc` arrived in OpenSSL
# 3.0, so on a 1.1.1 host *every* review would have been a no-verdict — the
# machine here runs 3.5.5, which is why nothing showed it. 3.x still accepts
# `-nodes`, measured on 3.5.5, so the older spelling is the one that works on both.
umask 077
if ! command -v openssl >/dev/null 2>&1; then
    no_verdict "openssl is not installed, so the proxy cannot open the TLS it has to check (H-1)."
fi
if ! openssl req -x509 -newkey rsa:2048 -nodes -days 1 \
        -keyout "$CA/ca.key" -out "$CA/ca.crt" \
        -subj "/CN=secrev pr-reviewer transient CA" \
        -addext "basicConstraints=critical,CA:TRUE,pathlen:0" \
        -addext "keyUsage=critical,keyCertSign" >"$PRIV/openssl.err" 2>&1 \
   || ! openssl req -newkey rsa:2048 -nodes \
        -keyout "$CA/leaf.key" -out "$CA/leaf.csr" \
        -subj "/CN=api.anthropic.com" >>"$PRIV/openssl.err" 2>&1 \
   || ! printf '%s\n%s\n%s\n' \
        "subjectAltName=DNS:api.anthropic.com" \
        "extendedKeyUsage=serverAuth" \
        "basicConstraints=critical,CA:FALSE" >"$CA/leaf.ext" \
   || ! openssl x509 -req -in "$CA/leaf.csr" -CA "$CA/ca.crt" -CAkey "$CA/ca.key" \
        -CAcreateserial -days 1 -out "$CA/leaf.crt" -extfile "$CA/leaf.ext" \
        >>"$PRIV/openssl.err" 2>&1; then
    [ -s "$PRIV/openssl.err" ] && head -5 "$PRIV/openssl.err" >&2
    no_verdict "the per-review CA could not be built, so no request can be checked (H-1)."
fi
# The one file that crosses in. The key beside it does not, and an assertion holds
# that it is unreachable from inside.
chmod 644 "$CA/ca.crt"

PROXY_SOCK="$PRIV/proxy.sock"
PROXY_READY="$PRIV/proxy.ready"
PROXY_LOG="$STATE/proxy-refusals.log"
# Fixed, because the sandbox has its own loopback: nothing else is listening in
# there, so there is no port to collide with. Picking a free one on the *host*
# would answer about the wrong namespace.
PROXY_PORT=8118

# The key goes in on **stdin, through a pipe** (F2). The proxy has to compare
# `x-api-key` against the reviewer's own key — a measured header name carrying
# someone else's key was forwarded, and the whole "it lands in the owner's account"
# argument rested on that not happening. A pipe rather than `--key-fd 3` with a
# heredoc, because dash writes a heredoc to a temporary file: that would put the
# key on disk to stop it going over the network. argv is out for the reason
# `--setenv` was (F12): `/proc/<pid>/cmdline` is world-readable.
#
# `$!` after a background pipeline is the last command's pid, which is the proxy —
# so the trap below still kills the right process.
printf '%s' "$REVIEWER_KEY" | "$SYSPY" -I "$PROXY_PY" serve \
    --socket "$PROXY_SOCK" --allow api.anthropic.com:443 \
    --leaf-cert "$CA/leaf.crt" --leaf-key "$CA/leaf.key" --key-fd 0 \
    --log "$PROXY_LOG" --ready "$PROXY_READY" >"$PRIV/proxy.err" 2>&1 &
PROXY_PID=$!
trap 'kill "$PROXY_PID" 2>/dev/null; rm -rf "$WORK" "$PRIV" "$CA" "$VERDICT_PY" "$GIT_SAFE" "$SYSPY_LIB" "$CACHED_CARRIED" "$FINDINGS_SRC"' EXIT
# The signal handlers that make this trap run are set where `$WORK` and `$PRIV`
# are created, well above: they were first written here, which left every line
# between the two unprotected. A non-interactive shell starts `&` children with
# `SIGINT` ignored, so the terminal's Ctrl-C never reaches the proxy itself, and
# `--die-with-parent` covers `bwrap` and nothing else — without those handlers
# each interrupted commit leaked one host-side proxy, listening, for the life of
# the session (F3).

# **A readiness file, not a sleep.** The proxy binds, chmods and listens before
# writing it, so the wait ends when the socket can actually be connected to. A
# sleep answers "has time passed", which is a different question and the one that
# reads as working until the machine is loaded.
PROXY_WAIT=0
while [ ! -f "$PROXY_READY" ]; do
    PROXY_WAIT=$((PROXY_WAIT + 1))
    if [ "$PROXY_WAIT" -gt 100 ]; then
        echo "pr-reviewer: the egress proxy did not come up within 10s." >&2
        [ -s "$PRIV/proxy.err" ] && cat "$PRIV/proxy.err" >&2
        no_verdict "the egress proxy did not start — refusing to review with the network open (H-1)."
    fi
    sleep 0.1
done
kill -0 "$PROXY_PID" 2>/dev/null || {
    echo "pr-reviewer: the egress proxy exited immediately after signalling ready." >&2
    [ -s "$PRIV/proxy.err" ] && cat "$PRIV/proxy.err" >&2
    no_verdict "the egress proxy is not running — refusing to review with the network open (H-1)."
}

# **The reviewer is confined by `bwrap`** (owner decision, 2026-12-29). The
# preflight above refuses to run it any other way; what follows is what that
# confinement was measured to do, by running a plain shell and then a Python
# script inside the very flags used below — a script, not only Bash and Read,
# because checking only the client's permission layer is the mistake the
# superseded table beneath made.
#
# **Re-measured with the final flags on 2026-12-30** (round 4, F17). The first
# table was taken before `/run` became a tmpfs and before the two claude binds
# replaced one, and it showed: a row reading `/opt/node/bin/claude`, which is not
# where this machine has it, and `write /home/naor/probe BLOCKED (ENOENT)`, which
# the final flags make ALLOWED. Neither was a lie about the sandbox; both were a
# description of a sandbox that no longer existed two edits later, read beside
# the one that does. A stale measurement is worse than none, because it is
# indistinguishable from a current one.
#
#   read /home/naor/.ssh (listdir)              BLOCKED (ENOENT)
#   read /home/naor/.ssh/id_ed25519             BLOCKED (ENOENT)
#   read ~/.claude/.credentials.json            BLOCKED (ENOENT)
#   read a file planted in /home/naor           BLOCKED (ENOENT) — masked
#   read the live repo /home/naor/secrev        BLOCKED (ENOENT)
#   list /run                                   ['systemd'] — the resolv bind only
#   list /run/user                              BLOCKED (ENOENT)
#   connect /run/docker.sock                    BLOCKED (ENOENT)
#   SSH_AUTH_SOCK, DBUS_SESSION_BUS_ADDRESS     ''  (unset)
#   environment                                 14 names: the 13 set, plus PWD
#   write /etc/probe, /var/tmp/probe            BLOCKED (EROFS)
#   write /home/naor/probe                      ALLOWED, onto the tmpfs
#   write into the work directory               ALLOWED
#   claude itself                               2.1.358, at its real nvm path
#
# **Re-measured again for the allowlist, 2026-12-30** (owner ruling 2). Two rows
# above changed and both are recorded rather than edited away: `list /run` is now
# `ENOENT` — `/run` is absent rather than a tmpfs with one bind in it — and
# `write /etc/probe` is now **ALLOWED**, which the row above calls `EROFS` and is
# the one row of ruling 2's table that does not pass as written. The errno is the
# control the item asked for, telling `absent` from `merely unwritable`:
#
#   /srv /opt /mnt /media /run /var/lib /var/snap /var/spool   ENOENT, absent
#   /usr                                        EROFS — present, read-only
#   /etc /home /tmp                             WRITABLE — the sandbox's own tmpfs
#   the work directory                          WRITABLE, as required
#   direct TCP to 1.1.1.1:443                   ENETUNREACH; interfaces ['lo']
#   ~/.ssh/id_rsa, the live repository          ENOENT
#
# **So "a write outside the work directory fails" is not literally true, and
# saying it would be the stale-measurement failure in a new place.** What holds is
# narrower and is the property that was wanted: **no write reaches the host.**
# `/usr` is read-only; every other host path is *absent*, which is stronger than
# the old `EROFS` because a path that is not there cannot be read either. `/etc`,
# `/home` and `/tmp` are writable because `bwrap`'s own root is a tmpfs and a
# directory nothing binds over is part of it — `/etc` exists at all only because
# `--ro-bind-try /etc/ssl/certs` creates it as a mount point. A file written there
# exists for the reviewer's own processes and dies with the namespace
# (`--die-with-parent`). It is a limit rather than a hole, and there is no `bwrap`
# operation that makes an existing tmpfs directory read-only; binding `/etc`
# itself would expose every file in it, which is the polarity this commit inverts.
#
# **`DNS and HTTPS to example.com  ALLOWED (200)` stood here and is now false**
# (owner ruling 1, 2026-12-30). It was the honest record of the gap this commit
# closes, and leaving it would be the stale-measurement failure the paragraph
# above describes, one commit after writing it down. What replaces it is the
# network table below.
#
# **The network, measured with the final flags on 2026-12-30**, from inside the
# sandbox through a *script* rather than only Bash and Read, and every refusal
# paired with a control that succeeds — so a row says the flag did it, and not
# that the target was absent:
#
#   abstract listener, --share-net  (control)   REACHED
#   abstract listener, --unshare-net            ECONNREFUSED (111)
#   egress by IP, --share-net       (control)   OPEN, both hosts
#   egress by IP, --unshare-net                 ENETUNREACH (101), both hosts
#   CONNECT api.anthropic.com:443 via the proxy  200 Connection established
#   CONNECT example.com:443                     403 Forbidden, recorded
#   CONNECT api.anthropic.com:80                403 Forbidden, recorded
#   the refusal log after the run                names both destinations
#   the proxy killed, forwarder still bound      ECONNRESET on every destination
#   write /var/tmp, /srv                         refused (EROFS)
#   write $HOME                                  ALLOWED, onto the tmpfs
#   /srv, /opt, /mnt                             STILL PRESENT — ruling 2
#
# **The requests themselves, measured on 2026-12-31 under ruling 1**, with the
# proxy opening each session. Allowing one host was never enough: the route runs
# *through* that host, because a request can tell Anthropic's servers to fetch a
# destination it names. Every row ran against the real `serve` with a real leaf and
# a stub upstream, so nothing left the machine:
#
#   a request of the measured shape           200, body byte-identical upstream
#   GET /api/claude_code/settings             200
#   GET /api/claude_code/policy_limits        200
#   a `web_fetch` server tool                 403, "server tool type"
#   `mcp_servers`                             403, "body carries mcp_servers"
#   `container`                               403, "body carries container"
#   an image with `source.type: "url"`        403, naming the block and the source
#   the same, inside a `tool_result`          403, naming the nested path
#   POST /v1/files                            403, "route"
#   POST /v1/messages/batches                 403, "route"
#   `Transfer-Encoding: chunked`              403, "not checked here"
#   an `anthropic-beta` never measured        403, naming the value
#   an unmeasured top-level key               403, naming the key
#   a body that is not JSON                   403, "not JSON this proxy can read"
#   a client offering `h2` in ALPN            negotiated `http/1.1`
#   the refusal log after all of it           reasons, key names, type names,
#                                             beta values, host and query — each
#                                             sanitised and capped; never a body
#   the CA private key inside the sandbox     ENOENT; only `ca.crt` is bound
#   `openssl` made to fail                    no verdict, never a blind proxy
#
# **Added by round 1 of the owed review**, where each of these was forwarded:
#
#   a server tool behind a second `tools` key 403, "repeats the key 'tools'"  (F1)
#   a url source behind a second `source` key 403, naming the nested key      (F1)
#   a server tool under a message's own key   403, naming the key             (F4)
#   a beta behind a bare line feed            403, "control byte"             (F3)
#   `Transfer-Encoding` behind a bare LF      403, "control byte"             (F3)
#   a header smuggled into the request line   403, "control byte"             (F3)
#   `Accept\t:` — whitespace before the colon 403, "is not a token"           (F3)
#   a header name never measured              403, naming it                  (F2)
#   a `Host` naming another destination       403, "not the one destination"  (F2)
#   a request under another account's key     403, and the log holds no key   (F2)
#   the reviewer's own key                    200, forwarded intact           (F2)
#   a block `type` that cannot be hashed      403, not a crash                (F8)
#
# **Added by rounds 2 and 3**, where each of these was forwarded too:
#
#   a server tool in a text block             403, naming the position        (F4)
#   the same in a `tool_result`               403                             (F4)
#   the same in a `system` block              403                             (F4)
#   the same in `output_config`               403                             (F4)
#   `mcp_servers` in `context_management`     403                             (F4)
#   `mcp_servers` inside a tool               403                             (F4)
#   any of those under an `input_schema`      403; the exemption is a position(F4)
#   an ordinary tool schema naming `source`   200, so a review can still run  (F8)
#   a newline in a JSON key                   one log line, not two           (F12)
#   a 200 KB key name                         the line is capped              (F12)
#   a lone surrogate in a key                 refused *and* recorded          (F12)
#
# **Added by round 4**, where the first three were forwarded and the last two were
# refused when they should not have been:
#
#   an object as a tool `type`                "a dict" in the log, not it     (F14)
#   a short object as a tool `type`           the same, so the bound is shape (F14)
#   a non-ASCII `x-api-key`                   403 naming the key, not a crash  (F8)
#   a tool called with a `tools` argument     200, so a review can still run   (F8)
#   a capability under a text block's input   403; the exemption is a position (F8)
#
# **And the real client again**, through the full proxy with the allowlist live: no
# refusals logged, and the API answered on the request's merits. That last part is
# the measurement that matters, because the first attempt answered `400 The request
# body is not valid JSON` — the proxy was duplicating the body's first bytes, and
# the harness could not see it, since its stub upstream read only as far as the
# blank line. **A review that completes is now measured too**: the owner raised the
# key's cap on 2026-12-31 and the eight commits owed a review got one through this
# proxy — ten findings in the grammar, and not a single refusal in the log, which is
# the row that matters most. An allowlist nothing real passes through is a closed
# door described as a gate.
#
# What that review found is why the rows above grew: a duplicate JSON key, a bare
# line feed in the head, an unchecked key inside a message and an unpinned
# `x-api-key` were each forwarded. Round 1's reviewer could *not* run a full
# `serve()` over TLS — its permission layer refused — so a CONFIRMED there meant the
# proxy's checks accept a request and not that the API would. **From round 3 it was
# running the real `serve()`**, which is how the `input_schema` hole and the log's
# own writability were found; what a CONFIRMED still does not say is how the API
# would treat the body, because nothing here sends one to it.
#
# **And the real client, not a probe**: `claude -p` under these exact flags,
# network unshared, answered `pong`. The control is the same call with the proxy
# stopped, which fails with `API Error: Connection dropped (ECONNRESET). Check
# the proxy set in HTTPS_PROXY` — so the answer came through the proxy rather
# than by some other route, and the client names the variable it honoured. This
# was measured *before* the commit depended on it, because a client that ignores
# `HTTPS_PROXY` would make every review a no-verdict and nothing else here would
# matter.
#
# **The refusal log after that run is empty**, which is ruling 1 §4's own check:
# with the six variables set, the client asked for no destination but the API. An
# empty log is the evidence that nothing was added to the allowlist to keep
# something else working.
#
# (The exit status of those runs says nothing and is not quoted: the probe pipes
# into `head`, which discards it — the `cmd | head` status loss this repository
# found twice in its own gate.)
#
# **Egress is measured by address and not by name.** The first version dialled
# hostnames, and the `--share-net` *control* failed with "Temporary failure in
# name resolution" — this probe drops `/run` to a tmpfs without the resolv.conf
# bind the hook carries, so the `--unshare-net` row then failed for a DNS reason
# while reading as a namespace result, proving nothing. The addresses are
# resolved on the host at probe time rather than written down, because an address
# literal is a probe with an expiry date and nothing says when it has passed —
# the same mistake, measured a second time, is what found this one.
#
# **The last row was this commit's own limit and ruling 2 closed it.** A pathname
# socket under `/srv`, `/opt`, `/mnt` or anywhere else outside the five masked
# directories was reachable, because the mount set was `--ro-bind / /` plus a
# denylist, and no proxy touches that: it is a file, and there is no packet in it.
# Those paths now answer ENOENT — the mount set is the allowlist below, and a
# socket in a directory that is not there cannot be connected to.
#
# **`write /home/naor/probe` succeeds and is not a leak**, which is why the row
# says where it lands rather than only that it was allowed. `bwrap` creates the
# mount points for the two claude binds, so `/home/naor/.nvm/...` exists *on the
# tmpfs* and `/home/naor` with it. Measured both ways: `stat -f` reports tmpfs,
# and after the sandbox exits `$HOME/probe` is absent on the host while a file
# planted there before it is still intact. A reader who sees ALLOWED and stops
# would conclude the opposite of what holds, so the row carries its own answer.
#
# **The row nobody asked for is the one that changes the most**: the live
# repository is under `/home`, so the tmpfs hides it whole — the index, `.git/`,
# an untracked `.env`. That is strictly stronger than `snap()`, which only ever
# compared the *names* git reports (item 24, F18).
#
# **What is still open, stated plainly: one thing, and it is not the filesystem
# any more.** Egress and the abstract sockets closed together with
# `--unshare-net` and the proxy; the **filesystem** closed with ruling 2's
# allowlist. A pathname socket used to be refused only where it sat under one of
# the masked paths — `/run/docker.sock` among them, which is the one that
# mattered — while elsewhere `--ro-bind / /` still showed it and a read-only bind
# does not stop `connect()`, so a socket under `/var/spool` or `/srv` was
# reachable, as was any readable *file* outside those five directories: `/srv`,
# `/opt` and `/mnt` were measured present inside. All of those answer ENOENT now,
# because a path the mount block does not name does not exist in the namespace.
# That sentence has been corrected three times about *this* installation while
# describing the rule, which is why the measurement table below is the claim and
# this paragraph only points at it.
#
# Exfiltration **through the API itself** is closed too, and this line said it was
# "beyond this milestone" and described it as a reviewer putting the diff in a
# message. Both were wrong (ruling 1, 2026-12-31). A message lands in the owner's
# own account and no attacker reads it; the route is anything that makes
# Anthropic's servers fetch a destination the request names — `web_fetch` and the
# other server tools, `mcp_servers`, a content block with `source.type: "url"`,
# Files and Batches. The proxy now opens each session and checks the request
# against an allowlist built from a measured run; ledger item 49 carries it, and
# the request table below is the claim.
#
# **The two halves take different instruments, and saying they took one was the
# fourth such claim** (owner ruling 3, 2026-12-30). This comment read "both gaps
# close with the same instrument, a proxy"; the commit message of `b03eec3` read
# "a proxy closes neither socket case". Neither is right, and they are wrong in
# opposite directions:
#
#   * The **abstract** socket and **egress** close together, because an abstract
#     name belongs to the network namespace: `--unshare-net` removes both, and a
#     proxy admitting the API alone is what makes `--unshare-net` affordable
#     rather than a no-verdict on every review.
#   * A **pathname** socket closes with neither. It is a file, reached through
#     the mount namespace, so what closes it is binding in only what the reviewer
#     needs instead of binding `/` and masking — a different design for the whole
#     mount set, not a mount to add.
#
# Both halves are **done**: the network one in the commit that added
# `--unshare-net` below with the proxy above it, the mount one in the commit that
# inverted the mount block to an allowlist (ruling 2 of 2026-12-30, ledger item
# 44). This read "the mount half is the commit after" until that commit landed,
# which is the same tense defect as the sentence below it: this paragraph also
# read "`--share-net` is therefore deliberate and is being removed" for as long as
# the flag was still here, right then and false the moment it went (F4). A comment
# in the future tense is a comment with an expiry date on it.
#
# **Why the key is passed and not inherited** is above. `--setting-sources user`
# now resolves against the tmpfs `HOME`, so the owner's own settings and hooks
# are not loaded either; that used to be how auth worked, and auth is the key.
#
# Superseded, kept because it records what was true and why it changed: Claude's
# own sandbox was dropped on 2026-12-27 after it could not start, and the reach
# left behind was measured under ruling 4 on 2026-12-28 as:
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
# None of that was a sandbox: every refusal in the superseded table is the
# client's permission layer rather than the kernel's, a mode change or an upgrade
# moves every row, and nothing asserted any of them. The rows above it are the
# kernel's, which is the whole of the change. `blockReadsOutsideWorkingDirectories`
# is kept as well, not instead: two layers that fail differently.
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
#
# **What it is for changed on 2026-12-29 and it is deliberately kept** (owner
# condition 5). It was the detection that replaced prevention; `bwrap` now
# prevents, and the live repository is not even visible from inside the sandbox,
# so every write this could have caught is refused before it happens. What that
# leaves it watching is a `bwrap` escape, or a bug in the flags below that leaves
# a path bound writable by mistake — neither of which is hypothetical enough to
# drop a check that costs two `git` calls. A layer kept for a narrower reason is
# worth more than one removed because the reason it was added is gone.
snap() {
    { git_ro -C "$ROOT" status --porcelain=v1 -uall --ignored
      git_ro_patch -C "$ROOT" diff
      git_ro_patch -C "$ROOT" diff --cached; } | cksum
}
BEFORE=$(snap)

OUT="$PRIV/out.md"
# --setting-sources user: the staged tree's .claude/ settings and hooks are
# never loaded, because they belong to the change under review. The USER's own
# ~/.claude settings and hooks are **not** loaded: `HOME` is the tmpfs, so there
# is nothing there to load. That used to be how auth worked, and auth is now the
# key passed in above. This line said the opposite for one round, two hundred
# lines from the paragraph that states it correctly (round 5, F22).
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
# **`--clearenv` is what makes the `unset` list above redundant and is kept
# anyway.** The list answers a measured defect (F26) and `--clearenv` answers the
# class, including every `GIT_*` name nobody has thought of yet; neither is a
# reason to delete the other, and the list is also what protects the `git_ro`
# calls in `snap()`, which run outside the sandbox.
#
# **The bind set is an allowlist** (owner ruling 2, 2026-12-30). It was
# `--ro-bind / /` with five `--tmpfs` over it until 2026-12-31, which exposed
# everything outside those five — `/srv`, `/opt` and `/mnt` measured present —
# and a pathname socket under any of them was reachable, because a read-only bind
# does not stop `connect()`. **Seven rounds each corrected *which* path to hide**
# and none corrected what must be *present*: `/home` by its literal name while
# `$HOME` can be `/root`; the repository's root while its git directory sits
# elsewhere; the main worktree as well; every worktree git lists rather than the
# first; whitespace per path; the de-duplication's anchor. The second list is five
# mounts and has not changed. That asymmetry is the argument.
#
# Each line with the reason it is that way rather than simpler:
#   --ro-bind /usr       python3, git and the CA bundle all live here. **Not
#                        ripgrep**: the sentence this replaced said so and there
#                        is no such binary — `rg` is a shell function wrapping
#                        `claude.exe`, measured here with `type rg` and a missing
#                        `/usr/bin/rg`. A bind entry justified by a tool that does
#                        not exist is a reason nobody can check, and this was the
#                        commit that would have made it the reason for one.
#   /lib /lib64 /bin /sbin  bound where real, **recreated as symlinks where the
#                        system merged `/usr`** — which is this machine. A
#                        `--ro-bind` of a symlink mounts its *target* at that
#                        name, which works and hides that the system merged, so
#                        the link is reproduced instead and `readlink` is asked.
#   --ro-bind-try /etc/ssl/certs  the CA bundle for the proxy's CONNECT tunnel.
#                        **Measured against the actual mount set**: `ssl` reports
#                        **112 roots** inside with this line and **0** without,
#                        which is the question, and `/usr/share/ca-certificates`
#                        — where those certs really live, `/etc/ssl/certs` being
#                        symlinks into it — arrives free with `/usr`. An earlier
#                        probe used `claude --version`, which starts with nothing
#                        at all from `/etc` and opens no TLS connection, so it
#                        could not answer and this row said "kept on reasoning"
#                        for one commit. `-try` because the path differs across
#                        distributions.
#   --dev /dev --proc /proc  a container's minimum; `/proc` is what `claude` reads
#                        to find its own executable.
#   --tmpfs /home /tmp   writable scratch, and nothing of the host's: credentials,
#                        `~/.ssh`, `~/.claude` and **the live repository** are
#                        simply not in the namespace. This used to be the line
#                        that hid them; now it only provides somewhere to write.
#   (no /run, /var/*)    they are absent rather than masked, so the "mounted only
#                        where it exists" test and the stub-resolv.conf bind both
#                        went with them. DNS is not needed inside: the one route
#                        out is an HTTP CONNECT to a Unix socket, and the proxy
#                        outside resolves.
#   --ro-bind CLAUDE_BINDS  claude itself, bound back in above the tmpfs that
#                        would otherwise hide it, at its own paths — **as files**
#                        since ruling 2, never the directories holding them, which
#                        on this install also carried `node`, `npm`, `npx`,
#                        `pnpm`, `corepack` and `gemini`. Never a common ancestor
#                        either: that is `$HOME` under layouts this machine does
#                        not use, and binding it undoes the line above (round 4,
#                        F14).
#   --ro-bind PRIV       the prompt and the settings file. Read-only: they are
#                        the instructions, and an agent that can rewrite its own
#                        instructions is not under them.
#   --bind WORK          the export and the diff. The only path whose writes
#                        **outlive the sandbox** — which is the accurate form of
#                        "the only writable path", and the stronger claim was in
#                        this table until the allowlist made it measurably false:
#                        `/etc`, `/home` and `/tmp` are writable, because bwrap's
#                        own root is a tmpfs and anything nothing binds over is
#                        part of it (`/etc` exists only as the CA bind's mount
#                        point). No bwrap operation makes an existing tmpfs
#                        directory read-only, and binding `/etc` itself would
#                        expose every file in it, which is the polarity this
#                        inverts. What holds is **no write reaches the host**.
#   --unshare-all        PID, IPC, UTS, cgroup, user *and network* namespaces.
#   --unshare-net        kept beside it, redundantly: `--unshare-all` already
#                        covers the network, and spelling it out is what makes a
#                        later `--share-net` read as the reversal it would be,
#                        since bwrap takes the last of the two.
#   --setenv HTTPS_PROXY the one route out: the forwarder on loopback, to the
#                        proxy on a Unix socket, to the API and nowhere else.
#   --die-with-parent    a hook that is killed does not leave a reviewer running
#                        — **once the hook actually dies**, which for a signal
#                        sent to the shell *alone* is not at once (F14). dash
#                        defers a trapped signal while a foreground child runs,
#                        so a `TERM` to the hook's pid is held until the model
#                        call returns: measured at 5.7s against a 6s child,
#                        where the same hook without the traps died in 0.0s.
#                        Ctrl-C in a terminal signals the whole process group and
#                        does exit at once, which is the case that prompted the
#                        traps, so ordinary use is unaffected. Running the review
#                        in the background and `wait`ing on it would close the
#                        rest; it is not done, and the limit is stated here
#                        rather than left for the next reader to measure.
#   --new-session        a fresh session keyring, and no TIOCSTI into our tty.
#
# `$OUT` is redirected by the *outer* shell, so the sandbox needs no write access
# to `$PRIV` to produce its transcript.
#
# **One line per model call, written here and not inside.** It is the only record
# of what a review cost, and the cache's whole claim — that a second attempt at
# one tree is free — is a claim about this number. Written by the hook rather
# than by the reviewer for the reason every other count here is: a party that
# reports its own invocations is not a record of them. It is also what the guard
# assertions count, and they used to count a file the reviewer appended to from
# inside; under confinement that write lands on the sandbox's own tmpfs and is
# gone, so the assertion measured nothing and said the stub never ran. The
# confinement was right and the observation was in the wrong place.
# **The arguments go in on a file descriptor, not on the command line** (round 4,
# F12 **CONFIRMED security**). `--setenv ANTHROPIC_API_KEY "$REVIEWER_KEY"` put
# the key in `bwrap`'s argv for the whole review, and `/proc/<pid>/cmdline` is
# world-readable: a scan of `/proc/*/cmdline` during a stub run found it at mode
# 0444. That undercut the keyring entirely, whose point is that nothing is in
# plaintext. `--args` takes NUL-separated arguments, so the key is only ever in
# this file — in `$PRIV`, which is a `mktemp -d` at 0700 and is removed on exit.
#
# **The file holds options only; the command stays on the command line.** Four
# spellings were measured against this `bwrap` (0.11.0) and only one works: the
# whole invocation in the file exits with the bare usage text and no error line,
# space- and newline-separated forms are rejected by name, and `--args 0` fails
# like the first. That is the opposite of what `--args FD` reads like, and a
# silent usage message is how it presents, so nothing here infers it. It costs
# nothing: the secret is a `--setenv` option and goes in the file, while
# `/bin/sh -c …` carries no secret and is readable in `ps` as before.
: >"$PRIV/bwrap.args"
chmod 600 "$PRIV/bwrap.args"
{
    # **The mounts are an allowlist** (owner ruling 2, 2026-12-30). Until this
    # commit they were `--ro-bind / /` and a list of `--tmpfs` over directories
    # known to hold something: `/home`, `/tmp`, `/run`, `/var/lib`, `/var/snap`,
    # plus `$HOME`, the repository and its git directories by their own paths.
    # That is a denylist, which is the polarity H-2 and P3 refuse, and it was
    # wrong in the way a denylist is always wrong — measured before this change,
    # `/srv`, `/opt` and `/mnt` were all **present** inside, and rounds 5 to 11
    # each found another layout that bound a masked path back in or named the
    # wrong one. A pathname socket under `/var/spool` or `/srv` was reachable,
    # and so was every readable file anywhere not on the list.
    #
    # So nothing is present unless it is named here, and each entry carries the
    # measurement that put it there. What came out with the polarity: the five
    # `--tmpfs` mounts, the "mounted only where it exists" test behind them, the
    # `$MASKED` list with its whitespace refusal and its prefix de-duplication,
    # the git-directory and worktree derivations, and the linked-worktree refusal
    # — 1,629 lines to 1,561, with most of what was added being this reasoning
    # rather than mechanism. Round 11's refusal of a
    # linked worktree existed because no query distinguishes a `--separate-git-dir`
    # layout from an ordinary one; under an allowlist no checkout is bound in at
    # all, so there is nothing to distinguish and the review runs.
    #
    # **The install-location test did *not* come out, and it gained a second
    # half.** It is the one thing an allowlist still needs, because the claude
    # binds are applied last: a `claude` at or above `$HOME` or the repository
    # binds that path back in. The new half is the inversion's own hole — `/usr`
    # is bound whole, so a `$HOME` or repository *under* a bound prefix is
    # readable, which the denylist had no equivalent of. Both refuse with no
    # verdict. **Deleting the second added zero failures** when the mutation suite
    # ran, so the guard written for this commit's own weakening was the one thing
    # nothing tested; `attack.py` holds it now.
    #
    # `/run` carried the sharpest finding of the fifteen (round 4, F13
    # **CONFIRMED security**): a read-only bind does not stop `connect()` on a
    # Unix socket, and `/run/docker.sock` is `srw-rw---- root docker` with this
    # user in `docker`, which is root on the host and therefore `~/.ssh` and the
    # live repository. The reviewer could not confirm that last step, since
    # reading the socket's mode was refused; `ls -ld` from outside confirms every
    # part of it. It is absent here rather than masked. Abstract sockets went with
    # `--unshare-net` and the proxy (ruling 1).
    printf '%s\0' --unshare-all --unshare-net --die-with-parent --new-session
    # `/usr` holds the interpreters and shared libraries. The other four are a
    # layout question rather than a choice: on a merged-`/usr` system they are
    # symlinks into it — measured here, `/lib -> usr/lib`, `/lib64 -> usr/lib64`,
    # `/bin -> usr/bin`, `/sbin -> usr/sbin` — and a `--ro-bind` of a symlink
    # mounts its *target* at that name, which works and hides that the system
    # merged. Recreating the link says what the system says. Where they are real
    # directories, as on an unmerged system, they are bound.
    printf '%s\0' --ro-bind /usr /usr
    for top in /lib /lib64 /bin /sbin; do
        if [ -L "$top" ]; then
            printf '%s\0' --symlink "$(readlink "$top")" "$top"
        elif [ -d "$top" ]; then
            printf '%s\0' --ro-bind "$top" "$top"
        fi
    done
    # **`/etc/ssl/certs` is measured, and finding a probe that could answer took
    # two attempts.** `claude --version` launches with *nothing* from `/etc` —
    # measured, each of seven candidates removed in turn and then all of them —
    # but `--version` opens no TLS connection, so it cannot answer for the CA
    # bundle the API call needs through the proxy's CONNECT tunnel. A probe that
    # cannot see the thing it is asked about reports success either way, which is
    # the `/etc`-write probe's mistake from round 6, so this entry read "kept on
    # reasoning rather than measurement" for one commit. The probe that answers is
    # `ssl.create_default_context().get_ca_certs()` inside the real mount set:
    # **112 roots with this line, 0 without**, and `/usr/share/ca-certificates` —
    # where the certificates actually are, these being symlinks into it — arrives
    # with `/usr`. Held by an assertion in `attack.py`, because a missing bundle is
    # the one mount failure that looks like a review which started, cost turns and
    # did not finish. `-try` because the path differs by distribution and a missing
    # one must not end the launch (round 7, F29).
    printf '%s\0' --ro-bind-try /etc/ssl/certs /etc/ssl/certs
    # No `resolv.conf`: with `--unshare-net` and the proxy there is no name to
    # resolve inside the namespace. It was bound here until this commit, which was
    # already pointless once ruling 1 landed and is now also absent by default.
    printf '%s\0' --dev /dev --proc /proc --tmpfs /tmp --tmpfs /home
    # claude itself, as files (ruling 2) — never the directories holding them,
    # which on an nvm install means `node`, `npm`, `npx`, `pnpm`, `corepack` and
    # `gemini` were readable inside and are now ENOENT. One `--ro-bind` per entry
    # of `$CLAUDE_BINDS`, which the refusal above has already checked.
    while IFS= read -r _b; do
        [ -n "$_b" ] || continue
        printf '%s\0' --ro-bind "$_b" "$_b"
    done <<EOF
$CLAUDE_BINDS
EOF
    printf '%s\0' --ro-bind "$PRIV" "$PRIV"
    # **The CA certificate, as a file** (ruling 1). `$CA` holds the private key
    # that signs for `api.anthropic.com`, and `$PRIV` is bound whole — so the CA
    # lives in its own directory and only this one file of it crosses in.
    printf '%s\0' --ro-bind "$CA/ca.crt" "$CA/ca.crt"
    printf '%s\0' --bind "$WORK" "$WORK" --chdir "$WORK"
    printf '%s\0' --clearenv
    # **The launcher's directory is not on PATH** (ruling 2). It is not bound, so
    # putting it here would name a path that does not exist; `claude` is invoked
    # by its absolute path instead, which is also what makes the file bind enough.
    printf '%s\0' --setenv PATH "/usr/local/bin:/usr/bin:/bin"
    printf '%s\0' --setenv HOME /home/reviewer
    printf '%s\0' --setenv TMPDIR /tmp
    printf '%s\0' --setenv LANG "${LANG:-C.UTF-8}"
    printf '%s\0' --setenv ANTHROPIC_API_KEY "$REVIEWER_KEY"
    # The only route out of the namespace. `claude` honours the standard proxy
    # variables and does not speak SOCKS, which is why the proxy is HTTP CONNECT
    # rather than something smaller.
    printf '%s\0' --setenv HTTPS_PROXY "http://127.0.0.1:$PROXY_PORT"
    printf '%s\0' --setenv HTTP_PROXY "http://127.0.0.1:$PROXY_PORT"
    # Measured honoured on this build, not inferred from the name (ruling 1). The
    # reviewer trusts this CA *in addition* to the system store, so a request to
    # anywhere else still meets a certificate it has no reason to accept — and the
    # proxy refuses every other destination before TLS is reached anyway.
    printf '%s\0' --setenv NODE_EXTRA_CA_CERTS "$CA/ca.crt"
    # **Every other destination is switched off at the source, not allowlisted**
    # (owner ruling 1 §4). Adding telemetry or an update check to the proxy's
    # allowlist would widen the one thing this commit exists to narrow. The names
    # below were read out of the installed binary rather than recalled: a seventh
    # that memory supplied, `DISABLE_NON_ESSENTIAL_MODEL_CALLS`, **is not in this
    # build at all**, so writing it from memory would have set a variable nothing
    # reads and left the traffic it names running.
    #
    # **Their effect is now measured and not just their spelling** (ruling 1,
    # 2026-12-31). This list was correct and unverified: the comment said the check
    # on it was what the proxy refused during a real review, which could never have
    # shown anything, since every one of these destinations *is*
    # `api.anthropic.com` and the proxy allows that host. Opening the TLS is what
    # made them visible. Without these variables one `claude -p` sent
    # `GET /api/claude_code/organizations/metrics_enabled` and two
    # `POST /api/event_logging/v2/batch`, the second carrying **268 KB** of events.
    # With them, both are gone and three paths remain: `GET
    # /api/claude_code/settings`, `GET /api/claude_code/policy_limits` and
    # `POST /v1/messages?beta=true`. A 268 KB body the hook cannot read is an
    # egress channel whatever it is called, and it was open under a proxy whose
    # whole purpose was to close egress.
    printf '%s\0' --setenv CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC 1
    printf '%s\0' --setenv DISABLE_TELEMETRY 1
    printf '%s\0' --setenv DISABLE_AUTOUPDATER 1
    printf '%s\0' --setenv DISABLE_ERROR_REPORTING 1
    printf '%s\0' --setenv DISABLE_BUG_COMMAND 1
    printf '%s\0' --setenv DISABLE_COST_WARNINGS 1
} >"$PRIV/bwrap.args"

printf '%s %s\n' "$TREE" "$ROUND" >>"$STATE/calls"
if ( unset GIT_INDEX_FILE GIT_PREFIX GIT_DIR GIT_WORK_TREE \
        GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_AUTHOR_DATE GIT_EDITOR \
        GIT_REFLOG_ACTION GIT_EXEC_PATH GIT_INDEX_VERSION \
        && exec 3<"$PRIV/bwrap.args" \
        && bwrap --args 3 \
        /bin/sh -c 'mkdir -p "$HOME" \
        && '"$SANDBOX_PY"' -I '"$PROXY_PY"' forward --socket '"$PROXY_SOCK"' \
            --port '"$PROXY_PORT"' --ready /tmp/fwd.ready 2>/dev/null & \
        w=0; while [ ! -f /tmp/fwd.ready ]; do \
            w=$((w+1)); [ "$w" -gt 100 ] && { \
                echo "pr-reviewer: the in-sandbox forwarder did not bind" >&2; exit 2; }; \
            sleep 0.1; \
        done; \
        exec '"$CLAUDE_LAUNCHER"' -p --model opus \
        --setting-sources user --settings '"$PRIV"'/settings.json \
        --append-system-prompt-file '"$PRIV"'/prompt.md \
        --permission-mode dontAsk \
        --tools "Read,Grep,Glob,Bash" \
        --allowedTools "Read" "Grep" "Glob" "Bash" \
        --disallowedTools "mcp__*" --strict-mcp-config \
        --max-turns 60 --max-budget-usd 5 --no-session-persistence \
        "MODE: pre-commit. Review the change in review/staged.diff."' \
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

# The verdict is **computed** here, above the probe test, and acted on below it.
# Computing one is not believing one: the probe test still runs before anything
# is cached or returned, which is the property it has (H-1). It moved up because
# the rejected-key branch needs `$CODE` to tell a real rejection from a review
# that merely quotes the phrase, and that branch has to come first — see F20.
PREV=-
[ -f "$STATE/findings-$PARENT.md" ] && PREV="$STATE/findings-$PARENT.md"
set +e
"$SYSPY" -I "$VERDICT_PY" "$OUT" "$PREV" "$ROUND" >"$PRIV/carried" 2>"$PRIV/verdict.err"
CODE=$?
set -e
cat "$PRIV/verdict.err" >&2

# **The authentication message goes before every no-verdict branch, not inside
# one of them** (round 5, F20). It sat in the final `case`, past the exit-code
# branch below, so it printed only if `claude` exited **zero** on a rejected key
# — and nothing here knows that it does. If it exits non-zero, the reader got
# "the reviewer exited 1" and no mention of the key, while item 41 promised
# "`no verdict` with the reason". The reason has to be reachable on whichever
# path the failure actually takes.
#
# **"Every" was still false after that fix** (round 6, F20 again): the
# `exec-probe` test stood between this and the hook's end, and a reviewer the API
# refused runs **no commands at all**, so the probe is always left behind. The
# reader was sent after "the reviewer never executed a command" — a true sentence
# about a review that never started, pointing at the wrong cause — and the key
# was never mentioned. The two tests are now in the order their causes stand in:
# a rejected key explains an unexecuted probe, and never the reverse. The test
# that should have caught it could not, because `_confined_review` appended
# `rm -f review/exec-probe` to every stub, which is the one thing a refused
# `claude` cannot do; the helper takes a flag for that now.
#
# **And "every" was false a third time, for the commonest case of all** (round 7,
# F20 again). The gate was `CODE != 1`, and `$CODE` is 1 whenever an **earlier**
# round left a blocking finding — R4 carries it forward on silence, and a
# rejected key is silence. So on every retry after a refusal the key message was
# skipped and the probe explained it instead, which is the state this very commit
# attempt was in. Three rounds, three instances: the branch's position, the probe
# standing after it, and now the condition itself — each a narrower reading of
# "every" than the one before.
#
# The question the gate has to ask is whether **this** output blocks by itself,
# not whether anything blocks; `BLOCKS_ALONE` above is that question, already
# asked on the cache path, so this runs the same recomputation with `-` for the
# previous file. F11 stays closed because a review that merely *quotes* the
# phrase carries its own blocking finding and so blocks alone, and `no_verdict`
# refuses the commit in either case — nothing is cached and nothing is cleared.
set +e
"$SYSPY" -I "$VERDICT_PY" "$OUT" - "$ROUND" >/dev/null 2>&1
OUT_BLOCKS_ALONE=$?
set -e
if [ "$OUT_BLOCKS_ALONE" != 1 ] && [ "$(wc -l <"$OUT")" -le 5 ] \
        && grep -q "Invalid API key" "$OUT" 2>/dev/null; then
    cp "$OUT" "$STATE/no-verdict-$TREE.md"
    if [ -n "${SECREV_REVIEWER_API_KEY:-}" ]; then
        key_source="the SECREV_REVIEWER_API_KEY environment variable"
    else
        key_source="the login keyring"
    fi
    echo "pr-reviewer: the reviewer's API key was rejected by the API." >&2
    echo "  The key came from $key_source." >&2
    echo "  Nothing was reviewed. This is not a finding about the change." >&2
    echo "  output: $STATE/no-verdict-$TREE.md" >&2
    no_verdict "reviewer API key rejected"
fi

# The probe, after the rejected key and before anything is cached or returned: a
# review that executed nothing has not checked anything it claims, whatever its
# last line says, so it is not a verdict to cache (H-1). Below the incident test
# as well, because a reviewer that reached the live tree is the worse answer and
# is reported as such.
if [ -f "$EXEC_PROBE" ]; then
    cp "$OUT" "$STATE/no-exec-$TREE.md"
    echo "pr-reviewer: the reviewer never executed a command — review/exec-probe" >&2
    echo "is still there, so every finding would be UNEXECUTED and 'clean' would" >&2
    echo "mean 'nothing was run'. Not a verdict: $STATE/no-exec-$TREE.md" >&2
    no_verdict "the reviewer could not execute"
fi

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
        # The authentication message is above, before every no-verdict branch
        # rather than inside this one (round 5, F20). It lived here for one
        # round, where it printed only if `claude` exited zero on a rejected key.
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
