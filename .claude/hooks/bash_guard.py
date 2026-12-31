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
matches none of them — so each reaches an approval dialog, and the commit record
prints what was staged whatever did the staging. **The dialog is the live half of
that**: since 2026-12-26 the commit record only prints, so the backstop named
here is something to read afterwards rather than a second gate. Closing it here
would mean predicting git's own name resolution from shell text.

A third KNOWN LIMIT, from M7's review rounds and in the same family: this pass
models quotes, comments, line continuations and expansions, each measured, and
**not** a heredoc body, `$'…'`, or an unparenthesised `case` pattern inside a
substitution, where text it reads as ordinary can carry an apostrophe, a `#` or a
`)` that moves a boundary — the shape of F32, F34, F37 and F57. "Comments" was
true of the *line* and false of an expansion's body for one round, which is F56:
the body's span was located before comments were stripped, so a `)` inside one
closed it early and the command after it ran unseen. **"Each measured" is a claim
about the constructs and not about their combinations**, and F59 is why that is
now said out loud: comments and line continuations were each modelled while a
continuation *in front of* a comment reopened F56 in full, because this pass
cleared the word-start flag a continuation leaves alone. A bash 5.3 `${ cmd; }`
command body is **not** in that list, because it is refused rather than modelled:
A **nested backtick** belongs in the list and was missing from it for a round
(F87): a backtick body holding an escaped backtick around `git add -f .env` is
permitted, because the body is passed on with those escapes intact, so the inner
command's first word keeps a leading backtick and matches nothing. (Spelled in
words: a literal here would need a raw docstring, and changing the quoting of
this whole file to carry one example is a worse trade than one sentence.)
Pre-existing, measured by review, and listed here
rather than answered — removing one level of escaping is a sixth construct, and
round 21's whole argument is that answering constructs one at a time is the wrong
polarity. A limit stated where the reader is standing costs nothing; a limit in a
ledger they are not reading is a limit nobody knows about.
six rounds answered one construct of it at a time and each fix was defeated by
another spelling, so `_expansion_end` now returns -1 for the whole form. The
`case` limit above therefore stands for `$( … )` alone, which is the scope F57
gave it and the scope F77 showed it had to keep.

**"Well enough" stood here and a review called it false**, with four rounds of
evidence: each round met a new construct, so the claim was a prediction about
constructs nobody had tried yet. What is claimed instead is the behaviour on the
rest: inside an expansion, text this pass cannot read **refuses** rather than
falling back to a model already known to be wrong (F41). That costs a command
substitution whose heredoc body holds an unbalanced quote — pass such a message
with `-F`. **It does not cover a body whose quotes a later one rebalances**, and
for one round this paragraph read as though it did (F54); `_shell_text`'s
docstring carries the measurement and why narrowing it was reverted. A full shell
parser here would be the wrong answer to H-2: enforcement
that cannot be defeated by how a command is spelled belongs to the layers that do
not read shell text at all.

A fourth KNOWN LIMIT, and the one a session is most likely to use by accident:
**write a script, then run it, and nothing reports the write.** `.claude/TASKS_M0.md`
records the chain as residual risk ("Raised", item 6) on the grounds that "the
first link is guarded" — which holds for a script under `scripts/` and fails for
one written anywhere else, since the trigger is a test over path spellings. That
is what M7 adds, measured rather than argued: a reordering of
`.claude/REVIEW_LOG_M7.md` went in through a `python3 <x.py>` whose script sat in
a scratch directory, and no guard reported either link.

**Two routes permit it, and only one of them is `is_execute`.** When the line
names no protected path, `evaluate` permits at `protected_token(command) is None`
before any rule runs: `python3 /tmp/x.py` — and `python3 -c pass` with it — exits
0 there, `is_execute` never consulted. `is_execute` decides only once a protected
path *is* spelled. Its docstring argues that passing `--anything` to a script
"grants no reach the script did not already have", true of the arguments and
silent about a script this session wrote a minute ago.

So refusing the execute category would not close this, which the first version of
this paragraph had wrong. The fix is the inverted polarity of open question 8 in
`.claude/TASKS_M0.md` — decide on what a command *is* — and the cost is the one
that question already names, measured here: `sh scripts/check.sh --fast` and
`python3 scripts/self_check.py` both reach the rules and are permitted by this
category. Not the git hooks, which git runs rather than the Bash tool. Ledger
item 45 names the owner.

**What notices afterwards depends on the file, and for one file nothing does.**
A write to a *tracked* protected file appears **by name** in the commit record —
`--name-status`, so that it changed and not what changed — and **by content** in
`pr-reviewer`'s staged diff. A write to a *new* file is invisible to both until
someone stages it. A write to an **ignored** path is invisible to both **even
after `git add -A`**, and `.claude/.gitignore` ignores `settings.local.json`,
which is where a permission grant auto-approving everything would be written.
Measured in a throwaway repository carrying the real ignore file: on disk `True`,
in `git diff --cached` `False`, in `git diff` `False`, after `git add -A` still
absent.

Two earlier versions of this paragraph were each a false assurance. The first
named `scripts/protected_snapshot.py` as the layer that answers afterwards; it
snapshots, runs a child command, snapshots again and compares, so a write made
before it starts is its *baseline*, and its own docstring says "a plant made
outside a watched run is not seen by this at all". The second said "nothing
detects this write except reading the staged diff", which is true of a tracked
file and false of the one that matters most. So: this guard narrows a Bash write
to a protected path and does not close it, and for an ignored path there is no
layer behind it at all.
"""

from __future__ import annotations

import re
import shlex
import sys
from typing import NamedTuple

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
# does not close it. See the first KNOWN LIMIT above, the one about spellings.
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
# H-2, H-3 and H-4 defeated together. It is worse than the first KNOWN LIMIT
# above, which is about a glob or a variable defeating a spelling test: here the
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
# It moved to commit — `commit-review.sh` prints the staged set, protected paths
# flagged, at every commit. That hook was the replacement for the checkpoint this
# category removed, not an optional improvement to it.
#
# **Since 2026-12-26 it prints and no longer asks** (owner decision), so the
# replacement is a record rather than a decision, and this category's premise is
# weaker than when it was written. What covers a protected path changed without a
# Write or Edit is `pr-reviewer`'s refusal and the printed record — which names a
# *tracked* file and shows nothing for an ignored one, `settings.local.json`
# included. **`protected_snapshot.py` is not part of it, and this comment said it
# was for as long as the docstring above did**: it compares a before and after
# around a child command, so a write made earlier is its baseline whatever gate
# runs it, and the gate it runs in was never the point. Staging is still the
# index and never the working tree, which is the half of the original claim that
# never depended on anyone looking.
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

# shlex's default punctuation set **plus the newline**. Any token made only of
# these is an operator.
#
# The newline is here because it separates commands as surely as `;` does, and
# leaving it to shlex's whitespace rule meant `segments` could not see it: a
# commit on its own line after any other `git` was read as that command's
# arguments, so `commit_review.py` found `checkout` where `commit` stood and
# printed **no record at all** — not a missing flag, the whole checkpoint. The
# settings auto-approve `git checkout -b` and `git commit` both, so the gate and
# the reviewer were skipped silently; the reverse error reported a `-n` from a
# `git log` on the next line as that commit's flag. Confirmed by review against
# the real hook (M7 item 24, F28).
#
# **It does change what this guard refuses, and the first version of this comment
# denied it.** `_syntax_refusal` tests the raw string for a newline and returns
# before reaching any operator token, which covers a line naming a protected
# path — but `STAGE_FLAGS` and `READ_FLAGS` are checked on *every* `git add` and
# every read-only command, protected path or not, and those go through
# `segments`. Two refusals were lost until `_shell_text` arrived with it (F32 —
# and its first version, which joined continuations on a flag it flipped at every
# apostrophe, lost them again whenever one sat inside double quotes), and a third
# moved on purpose: `git add -A` followed on the next line by
# `git commit --no-verify` was refused as one malformed command and is now
# permitted as the two commands it is, with the bypass named in the commit
# record instead. A refusal that came from misreading the line is not a refusal
# worth keeping.
OPERATOR_CHARS = "();<>|&\n"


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


#: Where a `#` begins a comment: at the start of a word. A shell decides this by
#: what precedes it, so the set is the characters that end a word — whitespace
#: and every operator — plus the start of the command.
WORD_BREAK = " \t\n;&|()<>"


#: What an expansion becomes in `ShellText.structure`: one plain word, carrying
#: no operator and no quote. **It is not free of path characters, and the first
#: version of this comment said it was** — its letters are word characters to
#: `PROTECTED_RE`, which is exactly what broke the boundary in
#: `${ROOT}src/secrev/cli.py` (F43). The path test does not run on this text at
#: all; see `ShellText.written`. **Flattening the body instead was a
#: regression and this replaced it.** Turning `;`, `&&`, `|` and newlines inside
#: a substitution into spaces merged its commands into the outer one, so
#: `x=$(cd sub && git log --output=notes.txt)` — refused by a baseline built by
#: reverse-applying the change — came out permitted, and
#: `echo $(git checkout -b t && git commit --no-verify -m x)` lost its whole
#: commit record rather than only its notice. The same merge ran the other way
#: too: `v=$(cat VERSION | tr -d x)` was refused as `cat -d`, naming a flag
#: nobody passed, on an everyday idiom (M7 item 24, F39 and F40).
#:
#: So a substitution leaves the outer command as a word, and its body is
#: checked **as its own command**, which is what it is.
EXPANSION_WORD = "secrev_expansion"

#: How deep expansions may nest before the guard stops following them. Reaching
#: it refuses: a bound that gives up quietly is a bound that can be walked past.
EXPANSION_DEPTH = 8

#: A `${…}`'s parameter name, so that what follows is its operator and word.
#: **Digits and the special parameters are names**, which the first version of
#: this pattern left out: `${1:-src/secrev/cli.py}` matched nothing, so nothing
#: was stripped and the `-` before `src` went on hiding the path (F49). `$@`,
#: `$*`, `$?`, `$$`, `$!`, `$#` and `$0` fail the same way, so the alternation is
#: the shell's own set of names and not the subset a test happened to use.
BRACE_NAME = re.compile(r"^[#!]?(?:[A-Za-z_]\w*|\d+|[-@*?$!#0])(?:\[[^]]*\])?")
#: The operator between that name and the word. **This is the shell's operator
#: alphabet rather than "any punctuation", and that distinction is the other half
#: of F49**: `[^\w\s]*` is greedy, so on `${OUT:-.claude/hooks/bash_guard.py}` it
#: ate the leading dot as well, and the word became `claude/hooks/…`, which is
#: not a protected name — the guard's own directory, permitted. Enumerating
#: *operators* is not the denylist P3 warns about: the shell's set is closed and
#: published, unlike the flags of every command that might ever be added.
BRACE_OPERATOR = re.compile(r"^[:\-=?+#%/^,]*")


class ShellText(NamedTuple):
    r"""One command line read four ways, because four questions need it.

    `structure` is what gets tokenized for the questions about *commands* —
    segments, staging flags, read flags — with each expansion standing as one
    word so nothing inside it can split the command around it.

    `commands` is each substitution body, to be checked as the command it is.

    `written` is each word of that line **as it was typed**, expansions left in
    place, and it is what the protected-path test runs on, because that test
    cannot use `structure`. A placeholder deletes a path inside
    `${OUT:=src/secrev/cli.py}` and merges with one written
    `${ROOT}src/secrev/cli.py`, where the word character before `src` then fails
    `PROTECTED_RE`'s boundary — both measured permitted against a baseline that
    refuses them, and both plain sight rather than the spelling-test limit (M7
    item 24, F43). Running that test on the *raw* command instead was the obvious
    answer and is wrong: `PROTECTED_RE` ends in `(?:/|$)`, so a bare `mv surfaces
    old` matches only because `$` is the end of a *token*, and over whole text
    that assertion goes quiet.

    **This was one string, lexed again by shlex, until a review measured what
    that costs** (F47). shlex does not model `$(…)`, which is the whole reason
    this pass exists, so `echo "$(echo "it's")"` anywhere in the line made the
    second lex fail — and the failure was spelled `or []`, turning "could not
    read" into "nothing found" and handing F43's bypass straight back. The answer
    is not a safer fallback but **no second lexer**: this pass already knows where
    a word ends, so it says so, and there is no longer a question to answer badly.

    `words` is each `${…}`'s *word* — what follows the parameter name and its
    operator. It exists because `PROTECTED_RE`'s boundary is `[^\w.-]`, which
    excludes `-` on purpose so that `my-scripts/` is not `scripts/` — and that
    makes `${OUT:-src/secrev/cli.py}` invisible while `${OUT:=…}` is caught, a
    distinction nothing could justify. The review filtered this row as
    pre-existing, which it is; a fix covering the rarer operator and not the
    commoner one is the case rather than the class. The split is on the shell's
    own grammar, `${name<op>word}`, not on a list of operator spellings.
    """

    structure: str
    commands: list[str]
    written: list[str]
    words: list[str]


def _expansion_end(
    command: str, start: int, *, quoted: bool = False, apostrophe_literal: bool = False
) -> int:
    """Index just past the expansion opening at `start`, or -1 if it is unclosed.

    `start` points at a backtick or at the `$` of `$(` or `${`. Quotes *inside* a
    command substitution are independent of the quotes around it, which is the
    whole reason this function exists — see `_shell_text`.

    **An apostrophe opens a quoted span here exactly as it does anywhere else,
    and the round that said otherwise is the deepest mistake on this branch**
    (M7 item 24, F44 then F48). The claim was that a parameter expansion's word
    stays inside the enclosing quotes, so an apostrophe in a double-quoted `${…}`
    is literal. That is true of *expansion* and false of *parsing*, and this
    function asks the parsing question. Bash 5.3.9, asked directly:

    - `echo "${X:-don't}"` is a **syntax error** — "unexpected EOF while looking
      for matching `}`" — so the apostrophe did open a quote, and the round that
      called refusing it a false refusal was wrong about the shell.
    - `echo "${X:-'}"; echo MARKER; echo "'}"` prints no MARKER: the span really
      does run to the next apostrophe, so permitting that line is right, because
      nothing after the expansion is a command at all.
    - `: "${X#'"'}"; echo MARKER` prints MARKER, which the literal rule could not
      see: it read the inner `"` as opening a string and ran past the `}`,
      swallowing every command after it (F48).

    **The lesson is not about apostrophes**: two rounds reasoned about shell
    semantics from documentation while `bash -n` and a marker command were
    available the whole time, and every check in between — the assertions, the
    mutation run, both gates — compared the guard against its own model.

    **And one rule was still not enough, because the shell has two** (F53). Under
    `set -o posix` the apostrophe in a double-quoted `${…}` *is* literal, so

        set -o posix
        echo "${X:-'}"; echo MARKER; echo "'}"

    prints MARKER where default bash prints nothing. The span's end therefore
    depends on a mode this guard cannot see, which is F41's situation exactly:
    text that cannot be read refuses. So the scan runs **twice**, once under each
    rule, and `_shell_text` refuses when the two ends differ — `apostrophe_literal`
    selects the posix reading and `quoted` says the expansion sits in double
    quotes, which is the only place the two rules disagree. Where they agree, as
    in `"${X#'a'}"`, nothing is refused: the cost is paid only by the lines whose
    meaning genuinely is ambiguous. Refusing every double-quoted `${…}` with an
    apostrophe was the simpler option and would have taken ordinary lines with it.

    **Nesting is by recursion rather than by counting**, which is the second half
    of F44. A bare `{` does not nest in a shell, so counting it closed `${X:-{}`
    one brace too late and took `git add -f .env` after it along; a nested `$(…)`
    *does* open a context of its own, and its `}` or `)` is not this one's. With
    every nested expansion skipped as its own span, the first unquoted closer is
    the right one **in an ordinary `${name…}` word**, and the paren depth that
    remains counts only bare parens —
    a subshell or a parenthesised `case` pattern — which is what it was always for.

    **"A `case` pattern" stood there unqualified and is false of the common form**
    (F57). `case a in a) …;; esac` writes the pattern's `)` with no `(` before it,
    so the depth reaches zero there and `"$(case a in a) touch RAN;; esac)"` runs
    its body with nothing refused — measured in bash by the file it leaves, and the
    lexer this replaced missed it too, reading the whole quoted string as one
    token. Telling that `)` from a closer needs the `case` grammar, and refusing
    every body with an unquoted `case` word in it would take `echo $(grep case f)`
    along, which is F54's reverted fix in a second place. So it is a KNOWN LIMIT
    and this paragraph is the record of it, not a claim that it is handled.

    **A `${ cmd; }` body is refused as a whole, and that is the end of a sequence
    worth keeping** (F60, F61, F62, F63, F64, F65, F67, F70, F71, F73): placing its
    end needs a shell parser, and six rounds proved it one construct at a time. The
    closer is narrower than "the first unquoted `}`" — `x=${ echo hi }` is a syntax
    error, measured with `bash -n` — so a literal `}` *argument* ended the span and
    everything after it became string text. Keying on the separators bash accepts
    was a partial reading, and running past the real closer hid every command up to
    a later `; }`. Then each of a `{ …; }` group, a bare `(`, `[[ … ]]`, a `case`
    pattern, every separator spelling of the group keyword and every spelling of
    `case` needed its own test, and the next round defeated each with another
    spelling: a tab, a continuation inside the word, a stray `]]`. **That is a
    denylist over shell grammar, which is the polarity H-2 and P3 refuse**, and the
    F57 paragraph above had already rejected its `case` half in advance for
    `$( … )` — refusing a body for holding the word takes `echo $(grep case f)`
    along. F77 was exactly that, one construct over, and F73 the spellings. One rule
    replaces all of it and enumerates nothing, so a construct nobody has thought of
    is refused too. The cost is measured and not assumed: `${ cmd; }` is bash 5.3
    and newer, and every occurrence in this repository is a line written for these
    tests or a record of one.
    """
    if command[start] == "`":
        index = start + 1
        while index < len(command):
            if command[index] == "\\":
                index += 2
                continue
            if command[index] == "`":
                return index + 1
            index += 1
        return -1
    brace = command[start + 1] == "{"
    # A `#` starts a comment in a *command* body and is literal in an ordinary
    # `${name…}` word, which is why this is decided here and not in the loop
    # (F56). `${ cmd; }` and `${| cmd; }` are command bodies; `${X:- # …}` is not,
    # measured by whether a `touch` in the word created its file.
    commands = not brace or command[start + 2 : start + 3] in (" ", "\t", "\n", "|")
    if brace and (commands or command[start + 2 : start + 3] == "\\"):
        # **A `${ cmd; }` body is a shell program, and placing its end needs a shell
        # parser.** Six rounds said so one construct at a time — a `{ …; }` group, a
        # bare `(`, `[[ … ]]`, a `case` pattern, each separator spelling of the group
        # keyword, each spelling of `case` — and every fix was a denylist entry that
        # the next round defeated with another spelling. That polarity is what H-2
        # and P3 refuse, and this file's own F57 paragraph had already rejected the
        # `case` half of it in advance, for `$( … )`, on the grounds that refusing a
        # body for holding the word would take `echo $(grep case f)` along. F77 is
        # exactly that, one construct over. So the whole form refuses: **nothing is
        # enumerated, and a spelling nobody has thought of is refused too.**
        #
        # The cost is measured rather than assumed. `${ cmd; }` is bash 5.3 and
        # newer; every occurrence of it in this repository is a line crafted for
        # these tests or a record of one, so no real caller pays. A backslash is
        # included because `${\<newline> cmd; }` is a body the removed continuation
        # leaves against a blank, and testing the character after `${` read it as an
        # ordinary parameter word and hid the command inside it (F75).
        return -1
    index = start + 2
    depth = 1
    quote = ""
    at_word_start = True
    while index < len(command):
        char = command[index]
        following = command[index + 1 : index + 2]
        if quote == "'":
            if char == "'":
                quote = ""
            index += 1
            continue
        if char == "\\":
            if following == "\n":
                # A continuation is *removed* by the shell, so the word boundary
                # on either side of it is whatever it already was — a `#` after
                # one still starts a word (F59). Setting `at_word_start = False`
                # for every backslash made this pass disagree with `_shell_text`,
                # which skips a continuation without touching its own flag, and
                # the disagreement reopened F56 exactly: the comment check did not
                # fire and the `)` inside the comment cut the span again.
                index += 2
                continue
            index += 2
            at_word_start = False
            continue
        if commands and char == "#" and at_word_start and quote == "":
            # The span was located *before* comments were stripped, so a `)` or a
            # backtick inside one closed it early and an apostrophe after it
            # opened a quote that swallowed the rest — measured in bash, the
            # hidden command really runs. `_shell_text` strips comments, but by
            # then the span has already been cut in the wrong place.
            newline = command.find("\n", index)
            if newline < 0:
                return -1  # the closer can only be inside the comment
            index = newline + 1
            at_word_start = True
            continue
        # F69's `$\<newline>(` test is **not** repeated here, and the mutation run is
        # why: a copy of it in this function added zero failures, and ten
        # constructions — nested bodies, backticks, quoted and unquoted, a `}` inside
        # the split substitution — gave the same answer with it removed. Every
        # character inside a body is re-scanned by `_shell_text`, whose own test
        # refuses, so the copy had no reachable case. A second place to be right is a
        # second place to drift, and the nested rows in `attack.py` pin the behaviour
        # whether it is answered here or there.
        if char == "`" or (char == "$" and following in "({"):
            inner = _expansion_end(
                command,
                index,
                quoted=quote == '"' or (brace and quoted),
                apostrophe_literal=apostrophe_literal,
            )
            if inner < 0:
                return -1
            index = inner
            at_word_start = False
            continue
        if quote == '"':
            if char == '"':
                quote = ""
            index += 1
            at_word_start = False
            continue
        if char == '"':
            quote = '"'
        elif char == "'" and not (apostrophe_literal and brace and quoted):
            quote = "'"
        elif brace:
            if char == "}":
                return index + 1
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return index + 1
        at_word_start = char in WORD_BREAK
        index += 1
    return -1


def _brace_words(inner: str) -> list[str]:
    """A `${…}`'s word, with and without the operator stripped.

    Two candidates rather than one, because either stripping rule can be the
    wrong one and both are cheap: the name-stripped remainder matches when the
    operator's last character is a boundary `PROTECTED_RE` accepts (`${OUT:=src/…}`
    ends in `=`), and the operator-stripped one matches when it is not
    (`${OUT:-src/…}`, where `-` is excluded on purpose so `my-scripts/` is not
    `scripts/`). Enumerating offsets inside the punctuation run was the other
    option; two candidates say the same thing without a loop whose bound is the
    attacker's to choose.
    """
    name = BRACE_NAME.match(inner)
    rest = inner[name.end() :] if name else inner
    operator = BRACE_OPERATOR.match(rest)
    stripped = rest[operator.end() :] if operator else rest
    return [rest] if stripped == rest else [rest, stripped]


def _shell_text(
    command: str, *, brace_word: bool = False, quoted: bool = False
) -> ShellText | None:
    """The command line read four ways, or None if it cannot be read at all.

    `brace_word` says this text is a `${…}`'s word rather than a command line, and
    `quoted` that the expansion around it sits in double quotes. Both change what
    counts as quoting, and both are *expansion*-level rules measured against bash
    5.3.9 rather than inferred (F50) — see the brace branch below.

    **One pass for both, because splitting them is what two review rounds kept
    finding.** The first version joined continuations with a naive single-quote
    flag and left comments to shlex; three bypasses followed, all from the same
    two mistakes — an apostrophe in a comment or inside double quotes was read as
    opening a quoted string, and a comment was taken as ordinary text.

    - **`git checkout -b topic # don't push`** then `git commit --no-verify`:
      the two apostrophes in the two comments paired into one quoted string that
      swallowed the newline between them, so the checkpoint printed **nothing at
      all**. The same line with "do not" was recorded.
    - **`git add "it's.txt" \\`** then `-f .env`: the apostrophe inside double
      quotes flipped the flag, so the continuation was not joined, the token
      `"\\n"` split the command in two, and a forbidden stage of an ignored file
      was permitted. The same with `git log --grep "don't" \\` and
      `--output=notes.txt`, which writes that path.
    - **`ls # what's here`** was *refused*, with a message naming a protected
      path that the line does not contain — H-9 inside the answer, and a command
      a session types all day.

    Measured in all three directions (M7 item 24, F28, F32 and F34). Inside
    single quotes everything is literal, including `#`, the backslash and the
    newline; inside double quotes a backslash still ends a line, and an
    apostrophe is ordinary text; a comment runs to the newline and **the newline
    is kept**, because `segments` splits on it and a shell does not continue a
    comment through a trailing backslash.

    **An expansion becomes one word here and its body is returned separately, to
    be checked as the command it is.** Quotes inside `$(…)`, `${…}` or backticks
    are independent of the quotes around them, so this pass read the inner `"` as
    closing the outer one, a newline between the inner quotes looked unquoted,
    and — the newline now being a separator — one command became two. Measured
    against a baseline built by reverse-applying the change: `git log --grep
    "$(printf "a<newline>b")" --output=notes.txt` went from refused to
    **permitted, and writes that file in a shell**; the same shape staged an
    ignored `.env`; and the ordinary heredoc commit form with a quoted phrase
    wrapping a line lost its `--no-verify` notice entirely (M7 item 24, F36). It
    also closed two rows of a pre-existing finding, F37, where a `#` *inside* a
    substitution was read as a comment and took a redirect into `src/` away with
    it.

    **Three further rounds each found the same thing in a new place, and the
    answer stopped being a new case each time.** Locating the span was not enough
    — shlex then read the body with the same flaw this pass had worked around.
    Flattening the body instead merged its commands into the outer one, in both
    directions (F39, F40). And `${…}` was not a context at all (F41). What holds
    now is two rules rather than four fixes: a body is a command and is checked as
    one, and **text this pass cannot read refuses** instead of falling back to a
    model already known to be wrong.

    **What is still not modelled, and is a KNOWN LIMIT rather than a claim:** a
    heredoc body is ordinary text to this pass, and `$'…'` is read as a `$`
    followed by single quotes. Both can carry an apostrophe or a `#` that moves
    a word boundary.

    **The consequence inside an expansion is a refusal only when the quotes stay
    unbalanced, and this said otherwise for a round** (F54). A later quote on the
    line rebalances them, the span closes, and the commands in between become
    quoted text: `: $(cat <<'E'\n'\nE\n); git add -f .env; echo ')' \'` is
    permitted, and the `git add` really runs. Refusing every heredoc body that
    carries a quote was tried and reverted — it took the ordinary commit message
    with it, `git commit -m "$(cat <<'EOF'…"` with a quoted phrase inside, which
    this pass handles correctly and which a session writes often. What would
    separate the two is a parity count over apostrophes, and a spelling test is
    what the eight rounds above were. So the limit is **stated** rather than
    narrowed, the cost of an unbalanced body is still a refusal with `-F` as its
    remedy, and the enforcement that does not read shell text is where the rest
    belongs (STACK.md §8 H-2).

    `commenters` stays cleared in `tokenize` even so: this removes a `#` that
    *starts a word*, and `echo a#b > src/secrev/cli.py` has to keep its word
    whole, which is F33.
    """
    out: list[str] = []
    written: list[str] = []
    word: list[str] = []  # the current word, as it was typed
    bodies: list[str] = []
    words: list[str] = []
    quote = ""  # "", "'" or '"'
    at_word_start = True
    index = 0

    def flush() -> None:
        if word:
            written.append("".join(word))
            word.clear()

    while index < len(command):
        char = command[index]
        following = command[index + 1] if index + 1 < len(command) else ""
        if quote == "'":  # literal throughout, the backslash included
            if char == "'":
                quote = ""
                out.append(char)
                index += 1
                continue  # the quote itself is not part of the word (F51)
            out.append(char)
            word.append(char)
            index += 1
            continue
        if char == "\\" and following == "\n":
            index += 2  # a line continuation, in double quotes as well as out
            continue
        if char == "\\":
            out.append(char)
            out.append(following)
            word.append(following)  # the escape is not part of the word (F51)
            index += 2
            at_word_start = False
            continue
        if char == "$" and following == "\\" and command[index + 2 : index + 3] == "\n":
            return None  # `$\<newline>(cmd)` is a substitution this pass cannot place
        if char == "`" or (char == "$" and following in "({"):
            # Both readings of an apostrophe, because the shell has two and the
            # mode is invisible from here (F53). Where they agree this costs
            # nothing; where they differ, what follows the expansion is a command
            # under one reading and quoted text under the other, and there is no
            # third answer to give.
            end = _expansion_end(command, index, quoted=quote == '"')
            posix = _expansion_end(command, index, quoted=quote == '"', apostrophe_literal=True)
            if end < 0 or end != posix:
                # **Cannot read it, so cannot answer: refuse (H-1).** This
                # branch used to fall back to the broken model and permit, which
                # is how a heredoc body carrying an apostrophe — `Don't` — let a
                # `git commit --no-verify` through with no record (F41). The
                # pass does not model heredoc bodies and this is the honest
                # consequence rather than a fifth construct to chase: one rule
                # that generalises past spellings instead of one more spelling.
                return None
            inner = command[index + (1 if char == "`" else 2) : end - 1]
            if following == "{":
                # A parameter expansion is not itself a command — but the shell
                # **runs a substitution inside its word** whenever the default
                # applies, and dropping the text unread permitted
                # `: ${X:-$(git add -f .env)}` and lost the record of
                # `: ${X:-$(git commit --no-verify -m x)}` entirely (F42). So the
                # word is read for the commands in it, without being one itself.
                #
                # Except in bash 5.3's command forms, where the word *is* a
                # command list: there the whole of it is one. **Both of them** —
                # `${ cmd; }`, which captures the body's output, and `${| cmd; }`,
                # which returns its REPLY. Only the first was covered, and the
                # second ran `git add -f .env` unchecked and lost the record of a
                # `git commit --no-verify` (F46). Measured on bash 5.3.9: the
                # space after `${` is required, after `${|` it is not, so the two
                # are tested separately rather than by one lenient rule.
                if inner[:1] == "|":
                    bodies.append(inner[1:])
                elif inner[:1] in (" ", "\t", "\n"):
                    bodies.append(inner)
                else:
                    # A brace word is not a command line, so it is not read as
                    # one (F50). `#` never starts a comment there — measured: the
                    # substitution in `: ${X:- # $(…)}` runs — and an apostrophe
                    # inside a *double-quoted* expansion does not quote, so
                    # `: "${X:-'$(…)'}"` runs its body while the same line
                    # unquoted does not. That is the expansion-level rule, which
                    # is the one this branch needs and the one `_expansion_end`
                    # must not use.
                    # `quoted or`, not `quote ==`: the local state resets one
                    # level down, so a brace inside an already-quoted brace read
                    # its apostrophes as quotes again and
                    # `: "${X:-${Y:-'$(git add -f .env)'}}"` ran its body
                    # unchecked (F50, round 14).
                    nested = _shell_text(inner, brace_word=True, quoted=quoted or quote == '"')
                    if nested is None:
                        return None
                    bodies.extend(nested.commands)
                    # The split runs on the nested pass's **words**, not on the
                    # raw text, so the two compose: quotes are gone by then, and
                    # `${OUT:="src"/secrev/cli.py}` reaches the operator split as
                    # `OUT:=src/secrev/cli.py` instead of keeping a closing quote
                    # that breaks `PROTECTED_RE`'s trailing anchor (F51). Running
                    # it on `inner` as well would be a second place to be wrong.
                    for typed in nested.written:
                        words.extend(_brace_words(typed))
                    words.extend(nested.words)
            else:
                bodies.append(inner)
            out.append(EXPANSION_WORD)
            word.append(command[index:end])
            index = end
            at_word_start = False
            continue
        if quote == '"':
            if char == '"':
                quote = ""
                out.append(char)
                index += 1
                continue  # F51
            out.append(char)
            word.append(char)
            index += 1
            continue
        if char in "'\"":
            # An apostrophe in a double-quoted brace word does not quote, which
            # is why `: "${X:-'$(touch f)'}"` runs its body and the same line
            # unquoted does not (F50). This is the expansion-level rule, and it
            # belongs here and not in `_expansion_end`.
            if not (char == "'" and brace_word and quoted):
                quote = char
            out.append(char)
            index += 1
            at_word_start = False
            continue
        if char == "#" and at_word_start and not brace_word:
            while index < len(command) and command[index] != "\n":
                index += 1
            continue  # the newline is left for the next turn of the loop
        out.append(char)
        if char in WORD_BREAK:
            # The break itself is not part of the word, and that is not a detail:
            # `PROTECTED_RE` ends in `(?:/|$)`, so a trailing space would stop
            # `mv surfaces old` matching, which is the one case the raw-text
            # answer to F43 could not do either.
            flush()
        else:
            word.append(char)
        at_word_start = char in WORD_BREAK
        index += 1
    # No test for an unterminated quote here, and that is the measurement rather
    # than an oversight: a `return None` on `quote` was written, and removing it
    # again added **zero** failures. shlex in posix mode raises on an unterminated
    # quote, so `_lex` already answers None for every spelling of it — measured on
    # four. A second check that cannot change an outcome is the branch nobody
    # looks at, which is the shape this file has been finding all milestone.
    flush()
    return ShellText("".join(out), bodies, written, words)


def tokenize(command: str) -> list[str] | None:
    """Shell-ish tokens, or None when the command cannot be read.

    An *unquoted* newline arrives as its own operator token rather than as
    whitespace, so `segments` splits on it (F28). It has to be taken out of the
    whitespace set as well as added to the punctuation set, because shlex tests
    whitespace first and whitespace would otherwise win. A newline **inside
    quotes** stays inside its token, which is the case that matters here: a
    commit message is one argument however many lines it spans.

    **`commenters` is cleared, and that is a second finding rather than tidiness.**
    shlex's default is `#`, which discards the rest of the line *including the
    newline this split depends on* — so `git checkout -b topic # start` followed
    by `git commit --no-verify` was one segment and the checkpoint printed
    nothing at all. shlex also ends a word at a `#` the shell would keep, which
    is older than any of this and worse: `echo a#b > src/secrev/cli.py` tokenized
    to `['echo', 'a']`, so no protected path was seen and the guard **permitted
    the redirect**. Measured (M7 item 24, F28 and F33). `_shell_text` takes the
    comment off first, so clearing this only keeps a `#` *inside* a word.

    **The claim that stood here was false and this is its correction.** It said a
    trailing comment "can produce a false notice and never a missing one". Both
    halves were wrong: a comment carrying one apostrophe hid a `git commit
    --no-verify` from the record entirely, and `ls # what's here` was refused
    with a message naming a path the line does not contain. Written in the same
    commit as the change it described, which is the habit M7 item 24 records.
    """
    read = _shell_text(command)
    return None if read is None else _lex(read.structure)


def _lex(text: str) -> list[str] | None:
    lexer = shlex.shlex(text, posix=True, punctuation_chars=OPERATOR_CHARS)
    lexer.whitespace = lexer.whitespace.replace("\n", "")
    lexer.commenters = ""
    lexer.whitespace_split = True
    try:
        return list(lexer)
    except ValueError:
        return None


def all_tokens(command: str, depth: int = 0) -> list[list[str]] | None:
    """Tokens for each command this line runs that this pass can find, or None if
    it cannot be read.

    The outer command first, then each substitution body, recursively — a body
    *is* a command, and checking only the outer one is what let
    `x=$(cd sub && git log --output=notes.txt)` through (F39) while charging the
    second command's flags to the first (F40). Every caller that asks a question
    about a command asks it of each of these, so a check added in one place
    reaches a substitution body for free.

    **"Every command" stood here and a review called it false the round after it
    was written** (F42): a `$(…)` inside a `${…}` word was dropped unread, so the
    docstring named a property of the design and not of the code. The brace word
    is read now, and the wording says what is actually promised, because the next
    construct this pass has not met will make the stronger claim false again.
    """
    read = _shell_text(command)
    if read is None:
        return None
    outer = _lex(read.structure)
    if outer is None:
        return None
    if depth >= EXPANSION_DEPTH:
        return None  # refusing beats looking no further (H-1)
    lists = [outer]
    for body in read.commands:
        nested = all_tokens(body, depth + 1)
        if nested is None:
            return None
        lists.extend(nested)
    return lists


def _as_typed(command: str, depth: int = 0) -> list[str] | None:
    """Every word of every command in the line, as it was typed, or None when the
    line cannot be read.

    `all_tokens`' shape and for `all_tokens`' reason: a substitution body is a
    command, so the question asked of the outer line is asked of each body too,
    and a check added in one place reaches them all. Written separately from
    `all_tokens` because the two return different things — structural tokens with
    each expansion standing as a word, against words with the expansions left in —
    and a caller that conflated them is what F43 was.
    """
    read = _shell_text(command)
    if read is None or depth >= EXPANSION_DEPTH:
        return None
    found = list(read.words)
    found.extend(read.written)
    for body in read.commands:
        nested = _as_typed(body, depth + 1)
        if nested is None:
            return None
        found.extend(nested)
    return found


def protected_token(command: str) -> str | None:
    """The protected path this command names, or None, searched the way the
    refusal has to name it.

    Over the words **as they were typed**, expansions in place, so
    `${OUT:=src/secrev/cli.py}` and `${ROOT}src/secrev/cli.py` are both found and
    both named as typed rather than as a placeholder (F43). The structural tokens
    and every substitution body are searched too, so a path reachable by any of
    the three is found by the union.

    **There is no `or []` here any more, and that is F47.** This used to lex the
    written text a second time with shlex, which does not model `$(…)` — so one
    `"$(echo "it's")"` in the line made that lex fail, the failure read as
    "nothing found", and the attached-path bypass came straight back. The words
    now come from the pass that can find them.

    **And they come from every command, not only the outer one** (F52). Taking
    `written` and `words` from the top level left a substitution body contributing
    only its *structural* tokens, where the placeholder has already merged with
    the path — so `y=$(rm -rf ${ROOT}src)` was permitted while the baseline
    refused it, and the docstring here claimed the bodies were searched. The claim
    is true now because `_as_typed` recurses the way `all_tokens` does.
    """
    read = _shell_text(command)
    if read is None:
        return None
    # **Finest source first, because the answer is also the refusal's wording.**
    # `written` holds whole shell words, so `cat $(ls src/secrev/cli.py)` is one
    # of them and naming it would put the substitution in the message where the
    # path belongs (F38's rule). The body's own tokens say `src/secrev/cli.py`.
    # The old shlex pass only got this right by accident — it split on the space
    # *inside* the substitution, which is the same flaw that made it fail on
    # nested quotes.
    searched: list[str] = []
    for part in all_tokens(command) or []:
        searched.extend(part)
    searched.extend(_as_typed(command) or [])
    return first_protected(searched)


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
        # Not "command substitution" flatly: `${…}` is in SUBSTITUTION too and
        # runs nothing, so that wording named the wrong mechanism for a third of
        # what this line refuses (H-9). What the guard cannot establish is what
        # the word becomes, which is true of all three spellings.
        return "an expansion — the guard cannot establish what the command becomes"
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

    every = all_tokens(command)
    if every is None:
        # Cannot parse, so cannot answer. Refusing is the only honest outcome
        # (H-1); the raw string is not consulted, because a guard that falls
        # back to substring matching when its parser fails is guessing.
        # **The remedy belongs in the refusal, not only in a docstring**, and a
        # review found the ledger claiming it was already there (F45). The usual
        # cause is an unbalanced quote inside an expansion — an apostrophe in a
        # heredoc body, which this pass does not model — and the generic advice
        # below, to use Write or Edit "for this change", answers nothing when the
        # change is a commit message (H-9).
        return REFUSE, (
            "the command could not be parsed, so it could not be checked — commonly an "
            "unbalanced quote inside a $(…) or ${…}, such as an apostrophe in a heredoc "
            "body, which this guard does not model, or a `${ cmd; }` command body, whose "
            "end cannot be placed without a shell parser and which is refused as a whole. "
            "For a commit message, `git commit -F <file>` avoids the expansion entirely"
        )
    tokens = every[0]

    # Before the protected-path test, not after it: see STAGE_FLAGS, and
    # READ_FLAGS, which inherits the argument. Asked of every command the line
    # runs, substitution bodies included, which is F39's and F40's correction.
    for part in every:
        staging = _staging_refusal(part)
        if staging:
            return REFUSE, staging
        flags = _read_flag_refusal(part)
        if flags:
            return REFUSE, flags

    if protected_token(command) is None:
        return PERMIT, ""

    # With operators banned above, what remains is a single command.
    refusal = _syntax_refusal(command, tokens) or _command_refusal(tokens)
    return (REFUSE, refusal) if refusal else (PERMIT, "")


def main() -> int:
    command = sys.stdin.read()
    code, reason = evaluate(command)
    if code == PERMIT:
        return PERMIT
    # The same search the gate used, so the message cannot name something other
    # than what refused — and never the placeholder, which F38's rule forbids:
    # a reader told to respell a path they never wrote stops believing the guard.
    token = protected_token(command)
    # **The refusal names a protected path only when one matched.** It used to
    # say "this command touches a protected path" whenever no token did, so
    # `ls 'foo` and `git add -f .env` were both refused with a sentence naming
    # paths the line does not contain, followed by advice about spelling a path
    # another way — H-9 inside the answer, and both of those refusals come from
    # checks that run with no protected path involved at all (M7 item 24, F38).
    if token:
        opening = f"`{token}` matches a protected name ({PROTECTED_DISPLAY}) and {reason}"
        mistaken = (
            "If that token is a command word or a branch name rather than a path, this is a "
            "false positive of a test over spellings: have the user run it, or spell the "
            "path another way.\n\n"
        )
    else:
        opening = reason[0].upper() + reason[1:]
        mistaken = ""
    sys.stderr.write(
        f"BLOCKED — {opening}.\n\n"
        f"{mistaken}"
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
