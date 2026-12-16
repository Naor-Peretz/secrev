# TASKS_M7 — M7's ledger

The live record for M7: decisions as they are taken, findings as they arrive, and the carried
obligations M6 named this milestone as owner of.

**Created before `BRIEF_M7.md` referenced it**, and committed in its own commit ahead of the brief.
That ordering is not ceremony. M5 recorded, as a finding about itself, that `BRIEF_M5.md` §1 pointed
at `TASKS_M5.md` for a full commit before the file existed, and that nothing asserts a brief's named
ledger exists; M6 created its ledger first for that reason and carried the missing assertion
forward. It is carried again below, unfixed, because it is harness work.

## The harness rule for this milestone

A harness finding that arises during M7 is **recorded here and not fixed**, unless it is a defect in
something M7 itself adds. `BRIEF_M7.md` §1 states it. M5 held it across twenty-two boxes with the
guard assertion count unchanged; M6 held it except once, recorded with what would make the call
wrong stated beside it; M4, which did not have the rule, spent eighteen of twenty-two commits on the
harness.

The exception stays narrow and testable: *did this milestone introduce it?*

## Decisions

1. - [x] **`d4d197e` is kept, not reverted** (2026-12-16). M6's item 30 recorded a scope call — a
        `harness.yml` repair made inside a milestone whose brief excludes harness work — and named
        `git revert d4d197e` so that reversing it would cost one command. It is now an ancestor of
        `main`. **Kept**, because the commit repaired a CI step whose expression had matched no line
        since 29 November, and reverting would put that back: the project would hold a check that
        reads as "the suite can fail" while defeating nothing, which is the H-1 collapse the whole
        harness exists to refuse. The scope objection was real and is answered by the record rather
        than by the revert — item 30 states the reasons, states what would make the call wrong, and
        names the revert. A decision defended only by its own reasons cannot be reviewed; one with
        its reversal written beside it can.

        What the call does **not** license is a second one. `BRIEF_M7.md` §1 names item 36 in the
        exclusion table rather than letting it be inherited, for exactly that reason.

## Carried from M6, open

2. - [ ] **Whether `src/secrev` is held to importing no process module** (M6 item 11, which carried
        it from `TASKS_M5.md:1110`). Answered in substance on 2026-12-13 and **assigned here by
        name**: hold it, because measuring the cost found none — nothing under `src/secrev/` imports
        `subprocess`, `multiprocessing`, `pty`, or any `os` exec or spawn member. The obstacle was
        structural: `ALLOWED_IMPORTS` is one flat allowlist over two trees, and all five
        `subprocess` imports are in `scripts/` — `codeql_check.py`, `deps_audit.py`,
        `determinism_check.py`, `license_check.py`, `protected_snapshot.py` — which must invoke
        `git`, `pip-audit` and the CodeQL CLI. So the package inherits a permission it has never
        used and an `import subprocess` added there today passes the gate in silence.

        Mechanism: a **per-tree allowlist**, the shape this project already uses twice — a version
        per pack rather than per catalog, a permit per filename rather than per directory. It is
        `scripts/self_check.py` plus a `STACK.md` §2.1 amendment, both of which M6 was refused by
        name. Box E3.

3. - [ ] **What is in scope when FR-4.3 fires** (M6 item 23; `BRIEF_M7.md` §6 Q2). The first
        end-to-end self-review produced **2,940 unresolved candidates** — pattern 1,655, closure
        1,214, structure 42, surface 29 — and FR-4.3 blocks the report while any is `unresolved`, so
        AC-10 becomes blocked by arithmetic the moment `secrev verify` exists. The closure is only
        41% of the total, so narrowing the closure alone does not answer it.

        The two narrowings the numbers already name: the **27.8%** produced by this project's own
        review records, and the **33.3%** sitting in prose. **E1's measurement bears on both and
        narrows neither comfortably**: on `anthropics/skills` prose dominance was *worse*, 60.1%, and
        the top instruction rule fired 88 times across 30 files — so "exclude prose" is not a
        self-review convenience, and "exclude our own records" is not a rule that generalises off
        this repository. Answered before any candidate is triaged (§3), because resolving two
        thousand and then deciding what was in scope is deciding scope by what was convenient to
        finish.

4. - [ ] **An escaping symlink enters no ledger** (M6 item 27, and M2's Q7 before it). `STACK.md` §5
        says such a symlink "is itself a candidate (a closure question, per P9)", unconditionally;
        `CLAUDE.md` restates it; FR-1.2 agrees from the other side, calling an unresolvable closure
        member "a finding candidate, not an omission". **The documents agree and the code does not
        meet them** — so there is nothing to raise and weakening the sentence is the wrong direction.

        Measured on a built target with one escaping link and one internal one: `recon.json` records
        both correctly, all five commands exit 0, and `hits.jsonl` holds **one** record, a surface
        candidate, with **zero** naming the escaping link. `closure.py` never reads `escapes_root`.

        **It matters more from here than it did in M5.** M7 owns the gate that blocks a report while
        any hit is `unresolved`, and a candidate that never enters the ledger can never *be*
        unresolved — so the escaping symlink is invisible to the one check designed to catch an
        unexamined thing, and the check reports success. H-1's shape in the product rather than the
        harness, in the first place a hostile target would put something. Box E1; the false analogy
        in `closure.py`'s docstring goes with the fix.

5. - [ ] **`recon` does not know `.claude-plugin/marketplace.json`** (M6 item 28, found by E1). On
        `anthropics/skills` at `c82f95bc` the target ships that file and `entrypoints.declared` came
        back **empty**, while `closure` independently found twenty `SKILL.md` roots. The divergence
        between the two commands is the design (P11) and is written into the procedure's Phase 1 with
        the measurement. The gap is narrower and real: a marketplace manifest declares what a host
        installs, which is exactly what `recon._entrypoints` exists to report. Carried with item 4
        deliberately — both are corrections to shipped behaviour and splitting them across owners is
        how one gets lost. Box E2.

## Raised during M7, not fixed here

6. - [ ] **Nothing asserts that a brief's named ledger exists** (carried from M5 through M6, still
        unfixed). `BRIEF_M5.md` §1 pointed at `TASKS_M5.md` for a full commit before the file did.
        M6 and M7 both created the ledger first, which answers the instance and not the class: the
        next brief can repeat it and nothing will say so. Harness work, so recorded rather than
        fixed. The shape of an answer is an `attack.py` assertion reading the `TASKS_M*.md` reference
        out of each brief and holding that the file is there — the same device as the
        Definition-of-done check that refuses an unticked box below the marker.

7. - [ ] **Every permit assertion in `attack.py` is vacuous since H-10, and only an attempted
        defeat found it** (2026-12-16, while adding M7's own). The shape is
        `rc == PASS_THROUGH and not asks(out)`, used by M5's and M6's permit tests and by M7's
        first draft. It cannot fail: a milestone branch that *lacks* a permit falls through to the
        directory note, which emits text and exits 0 — and since H-10 made the guards report
        instead of ask, `asks(out)` is false for a note as surely as for silence. So the assertion
        says "this write was not blocked", which has been true of every write under every milestone
        for two and a half weeks.

        **Measured, because the first draft of M7's permit test looked fine and was not.** Two of
        the five named permits were deleted in a copy with the live guard untouched, run as a delta
        against an identical unmutated copy: **zero added failures**. With the assertion rewritten
        to "the guard said nothing" — `scope_note`, and the note empty — the same defeat adds
        **exactly one**, and it is the right test. That is H-8 doing the only thing it is for: the
        guard was correct and the check on it was not, and nothing but an attempted bypass
        distinguishes those.

        **A silent permit and a noted permit are different states**, which is H-1's own distinction
        arriving inside an assertion rather than inside a gate. M7's is fixed; **M5's and M6's are
        not**, and they are not this milestone's to fix — the harness rule in `BRIEF_M7.md` §1 says
        a finding that is not a defect in something M7 adds is recorded here. The shape of the
        answer is one helper that every permit test calls, rather than six call sites each spelling
        the condition for themselves, which is the derivation question item 9 of M6's ledger keeps
        asking in other places.

## Open questions

`BRIEF_M7.md` §6 carries four, none answered at the time this ledger was created:

- **Q1 — FR-4.5 puts a timestamp inside `hits.jsonl` and NFR-3 forbids one.** The conflict this
  brief raises, and the milestone's central question. Three readings are stated there and none is
  chosen here. M6's Q2 is the precedent: raising the conflict is what corrected FR-2.2, and
  resolving it inside the brief would have lost that.
- **Q2 — what is in scope when FR-4.3 fires.** Item 3 above.
- **Q3 — does the PRD's §7 listing need correcting, or does the code?** `ledger.Hit` carries
  `match_excerpt`, which §7 does not list, and `catalog_version`'s name has been wrong for half the
  records it describes since M2, with the correction raised in `.claude/TASKS_M2.md` and never
  taken. Freezing the contract is this milestone's deliverable, so the divergence has to be settled
  rather than inherited.
- **Q4 — which command requires the Phase 2 acknowledgement.** `verify` leaves a run that never
  reaches `verify` ungated; every Phase 3 command fires it before content is read, which is what
  FR-2.2 asks for, at the cost of four commands learning about a fifth's artifact.
