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
# The verdict and its decision are cached per staged tree. Committing the same
# tree again gets the same decision, with no new model call. A new decision
# needs a new tree.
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

finish() {  # $1 = decision code from pr_review_verdict.py
    case "$1" in
        0)  rm -f "$VERDICT_PY"
            echo "$TREE" >"$STATE/approved-tree"
            rm -f "$STATE/unreviewed-since"
            exit 0 ;;
        1)  rm -f "$VERDICT_PY"
            cp "$VERDICT" "$STATE/findings-$PARENT.md"
            cat "$VERDICT" >&2
            echo "pr-reviewer: commit refused. Fix each blocking finding, or answer it" >&2
            echo "in the milestone ledger, then commit again. Same tree = same verdict." >&2
            exit 1 ;;
        *)  no_verdict "cached verdict is unreadable" ;;
    esac
}

[ -n "${SECREV_REVIEW_DISABLED:-}" ] && { echo "pr-reviewer: disabled by env" >&2; exit 0; }
[ -f "$VERDICT.decision" ] && finish "$(cat "$VERDICT.decision")"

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
trap 'rm -rf "$WORK" "$PRIV" "$VERDICT_PY" "$GIT_SAFE" "$SYSPY_LIB"' EXIT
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

if [ "$CODE" = 2 ]; then
    cp "$OUT" "$STATE/no-verdict-$TREE.md"
    echo "  output: $STATE/no-verdict-$TREE.md" >&2
    no_verdict "no verdict from the reviewer"
fi
# The cached verdict holds the reviewer's output plus the findings carried
# forward from earlier rounds, so the next round's previous.md loses nothing.
{ cat "$OUT"
  if [ -s "$PRIV/carried" ]; then
      printf '\n## Carried forward (still blocking, not listed this round)\n'
      cat "$PRIV/carried"
  fi; } >"$VERDICT"
echo "$CODE" >"$VERDICT.decision"
[ "$CODE" = 1 ] && echo "$ROUND" >"$ROUNDS"
finish "$CODE"
