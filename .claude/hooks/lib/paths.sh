# Protected paths — STACK.md §8 H-4. One definition, sourced by every guard.
#
# H-7 is the reason this file exists: two guards each deciding what "protected"
# means is how the two answers drift apart without either one looking wrong.
#
# The two predicates are not the same set, and the difference is deliberate.
#
#   is_self_application_path — Python under src/ and scripts/. What §2.1 forbids
#   is a construct in code the tool ships or runs.
#
#   is_scoped_path — anything under src/secrev/, patterns/, surfaces/,
#   structure/, scripts/, threat-models/, skills/security-review/ and
#   .claude/. Milestone scope is about
#   what is being built, whatever the file format. The list is kept current
#   here because a comment naming four of seven directories reads as a decision
#   that the other three are out — and it says `src/secrev/`, not `src/`,
#   because that is what the glob says: `src/other.py` is protected against
#   Bash and watched by the snapshot, and is *not* scope-guarded. A comment
#   that rounds the rule up is how the next reader learns a rule that is not
#   there.
#
# patterns/ is in the second and absent from the first, and that is the whole
# point of separating them. The catalog is the tool's *input*: a rule that
# detects `yaml.load` necessarily contains the string `yaml.load`. Running the
# self-application check over it would refuse the catalog for describing the
# construct it exists to find — data read as if it were code, which is the
# mistake this project argues other scanners make. patterns/ still matters at
# least as much as the code (BRIEF_M0.md §3): a rule added or altered without
# review is a check that silently disappears from every later run. That is a
# scope question, and the scope guard asks it.
#
# Two alternatives per directory, never a leading `*` (H-5, as corrected).
#
# `*/src/secrev/*.py` alone needs a leading directory, so it matches only
# because the client happens to send absolute paths — true today,
# undocumented, and not something a control should rest on. `*src/secrev/*.py`
# fixes that and buys `foosrc/secrev/`; the scripts/ equivalent bought
# `transcripts/` and `descripts/`. Spelling the relative case out explicitly
# costs one alternative each and matches neither.
#
# The over-match failed closed rather than open — it refused writes to paths
# this repository does not contain. That is still the wrong behaviour: a
# control that fires on the wrong file teaches people to work around it.

# Lexical normalisation, applied before any of the predicates below.
#
# **Recorded as open in `BRIEF_M4.md` §6 and closed here.** None of these globs
# normalised, so `…/.claude/../src/secrev/x.py` matched the harness case and was
# asked about rather than dispatched to the milestone that would have refused it
# — the harness case answers *before* the milestone, so an unnormalised path
# inverted the precedence rather than merely over-matching. `tests/fixtures/
# .claude/…` produced a question for nothing by the same route.
#
# Lexical and not `realpath`: resolving symlinks needs a process per call and a
# utility whose flags differ between GNU and BSD (STACK.md §1 keeps that class
# out). The two are not equivalent, and the difference is stated rather than
# hidden: with a symlinked component the lexical answer can disagree with the
# real one, and it disagrees in the direction that *over*-matches — our globs
# fire on a segment appearing anywhere, so collapsing `x/..` can only remove
# segments that would have matched, never invent one. Over-matching a guard that
# asks is a question nobody needed; under-matching would be a write nobody saw.
#
# **Call it as its own statement**, never `normalise_path "$(read_field …)"`:
# nested, the reader's `exit 2` ends only the subshell, the outer command
# succeeds, and `set -e` sees nothing — which turned a malformed payload into
# exit 0 in two guards until two assertions caught it.
normalise_path() {
    _np=$1
    # `//` → `/`, then `/./` → `/`, then `x/../` → ``, each to a fixed point.
    # Parameter expansion throughout: `tr -s /` would have been shorter and
    # would have cost a process on every tool call, which is the one thing these
    # hooks are careful about.
    while :; do
        case "$_np" in
          *//*) _np="${_np%%//*}/${_np#*//}" ;;
          *) break ;;
        esac
    done
    while :; do
        case "$_np" in
          ./*) _np=${_np#./} ;;
          */./*) _np="${_np%%/./*}/${_np#*/./}" ;;
          *) break ;;
        esac
    done
    while :; do
        case "$_np" in
          # A leading `../` has no parent to cancel, so it is left alone.
          ../*|..) break ;;
          */../*)
            _np_head=${_np%%/../*}
            _np_tail=${_np#*/../}
            case "$_np_head" in
              */*) _np="${_np_head%/*}/$_np_tail" ;;
              *) _np=$_np_tail ;;
            esac
            ;;
          */..)
            _np_head=${_np%/..}
            case "$_np_head" in
              */*) _np=${_np_head%/*} ;;
              *) _np=. ;;
            esac
            ;;
          *) break ;;
        esac
    done
    printf '%s' "$_np"
}

is_self_application_path() {
    case "$1" in
      src/secrev/*.py|*/src/secrev/*.py|scripts/*.py|*/scripts/*.py) return 0 ;;
      *) return 1 ;;
    esac
}

is_scoped_path() {
    case "$1" in
      src/secrev/*|*/src/secrev/*|patterns/*|*/patterns/*|scripts/*|*/scripts/*) return 0 ;;
      # The surface kinds (M2, TASKS_M2.md C-1): data like the catalog, and
      # scoped like it — self-application does not apply, milestone scope does.
      surfaces/*|*/surfaces/*) return 0 ;;
      # The structural rules (M4, BRIEF_M4.md §6 Q1). Third data directory on
      # the same terms, and absent from is_self_application_path for the same
      # reason patterns/ is: a rule that asks about `eval` names `eval`, and
      # running the self-application check over the question would refuse the
      # tool for describing what it exists to find.
      structure/*|*/structure/*) return 0 ;;
      # The threat models (M3, TASKS_M3.md D-1). Prose rather than data, and
      # read by the reviewing agent rather than by a script — so the mechanism
      # differs from patterns/ and surfaces/ while the failure mode does not: a
      # mandatory question removed here is a check that disappears from every
      # later review of that archetype. Scoped, so an M4 change cannot rewrite
      # the threat model while calling itself structural work.
      threat-models/*|*/threat-models/*) return 0 ;;
      # The procedure (M6, BRIEF_M6.md §6 Q1 and Q4). Prose like the threat
      # models, and scoped for the reason they are: the phase order and the
      # Phase 2 gate decide what every later review *does*, so an unreviewed
      # edit here removes a gate from every run while each one still reports
      # success. H-4's own argument, one level up from the data.
      #
      # **Two segments, which is the second entry here to need them, and the
      # reason is a basename collision rather than breadth.** A bare `skills`
      # would match `tests/fixtures/skills/quiet/SKILL.md`, and the usual
      # remedy — CLAUDE.md's rule that a fixture directory is never named like
      # a protected path — is available only because the *directory* name is
      # not load-bearing there; renaming it would re-identify two goldens,
      # since a candidate id is keyed on the relative path. The real path is
      # known, so there is no reason to buy the over-match: the same argument
      # `tests/golden` was added under.
      #
      # The file itself is not named. `skills/security-review/` is the unit,
      # so the references and templates that land beside `SKILL.md` in M9 are
      # covered by construction rather than by someone adding a second line.
      # A *second* skill directory is not covered, and joins this list in the
      # change that creates it — which is how surfaces/, threat-models/ and
      # structure/ each arrived.
      skills/security-review/*|*/skills/security-review/*) return 0 ;;
      # The harness itself (M4, round 5). Every other entry here is something
      # the project *builds*; this one is what builds it. It was outside this
      # function entirely, so `scope-guard.sh` exited 0 on every write to a
      # guard, an agent definition or a hook — the layer with the most
      # authority in the repository was the one nothing asked about.
      #
      # `Bash` is refused against `.claude/` and `Write`/`Edit` deliberately
      # are not: repairing a guard has to stay possible, and has to stay
      # visible. Visible was the half that was missing — the commit checkpoint
      # saw it only once it was staged, which is after the session had already
      # run with the changed guard in place.
      #
      # Scoped, not self-application-checked: `is_self_application_path` is
      # unchanged, for the reason patterns/ is absent from it. A guard names
      # the constructs it refuses.
      .claude/*|*/.claude/*) return 0 ;;
      *) return 1 ;;
    esac
}

# The files that own an NFR-3 rule. Here rather than inline in
# determinism-guard.sh for the same reason as the two predicates above: one
# definition, so correcting the glob form is one edit and not a hunt (H-7).
#
# surfaces.py is here before it exists (TASK-M2-001). It is a third consumer of
# the walk and a third generator of ids in hits.jsonl, and a guard that starts
# watching after the first write has already missed the write that matters.
#
# structure.py and parser.py are here on the same terms (M4, BRIEF_M4.md C2),
# both before either file exists. structure.py is the fourth consumer of the
# walk and the third generator of ids. parser.py is less obvious and is here
# deliberately: it decides the order nodes are visited in, and a traversal order
# that is not a property of the input reaches the output exactly as os.walk's
# does. It is the inventory.py of the AST, not the catalog.py of it.
#
# The rule *loader* is deliberately absent, matching catalog.py and kinds.py,
# which are also absent. Rule order does reach record order — but that is fixed
# by sorting at the point records are emitted, which is structure.py's job and
# is where the guard should fire.
is_nfr3_path() {
    case "$1" in
      src/secrev/ids.py|*/src/secrev/ids.py) return 0 ;;
      src/secrev/inventory.py|*/src/secrev/inventory.py) return 0 ;;
      src/secrev/sweep.py|*/src/secrev/sweep.py) return 0 ;;
      src/secrev/recon.py|*/src/secrev/recon.py) return 0 ;;
      src/secrev/surfaces.py|*/src/secrev/surfaces.py) return 0 ;;
      src/secrev/ledger.py|*/src/secrev/ledger.py) return 0 ;;
      src/secrev/structure.py|*/src/secrev/structure.py) return 0 ;;
      src/secrev/parser.py|*/src/secrev/parser.py) return 0 ;;
      # closure.py (M5), named **before the file exists** — the step M1, M2 and
      # M4 each took first. A new generator of deterministic output is silent
      # under `determinism-guard.sh` until it is listed here, and the one write
      # that decides traversal order, normalisation and identity is the first
      # one. A determinism check added afterwards is a retrofit onto code
      # composed without it, which is the one requirement that does not survive
      # being retrofitted (D-4).
      src/secrev/closure.py|*/src/secrev/closure.py) return 0 ;;
      # verify.py (M7), the same step a fifth time and the first one that is not
      # a candidate *source*. FR-4.5's verification record carries
      # `window_sha256` and `window_spec`, so the gate stores comparison keys
      # rather than only reading them — determinism-bearing by construction, and
      # FR-4.6's whole trigger table is a comparison of those keys across runs.
      # An assertion in attack.py holds the file **absent** while this name is
      # ahead of it, and says to invert itself on arrival; closure.py's said the
      # same and M5 did invert it.
      src/secrev/verify.py|*/src/secrev/verify.py) return 0 ;;
      *) return 1 ;;
    esac
}
