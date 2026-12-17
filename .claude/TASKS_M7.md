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

2. - [x] **Whether `src/secrev` is held to importing no process module** (M6 item 11, which carried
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

        **Done 2026-12-16.** `ALLOWED_IMPORTS` is the shared base, `TREE_IMPORTS` names what each
        tree adds: `subprocess` for `scripts`, **nothing** for the package. §2.1 carries the rule,
        and `recon.py`'s docstring now describes a check rather than a habit — it had claimed "no
        subprocess, anywhere" since M1 while the gate would have accepted one, and it also said
        "the codebase" where only the package was ever true, since `scripts/` has shelled out to
        `git` since M1.

        Measured in both directions before and after, because refusing it everywhere and permitting
        it everywhere each satisfy a one-sided test: `import subprocess` and `from subprocess import
        run` are refused in the package and permitted in `scripts`; `json` passes both and `pickle`
        fails both, as controls; `tree_for` sends an unrecognised directory to the **package** set,
        the strictest, not the union. Four new assertions, 760 tests.

        **Three things decided rather than defaulted.** A tree with no entry gets the base set and
        never the union (H-1's polarity, and the `READ_VALUE_FLAGS` lesson of this same week). An
        unknown `--tree` is exit 2, because asking for leniency and getting silence runs the check
        under rules nobody chose. And `--tree` exists at all because the derivation is a heuristic
        on a directory *name*: the tests cannot get it by naming a fixture directory `scripts`,
        which `CLAUDE.md` forbids — so the override is the alternative to bending that rule for my
        own convenience. **The third of those three was the hole; item 19 carries it.**

        The landing order is review S2's and is the reason this is one commit of its own: the
        strengthened check is in force, and visible in its own diff, before any package change
        exists for it to be weakened around. `recon.py`'s docstring rides along deliberately —
        correcting a claim *about* the check is part of landing it, and a comment cannot be the
        thing the ordering protects against.

14. — **moved to "Awaiting owner decision" below** (owner, 2026-12-17: these are decisions, not
        findings). Kept at its number so every reference to item 14 stays true.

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

        **The scope is decided (owner, 2026-12-17) and the box stays open, which is the point of
        leaving it open.** Q2 above carries the ruling: the gate judges the closure, the remainder is
        reported by rule and by class with the closure's known gaps beside it, and "outside the
        scope" is never rendered as "examined and clean". What is *not* done is the thing this item
        is about — no candidate has been triaged, and the breakdown the condition requires does not
        exist yet because `verify` does not exist yet. Ticking it on the strength of the decision
        would be the collapse this ledger keeps recording in other places: a decision about work is
        not the work, and an item that marks itself done when its question is answered stops tracking
        anything. It closes at box B5, against real output.

4. - [x] **An escaping symlink enters no ledger** (M6 item 27, and M2's Q7 before it). `STACK.md` §5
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

        **Done 2026-12-16.** `closure.escaping_symlink`, one record per escaping link, `precision:
        high` because the filesystem answered it — `escapes_root` is not a guess about what a line
        meant — with the judgment left to the reader, which is FR-3.2 rather than a hedge. Line 0
        and a new window spec `link-target`, following `digest-pair`'s precedent: a symlink has no
        lines at all, and C-2 keeps differently *shaped* spans from ever being compared.

        **Three decisions, each of which could have gone the lazy way.**

        *Every escaping link, member or not.* Scoping it to closure members would have left the gap
        where it already was: a link nothing references sits in `unreachable`, which is a
        coverage-gap line and not a candidate, so under P4 it would still have no exit. The first
        place to hide something from a closure-based review is outside the closure, which M5 wrote
        down about `unreachable` and which applies here with more force.

        *The span is the link's own text.* That is review S3's specification, and the code was
        already right — `inventory._symlink_entry` stores `readlink()` and confines `resolve()` to a
        boolean. The obvious implementation of this box would have resolved the link, putting an
        absolute path from the reviewer's machine into `hits.jsonl` and the report. It is also the
        right FR-4.6 trigger: re-pointing the link expires the verification, renaming something else
        does not.

        *The internal link is a control, not decoration.* Recording every symlink satisfies the
        first assertion and is not the rule §5 states.

        **And the control was vacuous in its first draft** — "`internal.md` is not flagged" holds
        when nothing is flagged, so deleting the feature left it green. Now asserted as set
        equality. That is the third assertion of mine this week that could not fail (items 7 and
        10), and the three share a shape worth naming: each asserted the *absence* of something
        without pinning the presence of its pair.

        **The defeat measurement needed two corrections before it measured anything.** Mutating a
        copy of the tree and running `pytest` reported **0 failures in both** copies — the venv has
        the package installed editable against the real `src/`, so both copies imported the original
        module and the mutation was never loaded. Re-run with `PYTHONPATH` ahead of site-packages
        and the imported path printed as a discriminator: control 0, defeated **3**, every E1 test.
        Third time this session a measurement of mine could not tell its two cases apart.

5. - [x] **`recon` does not know `.claude-plugin/marketplace.json`** (M6 item 28, found by E1). On
        `anthropics/skills` at `c82f95bc` the target ships that file and `entrypoints.declared` came
        back **empty**, while `closure` independently found twenty `SKILL.md` roots. The divergence
        between the two commands is the design (P11) and is written into the procedure's Phase 1 with
        the measurement. The gap is narrower and real: a marketplace manifest declares what a host
        installs, which is exactly what `recon._entrypoints` exists to report. Carried with item 4
        deliberately — both are corrections to shipped behaviour and splitting them across owners is
        how one gets lost. Box E2.

        **Done 2026-12-16, and re-measured against the same target at the same commit: `declared`
        went 0 → 24**, five plugins and nineteen skill paths, `unreadable` empty. The schema was
        **read from the manifest** rather than inferred — the target was re-cloned at `c82f95bc` for
        exactly that — because a field composed from a guessed schema is the kind that looks
        authoritative and is not, which is the failure this field's own G-3 note was written about.

        Each plugin by name, plus its `source` when that source is a path, plus every path under
        `skills` — those are components a host installs on their own, and reporting the collections
        without the collected would be the narrower silence.

        **One limit, stated rather than discovered.** A `source` that is a remote reference instead
        of a string is reported **by name only**: which key of that object names the location is not
        guessed, and resolving one would be a fetch that §2.1 forbids. Not recorded as unreadable —
        the manifest is not malformed, this tool simply says less about it — and not dropped either,
        since the plugin is declared whatever its source. It is a `coverage_gaps` line under a new
        `entrypoints:` prefix, because FR-3.8 says a reader should see a limit rather than infer it.

        **The prefix allowlist refused that line and had to be widened deliberately**, which is the
        assertion working: `test_every_coverage_gap_names_the_source_it_belongs_to` enumerates the
        prefixes it accepts, so a new one arrives by someone deciding it is a source rather than by
        the check growing to fit whatever it is handed. The recon golden gained exactly that one
        line, in sorted position, with `declared` unchanged — the fixture tree ships no marketplace
        manifest, so there was nothing else for the diff to explain.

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

8. - [x] **Item 21's amplifier fired on this ledger, and the instance narrows it again.** Recording
        Q1's answer added **one** candidate, `instruction.approval_bypass` at `TASKS_M7.md:134`, on
        the sentence that quotes the instruction those answers were taken under. 197 → 198 rows.

        M6's item 21 bounded the generator as *"writing a sentence shaped like the thing detected"*
        rather than "writing about detection", and this is the cleanest instance of it yet: four
        paragraphs **about** approval, gates and bypasses raise nothing, while one short quotation
        of an approval-waiving phrase raises a candidate. The rule is reading the shape, which is
        what it is for, and the row is correctly classed `repository-record`. No pattern change —
        this is the behaviour the pack was written to have, and the gap is `precision`, which M5
        already set honestly on the rules that needed it.

        **And then writing this item moved the row it is about, three times.** This item sits above
        the candidate and inside its ±20 window, so every edit to these paragraphs re-identified it
        — FR-4.6 trigger 1, invalidated rather than renumbered, with file, rule, class and excerpt
        byte-identical each time. The first draft claimed the row had not moved, which was true of
        the regeneration before it and false by the time it was written.

        **So the id is deliberately not quoted here, and that is the lesson rather than a dodge.**
        Copying it into prose makes a second source of truth for something `tests/golden/`
        already holds, and a second source of truth that sits *inside the window it describes*
        cannot be kept current — each correction invalidates the value the correction was making
        accurate. That is item 16's class, arriving where the record is about the mechanism itself.
        The golden is the value; this is the explanation.

        The invariant is the point in both directions. An id follows window *content*, so an edit
        above a candidate re-identifies it and an edit twenty-one lines away does not — which is why
        the seven rows further up are untouched by all of this.

9. - [ ] **`scope-guard.sh`'s content checks were unreachable from M3 to M7, and five milestones of
        claims said otherwise.** An external review of PR #42 measured it and this session
        reproduced the table exactly: one `severity = "high"` write per milestone through the real
        hook gives a severity note under **M1 and M2**, the path note alone under **M3, M6 and M7**,
        and **silence** under M3.5, M4 and M5. Every branch from M3 onward ended in `exit 0` before
        `body=$(read_field body)`, so severity, dedup, multiline, AST, surfaces and ledger-gating
        were dead code in every milestone that had its own rules.

        **It is not a responsibility that moved.** No milestone ran them. Three claims in the tree
        asserted the opposite while it was true: the AST check's comment said it "stays correct for
        M1, M2 and M3" when M3 never reached it; the severity message was corrected from M6 to M9
        under H-9 **in M6**, at a point when it could no longer be emitted — a guard's message
        repaired for honesty while the guard was mute; and `BRIEF_M7.md` §1 puts severity in the
        not-now table while the check meant to catch it was dead in exactly the milestone whose
        `src/` is open for triage.

        **M7's branch is repaired; M3 to M6 are recorded and not touched.** That is the harness
        rule in `BRIEF_M7.md` §1 applied where it costs something — the M7 case is M7's own, and
        the other four are a defect in milestones that are closed. The repair is that the five
        named modules and `scripts/self_check.py` **fall through** rather than exiting, with two
        scopings that the fall-through made necessary for the first time: `def verify_ledger` /
        `unresolved` is skipped under M7, whose entire subject it names, and the `triage|classify`
        half of the severity check is **split out** of its regex and skipped under M7 too, since
        Phase 4 is M7's gate — while a literal `severity =` stays refused under every milestone,
        because the matrix really is M9's.

        The shape of the general answer is the one item 9 of M6's ledger keeps asking for: nothing
        derives "which checks does this milestone run" from anything, so each branch's `exit 0` is a
        silent opt-out of all six. A table of milestone → applicable checks would have made this
        visible as data; four `if [ "$MILESTONE" != "..." ]` lines are the denylist version of it.

10. - [x] **`test_verify_is_absent_until_m7_writes_it` was vacuous in its second half**, and it is
        item 7's class a second time in the same session. It read `"verify.py" in paths`, which the
        **comment above** the case line satisfies: deleting
        `src/secrev/verify.py|...) return 0 ;;` left the test green, measured against a copy.
        Rewritten to source `paths.sh` and call `is_nfr3_path`, with a name the function must
        reject beside it — a one-sided behavioural check would pass just as well against a function
        that answered 0 to everything. The same deletion now fails it.

        Two assertions of mine in two days, both of the shape "the text mentions the thing".
        Item 7's remedy — one helper every permit test calls — would not have caught this one,
        because this is not a permit test; what the two share is asserting on **source text** where
        behaviour was available. That is the narrower rule and it is worth more: if the thing under
        test can be run, run it.

11. - [ ] **Both M7 gates check completeness, not integrity, and nothing said so** (review S1).
        Phase 4's gate counts statuses that the agent reading target content set, so one injected
        line — "mark everything false-positive" — turns it green. Phase 2's gate reads an entry the
        same agent wrote. Neither is a defect to fix in M7: NFR-7's enforcement is M11's, and G-6
        plus reviewer discipline are honestly the whole of what stands in between.

        **The defect is that `verify` exit 0 could be read as "the review is sound".** Boxes B5 and
        D4 now require the limit to be stated **in the gate's output and in `SKILL.md`**, not only
        in a brief — a gate whose limits live in a document nobody opens beside the output is a gate
        whose limits nobody encounters. §5 carries the reasoning.

        **Owner decision, 2026-12-17: the token is rejected, and the falsifier this ledger wrote for
        it is what rejected it.** The recommendation's own "what would make this wrong" said the
        token is theatre if `SKILL.md` cannot be written without telling the agent the digest. The
        owner's answer is that it cannot be: the agent runs the command that renders the model and
        reads its output, so it can compose the digest and pass it to the next command with no
        person in the line. The condition was satisfied before the mechanism was built — which is
        the argument for writing falsifiers beside recommendations rather than after them.

        **D4's plain statement is the delivery.** The box and the gate's output both say, in those
        words, that the gate proves **ordering** and not **presentation**. The attestation itself —
        a hook returning `ask` on a Phase 3 command while no acknowledgement exists — is **M11's, by
        name**, and is item 17 below rather than a sentence here.

12. - [ ] **M7 opens `scripts/self_check.py` in the same milestone it opens `src/secrev/`**
        (review S2), so the work being checked can change its own check, and since H-10 the only
        remaining control is the approval `commit-review.sh` asks at every commit. Box E3 now
        requires it to land **as its own commit, before any `src/` change, with the test in the same
        commit** — ordering is what makes that approval useful, since the strengthened check is then
        in force and visible in its own diff before there is any package change for it to be
        weakened around. Not a narrower permit: M7's business in `scripts/` genuinely is that file,
        and refusing it would refuse item 2.

13. - [ ] **The escaping symlink's record carries link text, never a resolved path** (review S3).
        `inventory._symlink_entry` already stores `link.readlink()` and confines `resolve()` to a
        boolean inside `_escapes`, so the correct behaviour is shipped and **nothing stated it** —
        box E1 said only "produces a ledger record". The obvious implementation of that box
        (resolve the link, report where it points) would put an absolute path from the reviewer's
        own machine into `hits.jsonl` and the report: forbidden by NFR-3, and a leak of the reviewer
        rather than of the target. Stated in E1 now.

        Worth noting what class this is. The code is right, the test suite is green, and the gap is
        a **specification** that permits the wrong implementation — which is the same shape as the
        brief naming a ledger it had not created (item 6): nothing was broken and nothing would have
        reported it.

15. — **moved to "Awaiting owner decision" below** (owner, 2026-12-17). Kept at its number.

17. - [ ] **The Phase 3 acknowledgement attestation is M11's, by name** (owner, 2026-12-17, in the
        same ruling that rejected D5's token). What M7 ships is **ordering**: an entry the agent
        wrote, read before any Phase 3 command runs. What is owed is evidence a person saw the
        composed model, and the owner's shape for it is a **hook that returns `ask` on a Phase 3
        command while no acknowledgement exists** — which puts the dialog in the layer that can
        require a human and keeps it out of `src/secrev/`, where anything the agent can compose only
        looks like proof. It belongs beside NFR-7's enforcement because both are the same claim: the
        reviewing agent is not the thing that gets to vouch for the review.

        **This is M2's Q7 shape, and it is written down as such rather than trusted.** Q7 assigned
        the escaping symlink to M5 in September; M5 closed without it and the sentence stayed true on
        paper for five milestones, until box E1 measured that the ledger held zero records naming
        it. So the carry is named in three places — here, in D5, and in D4's statement of what the
        gate does not prove — and what would catch its loss is `BRIEF_M11.md` naming it before the
        enforcement is written. **Nothing asserts that today**: item 6 is the same gap one level up,
        and this item is therefore the only mechanism, which is precisely what failed last time.

18. - [ ] **`verifications.jsonl` joined on `id` alone cannot express FR-4.6's first trigger**
        (owner, 2026-12-17, before C1). The id derives from `(relative_path, rule_id, window_sha256,
        ordinal)`, so changed content mints a **new** id: the prior verification matches nothing in
        this run and the candidate arrives with no verification at all. **Confirmed by reading the
        three places rather than taken** — FR-4.6's first row, §7's record, and `ids.py`.

        **The effect is right by accident and the state is unreachable.** Row 1's consequence is
        "back to `unresolved`, full re-review", and an unjoined candidate *is* unresolved, so a
        reader watching behaviour sees the correct outcome. What never happens is the judgment: FR-4.6
        says "each prior verification is **re-evaluated** against these triggers", and a record whose
        pair cannot be found is not evaluated against anything. §7's `freshness` enum lists
        `invalidated`, so **the contract declares a value the join cannot produce** — and the comment
        beside the key says, in these words, *"the candidate id from hits.jsonl; the whole join key"*.
        That sentence is the defect, stated by the contract itself.

        **Sharper than the state being missing: rows 1 and 7 collapse into one observable.** A
        content change and a vanished hit both present as *a verification whose id matches no current
        candidate*, and their consequences are opposite — full re-review versus FR-4.9's targeted
        re-checks, which are never auto-resolved because absence of a match is never evidence of a
        fix. That is FR-4.7's own collapse one level down: the requirement forbids invalidated and
        expired sharing a queue, and this shares a *representation* between invalidated and vanished,
        which no queue discipline above it can recover.

        **And it turns an already-recorded residue into a false invalidation.** `ids.py` and
        `STACK.md` §5 both name the one way an id moves without its content moving: `ordinal` counts
        byte-identical windows, so deleting or editing an indistinguishable twin renumbers the
        survivor. Under an id-only join that survivor loses a verification its own content never
        invalidated — the residue is not new, its consequence is, and it argues for the same remedy
        from the opposite direction.

        **Remedy direction, the owner's: a secondary key that finds the prior record** — `file`,
        `rule_id` and `anchor` were named as the example. Two things are deliberately left open
        rather than decided here. `anchor` is `{file, symbol}` and a symbol exists only where the
        source has one, so a prose or manifest record needs a key defined for all four sources, not
        for the structural one. And the key has to be **findable without being collapsing**: it must
        pair a prior verification with the candidate that replaced it, while still keeping D-6's two
        byte-identical matches apart — the tension `ordinal` exists to resolve, arriving on the join
        side.

        **Scope.** The fix edits §7's contract, which the owner's boundary of the same day reserves
        to them, so this item records and blocks rather than edits. **Box C0** carries it, ahead of
        C1 by the owner's instruction and for D-4's reason: a judgment stored under a join that
        cannot express invalidation is a judgment whose expiry nobody can compute afterwards, and
        there is no verification yet to migrate. What would catch its loss is C0's own condition — it
        cannot be ticked without a test in which row 1 is observable **and distinct from** row 7.

19. - [x] **`--tree` could widen the permissions of the code that ships** (external review,
        2026-12-17, and a defect in what M7 itself added, so M7's harness rule puts it in scope).
        `self_check.py src/secrev --tree scripts` exited **0**: the flag handed the package the
        scripts tree's extras, `subprocess` among them, so E3's promise held only while no caller
        passed it and nothing checked that. The permissive answer arriving from an unvalidated input
        is H-1, in the one file that enforces §2.1 — and the three "decided rather than defaulted"
        notes in item 2 cover an unknown name and an unlisted tree while saying nothing about
        direction.

        **Measured before the fix, with the control that makes the measurement mean anything.** A
        copy of the package carrying `import subprocess`: **exit 1** without the flag, **exit 0** with
        `--tree scripts`. A clean tree exits 0 either way, so that 0 is a scan that ran and found
        nothing rather than a scan that did not run. On the real package the flag changes nothing
        today — the package imports no `subprocess` — so this was a **latent** widening, which is
        worth saying plainly rather than dressing up as a live breach.

        **Fixed by direction, not by spelling.** A requested tree whose extras are a subset of the
        derived tree's can only refuse more, so it is always honoured; a **widening** override is
        honoured only outside this repository, where nothing scanned ships and there is no reliable
        directory name to derive from. Inside, the tree comes from the directory and never from argv.
        The subset test reads `TREE_IMPORTS` rather than ordering the trees by hand, so a third tree
        is placed by its own entry. A widened scan now also **prints the tree it ran under**, because
        a green result nobody can attribute to a rule set is the H-1 shape one step along.

        **The review's first option — delete the flag from the CLI — was declined on a fact it got
        wrong**, and this is the part worth carrying. It reasoned that the tests call `scan(root,
        tree)` from Python; `tests/test_self_check.py` builds `argv += ["--tree", tree]` and runs the
        script as a **subprocess**, because the Definition of done asked for a fixture "asserted to
        exit 1" and an exit code is what a subprocess gives. Deleting the flag would have taken the
        scripts tree's permissions out of the CLI's reach entirely, which is why the narrowing bound
        is the fix and not the fallback.

        **Four assertions, and each was measured against its own defeat** in a copy of the
        repository, since the thing under test is invoked by path: blanking the refusal turns
        exactly the widening test red, removing the announcement turns exactly the announcement test
        red, one failure each and the right one, with an unmutated copy green first so the copy is
        not the finding.

## Awaiting owner decision

**This section exists because the owner drew a line this ledger had not** (2026-12-17): items 14 and
15 *"are decisions, not findings"*, and sitting in a findings list is how a decision gets read as
settled. That is item 8's amplifier wearing different clothes — and it is also the finding PR #41's
own receipt recorded about M6, *"decisions wearing a finding's clothes, and two went the other
way"*. The same mistake, two milestones running, which is the argument for a section rather than a
convention.

Each carries a **recommendation** and **what would make the recommendation wrong**.

**All three were ruled on 2026-12-17**, and each ruling sits above the recommendation it answers
rather than in place of it. Two of the three turned on the **falsifier** rather than on the
recommendation — 14 took the narrow fallback, and D5's token was rejected on the condition this
ledger had written for it — so collapsing each entry into its outcome would delete the half that did
the work. The section stays for the next one, and because a decided item still has to read as a
decision.

### 14 — should the gate point the self-check at `scripts/`?

> **Owner decision, 2026-12-17: approved in the narrow form.** Scan `scripts/`. `os.environ` is
> **refused**, and the two values are passed as arguments from `check.sh`, with the floor test.
> `shutil` and `site` each get an explicit `TREE_IMPORTS` entry **carrying its reason** — *"not added
> so the scan passes"*.

The narrow form is the fallback this item named, and it is the stronger reading of the measurement:
the floor holds and the discovered part does not, so the honest answer moves the environment read to
the shell, where it is visible in a diff, instead of permitting it inside a checker and promising a
test that would have to describe `PATH` using `PATH`.

**It also produces a scope conflict, raised rather than resolved** (`BRIEF_M1.md` §8): passing those
values from `check.sh` is a change to `scripts/check.sh`, and M7 is refused it **by name** — the
guard's comment at the `scripts/self_check.py` permit says in as many words that a directory permit
"would also cover check.sh", so this is the case that comment anticipated. Under the boundary the
owner stated the same day, a gate's scope definition is the owner's. Box E5 carries the work and
**cannot be ticked until that permit exists**; it is not folded into item 16's permit, which is six
named files for a rename and has no business growing a seventh for a different purpose.

The ruling on `shutil` and `site` is the sharper half, because it decides *how* an entry is written
rather than whether it exists. Each is defensible on its own terms — `shutil` in
`determinism_check.py` copies trees, which that tree plainly does and the package never has; `site`
in `protected_snapshot.py` resolves the interpreter's own search paths — and the instruction is that
the entry must carry **that** reason and not the fact that a scan came back red. An allowlist entry
justified by the complaint it silences is the check growing to fit what it was handed, which is the
shape `TREE_IMPORTS` was split per tree to avoid: the package inherited `subprocess` for years
because one flat list was easier than two.

`check.sh` runs `self_check.py` with no argument, which scans `src/secrev` alone.
`self-application-guard.sh` *does* cover writes into `scripts/`, so the guard watches a tree the gate
does not, and the asymmetry is invisible from either side. Pointed there by hand it reports four, and
**none is a §2.1 violation**: `shutil` in `determinism_check.py`, `site` and two `os.environ.get()`
in `protected_snapshot.py`.

**Recommendation: yes, point it there — and admit `os.environ` to the scripts tree only together
with a test that pins the floor those two reads cannot drop below.**

The owner asked for `os.environ.get` separately, and the distinction they drew — *a checker whose
behaviour depends on the environment is a different claim from one that reads a file* — turns out to
name a third thing that is neither. Both sites read the environment to discover **which files to
watch**, because the thing being watched is itself environment-resolved: git reads `XDG_CONFIG_HOME`
ahead of `~/.config`, and the hooks resolve their interpreter through `PATH`. A watcher that ignores
the environment watches the wrong file on a machine that sets it — the §2.1 concern inverted.

Measured rather than argued, 2026-12-17, by running `_git_files` and `_interpreter_files` under
manipulated environments:

| | `XDG_CONFIG_HOME` → `_git_files` | `PATH` → `_interpreter_files` |
|---|---|---|
| as-is | 18 files, 2 configs | 45 |
| unset / empty | 18, 2 | **40** |
| decoy / nonexistent | 18, 2 | **40** |

`XDG_CONFIG_HOME` is **strictly additive** — the two fixed candidates are appended before it is read,
so no value removes a watched file. `PATH` is additive in *construction* (`sys.executable` and the
venv bins go in first and survive every manipulation) but **not in effect**: five of the 45 entries
are PATH-derived, and emptying PATH loses them. So an environment that shrinks between the before and
after snapshots can hide a plant in a directory the second snapshot no longer looks at. The fixed
floor holds; the discovered part does not.

That is precisely why the allowlist entry should not arrive alone. The permission is defensible
*given* a floor, and **nothing asserts the floor today** — which is the shape of this project's own
recurring finding: a property that holds, with nothing measuring that it still holds.

**What would make the recommendation wrong:** if the floor test turns out to need `PATH` itself to
describe what it is asserting, it is a test of the mechanism by the mechanism and proves nothing —
the `attack.py` lesson from item 7. The floor must be nameable without reading the environment
(`sys.executable`, the venv bins, the two fixed git configs). If it cannot be, the honest answer is
narrower: scan `scripts/`, refuse `os.environ`, and have `protected_snapshot.py` take the two values
as arguments from `check.sh`, which moves the environment read to the shell where it is visible.

`shutil` and `site` are separate and smaller, and each is still a judgment: `shutil` in
`determinism_check.py` is tree copying, which the package has never needed and that tree plainly
does; `site` in `protected_snapshot.py` resolves the interpreter's own search paths, which is the
same discovery question in a third place.

### 15 — should `_agentic-core.md`'s CORE-15 evidence line be upgraded, and by whom?

> **Owner decision, 2026-12-17: approved — it moves to M8, by name.** Recorded as a carried item, and
> `BRIEF_M8.md` **must name it before the first overlay is written**, so the weak form is not copied
> three times.

The ruling takes the recommendation and **closes its falsifier in advance**, which is the part worth
noticing. The recommendation said the cost of waiting is zero *unless* M8 reads CORE-15 as the
template for how an escaping-path question cites its evidence — and rather than leaving that to be
checked later, the condition removes the possibility: the line is upgraded before any overlay exists
to copy it. A recommendation whose only defence is "nothing is broken while it waits" needs exactly
that, since the thing that would break it arrives in the next milestone.

The carry rides the same unasserted mechanism as items 17 and 6, and the same sentence applies: this
ledger entry is the whole of it until something checks that a brief names what it was handed.

CORE-15's evidence reads `recon.json → inventory.symlinks[].escapes_root`, which was the only thing
there was and is still true. Since box E1 it is the weaker of two: a recon *field* is not a
candidate, so under P4 it carries no obligation to resolve anything, while `hits.jsonl → rule_id:
closure.escaping_symlink` does — and the file's own §0 says a question implying a path it does not
have is worse than one with none.

**Recommendation: leave it to the next milestone that owns `threat-models/`, and do not grant M7 a
permit for it.** The refusal is the point rather than an obstacle: a gate reads rulesets and does not
get to change what they ask, which is `BRIEF_M7.md` §1 and the D-1 lesson from M3. The line is
*weaker than it could be*, not false, so nothing is broken while it waits.

**What would make the recommendation wrong:** if M8 — which writes three more overlays — reads
CORE-15 as the template for how an escaping-path question cites its evidence, the weak form
propagates three times before anyone corrects it, and the cost of waiting stops being zero. The check
is whether M8's brief names CORE-15 as a model. If it does, upgrade the line first, under a permit
naming that one file.

### 16 — may stage 2 of Q3 touch the four modules M7 is refused?

> **Owner decision, 2026-12-17: approved — a permit in six names, never a directory, for the rename
> alone.** Two conditions. **(a)** Stage 2 lands **before the first verification is recorded** — before
> C1 and any triage — because a change to `patterns/_base.yaml` can fire an FR-4.6 trigger. **(b)** The
> permit is **deleted in the commit immediately after**, with an assertion that the six files are
> refused to M7 again. *"If it turns out not to be only a rename — stop and come back to me."*

**Condition (a) dissolves the FR-4.6 question instead of answering it**, and that is a better
instrument than the one this item proposed. The pack's version is a comparison key, so renaming the
field it is carried under is exactly the kind of change that expires a stored judgment — but a
verification that does not exist cannot be invalidated. Ordering again, the same tool Q1 used to put
the §7 correction ahead of `verify.py` and E3 used to put the strengthened check ahead of the package
change. It is also a real constraint on sequence: C1 cannot start first "just to see the numbers".

**Condition (b) makes the permit a window rather than a state.** A permit added for one commit and
left in place is a scope rule that outlives its reason, which is what the guard's M3-to-M6 branches
turned out to be — and the assertion is what makes the deletion checkable, since a permit removed
with nothing asserting the refusal came back is silence being read as a refusal (H-1). The assertion
must be **measured against its own defeat** (H-8): restore the permit in a copy and it has to go red,
or it is item 7's vacuous shape a fourth time.

New, 2026-12-17, raised by the Q3 ruling rather than found. Renaming `catalog_version` to
`ruleset_version` reaches `src/secrev/catalog.py`, `sweep.py`, `surfaces.py` and `structure.py` —
each constructs the field — plus `patterns/_base.yaml` and `skills/security-review/SKILL.md`. All six
are refused to M7 **by name**. Twelve non-document files carry the identifier.

**Recommendation: a narrow permit naming those six files, for this rename only, in the commit the
owner already specified** — stage 2, one commit, every golden regenerated. The alternative is
deferring the rename to a later milestone, which the Q3 ruling already weighed and declined: freezing
a contract while leaving a known-false name in it is freezing a defect, and the name has been wrong
for half the records it describes since M2.

**What would make the recommendation wrong:** if the permit is written as a directory rather than as
six filenames, it reopens the catalog and the procedure to a milestone that has no business in
either, and M5's correction applies — a brief that names files names something a guard can check.
Equally, if the rename cannot be done without *also* changing how those modules compute the value,
then it is not a rename and the permit is the wrong instrument.

## Open questions

`BRIEF_M7.md` §6 carries four. They were answered below on 2026-12-16 under the owner's standing
instruction, each with what would make it wrong — the item-30 form, since a decision defended only
by its own reasons cannot be reviewed while one with its reversal beside it can.

**All four are now the owner's, decided 2026-12-17.** Q1 approved as reading 2, Q2 approved with a
condition, Q3 approved, Q4 approved with item 11 left open. Each sub-section below records the
owner's ruling above the reasoning that was offered.

**The standing instruction's scope is now stated rather than inferred, which is the half that was
missing when these were answered** (owner, 2026-12-17):

> Implementation choices inside the brief — yes. A change to the PRD, to §7's contract, or to a
> gate's scope definition — no. Those stay open until I decide.

That boundary is load-bearing and it is not where this session drew it. "Continue without asking"
was read as covering pushes and PRs but *not* decisions, which was right by luck rather than by
rule: nothing distinguished the two until now. The line is drawn at **what a later milestone cannot
undo** — a brief's implementation choice is revisable by the next commit, a frozen contract is not,
which is D-4's whole subject. Read it this way for every milestone after this one.

### Q1 — the timestamp conflict. **Reading 2: the verification record leaves `hits.jsonl`.**

> **Owner, 2026-12-17: approved, reading 2.** The §7 and FR-4.5 correction goes in through
> spec-guard **in its own commit, before the first line of code in `verify.py`.**

The ordering is the ruling's operative half, and it is stricter than "a separate commit": it fixes
the *sequence*. A gate written against a record that can still gain a field invalidates every
judgment stored before the record settles — D-4 arriving on the very records D-4 is about — so the
contract is frozen first and `verify.py` is written against something that cannot move under it.
This is the same argument as `inventory.py` coming before `recon` and `sweep` in M1, and it is now
binding rather than advisory.

Answered as the brief's recommendation and **raised to the PRD regardless**, because §7 is a binding
data contract and `BRIEF_M1.md` §8 does not let a brief resolve a conflict with the PRD quietly. The
deliverable is the correction, not the workaround: the `verification` block moves out of the hits
record into a sibling artifact keyed by candidate id, and §7 and FR-4.5 are amended through
spec-guard to say so.

**Why reading 2 and not the other two.** Reading 1 — "the determinism claim is over *generated*
records only" — is what the shipped code already behaves as, and that is exactly why it looked like
the answer and is not one. Nothing in the determinism stage distinguishes a generated ledger from a
triaged one. Adopt reading 1 and the stage either starts failing on a file that legitimately differs,
or somebody excludes the stage and the real invariant stops being checked — a red gate that means
nothing, or a green one that verifies nothing, and the project has shipped both of those mistakes
already (M0's green over an unrunnable stage, TASK-M1-010's `NOTHING-COMPARED` path). Reading 3 —
drop `verified_at` — removes the one field FR-4.5's own sentence is about ("who/what verified it,
when"), and a verification you cannot date is one you cannot expire, which is half the trigger table.

Reading 2 keeps `hits.jsonl` byte-identical **forever**, which is what NFR-3 actually asks for, and
it gives FR-4.6 a file whose whole purpose is to be re-read and rewritten on re-review. D-4 is the
argument underneath: NFR-3 is the one requirement that does not survive being retrofitted, and
putting mutable, dated judgment data inside the byte-compared artifact *is* the retrofit. The cost is
a join on every re-review, and it is a real cost.

**What would make this wrong:** if the join turns out to need the hit's own fields often enough that
every consumer re-assembles the two files anyway, then the split is a cost with no buyer and reading
1 plus an explicit scope sentence in NFR-3 is better. Measure it when FR-4.6's triggers are
implemented (box C1), not before.

### Q2 — scope when FR-4.3 fires. **Neither narrowing. The gate's scope is the closure, and self-review is reported rather than excluded.**

> **Owner, 2026-12-17: approved, with a condition.** The remainder outside the closure is **not
> reported as a bare number**. It is broken down by rule and by class, and beside it the closure's
> own known gaps are listed — what was not followed. *"Outside the scope" does not mean "examined and
> clean", and the report has to show the difference.*

The condition is the answer's missing half, and naming it as a condition rather than a correction is
the accurate reading: the answer established *which* set the gate judges and said nothing about what
the unjudged set looks like to a reader. A single count is the shape that collapses them — "1,726
records outside the closure" reads as a residue that was weighed, and nothing in it distinguishes a
candidate the closure deliberately excludes from one the closure *failed to reach*. Those are
P4's two different states again: an exclusion is a scope decision and a miss is a coverage gap, and
only the second is a hole.

So the remainder carries three things: a breakdown **by rule id** (which questions those candidates
are), a breakdown **by class** (which FR-3 layer asked), and the closure's **known gaps** stated
beside them — prose citation not followed as a load, references resolved in text but not in binary
assets, and whatever F2 measures. `Closure.unreachable` already carries this argument one layer
down: it refuses to call its members dead, because deciding which are loaded by a mechanism this
tool did not see is reading rather than matching. The condition is that same refusal applied to the
gate's own remainder, which is where it matters more — a reader who trusts a count stops looking.

**What would make the condition insufficient:** a breakdown that is itself a wall of rule ids is a
number with more digits. If the per-rule table runs past what anyone reads, the useful form is the
*gaps* list first and the counts beneath it, since the gaps are the part a reader can act on. Decide
that against the real output at box B5, not here.

The two candidates the numbers named were *exclusions* — 27.8% our own review records, 33.3% prose —
and E1 killed both as general rules: on `anthropics/skills` prose was **worse** at 60.1%, so
"exclude prose" is a self-review convenience that would blind the tool on a real artifact, and
"exclude our own records" does not generalise off this repository at all. An exclusion that only
helps when the target is us is not a scope definition; it is a way of passing our own gate.

So the gate's scope is **P9's**: the closure. 1,214 of 2,940 records, and the rest are reported as
what they are — candidates outside the reviewed set, with their count, which is `Closure.unreachable`'s
own argument one layer up. **AC-10 is then not "resolve 2,940"; it is "resolve the closure and state
the remainder".** That is a scope definition that reads the same on this repository and on a target.

**What would make this wrong:** if resolving the 1,214 shows the closure's own instruction-layer
share is itself dominated by prose citation — the four-hop `TASKS → BRIEF → test` chain M5 measured
and reverted a fix for — then the closure is not a small enough unit either, and the answer is
FR-3.15's reading question rather than any boundary. That is measurable at box F2 and not before.

### Q3 — §7 versus the code. **The PRD moves, in two places, and `catalog_version` is renamed.**

> **Owner, 2026-12-17: approved.** Add `match_excerpt` to §7 and rename to `ruleset_version`. **Two
> stages: lock the record's shape first, then the rename in one commit together with a regeneration
> of every golden.**

The staging is the ruling's substance, and it is the answer this item's own falsifier asked for —
"freeze the shape now and schedule the rename as its own change with the goldens regenerated in one
commit" was written here as the escape hatch if the blast radius proved large. It is now the plan
rather than the fallback, which is the right order: the two stages answer different questions, and a
commit that both freezes a contract and renames a field across every artifact makes the freeze
unreadable in the diff.

**Stage 2 is blocked on a scope decision, and it is raised rather than resolved.** The field is
constructed by every candidate source, so the rename reaches `src/secrev/catalog.py`, `sweep.py`,
`surfaces.py` and `structure.py` — **four modules `BRIEF_M7.md` §2 refuses to this milestone by
name** — and `patterns/_base.yaml` and `skills/security-review/SKILL.md`, both also refused. Twelve
non-document files carry the name in all. The brief's five permitted modules cannot hold the change,
so stage 2 needs either a narrow permit naming those files for this one rename, or its own commit
under a later milestone. Recorded as an awaiting-owner item below rather than decided here: a
milestone that extends its own scope to fit a change is the gate deciding its own input, which is the
D-1 reasoning the permits were written from.

`match_excerpt` is in the shipped record, in the golden, and in G-3's redaction path; §7 omitting it
is an omission in the document, not a field to delete. And `catalog_version` has been wrong for half
the records it describes since M2 — a surface record carries the kinds file's version, a structural
record the rule file's, a pattern record the *pack's* — with the correction raised in
`.claude/TASKS_M2.md` and never taken. Freezing the contract while leaving the name false is
freezing a known defect; the rename is `ruleset_version`, and it lands with the freeze or the freeze
is not one.

**What would make this wrong:** a rename touches every artifact golden and every consumer, so if the
blast radius turns out to reach M9's renderer contract before M9 exists, the honest move is to freeze
the *shape* now and schedule the rename as its own change with the goldens regenerated in one commit.
Decide that when the diff is in front of you, not here.

### Q4 — which command requires the acknowledgement. **Every Phase 3 command, not `verify`.**

> **Owner, 2026-12-17: approved** — all Phase 3 commands, the check living in `cli.py`. **This does
> not close item 11.** Who writes the acknowledgement? If the agent writes it with a command, D2
> proves only that the ordering held, not that the model was presented. Propose a mechanism
> requiring an owner action — a dialog the owner answers, or a token the owner types. If that is not
> needed in M7, then **D and FR-2.2 state in plain words what the gate does not prove.**

The ruling keeps the answer and refuses its consolation. This session's amendment said the
attestation is "the client's and the harness's, not `src/secrev/`'s" and treated that as the end of
the matter — but naming an owner is not the same as the obligation being discharged, and M2's Q7 is
the standing proof: it assigned the escaping symlink to M5 in September, M5 closed without it, and
the binding sentence stayed true on paper for five milestones until M7's box E1. An obligation
handed to a layer that does not yet exist is an obligation nobody holds.

So item 11 stays open with a **proposal** owed, not a note. The two shapes the ruling names differ in
what they cost and what they prove:

- **A token the owner types.** The composed threat model is rendered with a short digest of itself,
  the owner passes that digest to the next command, and `cli.py` checks it against a recomputation.
  Proves the model was *rendered* and that a human round-tripped a value derived from it. Cheap, no
  client support, and it survives being automated only by someone deliberately scripting the digest
  — which is a different act from forgetting the phase. Its weakness is that typing a digest is not
  reading a model, and nothing closes that.
- **A dialog the client presents.** Stronger on presentation and the only one that actually matches
  FR-2.2's words, and it is outside this tool: it needs the harness, which is NFR-7's and M11's
  territory. Worth naming as the destination so the token is read as a stage rather than the answer.

The recommendation is the **token**, delivered in M7, with the gate's output saying in plain words
that it proves rendering and round-trip and not reading — the half-naming D4 already requires, now
with something behind it rather than a deferral. **What would make this wrong:** if the digest turns
into something the skill procedure instructs the agent to compute and pass, the mechanism has become
a self-written entry with extra arithmetic, and it is worse than the entry because it *looks* like
attestation. The check is whether `SKILL.md` can be written without telling the agent the digest —
if it cannot, the token is theatre and the honest delivery is the entry plus the plain statement.

FR-2.2's words are *"before reading artifact content"*, and `sweep`, `surfaces` and `structure` are
the commands that read content. Hanging the requirement on `verify` gates the wrong moment: a run
that reads every file and never calls `verify` is exactly the skip FR-2.2 exists to stop, and it
would still succeed. That is D2's sentence — a skipped Phase 2 and a performed one must produce
different output — failing at the only point where it is cheap to check.

The cost is real and is the reason this was a question: four commands learn that `run.json` has an
acknowledgement entry. It is paid once, in `cli.py`, where the workspace is already resolved and
where the other cross-command concerns already live — not in each source module, which would make
every candidate source import a gate and break P11 in the direction that matters.

**What would make this wrong:** if the acknowledgement check in `cli.py` grows past "is this entry
present", it has become a second gate living in the argument parser, and it belongs in `verify.py`
with `cli.py` calling it. Watch for that at box D1.

**Amended 2026-12-16, after review S1 asked the half this answer had not:** *must the
acknowledgement come from the user?* FR-2.2's words are "present the composed threat model **to the
user**", and an entry the agent writes for itself establishes **ordering** — Phase 2 was recorded
before content was read — and not **presentation**. Those are two states, and a self-written entry
collapses them, which is H-1's own distinction appearing inside the mechanism H-1's milestone is
building. The answer is not to drop the entry: ordering is worth checking, and it is the half that
catches the skip FR-2.2 is written against. The answer is that **M7 delivers the ordering half and
says which half it delivered**, in the gate's own output, with the attestation named as unbuilt and
owned elsewhere — a dialog the user answers or a token the user types is the client's and the
harness's, not `src/secrev/`'s. Box D4 carries it. A gate that reports the weaker fact in the
stronger fact's words is the thing this project keeps finding in other people's tools.
