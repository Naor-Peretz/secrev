"""What a commit is about to record, printed where the owner will see it.

Until 2026-12-26 that was "put in front of the owner at approval", because this
asked. It reports now, by owner decision, so the record is available rather than
unavoidable — the distinction this module's whole subject turns on, and the line
was still the old one for two days after the change.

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
index cannot be read (H-9): a record that cannot show what it reports on must
refuse rather than wave the commit through with an empty list. **That refusal is
the one thing here that still gates**, and it survived the conversion for the
reason H-9 gives: "I could not look" and "I looked and it is fine" are different
states whether or not anyone is asked to answer.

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
#: The commands the guard classifies as reads, borrowed rather than restated so
#: the two cannot come to disagree about what a read is (H-7 in the small).
READ_COMMANDS = frozenset(_guard.READ_FLAGS)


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
    """One git call, argument list only. Raises on failure so the caller can
    refuse — an unreadable index is not an empty one.

    The subcommand is the caller's first argument and was hardcoded to `diff`
    until the cache notice needed `write-tree` and `rev-parse`. The disarming
    above does not change with the subcommand, and `GIT_DISARMED`'s own comment
    states the one thing it does not cover: a call that generates a patch needs
    git's `--no-ext-diff` and `--no-textconv`, which no caller here asks for.
    """
    proc = subprocess.run(  # noqa: S603 - fixed argv, no shell
        [git, *GIT_DISARMED, *args],
        capture_output=True,
        text=True,
        cwd=root,
        env={**os.environ, **blanking},
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git {' '.join(args)} failed")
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
#: Marks a cached verdict the hook will not reuse, so the notice for it can say
#: something different. It said "no usable round — the hook will review it again"
#: and then, unconditionally, "committing it makes no model call", which is the
#: opposite (the reviewer's F3). Two states, two texts.
UNUSABLE_ROUND = "unusable: "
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


#: The options of `git commit` known to record the index exactly as it stands,
#: each mapped to whether the token after it is that option's value rather than a
#: pathspec. Anything absent from this table makes the answer "the tree may
#: change", **including an option git may add later and including an
#: abbreviation**: `--al` is not `--all` to this table, and is not read as safe
#: either.
#:
#: **It was a denylist for one round and the reviewer took it apart** (F10): an
#: unrecognised option fell through to `continue`, so `git commit -p`, `--patch`,
#: `--interactive` and `--al` were all called stable while the docstring claimed
#: the opposite polarity. That is P3 — this project's founding finding was a
#: denylist bypass — in a function whose own text said it was an allowlist.
COMMIT_SAFE_FLAGS = {
    "--message": True,
    "--file": True,
    "--author": True,
    "--date": True,
    "--template": True,
    "--reuse-message": True,
    "--reedit-message": True,
    "--fixup": True,
    "--squash": True,
    "--trailer": True,
    "--cleanup": True,
    # `--gpg-sign` and `--untracked-files` take an *optional* value, which git
    # accepts only attached. A separate token after either is a pathspec, so they
    # map to False: `git commit -S f -m x` commits `f`.
    "--gpg-sign": False,
    "--no-gpg-sign": False,
    "--untracked-files": False,
    "--amend": False,
    "--no-verify": False,
    "--no-post-rewrite": False,
    "--allow-empty": False,
    "--allow-empty-message": False,
    "--reset-author": False,
    "--signoff": False,
    "--no-signoff": False,
    "--edit": False,
    "--no-edit": False,
    "--quiet": False,
    "--verbose": False,
    "--dry-run": False,
    "--status": False,
    "--no-status": False,
    "--short": False,
    "--long": False,
    "--porcelain": False,
    "--null": False,
}
#: Short options that keep the index.
COMMIT_SAFE_CHARS = "mFCctSunqvse"
#: Of those, the ones whose value may stand in the next token. Deliberately NOT
#: `COMMIT_VALUE_CHARS`, which includes `S` and `u`: both take an attached value
#: only, so reusing that set would skip the `f` in `git commit -S f -m x` — which
#: is a pathspec, and is half of what F10 was about. The other set answers a
#: different question (where does a cluster stop carrying `-n`) and sharing it
#: here would be two meanings on one name.
COMMIT_SEPARATE_VALUE_CHARS = "mFCct"


def tree_may_change(command: str) -> bool:
    """Can the tree this line commits differ from the index as it stands now?

    The cache notice below hashes the index *before* the command runs, so it
    answers about the wrong tree whenever the line stages first. `git add f && git
    commit -m x`, `git commit -am x` and `git commit -m x path` all commit a tree
    this process cannot see, and the notice then says nothing at all while the
    reviewer goes on to serve a cached verdict for the real tree. Found by the
    reviewer on this commit (F4), which also caught the docstring claiming that
    no notice means the reviewer will run.

    Polarity: this recognises the **safe** shape and calls everything else a
    change (P3). The safe shape is a `commit` in the line's **first** segment,
    standing first in it, carrying only options from `COMMIT_SAFE_FLAGS` or
    `COMMIT_SAFE_CHARS`, and no pathspec.

    **Position, not kind, is what decides about the rest of the line**, and
    getting that wrong went both ways for a round. `cd ../other && git commit`
    and `export GIT_INDEX_FILE=…; git commit` read as stable although they
    commit an index this process never hashed, while `git commit -m x && git
    status` and `git commit -m x 2>&1 | tail -5` read as unknown although
    nothing after a commit can change what it recorded (the reviewer's F14 and
    F15). Both are measured. So: anything *before* the commit makes the answer
    unknown, whatever it is — an arbitrary program's effect on the index cannot
    be read from its name — a second commit anywhere on the line makes it
    unknown, a second commit anywhere makes it unknown, and so does a
    substitution body holding anything but a read, since the body runs first. A
    body of **reads** is stable, which is the whole point of the allowlist and is
    how `$(git log -1 --format=%s)` keeps working; this paragraph said a git
    command in a body was always unknown while the code and the harness both said
    otherwise (the reviewer's F38, round 9).

    KNOWN LIMITS, now four, because this answers a notice and not a refusal —
    being wrong costs a silent line and never a permitted write, and the hook
    prints its own line when it serves from cache:

    - A trailing all-digit token is dropped rather than read as a pathspec,
      because `2>&1` leaves the `2` in the commit's own segment and a pathspec
      that is a bare integer is not a thing sessions write. Calling `2>&1` a
      pathspec made the notice false on a line sessions write constantly, which
      is the reading a reader learns to skip (H-9).
    - **Arguments after a redirect target are missed**: `git commit > /tmp/o -am
      x` puts the `-am x` in a later segment, so this reads the commit as bare
      and calls it stable (the reviewer's F19). Closing it needs to know *which
      operator* ended each segment, and `segments()` drops operators by design —
      the fix belongs beside that function in `bash_guard.py`, where one
      definition can serve both, rather than as a second lexer here. Recorded in
      `TASKS_M7.md` item 34, the open box, with the detail under F19 in
      `REVIEW_LOG_M7.md`, "Ledger item 25" — whose ledger entry is ticked, so it
      records the finding and does not hold it.
    - **A heredoc body reads as unknown**, because the lexer splits the message
      text into segments and `_is_a_read` then tests the message's own words as
      command names. The body of this function says why that is stated rather
      than fixed.
    - **A flag's value is not distinguished from a command name** inside a body:
      the read allowlist tests the first word of each segment, so a body is
      judged by what it looks like rather than by what the shell will run. This
      is the same class as the heredoc and bounded the same way — a notice, never
      a permitted write.
    """
    every = all_tokens(command)
    if every is None:
        return True  # unreadable is not known-stable
    answer: bool | None = None
    commits = 0
    # `all_tokens` lists the outer command first and each substitution body after
    # it, so anything found past the first part runs inside a substitution — which
    # the shell evaluates *before* the commit (F19).
    #
    # **And a body's commands are allowlisted, not tested for being git.** The
    # first version refused only a `git` call inside a body, so `git commit -m
    # "$(make stage)"`, `$(sh stage.sh)` and a backticked `python3 stage.py` all
    # read as stable while the docstring said any preceding command made the
    # answer unknown "whatever it is" — the class was stated and the instance was
    # implemented (the reviewer's F28, round 7). A body of reads is still stable,
    # which keeps `$(git log -1 --format=%s)` working: that is how a message gets
    # written from the last commit.
    #
    # **A heredoc body is not, and the sentence above claimed it was for a round.**
    # `$(cat <<'E' … E)` lexes into segments holding the *message text*, so
    # `_is_a_read` tests the words of the message as command names and the answer
    # is "unknown" every time (the reviewer's F33, round 8). Stated rather than
    # fixed, because placing a heredoc body needs more of a shell than this pass
    # models — `bash_guard.py` says the same about its own — and being wrong here
    # costs a notice that says "unknown" when it could have said "served from
    # cache", never a permitted write. This repository passes messages with
    # `-F <file>`, which this reads correctly.
    #
    # **Process substitution is a third limit**: `git commit -F <(make stage)`
    # reads as stable, because `<(` is not a substitution `all_tokens` collects
    # (the reviewer's F35). Refused rather than left, since unlike the two above
    # it is a *program the shell runs* before the commit, which is exactly what
    # the first branch below is for.
    if "<(" in command or ">(" in command:
        return True
    for index, part in enumerate(every):
        if index and not all(_is_a_read(segment) for segment in segments(part)):
            return True
        for position, segment in enumerate(segments(part)):
            argv = git_argv(segment)
            if argv is None:
                continue
            keeps = _commit_keeps_the_index(argv)
            if keeps is None:
                continue  # another subcommand; position decides at the commit
            if index > 0:
                return True  # the commit itself inside a substitution body
            commits += 1
            if commits == 1:
                # `git_argv` returns the command from `git` onward, so a shorter
                # answer than the segment means something stood in front of it.
                answer = position == 0 and index == 0 and len(argv) == len(segment) and keeps
    # One check for "more than one commit", not two. An early return beside this
    # line was redundant — a second commit is never in the first position, so the
    # count refused it either way — and a mutation deleting that return added no
    # failure, which reads exactly like an assertion pinning nothing.
    if commits != 1 or answer is None:
        return True  # none found on a line `is_commit` called one, or several
    return not answer


def _is_a_read(segment: list[str]) -> bool:
    """Whether one command is in the guard's read-only set.

    `READ_FLAGS` keys a git read by two words — `git log`, `git diff` — so the
    pair is tried before the bare name. Keying only the name refused `git commit
    -m "$(git log -1 --format=%s)"`, which is how a message gets written from the
    last commit, and a notice that is wrong about the ordinary case is one a
    reader stops believing (H-9).

    The flags are deliberately *not* checked, and that is the limit: `git log
    --output=f` writes a file, so a body carrying it reads as stable here. The
    flag tables live in `bash_guard`, which refuses that line outright before
    this hook ever sees it, and duplicating them is how two readings of one word
    come to disagree. Being wrong here costs a notice, never a permitted write.
    """
    if not segment:
        return True
    name = segment[0].rsplit("/", 1)[-1]
    if name == "git" and len(segment) > 1:
        return f"git {segment[1]}" in READ_COMMANDS
    return name in READ_COMMANDS


def _commit_keeps_the_index(argv: list[str]) -> bool | None:
    """True when this one `git commit` records the index exactly as it stands.

    `None` means this git command is not a commit at all, which the caller needs
    to tell apart from "a commit that moves the index": a `git add` beside a
    commit matters because of where it sits, not because of what it is.
    """
    subcommand = None
    before_it = False
    for index, arg in enumerate(argv[1:], start=1):
        if arg.startswith("-"):
            before_it = True
            continue
        subcommand = index
        break
    if subcommand is None or argv[subcommand] != "commit":
        return None
    if before_it:
        # Nothing between `git` and `commit` is read as safe: `-C`, `--git-dir`
        # and `--work-tree` each point the command somewhere else, and `-c` can
        # set anything at all. Still a commit, so the answer is False, not None.
        return False
    rest = argv[subcommand + 1 :]

    # A redirect leaves its file descriptor behind as a bare token in this
    # segment: `2>&1` lexes to `2`, `>&`, `1`, so the `2` lands after `x`. See
    # `tree_may_change`'s KNOWN LIMIT for why it is dropped rather than read as
    # a pathspec.
    while rest and rest[-1].isascii() and rest[-1].isdigit():
        rest = rest[:-1]

    skip_value = False
    for arg in rest:
        if skip_value:
            skip_value = False
            continue
        if arg == "--":
            return False  # everything after is a pathspec
        if arg.startswith("--"):
            name, sep, _ = arg.partition("=")
            if name not in COMMIT_SAFE_FLAGS:
                return False
            skip_value = COMMIT_SAFE_FLAGS[name] and not sep
            continue
        if arg.startswith("-") and len(arg) > 1:
            for position, char in enumerate(arg[1:], start=1):
                if char not in COMMIT_SAFE_CHARS:
                    return False
                if char in COMMIT_SEPARATE_VALUE_CHARS:
                    # The rest of the token is that option's value when there is
                    # a rest; otherwise the value is the next token. Skipping
                    # that mattered here and does not in `_commit_bypasses`,
                    # which only looks for `n`: reading `x` in `-m x` as a
                    # pathspec called every ordinary commit a tree change, and
                    # the gate caught it on the first run.
                    skip_value = position == len(arg) - 1
                    break
                if char in "Su":
                    break  # an attached value, so the token ends here either way
            continue
        return False  # a bare word after `commit`, or a lone `-`, is a pathspec
    return True


def cached_verdict(git: str, root: Path, blanking: dict[str, str]) -> str | None:
    """Describe the cached pr-reviewer verdict this tree would be served, if any.

    `None` means there is no cached verdict **for the tree the index holds right
    now**; `UNREADABLE` means this could not be determined, which is not the same
    as "it will run" (H-1). Anything else is a one-line description for the
    record. It said "`None` means the reviewer will run" and that was false for
    any line which stages before committing — see `tree_may_change`, which is why
    the caller asks that first and prints "unknown" rather than this answer.

    **Why it is in the record at all.** `pr_review.sh` caches its verdict under
    `.git/pr-reviewer/<tree>.md`, and a commit served from that cache makes no
    model call — so a tree whose verdict was obtained once, or placed there, is
    committed without a review and nothing said so. `--no-verify` is reported
    here; this was not, and it is the quieter of the two. The hook's own fix
    recomputes the decision from the cached output instead of reading a stored
    exit code, which stops the one-byte forgery and not a forged output; the
    record is what covers the rest (owner decision, 2026-12-28, M7 item 25 F93).

    **`git write-tree` stores a tree object in the object database**, and it is
    stated rather than hidden. It said "this is the one call in this hook that
    writes", which the reviewer doubted and measuring settled: `git diff
    --name-status` rewrites `.git/index` when a tracked file's timestamps are
    stale, so that claim was false before this call existed (F8). The object this
    one writes is the one the commit a second later writes anyway, and it creates
    no ref. `GIT_OPTIONAL_LOCKS=0` was tried for the diff and measured not to
    prevent the refresh, so it is not set here: a flag that does not do what its
    presence would imply is worse than the sentence it was meant to fix.

    It has to be this call and not a listing of the cache directory, because the
    cache is keyed by that exact hash and a notice that fires for any stale
    verdict would be false most of the time (H-9).
    """
    try:
        tree = _git(git, root, blanking, "write-tree").strip()
        gitdir = _git(git, root, blanking, "rev-parse", "--absolute-git-dir").strip()
    except (OSError, RuntimeError):
        return UNREADABLE
    if not tree or not gitdir:
        return UNREADABLE
    cached = Path(gitdir) / "pr-reviewer" / f"{tree}.md"
    # Non-empty, exactly as the hook tests it: an empty stored output is rejected
    # there and reviewed again, and announcing it as served was this notice
    # describing a path the hook does not take (the reviewer's F3, second half).
    if not cached.is_file() or cached.stat().st_size == 0:
        return None
    # **The round file's content is planted data and reaches the record**, so it
    # is accepted only as ASCII digits: any other text would print whatever lines
    # it liked inside the notice, and invalid UTF-8 raised `UnicodeDecodeError`
    # past `except OSError` and out of `main`, which `commit-review.sh` turns
    # into exit 2 with a traceback instead of a refusal (the reviewer's F6).
    try:
        round_text = cached.with_suffix(".md.round").read_text(encoding="utf-8").strip()
    except (OSError, UnicodeDecodeError):
        round_text = ""
    if not round_text.isascii() or not round_text.isdigit():
        round_text = ""
    where = f"{cached.parent.name}/{cached.name}"
    if round_text:
        return f"{where} (round {round_text})"
    return f"{UNUSABLE_ROUND}{where}"


def review(root: Path, command: str = "") -> str:
    git = shutil.which("git")
    if git is None:
        raise RuntimeError("no git on PATH")

    # Read the configuration once: three `git diff` calls do not need three
    # listings, and one answer for all three cannot disagree with itself.
    blanking = _blanked(git, root)
    staged = _entries(_git(git, root, blanking, "diff", "--cached", "--name-status", "-z"))
    # A changed mode on an existing file, and a new file created executable.
    # The first draft looked only for "mode change", and its own test showed
    # that a new file staged with the executable bit reports as
    # `create mode 100755` instead — just as invisible to every guard, which
    # read content and never modes.
    modes = [
        line.strip()
        for line in _git(git, root, blanking, "diff", "--cached", "--summary").splitlines()
        if "mode change" in line or ("create mode" in line and "100755" in line)
    ]
    unstaged = _entries(_git(git, root, blanking, "diff", "--name-status", "-z"))

    lines = [
        "Commit record. Staging no longer needs your hand (owner decision,",
        "2026-09-22), so this is where the commit's contents are printed. Nothing",
        "stops here for an answer (owner decision, 2026-12-26).",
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
    # Three answers, not two, because this hook runs before the command does and
    # a line that stages first commits a tree it cannot hash (F4). "Unknown" is
    # the honest third, and collapsing it into the silent case is the H-1 shape
    # this whole notice exists to avoid.
    if tree_may_change(command):
        lines += [
            "",
            "This line can change the index before it commits — it stages, carries -a or",
            "a pathspec, points git at another index or tree, or runs or sets something",
            "ahead of the commit — so the tree it records is not the one this check can",
            "hash. Whether pr-reviewer answers it from cache is unknown; the hook says so",
            "itself when it serves one.",
        ]
    else:
        cached = cached_verdict(git, root, blanking)
        if cached == UNREADABLE:
            lines += [
                "",
                "Whether pr-reviewer would answer this commit from its cache could not be",
                "read, so it is unknown — not known to be a fresh review.",
            ]
        elif cached is not None and cached.startswith(UNUSABLE_ROUND):
            lines += [
                "",
                "pr-reviewer has a cached verdict for this exact tree that it will not",
                f"reuse: {cached.removeprefix(UNUSABLE_ROUND)} records no usable round, so R2 and R3",
                "cannot be re-applied. It reviews the commit again. A stored refusal there",
                "still refuses even if no fresh verdict arrives.",
            ]
        elif cached is not None:
            lines += [
                "",
                f"pr-reviewer has a cached verdict for this exact tree: {cached}.",
                "If that stored output still computes to a verdict, committing makes no",
                "model call: the decision is recomputed from it rather than re-reviewed. If",
                "it no longer does, the hook reviews again and says so. Recorded either",
                "way, so that a commit nobody reviewed is not indistinguishable from one",
                "that was.",
            ]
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
