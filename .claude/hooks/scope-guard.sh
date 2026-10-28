#!/bin/sh
# PreToolUse (Write|Edit) — milestone scope discipline (BRIEF_M1.md §1, §8).
#
# The realistic failure mode when building M1 is not a bug. It is an agent
# adding something that looks like an obvious improvement and is explicitly a
# later milestone: a severity decision, a dedup by location, a `multiline`
# field "for later". Each of those is forbidden by name in the brief, and each
# looks reasonable to anyone who has not read it.
#
# This does not block. It returns `ask`, which puts the call in front of the
# human — BRIEF_M1.md §8: raise a conflict, do not resolve it silently.

set -eu
INPUT=$(cat)

ROOT="${CLAUDE_PROJECT_DIR:-.}"
READER="$ROOT/.claude/hooks/lib/hook_input.py"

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

read_field() {
    printf '%s' "$INPUT" | "$SYSPY" -I -S "$READER" "$1" || {
        echo "scope-guard: unreadable hook payload — refusing (H-1)." >&2
        exit 2
    }
}

# The path filter runs FIRST, and the order is load-bearing. H-6 makes an
# unknown milestone exit 2; with the milestone checked first, that refusal
# would land on every write in the repository rather than on the scoped ones.
# A guard that refuses everything is as useless as one that refuses nothing.
# Normalised before any case below looks at it. An unnormalised `..` did not
# merely over-match here: the harness case answers *before* the milestone
# dispatch, so `…/.claude/../src/secrev/x.py` was asked about and permitted
# where the milestone would have refused it — the precedence inverted.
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
# It *asks*; it does not refuse. Repairing the harness from inside a session
# has to stay possible — `bash-guard.sh` refuses `Bash` against `.claude/` and
# points at Write/Edit for exactly that reason. What was missing is the second
# half of that sentence: it stays *visible*. Until now the only look came at
# commit, by which time the session had already been running with the changed
# guard.
#
# This does not need the milestone, so it is placed before the marker is read:
# an unreadable marker is not "no rules for this state" here (H-6), because
# the rule is the same for every state.
case "$path" in
  .claude/*|*/.claude/*)
    harness_reason="A write to the harness itself: ${path}

This is the layer that writes the project — guards, hooks, agent definitions,
the milestone marker. A change here changes what every later tool call in this
session is allowed to do, and it takes effect immediately, not at commit.

Nothing is refused: repairing a guard from inside a session is deliberate
(STACK.md §8, and bash-guard.sh points here for it). This is the look. Read the
diff as a change to the rules, not to the code: does it narrow what a guard
refuses, remove a check, or widen an allowlist?"
    syspy_ask "$harness_reason" "$ROOT/.claude/hooks/lib/hook_ask.py" scope-guard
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

refuse_no_rules() {
    {
      echo "BLOCKED — milestone ${MILESTONE:-<empty>} has no rules permitting this write, and it"
      # The list is the one a reader can act on: the directories that can
      # actually reach this message. `.claude/` is scoped too and never
      # arrives here — it is answered before the milestone is read, because a
      # repair must not depend on the marker being recognised.
      echo "touches ${path##*/}, which is inside the scoped tree (src/, patterns/, surfaces/,"
      echo "structure/, scripts/, threat-models/)."
      echo
      echo "STACK.md §8 H-6: a guard with no rules for the current state refuses. Not knowing"
      echo "what is permitted is not the same as concluding that everything is."
      echo
      echo "Either .claude/MILESTONE is stale, or this milestone needs its own rules added here."
    } >&2
    exit 2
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
          echo "BLOCKED — M1 is the pattern sweep; the threat models are M3."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "A closed milestone editing them is how a question disappears with"
          echo "nothing reporting it."
        } >&2
        exit 2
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
          echo "BLOCKED — M2 adds a candidate source, not catalog rules."
          echo "$path is in patterns/, and instruction and manifest packs are M5"
          echo "(BRIEF_M2.md §1). If a seed pattern is genuinely wrong, that is an"
          echo "M1 correction and belongs in its own commit, not in M2's work."
        } >&2
        exit 2
        ;;
      # Added when threat-models/ entered the scoped tree (TASKS_M3.md D-1).
      # An assertion written for M3 found this branch letting M2 write an
      # overlay: it refused patterns/ by name and passed everything else, so
      # scoping a new directory did not police it. The catalog's reasoning
      # applies unchanged — a milestone that can write anything has no scope —
      # and the questions M3 writes are checks exactly as a pattern is.
      *threat-models/*)
        {
          echo "BLOCKED — M2 is the surface source; the threat models are M3."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "A closed milestone editing them is how a question disappears with"
          echo "nothing reporting it. If an overlay is genuinely wrong, that is an"
          echo "M3 correction and belongs in its own commit."
        } >&2
        exit 2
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
  # Refused here with its own message rather than by falling through to
  # refuse_no_rules, which says "this milestone needs its own rules added
  # here". Once M3 has rules that sentence is false, and a guard that refuses
  # for a reason it no longer holds teaches a reader to stop believing the
  # message (H-9: answer in the protocol, and say the true thing).
  M3)
    case "$path" in
      *threat-models/*) exit 0 ;;
      *)
        {
          echo "BLOCKED — M3 is the threat-model layer, and it writes prose."
          echo "$path is in the scoped tree, and M3's deliverables are"
          echo "threat-models/*.md (BRIEF_M3.md §1, §2)."
          echo
          echo "structure.py is M4; the instruction and manifest packs are M5;"
          echo "SKILL.md and the Phase 2 gate are M6. If a pattern or a kind is"
          echo "genuinely wrong, that is a correction to its own milestone and"
          echo "belongs in its own commit, not inside M3's work."
        } >&2
        exit 2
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
          echo "BLOCKED — M3.5 hardens the machinery; it adds no reachability classes."
          echo "$path is in surfaces/, and a surface kind decides which entry points"
          echo "enter the ledger at all (P11, NFR-6). New kinds are M8."
          echo
          echo "Fixing how the surface source *reads* files is in remit —"
          echo "src/secrev/surfaces.py is permitted. Changing what it looks for is not."
        } >&2
        exit 2
        ;;
      *threat-models/*)
        {
          echo "BLOCKED — M3.5 hardens the machinery; the threat models are M3's, and closed."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "A milestone editing them is how a question disappears with nothing"
          echo "reporting it. If an overlay is genuinely wrong, that is an M3"
          echo "correction and belongs in its own commit."
        } >&2
        exit 2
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
          echo "BLOCKED — M4 adds a candidate source, not a reachability class."
          echo "$path is in surfaces/, and a kind decides which entry points enter"
          echo "the ledger at all (P11, NFR-6). New kinds are M8."
          echo
          echo "src/secrev/surfaces.py is not in remit either: the sources are peers"
          echo "and M4 has no business inside another one (D-11)."
        } >&2
        exit 2
        ;;
      *patterns/*)
        {
          echo "BLOCKED — M4 adds no patterns. BRIEF_M4.md §1."
          echo "$path is in patterns/. A structural rule that wants a pattern that"
          echo "does not exist is a finding about the catalog, recorded in the"
          echo "ledger — not a pack edited inside the milestone that would benefit."
          echo
          echo "Q1 is answered: the rule file is structure/_structure.yaml, not"
          echo "patterns/_structure.yaml, so this branch stays right. It said to"
          echo "change it only when the owner answered — they did, the other way."
        } >&2
        exit 2
        ;;
      # Answered by name, not by falling through to the permit below. A branch
      # written before a directory exists permits that directory by silence,
      # which is the D-1 lesson M3 paid a failed assertion for — and structure/
      # is precisely a directory that did not exist when this case was written.
      *structure/*) exit 0 ;;
      *threat-models/*)
        {
          echo "BLOCKED — the threat models are M3's, and closed."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "M4 writes the analysis that answers some of those questions. Editing"
          echo "the questions to suit the analysis is P11 in the small, which is the"
          echo "reason BRIEF_M3.md deferred this milestone in the first place."
        } >&2
        exit 2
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
          echo "BLOCKED — M5 maps the closure; it adds no reachability classes."
          echo "$path is in surfaces/, and a kind decides which entry points enter"
          echo "the ledger at all (P11, NFR-6). New kinds are M8."
          echo
          echo "A closure member that no surface kind reaches is a coverage gap to"
          echo "record (FR-3.8), not a kind to add here."
        } >&2
        exit 2
        ;;
      *structure/*)
        {
          echo "BLOCKED — the structural rules are M4's, and closed."
          echo "$path is in structure/, whose parameters decide which calls count"
          echo "as sinks (STACK.md §8 H-4)."
          echo
          echo "If the closure reveals a structural rule that is wrong or missing,"
          echo "that is an M4 correction in its own commit — or a recorded coverage"
          echo "gap, which is what BRIEF_M3.md did for the patterns M3 wanted."
        } >&2
        exit 2
        ;;
      *threat-models/*)
        {
          echo "BLOCKED — the threat models are M3's, and closed."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "M5 writes the packs that answer some of those questions. Editing the"
          echo "questions to suit the answers is P11 in the small."
        } >&2
        exit 2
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
          echo "BLOCKED — M1's catalog is closed, and M5 adds packs rather than editing it."
          echo "$path is in patterns/, and M5's remit there is exactly two files:"
          echo "_instruction.yaml (FR-3.13) and _manifest.yaml (FR-3.14)."
          echo
          echo "A seed pattern that is genuinely wrong is an M1 correction in its own"
          echo "commit. Weakening one deletes candidates from every later review with"
          echo "nothing reporting it — the same reason this case refuses the threat"
          echo "models (P11, BRIEF_M5.md §1)."
        } >&2
        exit 2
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
          echo "BLOCKED — M6 writes a procedure, not the gate that checks it."
          echo "$path is in scripts/, and M6's business there is exactly one"
          echo "file: protected_snapshot.py's root list, because Q4 put the"
          echo "procedure in the protected set."
          echo
          echo "A gate stage that the procedure needs is a finding to record,"
          echo "not a stage to add here — the rule that held from M1 to M5."
        } >&2
        exit 2
        ;;
      *src/secrev/*)
        {
          echo "BLOCKED — M6 writes the procedure; the pipeline it drives exists."
          echo "$path is in src/secrev/, and every command the procedure names"
          echo "is already implemented or is named as a later milestone's."
          echo
          echo "If this is the Phase 2 gate: BRIEF_M6.md §6 Q2 is unanswered."
          echo "The three options are prose only, a run.json entry now, or the"
          echo "mechanism specified now and built in M7 beside verify_ledger."
          echo "Answering it by writing the code is the question deciding"
          echo "itself — raise it instead (BRIEF_M1.md §8)."
        } >&2
        exit 2
        ;;
      *patterns/*)
        {
          echo "BLOCKED — the catalog is closed to M6."
          echo "$path is in patterns/: M1's two packs and M5's two packs, all"
          echo "four of them closed."
          echo
          echo "Running the whole pipeline in order for the first time will want"
          echo "patterns that do not exist. That is a coverage gap to record —"
          echo "the rule that produced M5's input, and it binds M6 again."
        } >&2
        exit 2
        ;;
      *surfaces/*)
        {
          echo "BLOCKED — M6 orders the phases; it adds no reachability classes."
          echo "$path is in surfaces/, and a kind decides which entry points"
          echo "enter the ledger at all (P11, NFR-6). New kinds are M8."
          echo
          echo "A triggerable surface FR-1.3 names and no kind enumerates is a"
          echo "coverage gap the procedure states, not a kind to add here."
        } >&2
        exit 2
        ;;
      *structure/*)
        {
          echo "BLOCKED — the structural rules are M4's, and closed."
          echo "$path is in structure/, whose parameters decide which calls"
          echo "count as sinks (STACK.md §8 H-4)."
          echo
          echo "Phase 3's description in the procedure reads these rules; it does"
          echo "not get to change them to make the description simpler."
        } >&2
        exit 2
        ;;
      *threat-models/*)
        {
          echo "BLOCKED — the threat models are M3's, and closed."
          echo "$path is in threat-models/, whose overlays decide which questions"
          echo "every later review of an archetype asks (BRIEF_M3.md §1)."
          echo
          echo "M6 composes them at Phase 2 (FR-2.1). Editing an overlay so the"
          echo "procedure reads better is P11 in the small, and the three new"
          echo "overlays are M8's. CORE-11 and CORE-18's incomplete starting"
          echo "sets are recorded in TASKS_M6.md and are not M6's to fix."
        } >&2
        exit 2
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
      *) refuse_no_rules ;;
    esac
    ;;

  *) refuse_no_rules ;;
esac

body=$(read_field body)
[ -n "$body" ] || exit 0

concerns=""
note() { concerns="${concerns}• $1 "; }

# severity_hint is a legitimate M1 catalog field; deciding a severity is not.
printf '%s' "$body" \
  | grep -vE 'severity_hint' \
  | grep -qE '\bseverity\b[[:space:]]*[:=]|def .*(severity|triage|classify)' \
  && note "assigns or computes a severity — Phase 6 / M6. In M1 patterns are questions, not verdicts (FR-3.2)."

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
# The objection stays correct for M1, M2 and M3, so it is scoped rather than
# removed. Its own message names M4 as the answer; firing it under M4 would be
# the guard contradicting itself.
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

printf '%s' "$body" | grep -qE '\bunresolved\b.*(count|gate|block)|def verify_ledger' \
  && note "gates on the ledger — M7. Nothing to gate until three sources exist."

[ -z "$concerns" ] && exit 0

reason="Milestone scope check (BRIEF_${MILESTONE}.md §1). This write appears to reach past
${MILESTONE}: ${concerns}
Building it now is not merely early — the brief says each of these gets designed wrong before its
prerequisite lands. If it is genuinely needed, that is a conflict with the brief and should be
raised (BRIEF_M1.md §8 states the rule), not resolved here."

syspy_ask "$reason" "$ROOT/.claude/hooks/lib/hook_ask.py" scope-guard
exit 0
