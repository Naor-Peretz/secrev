#!/usr/bin/env python3
"""Decide whether a Bash command may touch a protected path. Allowlist only.

BRIEF_M0.md §1: guards hook Write|Edit|MultiEdit, so a write performed through
Bash -- heredoc, `tee`, `sed -i`, `>` -- bypasses every one of them while the
harness still reports green. This closes that path.

STACK.md §8 H-2 fixes the polarity: permit a known-safe set and refuse
everything else. Do not enumerate write verbs. `tee`, heredocs, `sed -i`, `>`,
`>>`, `cp`, `mv`, `install`, `python3 -c` and `dd` are not a closeable list,
and adding another verb to a block list is the signal that the polarity is
wrong. This project's founding finding was a denylist bypass (P3); reproducing
that shape in the harness guarding the project would be hard to defend.

The same inversion is applied twice more, and both times it removes a special
case rather than adding one:

  Syntax.  Redirection is how an allowlisted command performs a write:
  `cat > src/secrev/cli.py <<'EOF'` runs `cat`, which is read-only, and writes
  the file anyway. Enumerating redirect operators repeats the mistake one level
  down -- miss `>|` and the write goes through. So the *separators* are
  allowlisted (`&&`, `||`, `;`, `|`) and every other punctuation token near a
  protected path is a refusal.

  Base directory.  `cd src/secrev && sed -i ...` moves the resolution base so a
  later relative path names a protected file without spelling it. There is no
  `cd` rule here: `cd` is not read-only, so the command allowlist already
  refuses it -- and so, for the same reason and with no further code, do
  `pushd`, `git -C`, `env -C`, `make -C` and `find -execdir`.

Exit: 0 permit - 2 refuse. A command that cannot be parsed is refused, because
a guard that could not read its input has not concluded the write is safe
(H-1).

KNOWN LIMIT, recorded rather than papered over. The trigger below asks whether
a command *mentions* a protected path, which is a test over path spellings, and
spellings do not close: `$HOME/secrev/src/secrev/cli.py`, `./sr*/secrev/*.py`,
`$P/cli.py` and `tar -x` all evade it. The verb polarity is right; the path
polarity is inherited from H-2's own wording and is the subject of open
question 8 in .claude/TASKS_M0.md (item 5 of its "Raised" list). Fixing it means making the trigger "the
command is read-only" rather than "the command mentions a protected path",
which refuses `uv sync`, `pytest` and `git commit` and needs its own allowlist.
That is a decision for a human, not something to settle inside this file.

Since M4 one command already works the inverted way: `_staging_refusal`
decides on what a `git add` *is*, wherever it sits and whether or not a
protected path is named. It is the prototype that question now has, and the
single-character evasions it records (`s?c/…`, `sr[c]/…`) are the reason it
stays open.

That prototype has its own KNOWN LIMIT, found in review and recorded rather
than claimed closed: it identifies the subcommand by the token after `git`,
and git itself resolves names this file cannot see. `git ad -f .env` runs `add`
when `help.autocorrect` is set; `git a -f .env` runs it through a configured
alias; and `git -c alias.a=add a -f .env` defines the alias inline, where the
`add` sits inside another token and the option-before-subcommand check, which
looks for `add` exactly, passes it. None is auto-approved — `Bash(git add:*)`
matches none of them — so each reaches an approval dialog, and the commit
checkpoint shows what was staged whatever did the staging. Closing it here
would mean predicting git's own name resolution from shell text.
"""

from __future__ import annotations

import re
import shlex
import sys

# The only two values PreToolUse gives meaning to (STACK.md §8 H-9). Named
# because a guard that answers outside the protocol's vocabulary has not
# answered — this milestone found three doing exactly that.
PERMIT = 0
REFUSE = 2

# STACK.md §8 H-4. Note H-5 and every existing hook say `src/secrev/`; H-4 says
# `src/`. Taking the broader one -- STACK.md wins on mechanism -- and the
# divergence is open question 5.
#
# `.claude` is here, and since M4's fifth review it is in lib/paths.sh too.
# The asymmetry is in the *answer*, not in which file knows the name: a `sed
# -i` on this file is refused, because a shell write removed the control with
# nothing objecting; a `Write` to it is asked about and never blocked, because
# the session that finds a guard broken has to be able to repair it. Repair
# stays possible and stays visible.
#
# This comment said `.claude` was "deliberately NOT in lib/paths.sh" for four
# milestones, and the second half of that sentence — "and stays visible" — was
# true of nothing: `scope-guard.sh` consults `is_scoped_path`, so leaving the
# name out meant no Write or Edit to any guard was ever remarked on, and the
# only look came at commit, after the session had already run with the changed
# guard.
#
# Nothing guarded the harness until now, and no component was defective on its
# own -- the guards covered the tool, and the tool's guards were not covered.
# That is composition risk in the sense of FR-0.8, found in the reviewer
# rather than in something reviewed.
# `surfaces` joined in M2 (TASKS_M2.md C-1): the surface kinds are tool input
# exactly as the catalog is, and they decide which entry points enter the
# ledger at all. Protected in the change that created the directory.
# `tests/golden` joined in M3 and is the only two-segment entry, deliberately.
# The question-id pin lives there as data rather than in Python, because AC-4
# requires a new archetype to cost no script change — and a pin editable without
# review is protection one step away from what it protects. Two segments because
# a bare `golden` would protect any directory of that name anywhere, and the
# over-match this file already carries for one-word names is not worth widening
# when the real path is known.
# `structure` joined in M4 on exactly the argument `surfaces` joined on, and in
# the change that created the directory rather than after it. The structural
# rules are tool input like the catalog and the kinds: the parameters in
# `_structure.yaml` decide which calls count as sinks and which functions count
# as validating, so an unreviewed edit there is a structural check that silently
# stops firing while every run still reports success. The owner placed the file
# in a directory of its own (BRIEF_M4.md §6 Q1) rather than under patterns/,
# which is what makes a separate entry here necessary at all.
# `skills/security-review` joined in M6, in the change that created the
# directory, and is the second two-segment entry. The procedure is tool input in
# the sense that matters most: `SKILL.md` carries the phase order and the Phase 2
# gate, so an unreviewed edit removes a check from every later review while every
# run still reports success — H-4's argument one level above the data it already
# makes it about. Two segments because a bare `skills` would match
# `tests/fixtures/skills/quiet/SKILL.md`, and the real path is known; this is
# `tests/golden`'s reasoning, not a new one. The directory rather than the file,
# so M9's templates and references land inside something already protected.
PROTECTED = (
    "src",
    "patterns",
    "surfaces",
    "structure",
    "scripts",
    "threat-models",
    "tests/golden",
    "skills/security-review",
    r"\.claude",
)

# The set as a reader sees it, derived rather than restated. The refusal message
# below used to spell the list out and had already drifted — it omitted
# `threat-models/` from the moment that directory was protected, so the guard
# refused a path its own explanation said was not covered. H-7's argument, in
# the smallest possible form: one definition, and the prose reads from it.
PROTECTED_DISPLAY = ", ".join(name.replace("\\", "") + "/" for name in PROTECTED)
# The boundary is "not a path-name character" rather than "/ or start", so a
# path inside a quoted argument still counts: shlex strips the quotes and
# leaves `open('scripts/check.sh'` as one token. This widens the trigger; it
# does not close it. See the KNOWN LIMIT above.
PROTECTED_RE = re.compile(r"(?:^|[^\w.-])(" + "|".join(PROTECTED) + r")(?:/|$)")

# Read-only commands. `find` is deliberately absent, and **the reason it is
# absent changed on 2026-12-15**: it used to be that admitting it "minus -delete
# and -exec" would be a denylist over flags, and READ_FLAGS below is the
# allowlist that objection asked for, so that argument no longer keeps it out
# (H-9). What keeps it out now is narrower and still true — `-exec` runs a
# program, so `find` is read-only only in the sense `rg --pre` turned out to be,
# and nothing in this project's workflow needs it. Open question 3.
READ_ONLY = frozenset({"cat", "grep", "egrep", "fgrep", "head", "tail", "wc", "ls", "rg"})

# `git` is not the unit of trust; these five subcommands are.
READ_ONLY_GIT = frozenset({"diff", "log", "show", "status", "blame"})

# **Every command in READ_ONLY is read-only because of what it *is* — and that
# was false of four of them.** An external review of PR #39 found it, and it was
# measured against the live `evaluate` on 2026-12-15: six spellings permitted,
# `git diff --output=src/secrev/x.py` and `rg --pre ./evil.sh x
# src/secrev/cli.py` among them. `git diff`, `git log` and `git show` all take
# `--output=<path>` and write it — truncating whatever was there, verified in a
# throwaway repository — and `rg` takes `--pre <cmd>` and `--pre-glob`, which run
# the program named, on every file matched.
#
# The sharpest spelling needs no operator and raises no dialog:
# `git log --output=.claude/hooks/bash_guard.py` overwrites this file, because
# `Bash(git log:*)` is in settings.json's `allow` and the `ask` rules on
# `.claude/hooks/**` name Write, Edit and MultiEdit and never Bash. One command,
# H-2, H-3 and H-4 defeated together. It is worse than the KNOWN LIMIT above,
# which is about a glob or a variable defeating a test over spellings: here the
# spelling is in plain sight and the category is simply wrong.
#
# So the flags are enumerated, exactly as STAGE_FLAGS enumerates staging's.
# Refusing `--output` and `--pre` by name was the cheaper repair and is the
# polarity this file exists to refuse (P3) — `find` sits outside READ_ONLY on
# that same argument. A command with no entry in this table is refused rather
# than trusted (H-1): a name added to READ_ONLY arrives with its flags, or it
# does not arrive.
#
# **Checked on every read-only command, whether or not a protected path is
# named** — STAGE_FLAGS' own argument arriving a second time. `git log
# --output=$HOME/.ssh/authorized_keys` mentions nothing protected, so a check
# confined to the protected branch would have closed the demonstrated spelling
# and left the class open.
_CAT_FLAGS = frozenset(
    {
        "-n", "-b", "-s", "-E", "-T", "-v", "-A", "-e", "-t",
        "--number", "--number-nonblank", "--squeeze-blank", "--show-all",
        "--show-ends", "--show-tabs", "--show-nonprinting",
    }
)  # fmt: skip

_GREP_FLAGS = frozenset(
    {
        "-n", "-H", "-h", "-i", "-v", "-c", "-l", "-L", "-o", "-q", "-r", "-R",
        "-E", "-F", "-G", "-P", "-w", "-x", "-s", "-a", "-z", "-Z", "-e", "-f",
        "-m", "-A", "-B", "-C", "-b", "-d", "-D", "-I", "-U", "-y",
        "--line-number", "--no-filename", "--with-filename", "--ignore-case",
        "--invert-match", "--count", "--files-with-matches",
        "--files-without-match", "--only-matching", "--quiet", "--silent",
        "--recursive", "--dereference-recursive", "--extended-regexp",
        "--fixed-strings", "--basic-regexp", "--perl-regexp", "--word-regexp",
        "--line-regexp", "--no-messages", "--text", "--null", "--null-data",
        "--regexp", "--file", "--max-count", "--after-context",
        "--before-context", "--context", "--byte-offset", "--binary-files",
        "--color", "--colour", "--include", "--exclude", "--exclude-dir",
        "--exclude-from", "--group-separator", "--no-group-separator",
        "--label", "--initial-tab", "--devices", "--directories", "--binary",
    }
)  # fmt: skip

_HEAD_TAIL_FLAGS = frozenset(
    {
        "-n", "-c", "-q", "-v", "-z",
        "--lines", "--bytes", "--quiet", "--silent", "--verbose",
        "--zero-terminated",
    }
)  # fmt: skip

_WC_FLAGS = frozenset(
    {
        "-l", "-w", "-c", "-m", "-L",
        "--lines", "--words", "--bytes", "--chars", "--max-line-length",
        "--files0-from",
    }
)  # fmt: skip

_LS_FLAGS = frozenset(
    {
        "-l", "-a", "-A", "-h", "-R", "-t", "-r", "-S", "-1", "-d", "-F", "-i",
        "-n", "-p", "-c", "-u", "-U", "-X", "-G", "-o", "-g", "-s", "-k", "-m",
        "-x", "-C", "-b", "-q", "-Q", "-N", "-v", "-Z", "-f",
        "--all", "--almost-all", "--human-readable", "--recursive",
        "--reverse", "--sort", "--time", "--time-style", "--color", "--colour",
        "--classify", "--directory", "--format", "--inode",
        "--numeric-uid-gid", "--indicator-style", "--literal", "--quote-name",
        "--size", "--group-directories-first", "--full-time", "--si",
        "--dereference", "--hide", "--ignore", "--width",
    }
)  # fmt: skip

# `--pre` and `--pre-glob` are the two absences this table exists for. So is
# `--hostname-bin`, which names a program `rg` runs for `--hyperlink-format`.
_RG_FLAGS = frozenset(
    {
        "-n", "-N", "-i", "-s", "-S", "-w", "-x", "-v", "-c", "-l", "-L", "-F",
        "-e", "-g", "-t", "-T", "-A", "-B", "-C", "-u", "-U", "-o", "-p", "-q",
        "-z", "-a", "-H", "-I", "-h", "-m", "-M", "-r", "-f", "-j", "-0", "-b",
        "-E", "-d",
        "--line-number", "--no-line-number", "--column", "--no-column",
        "--ignore-case", "--case-sensitive", "--smart-case", "--word-regexp",
        "--line-regexp", "--invert-match", "--count", "--count-matches",
        "--files-with-matches", "--files-without-match", "--files",
        "--fixed-strings", "--regexp", "--glob", "--iglob",
        "--glob-case-insensitive", "--type", "--type-not", "--type-add",
        "--type-list", "--after-context", "--before-context", "--context",
        "--context-separator", "--unrestricted", "--follow", "--only-matching",
        "--pretty", "--quiet", "--search-zip", "--text", "--with-filename",
        "--no-filename", "--no-ignore", "--no-ignore-vcs", "--no-ignore-dot",
        "--no-ignore-parent", "--no-ignore-global", "--hidden", "--max-count",
        "--max-filesize", "--max-depth", "--maxdepth", "--replace", "--color",
        "--colors", "--heading", "--no-heading", "--sort", "--sortr",
        "--stats", "--vimgrep", "--json", "--null", "--null-data",
        "--multiline", "--multiline-dotall", "--pcre2", "--engine",
        "--encoding", "--binary", "--byte-offset", "--crlf", "--mmap",
        "--no-mmap", "--one-file-system", "--path-separator", "--trim",
        "--ignore-file", "--ignore-file-case-insensitive",
        "--field-context-separator", "--field-match-separator",
        "--include-zero", "--no-require-git", "--no-unicode", "--passthru",
        "--block-buffered", "--line-buffered", "--no-messages", "--no-config",
        "--threads", "--dfa-size-limit", "--regex-size-limit",
        "--auto-hybrid-regex", "--line-terminator", "--no-context-separator",
    }
)  # fmt: skip

# One table for all five read-only subcommands rather than five: the union is
# what a reader has to check against anyway, and a flag `git log` does not know
# is git's own usage error rather than a write. `--output` is the absence this
# exists for; `--ext-diff` is a second, because it turns on an external diff
# driver, so `--no-ext-diff` is here and its opposite is not.
_GIT_READ_FLAGS = frozenset(
    {
        "-p", "-s", "-u", "-n", "-M", "-C", "-B", "-D", "-R", "-w", "-b", "-W",
        "-z", "-L", "-S", "-G", "-O", "-U", "-l", "-g", "-i", "-E", "-F", "-P",
        "-c", "-m", "-r", "-t", "-1", "-2", "-3", "-a", "-v",
        "--patch", "--no-patch", "--stat", "--numstat", "--shortstat",
        "--dirstat", "--summary", "--compact-summary", "--name-only",
        "--name-status", "--raw", "--oneline", "--graph", "--decorate",
        "--no-decorate", "--pretty", "--format", "--abbrev-commit",
        "--no-abbrev-commit", "--abbrev", "--color", "--no-color",
        "--color-words", "--word-diff", "--word-diff-regex", "--unified",
        "--function-context", "--src-prefix", "--dst-prefix", "--no-prefix",
        "--cached", "--staged", "--merge-base", "--no-index", "--reverse",
        "--follow", "--all", "--branches", "--tags", "--remotes",
        "--first-parent", "--merges", "--no-merges", "--min-parents",
        "--max-parents", "--since", "--until", "--after", "--before",
        "--author", "--committer", "--grep", "--grep-reflog", "--all-match",
        "--invert-grep", "--regexp-ignore-case", "--basic-regexp",
        "--extended-regexp", "--fixed-strings", "--perl-regexp",
        "--max-count", "--skip", "--date", "--date-order",
        "--author-date-order", "--topo-order", "--no-walk", "--do-walk",
        "--relative", "--no-relative", "--text", "--ignore-all-space",
        "--ignore-space-change", "--ignore-space-at-eol",
        "--ignore-blank-lines", "--ignore-cr-at-eol", "--find-renames",
        "--find-copies", "--find-copies-harder", "--no-renames",
        "--rename-empty", "--diff-filter", "--pickaxe-all", "--pickaxe-regex",
        "--diff-algorithm", "--anchored", "--exit-code", "--quiet",
        "--binary", "--full-index", "--histogram", "--patience", "--minimal",
        "--indent-heuristic", "--inter-hunk-context", "--line-prefix",
        "--output-indicator-new", "--output-indicator-old",
        "--output-indicator-context", "--porcelain", "--short", "--long",
        "--branch", "--show-stash", "--ahead-behind", "--untracked-files",
        "--ignored", "--ignore-submodules", "--submodule", "--stat-width",
        "--stat-name-width", "--stat-count", "--left-right", "--cherry-pick",
        "--cherry-mark", "--boundary", "--simplify-by-decoration",
        "--full-history", "--ancestry-path", "--children", "--parents",
        "--remove-empty", "--sparse", "--dense", "--walk-reflogs", "--reflog",
        "--single-worktree", "--show-signature", "--notes", "--no-notes",
        "--root", "--encoding", "--no-ext-diff", "--no-textconv",
        "--numbered", "--line-porcelain", "--incremental",
    }
)  # fmt: skip

READ_FLAGS: dict[str, frozenset[str]] = {
    "cat": _CAT_FLAGS,
    "grep": _GREP_FLAGS,
    "egrep": _GREP_FLAGS,
    "fgrep": _GREP_FLAGS,
    "head": _HEAD_TAIL_FLAGS,
    "tail": _HEAD_TAIL_FLAGS,
    "wc": _WC_FLAGS,
    "ls": _LS_FLAGS,
    "rg": _RG_FLAGS,
    "git diff": _GIT_READ_FLAGS,
    "git log": _GIT_READ_FLAGS,
    "git show": _GIT_READ_FLAGS,
    "git status": _GIT_READ_FLAGS,
    "git blame": _GIT_READ_FLAGS,
}

# **A short flag that takes a value may carry it attached, and then the rest of
# the token is the value and not more flags.** Round 2 of the review of PR #39
# found it on 2026-12-16: `flag_names` read every short token as a cluster, so
# `rg -g'*.py'` was parsed as `-g -* -. -p -y` and refused as `rg -*` — a flag
# that does not exist, which is H-9 in the message itself. Measured against the
# live `evaluate`, all five spellings the review listed were refused
# (`rg -g'*.py'`, `rg -tpy`, `git log -Sfoo`, `git log -G're'`,
# `git diff -O<file>`), and the probe found two more of the same class the review
# did not list: `tail -n+5` as `tail -+`, and `grep -f<file>` as `grep -p`.
# Repo-wide, since the check runs with or without a protected path.
#
# So this table names, per command, the short flags whose value may be attached.
# The scan stops at the first one it reaches — **after** testing it against the
# allowlist, so a value-taking flag that is not allowlisted is still refused and
# still named accurately. It cannot widen what writes: for a flag that genuinely
# takes a value, the characters after it are that value, and `rg -g--pre=x` asks
# for a glob named `--pre=x` rather than running anything. The risk runs the
# other way — declaring a flag value-taking when it is not would stop the scan
# early and skip the rest of a real cluster — so these are the flags each command
# documents as value-taking, and no more.
#
# `ls`'s three are value-taking and are deliberately **not** in `_LS_FLAGS`, so
# `ls -Ifoo` refuses naming `-I`: a read-only flag missing from an allowlist is
# the reviewer's own non-blocking class (git's `--check`, `--color-moved` and
# `--show-pulls` are the same), since the refusal names a flag that exists and
# the message stays true.
_GREP_VALUE_FLAGS = frozenset({"-e", "-f", "-m", "-A", "-B", "-C", "-d", "-D"})  # fmt: skip
_HEAD_TAIL_VALUE_FLAGS = frozenset({"-n", "-c"})
_LS_VALUE_FLAGS = frozenset({"-I", "-T", "-w"})
_RG_VALUE_FLAGS = frozenset(
    {
        "-A", "-B", "-C", "-E", "-M", "-T", "-e", "-f", "-g", "-j", "-m", "-r",
        "-t",
    }
)  # fmt: skip
_GIT_READ_VALUE_FLAGS = frozenset(
    {
        "-B", "-C", "-G", "-L", "-M", "-O", "-S", "-U", "-l", "-n",
    }
)  # fmt: skip

# Every key of READ_FLAGS appears here, `cat` and `wc` with an empty set because
# neither has a short flag that takes a value at all. An empty set and a missing
# key are different answers and the guard treats them as such: the first says
# nobody can attach a value, the second says nobody has looked, and a missing key
# reinstates the cluster bug for that one command in silence (H-1).
READ_VALUE_FLAGS: dict[str, frozenset[str]] = {
    "cat": frozenset(),
    "grep": _GREP_VALUE_FLAGS,
    "egrep": _GREP_VALUE_FLAGS,
    "fgrep": _GREP_VALUE_FLAGS,
    "head": _HEAD_TAIL_VALUE_FLAGS,
    "tail": _HEAD_TAIL_VALUE_FLAGS,
    "wc": frozenset(),
    "ls": _LS_VALUE_FLAGS,
    "rg": _RG_VALUE_FLAGS,
    "git diff": _GIT_READ_VALUE_FLAGS,
    "git log": _GIT_READ_VALUE_FLAGS,
    "git show": _GIT_READ_VALUE_FLAGS,
    "git status": _GIT_READ_VALUE_FLAGS,
    "git blame": _GIT_READ_VALUE_FLAGS,
}

# Staging, admitted by owner decision on 2026-09-22 — its own category, not an
# entry in READ_ONLY_GIT, because it is not read-only and a list whose name is
# false is how a later reader widens it by analogy.
#
# **What `git add` stages is whatever the session wrote — which the Write/Edit
# guards saw only if it arrived through Write or Edit.** The first version of
# this comment said the guards had "already seen" staged content, and a review
# disproved it with a test file that wrote into `threat-models/` under the
# auto-approved gate: `pytest` is code execution, `tests/` is not protected, and
# nothing on that path touched a guard. The owner's hand on staging had been the
# one control that would have noticed a protected file changed without a Write.
# It moved to commit — `commit-review.sh` puts the staged set, protected paths
# flagged, in front of the owner at the approval that is still asked every time.
# That hook is the replacement for the checkpoint this category removed, not an
# optional improvement to it.
#
# `git add` writes the index and never the working tree, which is the true part
# of the original claim and the reason staging needs no guard of its own on
# *content*. Every operator remains banned beside a protected path, so `git add
# src/x.py; rm -rf src` is still refused — the category is one command, not a
# chain that begins with one.
#
# Only `add` in the second position. `git -C <dir> add` is refused, because an
# option before the subcommand is how a git invocation stops meaning what its
# second token says.
STAGE_GIT = frozenset({"add"})

# The flags staging may carry — an allowlist, for the reason `find` is absent
# above: admitting `git add` "minus the dangerous flags" would be a denylist over
# flags. Everything the ordinary flow needs, and nothing else. The review named
# three that were admitted and should not be: `-f` stages a gitignored file,
# which is how `.env` and `notes/` leave the machine; `--chmod` changes a mode
# no guard reads; `--pathspec-from-file` stages paths that never appear in the
# command, so no test over the command's text can see what it touched.
#
# **Checked on every `git add`, protected path named or not**, and that is the
# half that makes the list mean anything. Two of the review's three examples —
# `git add -f .env` and `--pathspec-from-file=list` — name no protected path, so
# `evaluate` permitted them at its first line and never reached `is_stage`.
# Narrowing only the protected-path branch would have fixed the demonstrated
# case and left the class open.
STAGE_FLAGS = frozenset({"-A", "--all", "-u", "--update"})

# Interpreters permitted to *run* an existing script under a protected path,
# mapped to the extension they may run. Executing a script is not writing it,
# and the brief's allowlist has two categories where three are needed.
#
# `bash` is absent on purpose: STACK.md §1 is POSIX sh, and the execute
# category is not a place to quietly readmit it. The extension has to match,
# so `sh scripts/thing.py` is refused rather than guessed at. And no token
# after the interpreter may begin with `-`, which is the whole reason this is
# a shape and not a list of names: `python3 -c "open(…,'w')"` and `sh -c 'echo
# x > …'` are writes wearing an interpreter's name.
EXECUTE = {"sh": ".sh", "python3": ".py", "python": ".py"}

# An interpreter and the script it runs. Fewer tokens than this is an
# interactive interpreter, which is not "running an existing script".
INTERPRETER_AND_SCRIPT = 2

# `git` and its subcommand. Fewer tokens than this is a bare `git`.
COMMAND_AND_SUBCOMMAND = 2

# No shell operator may appear beside a protected path. Not `;`, `&&`, `||`,
# `|`, a redirect, a subshell or a substitution.
#
# An earlier design allowed `&& || ; |` as "safe separators" and checked each
# segment on its own. That is sound only while every command is classified by
# what it *is*; the execute category classifies by what it *runs*, and then
# `sh scripts/check.sh; cat > src/secrev/x.py` has an allowlisted first
# command and a chain that carries the write. Segment-checking does catch that
# one — because the second segment holds a redirect — but not
# `sh scripts/check.sh; rm -rf src/`, where nothing after the separator is
# punctuation at all. Banning the operators refuses both without depending on
# which of them happens to look dangerous.
#
# **One exception, added 2026-11-29: a pipeline whose every segment reads.**
# `cat src/x.py | grep foo` was refused until then, and the cost was not
# theoretical — reading protected files through pipelines is most of what a
# session does against this tree, and the refusal arrived several times an hour
# while nothing it prevented was ever attempted.
#
# It is sound for the reason the general ban is not. The argument above is that
# segment-checking holds "only while every command is classified by what it
# *is*; the execute category classifies by what it *runs*". So the exception
# admits exactly the category classified by what it is: every segment must be
# `is_read_only`, and `is_execute` and `is_stage` segments are not admitted at
# any position. A redirect, a `;`, an `&&`, a subshell or a substitution
# anywhere in the line disqualifies it — the only operator token permitted is a
# bare `|`, so `||` and `>` and `2>` each fall straight through to the ban.
# `tee` is not read-only, so `ls | tee src/x.py` is still refused.
#
# **This paragraph ended "and nothing in READ_ONLY can write without an operator
# this rule already rejects" until 2026-12-15, and that sentence was false the
# day it was written.** `git --output=` and `rg --pre` both do exactly that, with
# no operator at all — READ_FLAGS above carries the measurements. The claim is
# true again now, and only because of that table, so it is stated as a
# dependency rather than as a property of the set: a read-only command can write
# past this rule the moment one of them carries an unenumerated flag.
SUBSTITUTION = ("$(", "`", "${")

# shlex's default punctuation set. Any token made only of these is an operator.
OPERATOR_CHARS = "();<>|&"


def mentions_protected(token: str) -> bool:
    return bool(PROTECTED_RE.search(token))


def first_protected(tokens: list[str]) -> str | None:
    """The token that tripped the trigger, for the refusal message.

    Named in the message because the trigger is a test over spellings: a bare
    word equal to a protected name matches as surely as a path does, and two
    such words exist in this project's own vocabulary — the subcommand
    `secrev surfaces` and a branch called `m2/surfaces`. A reader who is told
    which token matched can tell that case from a real write without opening
    this file. Narrowing the rule to require a trailing `/` would end the false
    positives and admit `rm -rf src`, so the message is what improves.
    """
    for token in tokens:
        if PROTECTED_RE.search(token):
            return token
    return None


def tokenize(command: str) -> list[str] | None:
    """Shell-ish tokens, or None when the command cannot be read."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        return list(lexer)
    except ValueError:
        return None


def is_read_only(tokens: list[str]) -> bool:
    command = tokens[0].rsplit("/", 1)[-1]
    if command == "git":
        return len(tokens) > 1 and tokens[1] in READ_ONLY_GIT
    return command in READ_ONLY


def _operator_tokens(tokens: list[str]) -> list[str]:
    return [t for t in tokens if t.strip() and all(c in OPERATOR_CHARS for c in t)]


def is_read_only_pipeline(tokens: list[str]) -> bool:
    """A `|` chain in which every segment is itself an allowlisted read.

    Classified by what each command *is*, never by what it runs, which is the
    property the general operator ban exists to protect and the reason this
    narrow exception does not reopen it. `||`, `&`, `;` and every redirect
    arrive as their own operator token and are not a bare `|`, so one test
    rejects all of them without enumerating any.
    """
    ops = _operator_tokens(tokens)
    if not ops or any(op != "|" for op in ops):
        return False
    parts = segments(tokens)
    if len(parts) < 2:
        return False
    return all(part and is_read_only(part) for part in parts)


def is_stage(tokens: list[str]) -> bool:
    """`git add`, and nothing that merely begins with `git`."""
    command = tokens[0].rsplit("/", 1)[-1]
    return command == "git" and len(tokens) > 1 and tokens[1] in STAGE_GIT


def segments(tokens: list[str]) -> list[list[str]]:
    """The commands in a line, split on operator tokens. Used to find a
    `git add` wherever it sits — `true && git add -f .env` names no protected
    path, so the operator ban never sees it — and by `commit_review.py` to find
    a `git commit` the same way, so the two cannot disagree about where a
    command begins."""
    segments: list[list[str]] = [[]]
    for token in tokens:
        if token and all(char in OPERATOR_CHARS for char in token):
            segments.append([])
        else:
            segments[-1].append(token)
    return [segment for segment in segments if segment]


def git_argv(segment: list[str]) -> list[str] | None:
    """`git` and what follows it, wherever `git` sits in the command, or None.

    Shared with `commit_review.py` so the staging check and the commit
    checkpoint cannot disagree about which command is a git command — the first
    version of each read only the first word, and a wrapper walked past both.
    """
    for index, token in enumerate(segment):
        if token.rsplit("/", 1)[-1] == "git":
            argv = segment[index:]
            return argv if len(argv) >= COMMAND_AND_SUBCOMMAND else None
    return None


def _staging_refusal(tokens: list[str]) -> str | None:
    """A `git add` anywhere in the line that carries a flag outside
    `STAGE_FLAGS`, or that hides `add` behind an option.

    `git` is found wherever it sits in a command, not only in first position.
    The first version checked `segment[0]`, so `env git add -f .env`,
    `VAR=1 git add -f .env` and `sudo git add -f .env` all walked past it.
    Listing the wrappers — `env`, `sudo`, `nice`, `nohup`, `command`, `time` —
    would be a denylist over prefixes, which is the polarity this file refuses;
    locating `git` itself needs no list. What still defeats it is the KNOWN
    LIMIT above: a `git` spelled through a variable is not a token anyone can
    read.
    """
    for segment in segments(tokens):
        argv = git_argv(segment)
        if argv is None:
            continue
        if argv[1].startswith("-") and "add" in argv:
            return "an option before `git add` — the second token must be the subcommand"
        if argv[1] not in STAGE_GIT:
            continue
        for argument in argv[2:]:
            if argument == "--":
                break
            if argument.startswith("-") and argument not in STAGE_FLAGS:
                allowed = ", ".join(sorted(STAGE_FLAGS))
                return f"`git add {argument}` — staging may carry only {allowed}"
    return None


def read_only_key(segment: list[str]) -> tuple[str, list[str]]:
    """A read-only segment's key in READ_FLAGS, and its arguments.

    `git` is two words because `git` is not the unit of trust — READ_ONLY_GIT
    already says the subcommand is — and because `git add`'s flags are
    STAGE_FLAGS' business rather than this table's. The arguments come back
    with it so that no caller has to remember which of the two was skipped.
    """
    command = segment[0].rsplit("/", 1)[-1]
    if command == "git":
        return f"git {segment[1]}", segment[2:]
    return command, segment[1:]


def flag_names(word: str, allowed: frozenset[str], attached: frozenset[str]) -> list[str]:
    """Every flag one token spells. Empty when the token is not a flag.

    `word` rather than `token`: ruff's S105 reads `token == "-"` as a hardcoded
    credential comparison, and `_syntax_refusal` already renamed a variable for
    the same reason rather than silencing the rule with a `noqa`.

    Four spellings, because a flag allowlist that only understands one of them
    is defeated by typing another:

    - `--name=value` is one long flag; the value never reaches the test.
    - `-rn` and `-la` cluster several short flags in one token, so each
      character is a flag in its own right. A character that is *not* in
      `allowed` is still returned, which is what makes the cluster refusable.
    - `-n5`, `-m3`, `-U2` attach a numeric value to the flag before it, and a
      bare `-20` is `head`'s and `git log`'s count rather than a flag at all.
      The digits stop the scan only when what precedes them is allowed, so
      `-X9` is still read as `-X` and `-9` and refused on the `-X`.
    - `-g'*.py'`, `-Sfoo`, `-n+5` attach a value that is **not** digits, and
      reading those as a cluster is what produced `-*`, `-f` and `-+` — flags
      nobody passed, in a refusal message (H-9). `attached` names the flags
      whose value may be attached, and the scan stops at the first of them.

    The stop comes **after** the flag is recorded, so a value-taking flag
    outside `allowed` is still returned and still refused by its real name;
    only what follows it is treated as a value.
    """
    if not word.startswith("-") or word == "-":
        return []
    if word.startswith("--"):
        return [word.split("=", 1)[0]]
    body = word[1:]
    if body.isdigit():
        return []
    names: list[str] = []
    for char in body:
        if char.isdigit() and names and names[-1] in allowed:
            break
        name = "-" + char
        names.append(name)
        if name in attached:
            break
    return names


def _read_flag_refusal(tokens: list[str]) -> str | None:
    """A read-only command carrying a flag outside its allowlist.

    Every segment is examined, not only the first, for the reason
    `_staging_refusal` examines every segment: `true && git log --output=x`
    names no protected path and reaches no other check.
    """
    for segment in segments(tokens):
        if not segment or not is_read_only(segment):
            continue
        key, arguments = read_only_key(segment)
        allowed = READ_FLAGS.get(key)
        if allowed is None:
            # A name in READ_ONLY with no flags enumerated. Refusing is the
            # only honest answer: the category claims the command cannot write,
            # and this table is the whole of what establishes that (H-1).
            return f"`{key}` is read-only by name but has no flag allowlist, so it is unchecked"
        attached = READ_VALUE_FLAGS.get(key)
        if attached is None:
            # Same answer for the same reason: with no attached-value set this
            # command's clusters are parsed character by character again, which
            # is the round-2 finding, and the refusal would name a flag nobody
            # passed. A static assertion in attack.py holds the two tables to
            # one key set, so this path is unreachable in a checked tree.
            return f"`{key}` has no attached-value set, so its flag clusters cannot be read"
        for argument in arguments:
            if argument == "--":
                break
            for name in flag_names(argument, allowed, attached):
                if name not in allowed:
                    return (
                        f"`{key} {name}` — a read-only command carries only allowlisted "
                        "flags, because several of them write or execute with the right "
                        "one (`git --output=` writes a file, `rg --pre` runs one)"
                    )
    return None


def is_execute(tokens: list[str]) -> bool:
    """Running an existing script, as opposed to writing one.

    The script must be the *first* argument, and only that position is checked
    for a leading dash. Everything after it is an argument to the script.

    This was `any(token.startswith("-") for token in tokens[1:])`, which
    refused a flag anywhere — and so refused `sh scripts/check.sh --fast` and
    `--sast`, the two invocations CLAUDE.md documents and the git hooks use.
    A guard that forbids the project's own documented workflow does not make
    the workflow stop; it moves it somewhere the guard cannot see, and every
    other refusal in this file loses credibility with it.

    The security property is unchanged, because it never depended on the
    trailing positions. `python3 -c '…'` and `sh -c '…'` are writes wearing an
    interpreter's name, and both put the flag *before* the script — there is no
    argument in a later position that makes an interpreter evaluate a string.
    Passing `--anything` to an existing script grants no reach the script did
    not already have, and running it at all is what this category permits.
    """
    suffix = EXECUTE.get(tokens[0].rsplit("/", 1)[-1])
    if suffix is None or len(tokens) < INTERPRETER_AND_SCRIPT:
        return False
    if tokens[1].startswith("-"):
        return False
    return tokens[1].endswith(suffix)


def _syntax_refusal(command: str, tokens: list[str]) -> str | None:
    """Shell syntax that performs a write, or carries one past the first
    command."""
    if "\n" in command:
        return "a newline separates commands — this guard answers about one command"
    if any(marker in command for marker in SUBSTITUTION):
        return "command substitution — the guard cannot establish what runs"
    # Checked after the newline and substitution tests, never before them: a
    # pipeline is only a pipeline once the line is known to hold one command
    # list with nothing interpolated into it.
    #
    # A `|`-only chain that is *not* all reads gets its own refusal rather than
    # falling through to the operator ban below, which would name `'|'` as the
    # problem when the problem is `tee`. A guard that gives a reason it does not
    # hold teaches a reader to stop believing the message (H-9).
    ops = _operator_tokens(tokens)
    if ops and all(op == "|" for op in ops):
        if is_read_only_pipeline(tokens):
            return None
        offender = next(
            (part for part in segments(tokens) if not part or not is_read_only(part)), None
        )
        name = offender[0] if offender else "an empty segment"
        return (
            f"a pipeline is permitted only when every segment reads, and {name!r} does not "
            "— a segment is judged by what the command is, never by what it runs"
        )
    # A redirect or a separator is named ahead of a `|` that happens to come
    # first in the line: in `cat x | grep y > out` the `|` is admissible on its
    # own and the `>` is what disqualifies the line, so naming the `|` would
    # send a reader to rewrite the half that was fine (H-9).
    # `op` rather than `token`: ruff's S105 reads `token != "…"` as a hardcoded
    # credential comparison, and silencing a lint with a noqa here would be the
    # one place in this file where a rule is turned off rather than satisfied.
    offenders = [op for op in ops if op != "|"] or ops
    if offenders:
        return (
            f"shell operator {offenders[0]!r} — chaining, grouping and redirection "
            "all carry a write past the command the guard checked"
        )
    return None


def _command_refusal(tokens: list[str]) -> str | None:
    """A command that neither reads, stages, nor runs an existing script."""
    if is_read_only(tokens) or is_stage(tokens) or is_execute(tokens):
        return None
    return f"{tokens[0]!r} neither reads, stages, nor runs an existing script"


def evaluate(command: str) -> tuple[int, str]:
    if not command.strip():
        return PERMIT, ""

    tokens = tokenize(command)
    if tokens is None:
        # Cannot parse, so cannot answer. Refusing is the only honest outcome
        # (H-1); the raw string is not consulted, because a guard that falls
        # back to substring matching when its parser fails is guessing.
        return REFUSE, "the command could not be parsed, so it could not be checked"

    # Before the protected-path test, not after it: see STAGE_FLAGS, and
    # READ_FLAGS, which inherits the argument.
    staging = _staging_refusal(tokens)
    if staging:
        return REFUSE, staging

    flags = _read_flag_refusal(tokens)
    if flags:
        return REFUSE, flags

    if not any(mentions_protected(token) for token in tokens):
        return PERMIT, ""

    # With operators banned above, what remains is a single command.
    refusal = _syntax_refusal(command, tokens) or _command_refusal(tokens)
    return (REFUSE, refusal) if refusal else (PERMIT, "")


def main() -> int:
    command = sys.stdin.read()
    code, reason = evaluate(command)
    if code == PERMIT:
        return PERMIT
    token = first_protected(tokenize(command) or [])
    named = (
        f"`{token}` matches a protected name" if token else "this command touches a protected path"
    )
    sys.stderr.write(
        f"BLOCKED — {named} ({PROTECTED_DISPLAY}) and {reason}.\n\n"
        "If that token is a command word or a branch name rather than a path, this is a "
        "false positive of a test over spellings: have the user run it, or spell the "
        "path another way.\n\n"
        "Guards hook Write|Edit|MultiEdit, so a write through Bash is invisible "
        "to them (BRIEF_M0.md §1). Use the Write or Edit tool for this change so "
        "the self-application and scope guards can see it.\n"
        "Reading one of these paths is unaffected — cat, grep, head, tail, wc, ls, "
        "rg, git diff, git log — with allowlisted flags, since several of those "
        "write or execute when given the wrong one (git --output= writes a file, "
        "rg --pre runs one), so a refused flag is this and not the command. "
        "Staging with git add is unaffected too, and so is running an "
        "existing script: sh <x.sh>, python3 <x.py>. A `|` pipeline is fine while "
        "every segment is one of those reads, so `cat <f> | grep x | head` works; "
        "everything else is one command at a time — no `;`, `&&`, `||`, redirect or "
        "substitution beside a protected path, because each of those carries a "
        "write past the command that was checked.\n"
    )
    return REFUSE


if __name__ == "__main__":
    sys.exit(main())
