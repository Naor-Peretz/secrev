#!/bin/sh
# PreToolUse (Write|Edit) — milestone scope discipline (BRIEF_M1.md §1, §8).
#
# The realistic failure mode when building M1 is not a bug. It is an agent
# adding something that looks like an obvious improvement and is explicitly a
# later milestone: a severity decision, a dedup by location, a `multiline`
# field "for later". Each of those is forbidden by name in the brief, and each
# looks reasonable to anyone who has not read it.
#
# **This guard reports. It never refuses and it never asks** (owner decision,
# 2026-11-29; STACK.md §8 H-10). Every judgment below — a milestone writing
# outside its remit, a severity decision, an unknown milestone — ends in a
# `systemMessage` and `exit 0`.
#
# The reason is the one that decides whether this harness exists at all. Asking
# on every Write and Edit made the project undevelopable: the dialog arrived
# dozens of times per session, so the only way to work was to remove the
# harness, and a control that gets uninstalled protects nothing. A refusal is
# the same cost in a harder form. What replaces them is not nothing: the note
# goes out on every write that trips a rule, and `commit-review.sh` prints the
# whole staged diff, protected paths marked, in one record at every commit.
# **That approval was the whole of what replaced them, and it is gone** — owner
# decision, 2026-12-26: the same argument reached the commit dialog, which an
# owner who is not watching cannot exercise either. What remains in its place is
# the printed record and `pr-reviewer`, which refuses the commit on a finding.
#
# This paragraph named `scripts/check.sh` as "the gate that actually holds the
# line" until 2026-12-15, and the note below said it too, on every note this
# guard has ever emitted. An external review of PR #39 disproved it: the
# product gate runs no scope and no milestone check at all — `grep -n
# "scope\|spec\|milestone" scripts/check.sh` returns one hit, an unrelated
# comment about gitleaks fixtures. The sentence was true of
# `self-application-guard.sh`, whose rule the gate does run as a stage, and it
# was carried here by analogy where nothing supports it. A guard that offers a
# reason it does not hold teaches a reader to stop believing its messages
# (H-9), and this one offered it in the one line every note ends with.
#
# The one refusal left in this file is "the harness is broken" — a missing
# library, an unreadable payload, a note that cannot be emitted. That is not a
# judgment about the write; it is this guard reporting that it cannot speak,
# and `exit 2` is the only way it can be heard (H-1, and `hook_note.py`'s
# docstring has why stderr is not).

set -eu
INPUT=$(cat)

ROOT="${CLAUDE_PROJECT_DIR:-.}"
READER="$ROOT/.claude/hooks/lib/hook_input.py"
NOTE="$ROOT/.claude/hooks/lib/hook_note.py"

# JSON is read by lib/hook_input.py, not jq (STACK.md §2). Every path that
# cannot complete the check exits 2, never 0 (H-1).
SYSPY_LIB="$ROOT/.claude/hooks/lib/syspy.sh"
[ -f "$SYSPY_LIB" ] || {
    echo "scope-guard: $SYSPY_LIB is missing — cannot check (H-1)." >&2
    exit 2
}
. "$SYSPY_LIB"
resolve_syspy scope-guard

[ -f "$READER" ] || {
    echo "scope-guard: $READER is missing — cannot check (H-1)." >&2
    exit 2
}

PATHS="$ROOT/.claude/hooks/lib/paths.sh"
[ -f "$PATHS" ] || {
    echo "scope-guard: $PATHS is missing — cannot check (H-1)." >&2
    exit 2
}
. "$PATHS"

[ -f "$NOTE" ] || {
    echo "scope-guard: $NOTE is missing — cannot report (H-1)." >&2
    exit 2
}

read_field() {
    printf '%s' "$INPUT" | "$SYSPY" -I -S "$READER" "$1" || {
        echo "scope-guard: unreadable hook payload — refusing (H-1)." >&2
        exit 2
    }
}

# Every judgment in this file ends here: the message arrives on stdin, so each
# branch below keeps the `{ echo …; }` block it always had and only changes
# where it is pointed. The closing line is appended once, here, rather than
# written out nineteen times — a sentence repeated per branch is a sentence that
# drifts per branch.
#
# **`systemMessage`, not stderr.** A PreToolUse hook that exits 0 has its stderr
# discarded by the protocol, so `{ echo …; } >&2` — which is what every one of
# these branches used to do beside its `exit 2` — reaches nobody once the exit
# code is 0. That is the whole reason `hook_note.py` exists, and the reason this
# conversion is not a one-character change from 2 to 0.
#
# A note that cannot be emitted exits 2. That is the "harness is broken" class
# from the header, not a scope judgment: the alternative is a write that was
# neither reported nor questioned, which is H-1's collapse with nothing left to
# notice it.
emit_note() {
    _body=$(cat)
    printf '%s\n\n%s\n' "$_body" \
"Nothing is blocked — this guard reports and never refuses (STACK.md §8 H-10).
No approval remains either, since 2026-12-26: commit-review.sh prints the staged
set with its protected paths but no longer asks. What is left is a record and
pr-reviewer's refusal at the commit, not a decision anyone makes here.
scripts/check.sh is not that control: it runs no scope or milestone check." | "$SYSPY" -I -S "$NOTE" || {
        echo "scope-guard: could not emit the note — the harness is broken," >&2
        echo "and a write that is neither reported nor questioned is worse" >&2
        echo "than a refusal (H-1)." >&2
        exit 2
    }
}

# The path filter runs FIRST, and the order is still load-bearing for a weaker
# reason than the one it was written for. H-6 used to make an unknown milestone
# *refuse*, so with the milestone read first that refusal landed on every write
# in the repository; now it reports, and the cost is noise rather than access. A
# note on every write in the tree is still the thing nobody reads.
# Normalised before any case below looks at it. An unnormalised `..` did not
# merely over-match here: the harness case answers *before* the milestone
# dispatch, so `…/.claude/../src/secrev/x.py` got the harness message where the
# milestone's own was the true one — the precedence inverted.
# Two statements, never `normalise_path "$(read_field …)"`. Nested, the inner
# substitution's `exit 2` ends only the subshell, the outer command succeeds, and
# `set -e` sees nothing — a malformed payload then returned 0 from a guard whose
# whole contract is to refuse when it cannot read the state it gates on. Two
# assertions caught it immediately, which is the third time this repository has
# paid for the same shape (`out=$(cmd)` followed by `status=$?`).
path=$(read_field file_path)
path=$(normalise_path "$path")
is_scoped_path "$path" || exit 0

# The harness is answered HERE, ahead of the milestone dispatch, and never in a
# per-milestone branch. Two reasons, and the first is the expensive one:
#
#   1. A branch written before a directory existed permits that directory by
#      silence — the D-1 lesson M3 paid a failed assertion to learn, and the
#      one every case below now guards against by naming each directory. Put
#      `.claude/` into those branches and the next milestone's branch inherits
#      the same hole. Answered before the dispatch, it cannot be forgotten by
#      a branch that has not been written yet.
#   2. A change to a guard is not milestone work. It is the same act under M0
#      and under M12, so a rule that varies by milestone would be describing
#      something that does not vary.
#
# **It reports.** It asked until 2026-11-29, and this branch is the single
# largest reason the harness had to come off to get work done: it fires on every
# Write and every Edit to any file under `.claude/`, so a session spent
# repairing a guard — exactly the session this branch exists to permit — paid a
# dialog per edit. Converting the rest of this file while this branch still
# asked cost one dialog per conversion, which is the mechanism demonstrating the
# complaint against itself.
#
# What it was reaching for is kept: a change here takes effect immediately
# rather than at commit, and that is worth *saying*. Saying it is all this now
# does. `bash-guard.sh` still refuses `Bash` against `.claude/` and still points
# at Write/Edit, so the repair path is unchanged.
#
# This does not need the milestone, so it is placed before the marker is read:
# an unreadable marker is not "no rules for this state" here (H-6), because
# the rule is the same for every state.
case "$path" in
  .claude/*|*/.claude/*)
    harness_note="HARNESS — a write to the layer that writes the project: ${path}

Guards, hooks, agent definitions, the milestone marker. A change here changes
what every later tool call in this session is allowed to do, and it takes
effect immediately rather than at commit — which is why it is worth saying out
loud even though nothing stops.

Read the diff as a change to the rules rather than to the code: does it narrow
what a guard reports, remove a check, or widen an allowlist?"
    printf '%s\n' "$harness_note" | emit_note
    exit 0
    ;;
esac

# H-6: a guard with no rules for the current state refuses. This was
# `|| echo M1` followed by `|| exit 0` — two H-1 breaches in two lines. Unable
# to read the marker it assumed the one milestone it had rules for, and given
# a milestone it did not recognise it reported no objection. Both are "I did
# not check" wearing the face of "I checked and it is fine".
MILESTONE=$(cat "$ROOT/.claude/MILESTONE" 2>/dev/null) || {
    echo "scope-guard: cannot read $ROOT/.claude/MILESTONE — cannot check (H-1)." >&2
    exit 2
}
MILESTONE=$(printf '%s' "$MILESTONE" | tr -d ' \t\n\r')

# H-6 said a guard with no rules for the current state refuses, and this is the
# one place that rule is now served by a note instead. The reasoning survives
# the change of verb: not knowing what is permitted is still not the same as
# concluding that everything is, and the message says so. What it no longer does
# is stop the write — under M1 closing and M2 unwritten, that refusal locked the
# whole scoped tree, which is the shape that made this harness unusable.
note_no_rules() {
    {
      echo "SCOPE — milestone ${MILESTONE:-<empty>} has no rules describing this write, and it"
      # The list is the one a reader can act on: the directories that can
      # actually reach this message. `.claude/` is scoped too and never
      # arrives here — it is answered before the milestone is read, because a
      # repair must not depend on the marker being recognised.
      echo "touches ${path##*/}, which is inside the scoped tree (src/, patterns/, surfaces/,"
      echo "structure/, scripts/, threat-models/)."
      echo
      echo "STACK.md §8 H-6: not knowing what is permitted is not the same as concluding"
      echo "that everything is. This is the guard saying it does not know."
      echo
      echo "Either .claude/MILESTONE is stale, or this milestone needs its own rules added here."
    } | emit_note
    exit 0
}

case "$MILESTONE" in
  # M1 is the pattern sweep. Its remit is src/, patterns/ and their tests, and
  # the bare `;;` it had said so by permitting everything scoped — which was
  # true while src/, patterns/ and scripts/ were the whole scoped tree, and
  # stopped being true the moment surfaces/ and threat-models/ joined it. Same
  # omission as M2's, found in the same assertion (TASKS_M3.md D-1): a branch
  # written before a directory existed answers "permit" for it by silence.
  M1)
    case "$path" in
      *threat-models/*)
        {
          echo "SCOPE — M1 is the pattern sweep; the threat models are M3."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "A closed milestone editing them is how a question disappears with"
          echo "nothing reporting it."
        } | emit_note
        exit 0
        ;;
      *) ;;
    esac
    ;;

  # M2 is the surface source (BRIEF_M2.md). src/ is its remit — surfaces.py,
  # the cli subcommand, their tests — and so is surfaces/, the kind data the
  # source reads (TASKS_M2.md C-1, NFR-6). patterns/ is not: M2 adds a *source*,
  # not rules, and catalog packs are M5. Refusing it here is the same reasoning
  # as M0's, one milestone on: a milestone that can write anything has no scope.
  #
  # This branch exists because closing M1 moved the marker to M2, and until it
  # was written H-6 correctly refused every write to the scoped tree. The
  # answer to "no rules for this milestone" is to write the rules — never to
  # move the marker back to buy write access.
  M2)
    case "$path" in
      *patterns/*)
        {
          echo "SCOPE — M2 adds a candidate source, not catalog rules."
          echo "$path is in patterns/, and instruction and manifest packs are M5"
          echo "(BRIEF_M2.md §1). If a seed pattern is genuinely wrong, that is an"
          echo "M1 correction and belongs in its own commit, not in M2's work."
        } | emit_note
        exit 0
        ;;
      # Added when threat-models/ entered the scoped tree (TASKS_M3.md D-1).
      # An assertion written for M3 found this branch letting M2 write an
      # overlay: it refused patterns/ by name and passed everything else, so
      # scoping a new directory did not police it. The catalog's reasoning
      # applies unchanged — a milestone that can write anything has no scope —
      # and the questions M3 writes are checks exactly as a pattern is.
      *threat-models/*)
        {
          echo "SCOPE — M2 is the surface source; the threat models are M3."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "A closed milestone editing them is how a question disappears with"
          echo "nothing reporting it. If an overlay is genuinely wrong, that is an"
          echo "M3 correction and belongs in its own commit."
        } | emit_note
        exit 0
        ;;
      *) ;;
    esac
    ;;

  # M3 is the threat-model layer (BRIEF_M3.md): the core, two overlays and the
  # classifier, as prose in threat-models/ at the repository root. That path is
  # outside the scoped tree, so this guard never sees M3's actual deliverables
  # — which is the point. What it does see is a write to src/, patterns/,
  # surfaces/ or scripts/, and under M3 every one of those is out of remit:
  # structure.py is M4, the instruction and manifest packs are M5, SKILL.md and
  # the phase gate are M6, and M3 adds no surface kinds.
  #
  # Reported here with its own message rather than by falling through to
  # note_no_rules, which says "this milestone needs its own rules added
  # here". Once M3 has rules that sentence is false, and a guard that gives a
  # reason it no longer holds teaches a reader to stop believing the message
  # (H-9: answer in the protocol, and say the true thing).
  M3)
    case "$path" in
      *threat-models/*) exit 0 ;;
      *)
        {
          echo "SCOPE — M3 is the threat-model layer, and it writes prose."
          echo "$path is in the scoped tree, and M3's deliverables are"
          echo "threat-models/*.md (BRIEF_M3.md §1, §2)."
          echo
          echo "structure.py is M4; the instruction and manifest packs are M5;"
          echo "SKILL.md and the Phase 2 gate are M6. If a pattern or a kind is"
          echo "genuinely wrong, that is a correction to its own milestone and"
          echo "belongs in its own commit, not inside M3's work."
        } | emit_note
        exit 0
        ;;
    esac
    ;;

  # M3.5 is the hardening pass (BRIEF_M3.5.md): the reviewer against a hostile
  # target. Its remit is the machinery — src/ for the walk, the ledger, recon
  # and the CLI; scripts/ for self_check.py, which P3 makes a finding as it
  # stands; and patterns/ for exactly one rewrite, log.sensitive, which is
  # quadratic on a crafted line.
  #
  # patterns/ is permitted here and was refused under M2. That is a real
  # widening, and it is bounded by the brief rather than by this guard:
  # BRIEF_M3.5.md §2 says no pattern is added and no question changes. A guard
  # cannot check that; a reviewer can, and the positive/negative fixture pair
  # every pattern ships is what catches a changed rule.
  #
  # surfaces/ and threat-models/ are refused by name rather than by omission.
  # That is the D-1 lesson from M3, which cost a failed assertion to learn: a
  # branch written before a directory existed answers "permit" for it silently,
  # so every scoped directory is answered here explicitly.
  M3.5)
    case "$path" in
      *surfaces/*)
        {
          echo "SCOPE — M3.5 hardens the machinery; it adds no reachability classes."
          echo "$path is in surfaces/, and a surface kind decides which entry points"
          echo "enter the ledger at all (P11, NFR-6). New kinds are M8."
          echo
          echo "Fixing how the surface source *reads* files is in remit —"
          echo "src/secrev/surfaces.py is permitted. Changing what it looks for is not."
        } | emit_note
        exit 0
        ;;
      *threat-models/*)
        {
          echo "SCOPE — M3.5 hardens the machinery; the threat models are M3's, and closed."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "A milestone editing them is how a question disappears with nothing"
          echo "reporting it. If an overlay is genuinely wrong, that is an M3"
          echo "correction and belongs in its own commit."
        } | emit_note
        exit 0
        ;;
      *) exit 0 ;;
    esac
    ;;

  # M4 is the structural source (BRIEF_M4.md): the third and last peer candidate
  # source. Its remit is src/ for structure.py, the Parser interface, the CLI
  # subcommand and recon's coverage-gap line; scripts/ for determinism_check.py,
  # which must compare the structure block as it already compares the other two;
  # structure/ for the rule data; and tests/golden/ for the new goldens.
  #
  # patterns/ is refused, and that is a narrowing from M3.5 rather than an
  # omission. M3.5 was permitted patterns/ for exactly one rewrite; BRIEF_M4.md
  # §1 says no pattern is added and no surface kind changes. A structural rule
  # that wants a pattern is a finding about the catalog, recorded.
  #
  # **structure/ is permitted on the assumption Q1 resolves that way, and the
  # refusal below says so.** BRIEF_M4.md §6 Q1 is open: the PRD's §7 tree puts
  # the rule file at patterns/_structure.yaml, while M2 set the opposite
  # precedent by giving surface kinds a directory of their own. If the owner
  # resolves Q1 toward the PRD tree, this case changes with it — a guard that
  # silently permitted both would answer a question the owner has not.
  #
  # Every scoped directory is answered by name, which is the D-1 lesson M3 paid
  # a failed assertion to learn.
  M4)
    case "$path" in
      *surfaces/*)
        {
          echo "SCOPE — M4 adds a candidate source, not a reachability class."
          echo "$path is in surfaces/, and a kind decides which entry points enter"
          echo "the ledger at all (P11, NFR-6). New kinds are M8."
          echo
          echo "src/secrev/surfaces.py is not in remit either: the sources are peers"
          echo "and M4 has no business inside another one (D-11)."
        } | emit_note
        exit 0
        ;;
      *patterns/*)
        {
          echo "SCOPE — M4 adds no patterns. BRIEF_M4.md §1."
          echo "$path is in patterns/. A structural rule that wants a pattern that"
          echo "does not exist is a finding about the catalog, recorded in the"
          echo "ledger — not a pack edited inside the milestone that would benefit."
          echo
          echo "Q1 is answered: the rule file is structure/_structure.yaml, not"
          echo "patterns/_structure.yaml, so this branch stays right. It said to"
          echo "change it only when the owner answered — they did, the other way."
        } | emit_note
        exit 0
        ;;
      # Answered by name, not by falling through to the permit below. A branch
      # written before a directory exists permits that directory by silence,
      # which is the D-1 lesson M3 paid a failed assertion for — and structure/
      # is precisely a directory that did not exist when this case was written.
      *structure/*) exit 0 ;;
      *threat-models/*)
        {
          echo "SCOPE — the threat models are M3's, and closed."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "M4 writes the analysis that answers some of those questions. Editing"
          echo "the questions to suit the analysis is P11 in the small, which is the"
          echo "reason BRIEF_M3.md deferred this milestone in the first place."
        } | emit_note
        exit 0
        ;;
      *) exit 0 ;;
    esac
    ;;

  # M5 is the closure and the two layers that make the review agentic
  # (BRIEF_M5.md): `closure.py` for the reachable artifact set (FR-1.2), and
  # `_instruction.yaml` plus `_manifest.yaml` for FR-3.13 and FR-3.14. Its remit
  # is src/ for the closure walker, recon's gap lines and the CLI subcommand;
  # scripts/ for the determinism comparison; and patterns/ — which every
  # milestone since M1 has refused by name.
  #
  # **That widening is the one thing to read carefully here, and it is narrow.**
  # M2, M3, M3.5 and M4 each refused `patterns/`, because a milestone adding a
  # *source* has no business editing the questions. M5 is the milestone the
  # catalog packs were deferred *to*, so refusing them here would refuse the
  # work — but the permit is **the two filenames the brief names**, not the
  # directory. The first draft permitted the directory and said the bound was
  # the brief because "a guard cannot check that"; the owner's correction is
  # that `BRIEF_M5.md` §1 names two *files*, and a filename is exactly what a
  # guard checks. What a guard still cannot check is the *content* rule — that
  # no existing question changes — and the positive/negative fixture pair every
  # pattern ships is what catches that.
  #
  # **§6 Q2 is answered (owner, 2026-10-07): the packs live in `patterns/`**, so
  # this case rests on a decision rather than on an assumption, as an earlier
  # draft of this comment said it did. The M2/M4 precedent — a directory for data
  # with a different schema and engine — does not apply: these are the same
  # schema and the same `sweep`, and what differs is the *resolution* semantics
  # (FR-3.15, never auto-classify), which M7 reads off `layer`. `layer` has been
  # a validated field since M1 (`ledger.LAYERS`), so the distinction is already
  # in the data and needs no directory. The loader additionally enforces that a
  # pack's filename and its patterns' `layer` agree, so the name this case
  # checks and the semantics the loader checks cannot come apart.
  #
  # Every scoped directory is answered by name, including `.claude/`, which is
  # answered before this dispatch is reached.
  M5)
    case "$path" in
      *surfaces/*)
        {
          echo "SCOPE — M5 maps the closure; it adds no reachability classes."
          echo "$path is in surfaces/, and a kind decides which entry points enter"
          echo "the ledger at all (P11, NFR-6). New kinds are M8."
          echo
          echo "A closure member that no surface kind reaches is a coverage gap to"
          echo "record (FR-3.8), not a kind to add here."
        } | emit_note
        exit 0
        ;;
      *structure/*)
        {
          echo "SCOPE — the structural rules are M4's, and closed."
          echo "$path is in structure/, whose parameters decide which calls count"
          echo "as sinks (STACK.md §8 H-4)."
          echo
          echo "If the closure reveals a structural rule that is wrong or missing,"
          echo "that is an M4 correction in its own commit — or a recorded coverage"
          echo "gap, which is what BRIEF_M3.md did for the patterns M3 wanted."
        } | emit_note
        exit 0
        ;;
      *threat-models/*)
        {
          echo "SCOPE — the threat models are M3's, and closed."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "M5 writes the packs that answer some of those questions. Editing the"
          echo "questions to suit the answers is P11 in the small."
        } | emit_note
        exit 0
        ;;
      # **The two packs by name, and nothing else in the catalog.**
      #
      # This was `*patterns/*) exit 0` for one round, on the stated grounds that
      # "the bound is the brief, not the guard, which cannot check that". That
      # was false, and the owner said so: the brief names two *filenames*, and a
      # filename is precisely what a guard can check. Measured before the fix —
      # `_base.yaml` and `python.yaml` were permitted with no question, so M5
      # could rewrite M1's closed catalog, while this same case refuses
      # `structure/` and `threat-models/` on the grounds that they are closed
      # and a correction belongs in its own commit. `_base.yaml` is in that
      # category. Weakening a pattern deletes candidates from every later review
      # with nothing reporting it, which is the P11 argument this case already
      # makes about the threat models, applied to the tool's oldest input.
      #
      # A new pack of either kind is a brief edit first: the name appears here,
      # which is a `.claude/` write that asks, so the widening cannot happen by
      # accident.
      *patterns/_instruction.yaml|*patterns/_manifest.yaml) exit 0 ;;
      *patterns/*)
        {
          echo "SCOPE — M1's catalog is closed, and M5 adds packs rather than editing it."
          echo "$path is in patterns/, and M5's remit there is exactly two files:"
          echo "_instruction.yaml (FR-3.13) and _manifest.yaml (FR-3.14)."
          echo
          echo "A seed pattern that is genuinely wrong is an M1 correction in its own"
          echo "commit. Weakening one deletes candidates from every later review with"
          echo "nothing reporting it — the same reason this case refuses the threat"
          echo "models (P11, BRIEF_M5.md §1)."
        } | emit_note
        exit 0
        ;;
      *) exit 0 ;;
    esac
    ;;

  # M6 is the procedure (BRIEF_M6.md): SKILL.md, the phase order, the Phase 2
  # gate and the structural test that pins it. The shape of this case is the
  # inverse of M5's — M5 wrote data and code and was refused prose; M6 writes
  # prose and is refused both of the others.
  #
  # Two paths are permitted **by name** rather than by directory, which is the
  # correction the owner made to M5's first draft and the rule that came out of
  # it: a brief that names files names something a guard can check, and
  # declining to check it is a weaker rule arguing for itself.
  #
  # `src/` is refused, and that refusal is the one most likely to need changing.
  # BRIEF_M6.md §6 Q2 asks whether the Phase 2 gate is prose or a mechanism in
  # `run.json`; if the answer is a mechanism, `cli.py` enters M6's remit and
  # this branch is what has to say so. Changing it is a `.claude/` write, which
  # asks, so the widening cannot happen by accident — M5's argument about adding
  # a pack, in the one place where the answer is still open.
  M6)
    case "$path" in
      # The procedure and everything that lands beside it.
      skills/security-review/*|*/skills/security-review/*) exit 0 ;;
      # Protecting a new path means editing the root list the product gate's
      # snapshot walks. Named, because that is the whole of M6's business in
      # scripts/ and a directory permit would also cover check.sh and the
      # self-application check.
      scripts/protected_snapshot.py|*/scripts/protected_snapshot.py) exit 0 ;;
      *scripts/*)
        {
          echo "SCOPE — M6 writes a procedure, not the gate that checks it."
          echo "$path is in scripts/, and M6's business there is exactly one"
          echo "file: protected_snapshot.py's root list, because Q4 put the"
          echo "procedure in the protected set."
          echo
          echo "A gate stage that the procedure needs is a finding to record,"
          echo "not a stage to add here — the rule that held from M1 to M5."
        } | emit_note
        exit 0
        ;;
      *src/secrev/*)
        {
          echo "SCOPE — M6 writes the procedure; the pipeline it drives exists."
          echo "$path is in src/secrev/, and every command the procedure names"
          echo "is already implemented or is named as a later milestone's."
          echo
          echo "If this is the Phase 2 gate: BRIEF_M6.md §6 Q2 is unanswered."
          echo "The three options are prose only, a run.json entry now, or the"
          echo "mechanism specified now and built in M7 beside verify_ledger."
          echo "Answering it by writing the code is the question deciding"
          echo "itself — raise it instead (BRIEF_M1.md §8)."
        } | emit_note
        exit 0
        ;;
      *patterns/*)
        {
          echo "SCOPE — the catalog is closed to M6."
          echo "$path is in patterns/: M1's two packs and M5's two packs, all"
          echo "four of them closed."
          echo
          echo "Running the whole pipeline in order for the first time will want"
          echo "patterns that do not exist. That is a coverage gap to record —"
          echo "the rule that produced M5's input, and it binds M6 again."
        } | emit_note
        exit 0
        ;;
      *surfaces/*)
        {
          echo "SCOPE — M6 orders the phases; it adds no reachability classes."
          echo "$path is in surfaces/, and a kind decides which entry points"
          echo "enter the ledger at all (P11, NFR-6). New kinds are M8."
          echo
          echo "A triggerable surface FR-1.3 names and no kind enumerates is a"
          echo "coverage gap the procedure states, not a kind to add here."
        } | emit_note
        exit 0
        ;;
      *structure/*)
        {
          echo "SCOPE — the structural rules are M4's, and closed."
          echo "$path is in structure/, whose parameters decide which calls"
          echo "count as sinks (STACK.md §8 H-4)."
          echo
          echo "Phase 3's description in the procedure reads these rules; it does"
          echo "not get to change them to make the description simpler."
        } | emit_note
        exit 0
        ;;
      *threat-models/*)
        {
          echo "SCOPE — the threat models are M3's, and closed."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "M6 composes them at Phase 2 (FR-2.1). Editing an overlay so the"
          echo "procedure reads better is P11 in the small, and the three new"
          echo "overlays are M8's. CORE-11 and CORE-18's incomplete starting"
          echo "sets are recorded in TASKS_M6.md and are not M6's to fix."
        } | emit_note
        exit 0
        ;;
      *) exit 0 ;;
    esac
    ;;

  # M7 inverts M6 again. M6 wrote prose and was refused src/ and scripts/ by
  # name; M7 writes the gates, so both are open — but open *by filename*, which
  # is the normal form since M5 and the owner's correction to M5's first draft:
  # a brief that names files names something a guard can check, and declining to
  # check it is a weaker rule arguing for itself.
  #
  # The data directories stay refused by name, not by omission (the D-1 lesson
  # from M3). A gate reads rulesets; it does not get to change what they ask.
  M7)
    case "$path" in
      # The five modules BRIEF_M7.md §2 names, and no other. verify.py is new;
      # ledger.py gains the §7 fields; closure.py and recon.py are items 4 and
      # 5, the two corrections to shipped behaviour M6 could not make.
      #
      # **These fall through rather than exiting, and that is a repair.** An
      # external review of PR #42 measured it: every milestone branch from M3
      # onward ended in `exit 0`, so the content checks below — severity, dedup,
      # multiline, AST, surfaces, ledger-gating — were **unreachable from M3 to
      # M7**. One severity write per milestone through the real hook: M1 and M2
      # note it, M3, M6 and M7 emit only the path note, M3.5 to M5 say nothing
      # at all. The checks had not moved to another milestone; no milestone ran
      # them. Only M7's case is repaired here, because M7's case is the only one
      # M7 added (BRIEF_M7.md §1); M3 to M6 are recorded in TASKS_M7.md item 9.
      src/secrev/verify.py|*/src/secrev/verify.py) ;;
      src/secrev/ledger.py|*/src/secrev/ledger.py) ;;
      src/secrev/closure.py|*/src/secrev/closure.py) ;;
      src/secrev/recon.py|*/src/secrev/recon.py) ;;
      src/secrev/cli.py|*/src/secrev/cli.py) ;;
      # Item 2: the per-tree import allowlist. One file, because that is the
      # whole of M7's business in scripts/ and a directory permit would also
      # cover check.sh, the determinism check and the licence allowlist. Falls
      # through too — the AST check below already skips `scripts/`, which is the
      # one content check that would be wrong here.
      scripts/self_check.py|*/scripts/self_check.py) ;;
      # Phase 2's and Phase 4's gate paragraphs, which M6 wrote as prose naming
      # this milestone. M7 is what that prose names.
      skills/security-review/*|*/skills/security-review/*) exit 0 ;;
      *src/secrev/*)
        {
          echo "SCOPE — M7 writes the gates, not the sources that feed them."
          echo "$path is in src/secrev/, and BRIEF_M7.md §2 names five modules:"
          echo "verify.py, ledger.py, closure.py, recon.py and cli.py."
          echo
          echo "A source that needs changing so a gate reads better is P11 in"
          echo "the small. If this is a sixth module the gate genuinely needs,"
          echo "the brief is what moves — not this list, and not quietly."
        } | emit_note
        exit 0
        ;;
      *scripts/*)
        {
          echo "SCOPE — M7's business in scripts/ is one file."
          echo "$path is in scripts/, and the brief names self_check.py alone:"
          echo "the per-tree import allowlist, item 2, with its STACK.md §2.1"
          echo "amendment."
          echo
          echo "A gate stage the milestone wants is a finding to record, not a"
          echo "stage to add here — the rule that held from M1 to M6."
        } | emit_note
        exit 0
        ;;
      *patterns/*)
        {
          echo "SCOPE — the catalog is closed to M7."
          echo "$path is in patterns/: M1's two packs and M5's two packs."
          echo
          echo "Triaging 2,940 candidates is the first time anyone reads them in"
          echo "bulk, and it will want rules that do not exist. That is a"
          echo "coverage gap to record. Resolving a candidate by changing the"
          echo "rule that asked the question is the gate deciding its own input."
        } | emit_note
        exit 0
        ;;
      *surfaces/*)
        {
          echo "SCOPE — M7 gates the ledger; it adds no reachability classes."
          echo "$path is in surfaces/, and a kind decides which entry points"
          echo "enter the ledger at all (P11, NFR-6). New kinds are M8."
        } | emit_note
        exit 0
        ;;
      *structure/*)
        {
          echo "SCOPE — the structural rules are M4's, and closed."
          echo "$path is in structure/, whose parameters decide which calls count"
          echo "as sinks (STACK.md §8 H-4)."
        } | emit_note
        exit 0
        ;;
      *threat-models/*)
        {
          echo "SCOPE — the threat models are M3's, and closed."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "FR-2.2's gate is about having presented the composed model before"
          echo "reading content. Editing what is composed is M8's, and the three"
          echo "new overlays are M8's too."
        } | emit_note
        exit 0
        ;;
      *) exit 0 ;;
    esac
    ;;

  # M0 is harness repair (BRIEF_M0.md). Its own §2 edits scripts/check.sh, so
  # scripts/ is inside its remit; src/ and patterns/ are the tool and its
  # catalog, which M0 has no business touching. H-6 asks a guard to know what
  # is permitted — the answer to "no rules for this milestone" is to write the
  # rules, not to leave the guard ruleless and call the refusal correct.
  #
  # Every branch here ends in a decision. An earlier draft let M0 fall out of
  # the case and into the M1 severity checks below, which silently gave M0 the
  # rules of a different milestone.
  M0)
    case "$path" in
      *scripts/*) exit 0 ;;
      *) note_no_rules ;;
    esac
    ;;

  *) note_no_rules ;;
esac

body=$(read_field body)
[ -n "$body" ] || exit 0

concerns=""
note() { concerns="${concerns}• $1 "; }

# severity_hint is a legitimate M1 catalog field; deciding a severity is not.
#
# This read "Phase 6 / M6" from M1 until 2026-12-10, and was wrong for five
# milestones: PRD §13 gives M6 only "SKILL.md enforcing phase order and gates"
# and assigned the matrix to no milestone at all. BRIEF_M6.md §6 Q3 settled it
# on M9, where the ratings are rendered. A refusal citing the wrong milestone
# teaches a reader to stop believing the message (H-9), which is why the string
# is corrected here rather than only in the ledger.
printf '%s' "$body" \
  | grep -vE 'severity_hint' \
  | grep -qE '\bseverity\b[[:space:]]*[:=]' \
  && note "assigns or computes a severity — Phase 6, whose matrix is M9 (BRIEF_M6.md §6 Q3). Patterns are questions, not verdicts (FR-3.2)."

# The function-name half, split out on 2026-12-16 so it can be scoped. `triage`
# and `classify` are **M7's own verbs** — Phase 4 is the triage gate — so firing
# this under M7 would answer "assigns or computes a severity" about a write that
# computes no severity, which is a guard giving a reason that does not hold
# (H-9). `severity` above stays live under every milestone, because M7 genuinely
# must not compute one: that is M9's, settled by BRIEF_M6.md §6 Q3.
if [ "$MILESTONE" != "M7" ]; then
  printf '%s' "$body" \
    | grep -qE 'def .*(severity|triage|classify)' \
    && note "defines triage or classification — Phase 4 is M7's gate and Phase 6's matrix is M9."
fi

printf '%s' "$body" | grep -qE 'dedup|deduplicat|seen_locations|\(file,[[:space:]]*line\)[[:space:]]*in ' \
  && note "deduplicates by location — D-6 says two patterns on one line stay two hits, always."

printf '%s' "$body" | grep -qE '\bmultiline\b|re\.MULTILINE|re\.DOTALL' \
  && note "introduces multi-line matching — BRIEF §4 forbids it in M1; cross-line reasoning is a structural rule (M4) by definition."

# Skipped under scripts/, where `scripts/self_check.py` has been AST-based
# since M0 — deliberately, because `shell=True` is a structure question and a
# grep there would be the exact mistake the catalog is designed not to make
# (CLAUDE.md records the reasoning). Objecting to it under M3.5, whose remit
# includes hardening that very file, is the shape that teaches people to click
# through a guard — the same reason M2 does not fire the surfaces heuristic on
# the milestone that owns surfaces.
# Skipped under M4, where the AST is the milestone's entire subject — the same
# reason M2 does not fire the surfaces heuristic on the milestone that owns
# surfaces. A guard that objects to the work it exists to permit teaches people
# to click through it, and that costs every other check in this file its
# credibility.
#
# The objection stays correct for M1, M2 and M7, so it is scoped rather than
# removed. Its own message names M4 as the answer; firing it under M4 would be
# the guard contradicting itself.
#
# **This read "M1, M2 and M3" until 2026-12-16 and was false the day it was
# written**: M3's branch ended in `exit 0`, so nothing after the dispatch ran
# under M3, and the claim named the one milestone that could not reach the
# check. A comment is the second of the three places the stale-mechanism rule
# ranks — read by whoever comes to change the mechanism — and this one told them
# the check covered a milestone it had never seen. M7 is in the list because M7
# is the first milestone since M2 that reaches these checks at all
# (TASKS_M7.md item 9); M3 to M6 still do not, and that is recorded rather than
# repaired.
if [ "$MILESTONE" != "M4" ]; then
  case "$path" in
    scripts/*|*/scripts/*) ;;
    *)
      printf '%s' "$body" | grep -qE '^import ast|^from ast |ast\.parse' \
        && note "uses the AST — that is structure.py, M4. The ledger format has to settle first."
      ;;
  esac
fi

# Skipped under M2, where this is the milestone's entire subject. A guard that
# objects to the work it exists to permit teaches people to click through it,
# and that costs every other check in this file its credibility.
if [ "$MILESTONE" != "M2" ]; then
    printf '%s' "$body" | grep -qE '\bsurfaces?\b.*entry.?point|def .*surface' \
      && note "enumerates surfaces — M2, a separate candidate source with separate semantics."
fi

# Skipped under M7, where this is the milestone's entire subject — the AST-under-M4
# and surfaces-under-M2 precedent, and the same argument: a guard that objects to
# the work it exists to permit teaches people to click through it, and that costs
# every other check in this file its credibility. It also contradicts itself,
# since the note's own answer is "M7".
#
# Unreachable from M3 to M7 until 2026-12-16, so this is the first milestone in
# which the skip was ever needed: before the fall-through repair above, the check
# could not fire under M7 whether or not it was scoped.
if [ "$MILESTONE" != "M7" ]; then
  printf '%s' "$body" | grep -qE '\bunresolved\b.*(count|gate|block)|def verify_ledger' \
    && note "gates on the ledger — M7. Nothing to gate until three sources exist."
fi

[ -z "$concerns" ] && exit 0

reason="SCOPE — milestone scope check (BRIEF_${MILESTONE}.md §1). This write appears to reach
past ${MILESTONE}: ${concerns}
Building it now is not merely early — the brief says each of these gets designed wrong before its
prerequisite lands. If it is genuinely needed, that is a conflict with the brief and should be
raised (BRIEF_M1.md §8 states the rule), not resolved here."

printf '%s\n' "$reason" | emit_note
exit 0
