# Configuration-driven code execution, turned off for the git calls the hooks
# make — STACK.md §8. One definition, sourced by every hook that shells to git
# (H-7), and pinned equal to `commit_review.GIT_DISARMED` by an assertion in
# `tests/harness/attack.py`, because two lists of the same mechanisms drift
# apart without either one looking wrong.
#
# **Why this file exists.** The fourth review of M4 demonstrated three git
# configuration keys executing a command from inside a hook, and the fix went
# into `commit_review.py`, which runs `git diff`. A fifth review then measured
# `core.fsmonitor` still firing on `git status --porcelain` — the trigger the
# brief had *named* — in `session-start.sh` and `session-end.sh`. Those two run
# on SessionStart and on Stop: more often than the commit checkpoint, and
# `session-start.sh` runs before the owner has read anything. The fix had been
# applied to the file where the finding was demonstrated rather than to the
# hooks that make the call, which is this milestone's whole pattern.
#
# This disarms **our** calls. It does not make a planted key harmless — the
# owner's own `git add` still runs a clean filter, which is why
# `protected_snapshot.py` watches `.git/` and why the class stays open until
# the test run is confined (HARNESS-FS). Nor is it an allowlist: naming
# mechanisms is a denylist and git adds more of them. It is the narrow half
# that is free.
#
# `filter.<driver>.clean` and the other name-arbitrary families are *not* here,
# and cannot be: no fixed list of options reaches a driver whose name the
# target chooses. `commit_review.py` handles those by asking git which keys are
# actually configured and blanking each one through `GIT_CONFIG_COUNT`. These
# hooks do not read worktree content — `git status --porcelain` runs no clean
# filter — so the fixed keys are the whole exposure here. A hook that starts
# diffing content needs that mechanism, not another entry below.
#
# **And `diff.external=` is not a disarming at all for such a hook — it is a
# breakage.** Setting the key to the empty string does not turn the driver off;
# git tries to run the empty command. Measured when `pr_review.sh` became the
# first hook here to ask for a patch: `git -c diff.external= diff --cached` gives
# `error: cannot run : No such file or directory` and exit 128, while the same
# call with `--stat` succeeds, because no patch means no driver. So the entry
# below is inert for every caller that does not generate a patch and fatal for
# every caller that does — never protective. `git_ro_patch` is the answer, and
# it is a function rather than a fourth `-c` because no `-c` can express "off".

# Run git with the keys that execute a command turned off.
#
# A function rather than a variable, because `$GIT_FLAGS git status` re-splits
# on whitespace and an empty or unset variable silently becomes a bare `git` —
# the same "it looked like it was applied" failure one layer down.
git_ro() {
    git -c core.fsmonitor=false \
        -c core.hooksPath=/dev/null \
        -c protocol.ext.allow=never \
        -c diff.external= \
        "$@"
}

# `git_ro` for a call that generates a patch. Same arguments, in the same order:
#
#     git_ro_patch -C "$root" diff --cached
#
# Two flags git itself provides, because configuration cannot express them:
# `--no-ext-diff` turns off `diff.external` for real, and `--no-textconv` closes
# `diff.<driver>.textconv`, the sibling execution site that is name-arbitrary and
# so unreachable by any fixed `-c` — the same shape as `filter.<name>.clean`, and
# the reason this is not simply a fix for the empty-string bug above.
#
# A caller that asks only for `--stat`, `--name-status` or `--name-only` reaches
# neither driver and should keep using `git_ro`; the distinction this function
# draws is a patch, not a diff. `attack.py` holds that no shell hook generates
# one through `git_ro`, so the next hook to need one is refused rather than left
# to rediscover the exit 128.
git_ro_patch() {
    git_ro "$@" --no-ext-diff --no-textconv
}
