"""What a commit is about to record, put in front of the owner at approval.

The replacement for the checkpoint removed on 2026-09-22 — not an improvement
beside it. Until then the owner staged every protected path by hand, and that
was the one place a protected file changed *without* a Write or Edit would have
been noticed: a review showed a test file writing into `threat-models/` under
the auto-approved gate, reaching the index with no guard in the path. Staging
moved to the session; the owner's attention moved to commit. But the commit
approval showed only `git commit -m "…"`, which says nothing about what is in
the index — so the checkpoint had moved to a place that could not see.

This makes it see. On any `git commit` it prints the staged set, marks every
protected path and every mode change, and lists tracked files that are modified
but not staged (they enter the commit under `-a` or a pathspec, which this does
not try to predict). The text went out as an `ask`, through `hook_ask.py`, until
2026-12-26; by owner decision it now goes out as a `systemMessage` through
`hook_note.py`, so the list is printed and nobody is asked. This module builds
the same text either way — what changed is the wrapper, which is why the change
is in `commit-review.sh` and this docstring, and not here.

Silent — no output — when the command contains no `git commit`. Exit 2 when the
index cannot be read (H-9): a checkpoint that cannot show what it gates must
refuse rather than wave the commit through with an empty list.

The same KNOWN LIMIT as `bash_guard.py`: this reads shell text, so a commit
spelled through a variable or a script is not recognised. It is the owner's
view of an ordinary commit, not a control against a determined one.
"""

from __future__ import annotations

import importlib.machinery
import importlib.util
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import CodeType, ModuleType


class _SourceOnlyLoader(importlib.machinery.SourceFileLoader):
    """Compile from the `.py` every time; never consult `__pycache__`.

    This file imported `bash_guard` by putting the hooks directory at
    `sys.path[0]`, and a review showed what that bought: a `shutil.py` planted
    beside it ran inside this checkpoint, and a `.pyc` planted in
    `__pycache__/` with a header matching `bash_guard.py`'s mtime and size was
    loaded *instead of the source*. `-I` on the interpreter closes the first
    and not the second, because a normal import reads bytecode whenever its
    header matches. Moving the whole cache out of the tree closes both and
    costs ~45 ms per Python start, since the stdlib then recompiles every time.

    This is narrower and free: the one module of ours that any hook imports is
    loaded from source through the loader's own public API, and nothing is put
    on `sys.path`. `test_no_hook_module_imports_anything_but_the_stdlib` holds
    that no other import of our code exists to need it.
    """

    def get_code(self, fullname: str) -> CodeType:
        return self.source_to_code(self.get_data(self.path), self.path)


def _load_bash_guard() -> ModuleType:
    path = Path(__file__).resolve().parent / "bash_guard.py"
    loader = _SourceOnlyLoader("bash_guard", str(path))
    spec = importlib.util.spec_from_loader("bash_guard", loader)
    if spec is None:
        raise ImportError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


_guard = _load_bash_guard()
all_tokens = _guard.all_tokens
git_argv = _guard.git_argv
mentions_protected = _guard.mentions_protected
segments = _guard.segments


def is_commit(command: str) -> bool:
    """Any `git commit` in the line, found by `bash_guard.git_argv` so a
    wrapper — `env git commit` — cannot put a commit past the checkpoint while
    the staging check would have caught the same prefix."""
    every = all_tokens(command)
    if every is None:
        # Unparseable: say so by treating it as a commit, so the owner sees the
        # index rather than nothing. Asking is the conservative direction.
        return True
    for part in every:
        for segment in segments(part):
            argv = git_argv(segment)
            if argv is None:
                continue
            if argv[1] == "commit" or (argv[1].startswith("-") and "commit" in argv):
                return True
    return False


# Configuration that makes git run someone else's code, turned off for the
# calls this checkpoint makes. A review demonstrated all three from a test:
# `core.fsmonitor` and a clean filter (`.git/config` plus
# `.git/info/attributes`) both executed *inside this hook*, because it shells
# out to `git diff` — the control that replaced hand-staging was itself an
# execution site. `core.hooksPath` is here for the same family though it fires
# only on a real commit.
#
# This disarms **our** calls. It does not make a planted filter harmless: the
# owner's own `git add` still runs it, which is why `protected_snapshot.py`
# watches `.git/` and why the class stays open until HARNESS-FS confines the
# test run. Nor is it an allowlist — naming mechanisms is a denylist, and git
# adds more of them. It is the narrow half that is free.
GIT_DISARMED = (
    "-c",
    "core.fsmonitor=false",
    "-c",
    "core.hooksPath=/dev/null",
    "-c",
    "protocol.ext.allow=never",
    # A program run in place of git's own diff. It fires only when a patch is
    # generated, which none of the calls below ask for — it is here because
    # the next person to add `_git(git, root, blanking)` with no `--name-status`
    # would otherwise add an execution site, not because it is live today.
    #
    # **That next person arrived, and this entry does not do what the paragraph
    # above implies.** An empty value is not "off": git tries to run the empty
    # command, so a caller that does generate a patch gets `cannot run :` and
    # exit 128 rather than a disarmed diff. Measured on `pr_review.sh`'s first
    # commit (M7 item 23). The entry stays because it is inert for every call
    # here and because a planted *non-empty* value is still overridden; what it
    # is not is protection for a patch. That needs git's own `--no-ext-diff`,
    # plus `--no-textconv` for the name-arbitrary sibling driver, which is what
    # `git_safe.sh`'s `git_ro_patch` passes. Adding a patch-generating call here
    # means calling it that way, not trusting this line.
    "-c",
    "diff.external=",
)

# The mechanisms above are named; these are not, and that is the whole
# difficulty. A clean filter is `filter.<anything>.clean`, so no fixed list of
# `-c` options reaches it — after `core.fsmonitor` was disarmed the planted
# filter still ran. What is enumerable is the configuration actually present:
# ask git which of these keys are set, in every scope it reads, and blank each
# one. That covers a driver by any name, including one a future git adds under
# these prefixes, without naming drivers.
_EXECUTABLE_KEYS = re.compile(
    r"^(filter\..*\.(clean|smudge|process)|diff\..*\.(textconv|command))$"
)


def _blanked(git: str, root: Path) -> dict[str, str]:
    """Environment blanking every configured key in the driver families below.

    Not "every key that makes git run a command" — that was the first wording
    and it is a promise `_EXECUTABLE_KEYS` does not keep. `merge.*.driver`,
    `difftool.*.cmd`, `mergetool.*.cmd` and `trailer.*.command` are equally
    name-arbitrary and equally listed; none of them fires on the three calls
    this hook makes, so they are absent rather than unhandled. The comment
    above already argues that naming mechanisms is a denylist; a docstring
    claiming the denylist is complete is the same error in prose, and it will
    be read as a guarantee by whoever adds a fourth call.

    Reading configuration executes nothing; it is using it that does.

    **Through the environment rather than `-c key=`, because `-c` cannot carry
    these keys.** `-c` takes one `key=value` string and splits it at the first
    `=`, so a driver named with an `=` in it — `filter.a=b.clean` — makes
    `-c filter.a=b.clean=` set the key `filter.a` to `b.clean=`, leaving the
    real key untouched. A review planted exactly that and the filter ran. The
    `GIT_CONFIG_COUNT`/`KEY_n`/`VALUE_n` form passes key and value in separate
    variables, with no splitting to exploit; the same plant was measured inert
    against it. `GIT_CONFIG_KEY_n` is also the only form that can express an
    empty value unambiguously.
    """
    proc = subprocess.run(  # noqa: S603 - fixed argv, no shell
        [git, *GIT_DISARMED, "config", "--list", "--name-only"],
        capture_output=True,
        text=True,
        cwd=root,
        check=False,
    )
    # H-1 in the small: a listing that failed is not a repository without
    # dangerous keys. Refusing here surfaces as the checkpoint's exit 2.
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "git config --list failed")
    keys = sorted({key for key in proc.stdout.splitlines() if _EXECUTABLE_KEYS.match(key)})
    # **Extend the caller's pairs, never replace them.** git reads exactly
    # indices 0..count-1, so starting from zero silently drops whatever the
    # environment already carried — a CI image passing `safe.directory` that
    # way would lose it, and this hook would then fail with an exit 2 nobody
    # could trace. Anything hostile passed in is listed by the call above and
    # blanked like any other key, so inheriting costs nothing.
    try:
        inherited = int(os.environ.get("GIT_CONFIG_COUNT", "0"))
    except ValueError:
        inherited = 0
    environment = {"GIT_CONFIG_COUNT": str(inherited + len(keys))}
    for offset, key in enumerate(keys):
        environment[f"GIT_CONFIG_KEY_{inherited + offset}"] = key
        environment[f"GIT_CONFIG_VALUE_{inherited + offset}"] = ""
    return environment


def _git(git: str, root: Path, blanking: dict[str, str], *args: str) -> str:
    """One `git diff` call, argument list only. Raises on failure so the caller
    can refuse — an unreadable index is not an empty one."""
    proc = subprocess.run(  # noqa: S603 - fixed argv, no shell
        [git, *GIT_DISARMED, "diff", *args],
        capture_output=True,
        text=True,
        cwd=root,
        env={**os.environ, **blanking},
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git diff {' '.join(args)} failed")
    return proc.stdout


def _entries(raw: str) -> list[tuple[str, str]]:
    """`--name-status -z` as (status, path). A rename or copy carries two
    paths; the destination is the one being recorded, and both are shown."""
    fields = [field for field in raw.split("\0") if field]
    entries: list[tuple[str, str]] = []
    index = 0
    while index < len(fields):
        status = fields[index]
        if status[:1] in {"R", "C"} and index + 2 < len(fields):
            entries.append((status[:1], f"{fields[index + 1]} -> {fields[index + 2]}"))
            index += 3
        else:
            entries.append((status[:1], fields[index + 1] if index + 1 < len(fields) else ""))
            index += 2
    return entries


def _line(status: str, path: str) -> str:
    marker = "   <- PROTECTED" if mentions_protected(path) else ""
    return f"  {status}  {path}{marker}"


#: Ways of skipping `.githooks/pre-commit` entirely — the fast gate and the
#: reviewer both. `Bash(git commit:*)` is auto-approved since 2026-12-26, so
#: these now run with no dialog and no check, and the record said nothing about
#: them (M7 item 24, F20). Named rather than refused: `--no-verify` is
#: deliberately permitted here, and a bypass someone takes on purpose is
#: different from one nobody can see.
#:
#: **A miss here is not the safe direction, and the first version of this comment
#: said it was.** For a *refusal* an incomplete list errs towards asking; for a
#: *notice* it errs towards silence, which is the whole defect being fixed. So
#: the long form is matched by prefix — git accepts any unambiguous abbreviation,
#: and `--no-veri` skips the hooks exactly as well — and `-n` is looked for
#: inside short-flag clusters, because `git commit -nm x` is the same bypass
#: spelled shorter. Only the arguments of the `git commit` command are read, so
#: `git log -n 5` in the same line does not raise a false one.
NO_VERIFY_PREFIX = "--no-ver"
#: What `bypasses_hooks` reports when the line could not be read at all. A
#: distinct value rather than an empty list, because "it carries no bypass" and
#: "nobody could tell" are different states and the record has to say which —
#: H-1's split, in a notice instead of an exit code (F41).
UNREADABLE = "the line could not be read"

# Marks an entry of `bypasses_hooks` as an environment assignment rather than a
# flag, so the notice can say what is true of each. One string, compared with
# `endswith` and stripped with `removesuffix`, because two spellings of the same
# marker is how a report starts disagreeing with the thing it reports on.
ASSIGNMENT_SUFFIX = " (an assignment in front of git)"
#: `git -c core.hooksPath=…` before the subcommand points git at another hook
#: directory, which skips ours without naming a flag the list above could hold.
#: **Matched case-insensitively, because git matches it that way**: `git -c
#: core.hookspath=/dev/null config core.hooksPath` prints `/dev/null`, measured
#: in review (M7 item 24, F28). A case-sensitive comparison here is the
#: `.claude` / `.CLAUDE` mistake from `CLAUDE.md`'s own finding-class paragraph,
#: in the harness instead of in a rule.
HOOKS_PATH_KEY = "core.hookspath"
#: Git's own options, before the subcommand, that take a separate value. Their
#: value is not a subcommand and not a flag — `git -C . commit -n` was read as
#: the subcommand `.` until this list existed (M7 item 24, F20, round 6).
#: `--config-env` and `--attr-source` joined in round 15 (F58): both take a
#: separate value, so `git --config-env core.hooksPath=V commit -n` had its value
#: read as the subcommand and lost the bypass notice. **The list is git's own**,
#: which is why both were added rather than only the one demonstrated — an
#: enumeration that grows by the case shown is the shape eight rounds here were.
GLOBAL_VALUE_FLAGS = (
    "-c",
    "-C",
    "--git-dir",
    "--work-tree",
    "--namespace",
    "--exec-path",
    "--config-env",
    "--attr-source",
)
#: Short options of `git commit` that take a value, which ends the cluster: the
#: rest of the token is the value, so `-mnew` carries a message and not an `-n`.
COMMIT_VALUE_CHARS = "mFCctSu"


def _commit_bypasses(argv: list[str]) -> list[str]:
    """The hook-skipping spellings in one `git …` command, or none if it is not
    a commit. `arg` rather than `token` throughout: ruff's S105 reads
    `token == "commit"` as a hardcoded credential, and a rule is not widened to
    make a name pass."""
    found: list[str] = []
    rest: list[str] = []
    skip_value = False
    for index, arg in enumerate(argv[1:], start=1):
        # Before the subcommand: git's own options, where a redirected hook path
        # hides, as `-c core.hooksPath=x` or `--git-dir=…`.
        if HOOKS_PATH_KEY in arg.lower():
            # Name the token that carried it, not a spelling nobody typed: this
            # was a fixed `-c core.hooksPath=` until round 15, so a line passing
            # `--config-env` was reported as a `-c` it does not contain (H-9, in
            # the record this time rather than in a refusal).
            found.append(f"{arg} (redirects the hook path)")
        if skip_value:
            skip_value = False
            continue
        if arg in GLOBAL_VALUE_FLAGS:
            skip_value = True
            continue
        if arg.startswith("-"):
            continue
        if arg != "commit":
            return []  # another subcommand entirely; `found` was about its line
        rest = argv[index + 1 :]
        break
    else:
        return []

    for arg in rest:
        if arg == "--":
            break  # pathspecs from here on, never flags
        if arg.startswith(NO_VERIFY_PREFIX):
            found.append(arg)
        elif arg.startswith("-") and not arg.startswith("--"):
            for char in arg[1:]:
                if char == "n":
                    found.append(arg)
                    break
                if char in COMMIT_VALUE_CHARS:
                    break  # the rest of the token is that option's value
    return found


def bypasses_hooks(command: str) -> list[str]:
    """Which hook-skipping spellings this command line carries, in order.

    Over `segments`, because `is_commit` already had to split the line that way
    and the two must not disagree about where a command begins. Reading only the
    first `git` was *worse than the whole-line token scan it replaced*: `git add
    -A && git commit --no-verify` stopped at the `add` and said nothing, and
    both are auto-approved, so that is the gate and the reviewer skipped with an
    empty record (M7 item 24, F20, round 6 — raised from a note because the fix
    regressed the case the first version caught).

    A body is checked too, because a substitution's commands are commands:
    `echo $(git checkout -b t && git commit --no-verify -m x)` had the whole
    record disappear, not only the notice (F39).

    **Unparseable text says so rather than returning nothing.** `is_commit`
    already treats it as a commit so the index is printed; returning an empty
    list beside that printed a record whose silence about flags was
    indistinguishable from a commit that carries none (F41).
    """
    every = all_tokens(command)
    if every is None:
        return [UNREADABLE]
    found: list[str] = []
    for part in every:
        for segment in segments(part):
            argv = git_argv(segment)
            if argv is not None:
                found.extend(_commit_bypasses(argv))
                found.extend(_assignments_before_git(segment, argv))
    return found


def _assignments_before_git(segment: list[str], argv: list[str]) -> list[str]:
    """Environment assignments standing in front of `git` on a commit line.

    `git_argv` returns the command from `git` onward, so everything to its left
    was dropped — and that is where a hook is turned off without a flag:
    `SECREV_REVIEW_DISABLED=1 git commit -m x` skips the reviewer, and
    `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath
    GIT_CONFIG_VALUE_0=/dev/null git commit -m x` skips every hook. Both printed
    the staged list with no notice, measured by review (M7 item 24, F88), and the
    first is the escape hatch this hook's own refusal message recommends — so the
    record was silent about precisely the bypass the harness advertises.

    **Every assignment is reported, not a list of names.** Naming
    `SECREV_REVIEW_DISABLED` and the `GIT_CONFIG_*` family would be a denylist
    over variables, which the next variable walks past; `bash_guard.py`'s own
    header calls that polarity the thing this project exists to argue against. The
    notice says an assignment was there, which is a fact, and leaves what it means
    to the reader — a record that reports more than it can interpret is honest,
    while one that interprets only what it can name is silent in the cases nobody
    thought of.
    """
    if not (argv[1] == "commit" or (argv[1].startswith("-") and "commit" in argv)):
        return []
    found: list[str] = []
    for arg in segment:
        if arg.rsplit("/", 1)[-1] == "git":
            break
        name, sep, _ = arg.partition("=")
        if sep and name and (name[0].isalpha() or name[0] == "_"):
            if all(char.isalnum() or char == "_" for char in name):
                found.append(f"{name}={ASSIGNMENT_SUFFIX}")
    return found


def review(root: Path, command: str = "") -> str:
    git = shutil.which("git")
    if git is None:
        raise RuntimeError("no git on PATH")

    # Read the configuration once: three `git diff` calls do not need three
    # listings, and one answer for all three cannot disagree with itself.
    blanking = _blanked(git, root)
    staged = _entries(_git(git, root, blanking, "--cached", "--name-status", "-z"))
    # A changed mode on an existing file, and a new file created executable.
    # The first draft looked only for "mode change", and its own test showed
    # that a new file staged with the executable bit reports as
    # `create mode 100755` instead — just as invisible to every guard, which
    # read content and never modes.
    modes = [
        line.strip()
        for line in _git(git, root, blanking, "--cached", "--summary").splitlines()
        if "mode change" in line or ("create mode" in line and "100755" in line)
    ]
    unstaged = _entries(_git(git, root, blanking, "--name-status", "-z"))

    lines = [
        "Commit checkpoint. Staging no longer needs your hand (owner decision,",
        "2026-09-22), so this is where you see what the commit records.",
        "",
    ]
    if staged:
        lines.append(f"Staged — recorded by this commit ({len(staged)}):")
        lines.extend(_line(status, path) for status, path in staged)
    else:
        lines.append("Nothing is staged.")

    protected = [path for _, path in staged if mentions_protected(path)]
    if protected:
        lines += ["", f"{len(protected)} protected path(s) staged: {', '.join(protected)}"]
    if modes:
        lines += ["", "Executable bits staged (no guard reads modes):"]
        lines.extend(f"  {mode}" for mode in modes)
    if unstaged:
        lines += ["", "Modified but not staged — recorded only with -a or a pathspec:"]
        lines.extend(_line(status, path) for status, path in unstaged)
    skipped = bypasses_hooks(command)
    if skipped == [UNREADABLE]:
        lines += [
            "",
            "This command line could not be read, so whether it skips the hooks is",
            "unknown — not known to be clean. If it carries --no-verify or -n, neither",
            "the fast gate nor pr-reviewer sees this commit.",
        ]
    elif skipped:
        # **Two notices, because one of them was false for half of what it
        # covered.** The F88 fix reported every assignment in front of `git`
        # through the sentence below, so `GIT_AUTHOR_DATE=… git commit` was
        # announced as skipping every check while both hooks still run, and even
        # `SECREV_REVIEW_DISABLED=1` was overstated — `pre-commit` still runs
        # `check.sh --fast` and only the reviewer is skipped. The docstring said
        # the notice states that an assignment was there "and leaves what it means
        # to the reader"; the printed text did not (M7 item 24, F90). A record
        # that overstates is the same defect as one that understates, in the
        # direction that teaches a reader to discount it (H-9), and the record
        # only has value while every line of it is true.
        flags = [item for item in skipped if not item.endswith(ASSIGNMENT_SUFFIX)]
        assigned = [item for item in skipped if item.endswith(ASSIGNMENT_SUFFIX)]
        if flags:
            lines += [
                "",
                f"{' and '.join(flags)}: .githooks/pre-commit does not run, so neither the",
                "fast gate (format, lint, types, self-application, secrets, licences) nor",
                "pr-reviewer sees this commit. Permitted; recorded so it is not invisible.",
            ]
        if assigned:
            names = " and ".join(item.removesuffix(ASSIGNMENT_SUFFIX) for item in assigned)
            lines += [
                "",
                f"{names} set in front of git. What an assignment does is not read here:",
                "SECREV_REVIEW_DISABLED skips pr-reviewer and leaves the fast gate,",
                "GIT_CONFIG_* can redirect core.hooksPath and skip both, and most are",
                "harmless. Recorded because a hook turned off this way carries no flag.",
            ]
    return "\n".join(lines) + "\n"


def main() -> int:
    command = sys.stdin.read()
    if not is_commit(command):
        return 0
    root = Path.cwd()
    try:
        sys.stdout.write(review(root, command))
    except (OSError, RuntimeError) as exc:
        sys.stderr.write(
            f"commit-review: cannot read the index ({exc}) — refusing rather than "
            "approving a commit whose contents cannot be shown (H-9).\n"
        )
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
