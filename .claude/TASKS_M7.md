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
        than by the revert — M6's item 30 states the reasons, states what would make the call wrong,
        and
        names the revert. A decision defended only by its own reasons cannot be reviewed; one with
        its reversal written beside it can.

        What the call does **not** license is a second one. `BRIEF_M7.md` §1 names `TASKS_M6.md`
        item 36 in the exclusion table rather than letting it be inherited, for exactly that reason.
        (The ledger is named because this one has its own item 36 since `8438493`, a different
        thing — see item 37.)

29. - [x] **Eight rulings on the external review of PR #42** (owner decision, 2026-12-28), taken
        after a review raised three security findings, a false `CLAUDE.md` claim, a commit-scope
        objection, a deferral with no owner, and two decisions that had been taken in code. They are
        recorded here as a group because they were given as one, and each **lands in** its own
        commit on this branch. **This box records that they were decided, not that they are done** —
        landing is tracked in item 25, which names where each one landed and is **now ticked, for
        the recording only**: the work four of them assign stays open in items 26, 31, 32 and 33.
        That is the distinction the ledger has got wrong three times: a box ticked with one of eight
        present, an obligation reading as discharged the moment it is written in the past tense, and
        item 25's own closing paragraph sending a reader to a ticked box and to one that did not
        exist (round 42, F1). The
        number is 29 and not 2, because 2 is live in **items 12 and 19** and in `BRIEF_M7.md`'s box
        **E3**, and this ledger keeps numbers fixed so every such reference stays true. Cited by
        item, not by line: the first version gave three line numbers, two of which the same edit had
        already moved — a pointer that goes stale at the next insertion, inside the sentence
        arguing that references must not go stale.

        The standing instruction for this work was explicit — work to the end without
        coming back, decide in the safe direction where something does not hold as described, record
        the decision **and what would make it wrong**, and stop only for a CONFIRMED security
        finding with no available fix.

        1. **The forged cache is fixed** rather than recorded: a cache hit recomputes the decision
           from the stored output and `commit_review.py` reports a cache-served verdict at the level
           it reports `--no-verify`. Item 25 carries the mechanism and the KNOWN LIMIT it does not
           close.
        2. **`CLAUDE.md`'s `git commit` claim is corrected in its own commit**, code and prose kept
           apart, and the mechanism sweep is **run again** because the first run missed one. Items
           12 and 21 carry both, below this one.
        3. **The symlink narrowing is accepted as a narrowing**: the link's text is judged lexically
           against the root before the destination is touched. **The bound is not restated here** —
           item 26 carries exactly which text still reaches a `stat`, and it carries it *because*
           the first version of that entry stated a bound which was false. Repeating it under the
           owner's name would put a retracted claim back. `STACK.md` §5's "never followed" is
           corrected to say when a `stat` follows and why.
        4. **The reviewer's reach outside its working directory is to be measured, not assumed**,
           and the measurement goes in `pr_review.sh`. The container becomes **item 33**, with a
           milestone.
        5. **`f2ff362`'s mixed scope is an approved exception**, not a history rewrite: it is to be
           recorded with the owner's reasoning and with what that reasoning does not cover.
        6. **The CI reviewer becomes M8's first box**, before any other work there, and finding 4's
           container goes in the same box. `BRIEF_M8.md` must name both.
        7. **`ci.yml` gains 3.13 and 3.14.** A 3.13 failure is a finding to fix, not a reason to
           drop the version.
        8. **`escapes_root` is D-4 and the ruling is to add a field**: §7 gains
           `destination: inside | outside | unknown` while `escapes_root` stays as it is, `true` for
           unknown too, so the safe direction is kept and existing consumers do not break. The PRD
           change goes through spec-guard **in its own commit, before the code**.

        **What would make ruling 8 wrong**: if any consumer ever branches on `destination` without
        handling `unknown`, the field becomes a second place to get the same question wrong — which
        is the objection to `escapes_root` arriving one field over. The mitigation is that
        `escapes_root` remains the exit-bearing answer and `destination` is a reason, never a gate.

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

26. - [ ] **An in-root symlinked component is still followed to its destination** (the recorded
        remainder of owner decision 3, 2026-12-28). `_escapes` answers from the link's text where the
        text can answer, and touches nothing but our own root in doing so. Text that stays *inside*
        the root, or that crosses a symlinked component, falls through to the resolution that
        follows. So `sub/viacomp -> ../out/f.txt`, with `out -> ../outdir`, is still `stat`ed — and
        if `out` pointed at an autofs mount, the review would still reach it.

        **The bound this entry first claimed is false, and review found it the same round** (F7):
        "the destination is touched only when the text names no path outside the root" is denied by
        the paragraph above it, since crossing a symlinked component is exactly what makes the text
        decline. `l -> comp/../../../../outside`, with `comp` an in-root link, is followed however
        plainly it points away. A stated bound is worse than none — a reader checks the bound rather
        than the code — and this one contradicted its own first sentence. §5 now says it the other
        way round.

        Closing the rest needs a resolver that stops at every component and asks about each — which
        is reimplementing path resolution, the abstraction that produced three separate defects
        earlier in this milestone (item 24, F1). **`STACK.md` §5 states the remainder** rather than
        describing the narrowing as a fix, so a reader is not told the class is closed.

        **The first version of this entry gave the remainder as the only one and was wrong twice,**
        both found by `pr-reviewer` in round 25 and both since fixed. The traversal followed *every*
        link before `_escapes` was asked anything, because `os.walk` classifies an entry with
        `DirEntry.is_dir()`; and the lexical answer was unsound in the direction this entry called
        safe, because `..` after a symlinked component is applied by the kernel to the destination.
        A guarantee stated in a binding document on the strength of one function, while a second one
        upstream of it did the thing the guarantee forbids, is the H-1 shape — and the reviewer
        found both by reading the traversal this entry never mentioned.

27. - [ ] **An unreadable directory leaves the review with no trace** (round 28, F12; owner
        milestone **M8**, with the `recon` coverage work). `_scandir_walk` catches `OSError` and
        yields nothing, which is `os.walk`'s own behaviour with no `onerror`, so no entry is built —
        and `recon.json`'s `unreadable` is filled from entries, so it cannot name a directory. A
        directory at mode 000 hides everything under it and no `coverage_gaps` line says so, which is
        the H-1 collapse the four "present but not read" fields exist to prevent, in the one case
        they cannot see.

        The skip itself is pre-existing — `TASKS_M3.5.md` records it for `exclusions_applied` — and
        what was new was a docstring saying `recon.json` reported it. That claim is removed. Fixing
        it properly needs an entry kind for something that is not a file, or a second channel from
        the traversal to `recon`, which is a shape decision and not a line.

28. - [ ] **`pr-reviewer` cannot re-run a pytest reproduction in pre-commit mode** (round 29, F13
        **CONFIRMED** and F14; round 30, F20 **CONFIRMED**; owner milestone **M8**, in the same box
        as the container). Under `--permission-mode dontAsk` the documented command is refused
        before anything starts, and `pytest` is not installed in the interpreter the review has
        either. It produced a deadlock worth recording: three rounds running, the reviewer wrote
        "looks fixed, but its reproduction was not re-run" and relisted the finding as a `note`,
        which R6 refuses as a downgrade without a resolution — so F5 through F8 stayed blocking on
        an inability rather than on a defect, while being fixed and measured here.

        **The first statement of this was itself a security finding, and it is the sharpest of the
        **Five rounds of mutation reported a branch as caught while its mutation no longer applied**
        (round 33). `drop the prefix symlink test` had gone stale against the refactor, and the
        runner printed `caught -> <did-not-apply>` beside it — a false green behind a stale pattern,
        which is the quietest form this branch's instrument defect has taken. Repairing it showed the
        branch genuinely unpinned: nothing covered round 25's F2, the case the branch exists for.
        `d -> sub/deep/dir` with `l -> d/../../real.txt` collapses by text to a path *above* the
        root while the kernel lands inside it, so text crossing an in-root symlink cannot say where
        the link leads and the pre-check must decline. Without that, an ordinary in-root link is
        reported as escaping — a false claim about the target, in the direction that costs a reader
        their trust. Now pinned by
        `test_text_crossing_an_in_root_symlink_declines_rather_than_answering`, and the repaired
        mutation is caught by it and two others.

        Six stale patterns in all were repaired this round, and **the runner itself was wrong a
        second time**: it matched only `FAILED` lines, so a mutation that breaks the syntax produces
        collection `ERROR`s and zero `FAILED`s and read as *not caught*. It now matches both and
        falls back to the exit code.

        **A target could stall the review by writing one file, and only a cost measurement found
        it** (round 32, F24, **CONFIRMED**). `_prefix_role` called `root.resolve()` — a `realpath`,
        one syscall per component — **once per prefix**, so the walk was quadratic in the length of
        a link's text. Measured through the public `walk()`: one dangling link naming a 2 KiB path
        cost 10.8 seconds, five cost 9.3, ten cost 18.0, against 0.01 for ten short ones. Cost is
        linear in the number of links, so a thousand 2 KiB links extrapolates to about half an hour
        — a denial of service from a file a target writes, which is precisely what decision 3 exists
        to prevent and what this module already bounds for file *contents* via `--max-file-bytes`.
        Neither `STACK.md` §5 nor this ledger mentioned the cost, and the loop reads as cheap, which
        is why five rounds of review over the same function did not see it.

        **The first fix was the wrong half, and the benchmark that cleared it is why** (round 33,
        F24 again and F26). Resolving once per call was right and was not the cost: `resolve` is one
        call per *link* either way, while the cost grows with the **number of components**. The
        round-32 benchmark used 48 components of 40 characters and reported 0.02 seconds with the
        defect fully present; at 1,000 one-character components the same text still cost
        1.8 seconds, and ten such links 17.8. (The 10.8-second figure recorded for "a 2 KiB link"
        was a 4,079-byte one; corrected here rather than left to read as a measurement of something
        else.) The ledger's "0.02, 0.03 and 0.01 seconds" was
        therefore about a different input, and the test written beside it counted `resolve` calls,
        which are identical under both shapes — **a fix measured against a shape that does not
        exercise the defect, and a test that passes while it is present.** That is this branch's
        instrument defect arriving in a benchmark, after arriving in a mutation runner's regex and
        in a recorder watching the wrong call.

        Three per-prefix costs, found by profiling rather than by reading, and each fixed:
        `Path.is_relative_to` rebuilds each path's parents, so the role test was quadratic — 1.03 of
        1.29 seconds on 3.14 and 1.32 of 1.55 on 3.12 for a 500-component link — and now compares
        component tuples, measured at 1,000 components as 1.674 seconds against 0.001 with every
        role identical; `_collapsed` built a `Path` per prefix and now yields tuples, a caller
        materialising one only for a prefix it will `lstat`; and a dangling target whose first
        component is missing had every later prefix `lstat`ed anyway, so the shortest missing prefix
        is remembered and anything extending it is skipped, which is sound because what is not there
        cannot be a symlink, and only the *shortest* is kept because a `..` makes the next prefix
        shallower. Ten links of 1,000 components: **17.8 seconds to 0.071**.

        **That bound was false too, and in the same way: it measured only missing components**
        (round 34, F24 and F26 again). The skip fires when a component *is* missing; a target that
        **ships the directories** is skipped nothing and every prefix is reached. 1,900 real
        directories and one link naming the deepest cost 2.0 seconds, five cost 7.9 — against a
        0.034-second "worst a target can write" recorded here one round earlier. Two more costs, both
        in prefixes that exist:

        - `Path(*prefix)` parses and allocates per component, so **deferring** the build was not
          enough when every prefix reaches it. `os.lstat` on a joined string (`_as_text`) took 0.106
          seconds over 1,903 prefixes against 0.679, and 0.072 against 0.995 on 3.12, with identical
          answers — the reviewer's measurement. `lstat` joined `ALLOWED_OS_ATTRS` for it.
        - Both loops walked the same prefixes and the second learned nothing. `_lexically_outside`
          now reports how many leading prefixes it confirmed plain and `_dangling_escapes` starts
          there. **That is also the principled form of F5's fix**: the old conflation was "declined"
          silently becoming "inside", and an index that says *where* the first loop stopped is what
          distinguishes them.

        Measured after both: **2.0 seconds to 0.49 for one link, 7.9 to 0.87 for five**, on a tree
        whose own walk costs 0.31. `_collapsed` still copies its stack per prefix, which is
        quadratic; its mutation stays in the suite as **not pinned** rather than being removed,
        because no assertion claims that cost is gone.

        The test now carries **both shapes** — a target naming components that do not exist, and one
        that ships 300 of them. **And it counts `Path` *constructions*, which is round 35's
        correction**: counting `Path.lstat` saw a build only where `.lstat()` was called on the
        object, so the reviewer put the per-prefix build back inside `_collapsed` and inside
        `_as_text` and every assertion still held, at 18 times the cost. "Each of the five has a
        mutation caught by that test alone" was therefore false in the commit that wrote it — the
        second time this item has recorded coverage it did not have, and the reason the claim is now
        stated as a count rather than as a property.

        Counted per `_escapes` call the figures are **9 against 924 and 311**, and the 9 is constant
        at any depth. Getting there removed the last per-prefix object churn: `_inside_root` used
        `Path.is_relative_to`, which iterates `self.parents` and so builds a `Path` per level — 101
        of the 110 constructions in a 100-component call. It compares component tuples now, which is
        `_prefix_role`'s fix one level up, and nothing in either loop reaches that method at all.

        The counts are taken **below the root only**, because the root's own depth is not the
        target's doing: `root.resolve()` costs about three `lstat`s per level of wherever the
        temporary directory sits, and a whole-walk limit failed on correct code at a root ten levels
        deep while passing at nine (round 35, F29). A default pytest path is about five, so the
        assertion was one directory from failing for a reason that had nothing to do with the code.

    - **Three more from round 35, all recorded and two fixed.** `//<root>/real.txt` was reported as
      escaping (F28): `Path` keeps `//` as a *distinct* anchor while Linux opens the same file
      through either, so no prefix of the root matched and the role came back `away`. That is an
      ordinary in-root link called an escape, and `STACK.md` §5's accepted over-report does not cover
      it — that one is about text which genuinely leaves the tree. `_collapsed` now folds a `//`
      anchor to `/`. A second count was false in the same shape as the first (F27): `self_check.py`
      said the package "calls exactly two `os` members" while the paragraph admitting `lstat` sat
      directly below it, unread by the sentence above.

      **The third is not fixed and is a cost that went up** (F30). A link whose destination *exists*
      pays for both the text check and the resolver, where before the change it paid only the
      resolver: five links to the deepest of 1,900 directories cost 2.017 seconds against 0.735 on
      3.14, and 2.306 against 1.219 on 3.12. It is recorded rather than removed because the worst
      case per link **fell** — the most expensive link measured before the change was dangling at
      about 0.8 seconds — and because the text check is what the escape-reporting rule needs. The
      figures above cover dangling links; this one is the existing-destination case, stated here so
      the record is not read as covering both.

        **It was then too broad a second time, one round later** (F23), which is this milestone's
        own case-versus-class lesson inside a prompt. The replacement said that where a
        reproduction was a pytest run the finding should be settled through the ledger — and the
        reviewer answered it by writing a scratch script that imported `tree/src` and reproduced
        F5, F6 and F17 without pytest and without an installed package. So a pytest reproduction is
        not unreproducible; only `pytest` itself is absent. Worse, "settle it through the ledger"
        hands the resolution to a record the reviewed agent writes, and
        `pr_review_verdict.py` restricts only `recorded-open` — `answered` is accepted even for a
        confirmed security finding — so nothing mechanical would have caught it. The prompt now
        says to reproduce the behaviour with a scratch script and to quote the refusal if that is
        refused too, and says in as many words that a ledger entry claiming a test passes is not an
        answer. **Both corrections came from the reviewer confirming something about its own
        instructions**, which is the one thing in this loop neither gate can check.

        **The first statement of this was itself a security finding, and it is the sharpest of the
        thirty rounds** (F20). The fix above said the reviewer "cannot execute anything" — in the
        prompt, in the hook and in this item — and the next round disproved it by running
        `attack.py`, `self_check.py` and `determinism_check.py` inside the export. The permitted
        shape is `bash-guard.sh`'s own: an existing script runs, while a flag after the interpreter
        (`python3 -m pytest`), an environment assignment before the command, and `ln -s` are
        refused. So the boundary is the *form* of the command and not Bash as a whole.

        Overstating it switched off the execution half of an agent built to execute (H-8) — and
        worse, it walked past R3. `recorded-open` is refused only for a finding that is `security`
        **and** `CONFIRMED`, so a reviewer told it can never confirm anything would let a working
        exploit be closed by recording it from round 3, which is the one rule the owner made
        unconditional. A general claim inferred from one refused command, written into the
        instrument that acts on it: the measurement defect of this branch arriving in the prompt
        rather than in a test runner. The prompt now gives the measured boundary and says to try
        the command.

        **The attempt to fix it was wrong twice and is reverted rather than iterated on.** It wrote
        the path of `$ROOT/.venv/bin/python3` into the review directory, and (a) addressed a cause
        this session had assumed and never measured — the comment blamed "the absence of pytest" —
        while the actual blocker is the permission layer; and (b) would have been unsound had it
        worked, because `.venv/` is not a protected path and is git-ignored, so a planted
        interpreter, `.pth` file or pytest plugin never appears in the diff. `async-check.sh` and
        `scripts/check.sh` already say that in as many words, which makes this the project
        rejecting its own idea — and the comment had called it "the same standing as `claude`
        itself", which is false: `claude` is not inside the reviewed tree.

        A fix needs **both** an interpreter from outside the repository, built from the pinned
        requirements, **and** a permission mode that lets the review run it. Either alone is no fix,
        and the second half is the same question as **item 33**, the container.

36. - [ ] **A pytest run that crashed is indistinguishable by exit code from one that found a bug**
        (measured 2026-12-28, round 2 F2; pre-existing in `scripts/check.sh`; **owner milestone M8**,
        with the other gate work, since `check.sh` is the product gate and M7 is writing `verify`).
        `_gate_script` — which the pytest stage reaches through `sys_gate_script` — is explicit that
        "anything outside {0, 1, 2} is *could not run*, not *ran and found something*", and names 3
        (internal error), 4 (usage) and 5 (nothing collected) as arriving intact. That is H-1
        enforced in the one place the gate can enforce it. **It depends on pytest reporting 3, and
        pytest does not always.** Restoring item 35's broken wrapper on 3.11 gives exit **1**, with
        `INTERNALERROR` printed and **no summary line at all** — no "N passed", because the suite
        never finished. The gate recorded a crash as a finding, which is the collapse the comment
        above that mapping says it prevents.

        The tell is the **absent summary**, not the status, and nothing reads it. The shape of an
        answer is for the pytest stage to require a summary line in the output and exit 2 when there
        is none — a check on the *evidence that the stage ran*, which is what H-1 is about, rather
        than a wider status table that pytest can walk past again.

        **Two corrections to this entry, both from the round that opened it** (F3, F4). It first
        named `run()` as the function with the mapping. `run()` is the opposite: `"$@" || fail=1`
        flattens *every* non-zero status, and it is what the ruff and mypy stages use — so the entry
        sent whoever takes this to the wrong function and, worse, told a reader those two stages
        separate the states when they do not. **That flattening is a second instance of this same
        gap**, pre-existing, and belongs with the fix: a ruff that could not start and a ruff with
        findings are one state today.

        And "nothing asserts the existing behaviour" was half wrong.
        `test_the_childs_own_status_reaches_the_caller` already pins the *wrapper's* pass-through
        over `(1, 3, 4, 5)`, and its docstring states the distinction in as many words. What is
        unasserted is `_gate_script`'s **mapping** of those statuses to exit 2 — nothing under
        `tests/` reaches it. The missing cases belong to the mapping, not to the pass-through.

35. - [x] **`PurePath.__init__` takes the segments only from 3.12, and patching it broke the whole
        suite on 3.11** (CI, 2026-12-28, introduced by `98cba51` on this branch). The construction
        counter in `test_a_link_with_many_components_does_not_cost_work_per_component` wrapped
        `PurePath.__init__` and forwarded `*a, **k`. Before 3.12 the parsing is in `__new__` and
        `__init__` is `object.__init__`, which accepts nothing beside the instance — so **every**
        `Path` built while the patch was live raised `TypeError`. Fixed by forwarding only what the
        real initialiser accepts, measured on 3.11.13, 3.12 and 3.14 rather than read off a
        changelog.

        **It surfaced as a pytest `INTERNALERROR`, with no test named.** The patch is still installed
        while pytest formats the report, so pytest's own `Path(...)` calls raised in turn and the
        gate printed `gate failed` after every *later* stage — self-application, gitleaks, licences,
        determinism, the audit — had printed its own success. A reader scanning the tail of that log
        sees five green stages and a bare failure. Worth knowing before the next patch of a dunder:
        the blast radius is the interpreter, not the function under test.

        **And the exit code was 1, which is the H-1 collapse in a place `check.sh` believes it has
        covered** — measured on 3.11 by restoring the broken wrapper (round 2, F2, the reviewer
        asking how the later stages ran at all). `_gate_script`, which the pytest stage reaches
        through `sys_gate_script`, turns any status above 2 into `exit 2` with "the check did not
        run, so this is not a result", and pytest's documented status for an internal error is 3 —
        so the described log should have been impossible. It is not: pytest returned **1**, with
        `INTERNALERROR` printed and **no summary line at all**, no "N passed". So a suite that
        crashed arrives as a suite that found something. The tell is the absent summary rather than
        the code, and nothing reads it. Recorded as **item 36**; pre-existing in `check.sh`, and only
        this failure made it visible. (This paragraph said `run()` for one round — that is the
        *other* helper, which flattens every non-zero status and is what ruff and mypy use. F3.)

        **The local gate cannot see this class, and that is the part to carry.** It runs one
        interpreter — 3.14 here — so a version-specific break is invisible until a push. Ten commits
        were built against an interpreter this project supports and this machine does not have.
        Ruling 7 widened the matrix to 3.13 and 3.14 and **the version that broke was 3.11**, which
        had been in the matrix all along: widening it is not what found this, pushing is. `uv python
        install 3.11` is a one-command answer for the next time a CI-only failure needs reproducing,
        and `STACK.md` §3 permits `uv` (the recorded objection is to its advertised install method,
        not to the tool).

        **Measured on 3.11 as a result, which is coverage the branch did not have**: the whole
        product suite passes there, including `test_destination_names_how_the_answer_was_reached`
        and `test_a_resolved_path_over_path_max_is_unknown_not_inside`, both of which had only ever
        been run on 3.12 and 3.14. Two tests fail in a stripped copy —
        `test_notes_are_not_tracked` and `test_git_identity_reads_a_real_checkout` — and fail
        identically on 3.14, so they are the absent `.git` and not the interpreter.

        **The limit this leaves on 3.11, after one wrong account of it** (round 2, F1
        **CONFIRMED**). The counter sees only constructions routed through `__init__`. An explicit
        `Path(...)` is counted there; `/`, `joinpath` and `.parents` are not, because they go through
        `_from_parsed_parts`, so `list(p.parents)` counts 0 on 3.11 against 2 on 3.12+. That hook is
        not portable — different signature on 3.11, double-counts on 3.12+ — so the limit is stated
        rather than closed.

        **What it costs is a class of regression, not one case, and the 3.12+ legs are the only thing
        pinning them.** Three per-prefix builds measured, each with the base `Path` hoisted out of
        the loop:

        | mutation of `_as_text` | 3.11 | 3.12 | 3.14 |
        |---|---|---|---|
        | `str(BASE / "/".join(prefix[1:]))` | **survives** | red, 311 | red, 311 |
        | `str(BASE.joinpath(*prefix[1:]))` | **survives** | red, 311 | red, 311 |
        | `list((BASE / …).parents)` per prefix | **survives** | red, 47,573 | red, 47,573 |

        Every assertion holds on 3.11 for all three, `relative == []` included — so the claim this
        entry first made, that `relative == []` backstops what the counter misses, is **false**. A
        `cur = cur / part` loop in `_collapsed` is an ordinary way to write the regression the test's
        own docstring says must not come back, and 3.11 would not see it.

        **The first version of this paragraph was the branch's recurring error inside a paragraph
        about limits.** It measured *one* mutation — `str(Path(*prefix))` — found it red on 3.11, and
        concluded the test kept its teeth there. That mutation contains an explicit `Path(...)`,
        which is the one construction 3.11 does count. Verifying the reviewer's claim, I then wrote
        four more and all four reddened — because every one of them also wrote `Path(prefix[0])`
        inside the loop. Four mutations testing the same thing read as breadth and were not, which is
        round 11's broken-ruler lesson arriving in the check on a finding rather than in the fix.
        Hoisting the base is the whole difference.

38. - [ ] **`harness.yml` runs on `push` and on `pull_request`, so a branch with an open PR queues
        every macOS job twice** (observed 2026-12-28; **owner milestone M8**, with HARNESS-CI). Two
        runs were created four seconds apart on one push and the duplicate pair accounts for the
        cancellations item 37 was asked about: both copies queue, both compete for the same scarce
        macOS runner, and GitHub gives up on whichever does not get one. `harness.yml:33` already
        excludes `dependabot/**` with "A Dependabot branch always has a PR, and `pull_request` runs
        it there", which is this exact argument applied to one branch prefix — `CLAUDE.md:682` states
        the general form, "built through its PR instead, not twice", and `ci.yml:7-10` argues it in
        its own words. The shape of an answer is to widen that exclusion to any branch with an open
        PR, which GitHub's trigger syntax cannot express directly, so it is a condition on the job
        rather than a `branches-ignore` entry.

        **Not done with item 37's timeout change, and the distinction is the point.** A timeout is a
        budget; this decides *which pushes run the guard suite at all*, and getting the condition
        wrong means a push whose PR is open runs nothing. Under `BRIEF_M7.md` §1 harness work is
        recorded and not fixed, and item 37 is an owner request that does not extend to this.

        **What would make it wrong:** if the duplicate runs are cheap — a `pull_request` copy that
        reliably gets a runner while the `push` copy is the one cancelled — then the duplication is
        the redundancy that saved three of the four job names on 2026-12-28 and removing it would
        cost that. Nothing has measured which copy wins, and the number that settles it is how often
        *both* copies cancel.

37. - [x] **The harness job's `timeout-minutes` raised from 10 to 30 — owner request, 2026-12-29**,
        and the scope call is the owner's rather than this milestone's. `BRIEF_M7.md` §1 excludes
        "Harness work of any kind" and says a harness finding is recorded and not fixed "unless it is
        a defect in something M7 itself adds" — both in §1, at lines 59 and 62; this entry said §2
        for the second, which is "Deliverables" and starts at line 70 (F3). Item 1 says of M6's
        earlier `harness.yml` repair
        that what the call does **not** license is a second one. This is that second one, and it does
        not arrive through the exception: it arrives because the owner asked for it. The 2026-12-26
        ruling that put harness work outside M7 and approved it anyway covers the reviewer, not this.

        **What was measured, and it does not support the usual reason for the number.** The macOS
        jobs cancelled on this branch carried `runner_name: ""` and `steps: 0` — they never got a
        runner, and the quarter hour in those logs is GitHub's queue limit rather than this field. A
        job that never starts never reaches its own timeout, so the old value is not what cancelled
        them and the new one does not fix it. **No run of this job has been observed hitting 10
        minutes**, so the entry gives no measured duration: what it gives is a budget for a start
        that then runs long, which on macOS covers the "assertions can fail" step running the whole
        harness gate twice more. 30 matches `codeql.yml:37`, which is the only precedent here.

        **What would make this wrong:** a job that hangs rather than runs long now burns 30 minutes
        instead of 10 before anything reports, so if a future hang is the common case the number is
        the wrong instrument and a step-level timeout is the right one. **And it leaves the actual
        cause of the cancellations standing**: the workflow runs on `push` *and* `pull_request`, so
        a push to a branch with an open PR queues two identical macOS jobs four seconds apart and
        doubles the demand that produced them. **Not changed here**, because unlike the number it
        alters which pushes run the guard suite at all, which is a scope decision rather than a
        budget. **Its box is item 38**, owned by M8.

        **That pointer was wrong for one round and the error is worth more than the fix** (F2). It
        read "recorded for HARNESS-CI with item 33", and neither holds this work: item 33 is the
        reviewer's reach — reads, egress, writes, answered by a container — and names no trigger,
        while HARNESS-CI in `TASKS_M2.md` is a check that refuses unapproved commits to protected
        paths and says nothing about duplicate runs. So an obligation named as deferred sat inside a
        **ticked** box with no open box anywhere, which is precisely what item 34 was opened to stop
        and what its own closing argument forbids. One item later, in the item that cites it.

        **And this entry's citation of `ci.yml` was wrong too** (F3): "built through its PR instead,
        not twice" is `CLAUDE.md:682`; `ci.yml:7-10` makes the argument in different words, and
        `harness.yml:33` already applies it to `dependabot/**` — which this entry did not mention
        while proposing the same reasoning as new. Corrected in item 38.

        **One further defect, found while checking F3 and not reported by the review.** `BRIEF_M7.md`
        §1 and its §6 both say "item 36", meaning **`TASKS_M6.md`** item 36, the missing `READ_FLAGS`
        entries. `8438493` created a `TASKS_M7.md` item 36 — the pytest exit-code gap — so three
        references became ambiguous the moment that commit landed, and a reader holding this ledger
        open lands on the wrong one. Numbers here are deliberately never reused, so the answer is to
        name the ledger at each reference rather than to renumber a pushed item; the brief is edited
        for that and that only, which is a citation and not a scope change.

39. - [x] **The review rounds moved out of this ledger into `.claude/REVIEW_LOG_M7.md`** (owner
        decision, 2026-12-29). At 4,633 lines the ledger was mostly round-by-round transcript, and a
        decision buried in that is a decision nobody finds — which is the thing a ledger exists to
        prevent. The bodies of items 20, 22, 24 and 25 moved; each keeps its opening paragraph here
        and carries a "Rounds and evidence" line naming its section there. The decision and its
        evidence are one reference apart, deliberately: a decision with no evidence beside it is one
        nobody can check, and that is why this is a split and not a deletion. Measured as a move
        rather than asserted — 2,943 lines left this file, 0 of them are absent from the log, and the
        log gained 2,943 moved lines plus its own header.

        **What was moved was chosen by what it is, not by tick state.** A rule over `[x]` would have
        carried 4,024 lines and taken the owner decisions with them; a paragraph-level rule on round
        markers would have carried 977 and scattered each sequence across two files.

        **Three rounds, two of them refused, and every defect was in the split rather than in the
        text it moved.** `pr-reviewer` found all six: an item that ended at end of file carried two
        decision sections out as though they were transcript (F2), the ledger kept one *physical*
        line per item so item 20 ended mid-parenthesis (F1), the header claimed a test that did not
        exist (F3) and line counts that were wrong (F5), nothing told a reader the log existed (F6),
        and the golden was stale (F4). Rounds and evidence:
        `.claude/REVIEW_LOG_M7.md`, "Ledger item 39" — which is where a round now goes, this item
        being the first written under that rule.

        **The test is owner condition 3**, `tests/test_ledger_references.py`: a reference in either
        file must point at something that exists in its target. It is what F3's sentence had claimed
        and what nothing provided, and it states in its own docstring what it does **not** check —
        four things, counted here as "three" for one round, which is the kind of claim F18 exists to
        catch and which a count beside a list always invites. Said without a number for the reason
        R1–R12 are: a number is a second place to state the same thing, and the list is the one that
        has to be true. So it does not repeat F3 one level down. Eight assertions, eight mutations,
        each caught — including one that survived the first version and is recorded in the log,
        because the assertion written to answer the reviewer carried the very defect the reviewer's
        prompt exists to find.

        **Condition 1 said this commit moves text and edits nothing, and it is not kept.** Taken
        literally it makes F1 unresolvable: the reviewer closes a finding only by a fix or by a
        ledger entry, and both are content edits, so the condition forbids every exit from a finding
        it caused. Decided in the safe direction under the owner's standing instruction of
        2026-12-28 — no committed state should contain a false claim or a reference that leads
        nowhere — and recorded here rather than taken quietly. What condition 1 bought was an audit,
        and the audit is kept by a stronger instrument than the one it named: `verify_split2.py`
        recomputes the split from `git show HEAD:` and compares line multisets, so it would catch an
        edit to moved text that `git diff --numstat` reading `0 <n>` only implies. **What would make
        this wrong:** if the owner's intent was that the move be provable by `numstat` alone and a
        one-commit window of dangling references was acceptable, then the two commits were right and
        this one should be split again.

40. - [x] **An external review of PR #42's records, and two tests that only hold for a user who
        obeys file modes** (2026-12-29; owner rulings the same day, and work-to-the-end on
        2026-12-30). The review scored six problems 1 to 10. The other five are item 41 (8.5, the
        reviewer's reach), the `inventory.py` rewrite the owner assigned to its own PR off `main`
        (5.5, with 4.5's `destination` question absorbed into it), item 39 (3.5, the ledger), and
        item 32's CI reviewer (2.5, forging the cache through the stored output, which stays
        recorded because local enforcement against this session is friction rather than a control).
        This is the one scored 2.0, and the only one whose fix needed a scope call rather than only
        a correction.

        **`tests/test_determinism.py` is inside the rule**: M7 added that test, so a defect in it is
        a defect in something this milestone adds. `tests/test_protected_snapshot.py` is **not** —
        `protected_snapshot.py` records the behaviour as "open in `BRIEF_M4.md` §6 and closed here",
        with receipts, so the harness rule says record and do not fix. **The owner made that call**
        on 2026-12-30 ("you should fix all tests ... make sure we don't break any code development
        principles"), which is the same override as item 22's and is theirs rather than a quiet
        widening by this milestone. Recorded here because the rule's exception, like item 20's
        scope exception, stops being one if it lives only in a commit message — and because
        `pr-reviewer` blocked the commit for exactly this absence (round 1 of item 40, F7), having
        checked the rule, the precedent in `TASKS_M5.md:944` and `TASKS_M6.md` item 8, and found no
        record of the review anywhere in the tree.

        **It closes half of `TASKS_M6.md` item 8 and leaves the other half open.** That item's
        finding is two-part: three tests fail as root, *and* `git grep -n geteuid` over `tests/`
        returned one hit, in the harness, so "the product suite never asks". The unreadable-file
        test is now answered, and the two symlink-loop tests were answered by item 22 — so the first
        part is closed. The second is **not**, and it was already stale before this change: several
        product tests probe today. What item 8 actually asks for is the *quiet* version of the gap,
        a check that nobody has written, and that is M8's with the box below.

        **Both fixes probe rather than ask `os.geteuid() == 0`**, which also answers for
        `CAP_DAC_OVERRIDE` short of full root and for a filesystem that does not enforce modes.
        Two further findings were the review's and are corrected: a comment claimed a `finally`
        restored the mode on the skip path, which it never reaches (F8), and the determinism guard
        skipped the whole test when only its last row depends on modes (F9). The guard now sits
        around that row, and **the earlier assertions were measured to run**: with `chmod 0o000`
        made a no-op the test skips, and with an earlier assertion also broken it *fails* instead —
        so a root user keeps every check that the walk touches nothing outside the tree and loses
        only the one that cannot mean anything for them. **What is not verified:** behaviour as
        real root. The no-op `chmod` is a stand-in, and the probe's own branch is unexecuted here.

        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Ledger item 40".

41. - [x] **The reviewer could read any file this user can and reach the network, on every commit,
        and it now runs under `bwrap`** (external review 2026-12-29, scored 8.5; owner decision the
        same day, with six conditions). This milestone measured the exposure itself and recorded it
        honestly — a *script* the reviewer writes reads what the client's `Read` and `Bash` refuse —
        and then deferred the fix to M8. The review's contribution was not the exposure but the
        **diagnosis**: the OS sandbox fails because this distribution restricts unprivileged user
        namespaces for a binary with no AppArmor profile, which is a thing that can be fixed now
        rather than a container that cannot.

        **Measured, and the earlier inference was wrong.**
        `kernel.apparmor_restrict_unprivileged_userns` is 1 on Ubuntu 26.04.1, and
        `/proc/self/uid_map` is the init map — so "nested userns", which item 24 had recorded, was
        never the cause; the failure reproduces with this session's own sandbox disabled. A copy of
        `/usr/bin/unshare` at another path fails identically while `bwrap` succeeds, because Ubuntu
        ships it `bwrap-userns-restrict`. So the answer was neither to retry Claude's own sandbox
        nor to weaken a kernel setting for a 326 MB binary.

        **Every condition is in, and the table of what was measured is in `pr_review.sh` rather than
        inferred.** Reads of `~/.ssh` and of the Claude credentials fail with ENOENT; `/run/user`
        does not exist, since `/run` is a tmpfs; `SSH_AUTH_SOCK` and `DBUS_SESSION_BUS_ADDRESS` are
        unset; the environment holds the thirteen allowlisted names and `PWD`, which the shell sets
        — "exactly the six allowlisted names" is what this sentence said, and re-measuring it after
        ruling 1 added eight found that "exactly the allowlist" had never been the right phrase;
        writes to `/etc` and
        `/var/tmp` fail with EROFS, while a write under `/home` succeeds **onto the tmpfs** and
        reaches nothing on the host; and the network is unshared with one destination reachable
        through the proxy, which is the paragraph below. Three
        of those sentences said something else for one round — `/run/user` "is empty", and "writes
        outside the work directory fail" — each true of the flags before `/run` was masked, or true
        of the host and not of the mount (round 5, F22). **The row nobody asked for is the one that
        matters most**: the repository and `$HOME` are masked **by their own resolved paths**, so
        the index, `.git/` and an untracked `.env` are hidden **wherever the review runs from the
        main checkout** — which is strictly stronger than `snap()`, kept for the narrower job of
        catching a `bwrap` escape. **That qualifier was arrived at, not chosen.** The sentence read
        "wherever they live" for three rounds and "in every layout git will describe" for a fourth,
        while a readable checkout was found in each (F26 twice, F33 twice) — the last of them a
        repository whose directory is spelled `<x>/meta/.git`, which git describes *exactly* as it
        describes an ordinary repository at `<x>/meta` while the real checkout at `<x>/main` is
        named by nothing. So a review from a **linked worktree** does not run at all, bare
        repositories excepted, and the claim above is about the layout that remains rather than
        about every layout.
        That last sentence named `/home` for two rounds and was a claim about this machine rather
        than about the mechanism (round 5, F19); a home at `/root` or a repository on another disk
        was fully readable, measured with planted files against a control that read both. **Not the owner's credentials**: a separate key with its own
        spend cap, from the environment or the login keyring, and a rejected key is `no verdict`
        with the reason rather than a silent pass. **No fallback**: without `bwrap` the reviewer
        does not run.

        **Closed, as of 2026-12-30** (owner ruling 1), and this paragraph read "still open, and it is
        M8's with item 33" until then. The network is `--unshare-net`, and the one route out is a
        stdlib proxy on the host that answers `CONNECT api.anthropic.com:443` and nothing else — 403
        to every other destination and method, each recorded with the destination it asked for. It
        never opened the TLS, so the key and the review travelled end-to-end to Anthropic and the
        proxy could read neither — **true as written and superseded by ruling 1 of 2026-12-31**,
        which is item 49: one host is not enough when the route runs through that host, so the proxy
        now terminates each session and checks the request. It is reached through a Unix socket in
        `$PRIV`, which the existing
        `--ro-bind` already carries inside, because a read-only bind does not stop `connect()` —
        round 4's F13 escape and this commit's mechanism are **the same fact in two directions**.
        Six traffic-disabling environment variables, read out of the installed binary rather than
        recalled, switch every other destination off at the source instead of widening the allowlist.
        **The real client was measured before the commit depended on it**: `claude -p` under these
        flags answered, while the same call with the proxy stopped failed naming `HTTPS_PROXY` — and
        the refusal log after that run is **empty**, so nothing had to be admitted to keep anything
        else working.

        **One of the seven names memory supplied is not in this build at all.**
        `DISABLE_NON_ESSENTIAL_MODEL_CALLS` appears nowhere in `claude.exe`, so writing it from
        memory would have set a variable nothing reads while the traffic it names carried on — the
        difference between a measured list and a plausible one, in a change whose whole subject is
        what leaves the machine.

        **Still open, and it is M7's under owner ruling 2** — not M8's, which is what this paragraph
        said for one commit (F4, F5): a **pathname** socket, or any readable file, outside the five
        masked directories. `/srv`, `/opt` and `/mnt` are present inside the sandbox, measured. No
        proxy touches that — a pathname socket is a file, reached through the mount namespace, with
        no packet anywhere in it — and closing it is ruling 2's inversion of the mount set, which the
        same ruling places in M7 and in its own commit. **Writing "now M8's alone" was a ledger
        reassigning an owner ruling**, and item 33 four hundred lines below records the ruling it
        contradicted: "both are ruled to be closed in M7 rather than M8". As written it would have let
        M7 close with ruling 2 undone — which is the standing instruction's own boundary, since a
        gate's scope is not an implementation choice. Only exfiltration **through the API itself** was
        M8's, with item 33 — and ruling 1 of 2026-12-31 moved that to M7 as well, as item 49.

        **Three things were got wrong first, each caught by running it.** The harness stub wrote its
        marker into `/tmp`, which the tmpfs swallows, so the assertions reported that the stub had
        never run — the confinement was right and the observation was in the wrong place, and the
        hook now records each model call outside the sandbox. An `/etc` write probe measured nothing,
        because uid 1000 cannot write `/etc` either way, so `--ro-bind` → `--bind` added **zero**
        failures until the target became `/var/tmp`. And dropping `--clearenv` also added zero,
        because the `unset GIT_*` list already removed every name the probe looked for.

        **And the fix itself carried five CONFIRMED security defects**, every one found by running
        it: a rejected key printed in full, a review discarded for quoting the API's error phrase,
        the key on `bwrap`'s world-readable argv, Unix sockets reachable through a read-only bind
        with `/run/docker.sock` among them, and a bind that restored `$HOME` under two ordinary
        install layouts. That is the shape this milestone keeps meeting — a fix for a measured
        exposure, introducing exposures of its own, found only because something ran it rather than
        read it.

        **"Each is fixed and re-measured" is what this entry said next, and the reviewer declined to
        take it** (round 5): a finding closes when its reproduction is re-run, and that sentence was
        the author's word for it. What it measured instead is the gap behind the sentence —
        searching `tests/` for `Invalid API key`, `docker.sock`, `--args`, `CLAUDE_REAL_DIR` and
        `keyring` returned nothing, so **reverting any of the five left the suite green**. Five
        security fixes with no control over any of them, in a repository whose own rule is that a
        guard nobody has tried to defeat is an assumption (H-8). Four assertions in `attack.py` now
        cover them and a fifth covers the `bwrap` declaration itself, each run against the revert it
        is for as a delta from an unmutated copy: 8 of 8 defeats caught, one added failure each.

        **That sentence was false where it mattered, and round 6 is what measured it** (F24). Two of
        the five could still be reverted with nothing failing: F14's refusal, of which only the
        `pwd -P` spellings were checked and not the comparison they feed, and **F19, which had no
        behavioural test at all** — its docstring said it ran "in exactly the layout the finding
        describes" while the helper's `HOME` sat under `$TMPDIR`, already one of the literal mounts,
        so the derived paths were never exercised. F13 was two thirds untested: `/run` was asserted
        and `/var/lib` and `/var/snap` were not.

        **The reason "8 of 8" and "two can be reverted freely" are both true is the method, and it
        is the finding to keep.** My mutations edited the hook strings my assertions matched —
        `for extra in $EXTRA_TMPFS` and `pwd -P` — so each one broke the text *and* the behaviour,
        and every assertion caught its own. The reviewer mutated differently: it made the derived
        list **always empty**, which leaves every string in place and kills only the behaviour. A
        mutation written from the assertion tests the assertion against itself. A mutation has to be
        derived from the *fix*, and the question asked of it is whether the behaviour the fix
        produced is gone — not whether the line it is written on has changed. Four behavioural
        assertions replace or join the text ones, each run with the fix reverted rather than the
        line edited.

        **F20 took three rounds, each a narrower reading of one word.** The message was moved
        "before every no-verdict branch"; then the `exec-probe` test was found standing after it,
        and a reviewer the API refuses runs no commands, so the probe is always left behind; then
        the gate itself was `CODE != 1`, and `$CODE` is 1 whenever an **earlier** round carried a
        blocking finding — which is the state of every retry after a refusal, including the attempt
        that carried the second fix. It asks whether *this* output blocks by itself now.

        **Three fixes were untestable until the helper was given what they needed**, and each revert
        added zero failures before that: no test planted a previous findings file, so the
        retry-after-refusal state was unreachable; every repository is created under `$TMPDIR`,
        which is masked whatever the derivation does, so the repository half of F19 had no
        measurement; and a probe that needs the repository's path read `$CLAUDE_PROJECT_DIR`, which
        `--clearenv` removes. **The probe-measures-nothing failure now stands at five instances
        across three rounds**, the last two sharing one cause — the helper's repository lives inside
        the default `HOME`, so the tmpfs for `$HOME` covers it as well. That is past a slip: **a
        probe is not a measurement until its control has been run**, and the control is the mutated
        copy rather than the reasoning about it.

        **The hook has now had to learn three times what "the repository" means**, and the third is
        the one to carry: `/home` by name (F19), then the root by its own path (F23), then the git
        directory, which `--show-toplevel` does not name — so in a linked worktree, or under
        `git init --separate-git-dir`, the index, objects and config stayed readable with anything
        beside them (round 8, F26, **security**). Every assertion written up to then used an
        ordinary checkout, the single layout where the git directory sits inside the masked root. It
        asks git rather than deriving the layout now. A refusal that could not fire came with it:
        the whitespace test sat inside an unquoted `for`, so the shell had split on the space before
        it ran (F27).

        **The git-directory fix then introduced an exposure of its own, in its tidying-up** (round
        9, F31, **security**). A de-duplication added beside it compared a *prefix*, so any path
        beginning another already in the mask list was silently dropped: a bare repository beside a
        prefix-named worktree, a `HOME` whose name extends the repository's, a repository at `/`.
        Two of those had worked before the block existed, because `$EXTRA_TMPFS` compares whole
        entries — it removed a necessary mount to avoid a duplicate one that costs nothing, and
        F23's install test, reading the same list, lost the path with it. The same round found that
        masking `.git/` and the worktree root still left the **main checkout** readable, untracked
        files included, which the hook's own comment had named while the change did not cover it.
        Fourth time in this sequence that a fix for a measured exposure carried one; the new part is
        that it came from the cheap half of the change, **which is the half nobody measures**.

        **And the fix for that was itself answered from one layout** (round 10, F33, **security**):
        the main worktree was taken as the *first* entry of `git worktree list --porcelain`, which
        drops a sibling worktree in the commonest layout and, under
        `git init --separate-git-dir`, names the git directory while the real checkout is reported
        by **no query at all** — the very layout the comment gave as its reason. Every listed
        worktree is masked now.

        **And round 10's answer to that was a path comparison, which one spelling later was false**
        (round 11, F33 again, **security**). `--separate-git-dir=<x>/meta/.git` makes git report the
        main worktree as `<x>/meta` — *identical* to an ordinary repository at that path — while the
        real checkout at `<x>/main` is named by nothing and `core.worktree` is unset. **No query
        distinguishes the two**, measured in five layouts, so no further comparison can close it.
        **Four consecutive rounds found a readable checkout**, each in a layout the previous answer
        had not met, so the derivation was dropped rather than extended a fifth time: a review from
        a **linked worktree** does not run, whatever the layout. That is the `${ cmd; }` decision in
        a second place — one rule replacing an enumeration each round defeated with another
        spelling — and the cost is **measured**: `git worktree list` over this repository returns one
        entry, its own, so no review anybody runs here pays for it.

        The same round found the refusal firing where it should not (F34): keyed on the first listed
        worktree, it caught the main checkout of a `--separate-git-dir` repository and **every
        submodule**, both of which report their checkout perfectly well and have it masked already —
        and told them a reason that was false of them (H-9). It is keyed on `$GIT_OWN` differing from
        `$GIT_COMMON` now, which *is* "running in a linked worktree", and bare repositories are
        exempt because they have no checkout to leave readable. **That exemption was an unmeasured
        branch**: removing it added zero failures until round 11 built a worktree of a bare
        repository, and a refusal nothing can distinguish from an always-on one is H-1 in the other
        direction.

        **A review was read through `tail`, and a blocking security finding was lost** (round 8,
        F30). Round 7's record named three of its five findings and settled two of them nowhere,
        with nothing on screen to say so, because `tail` does not report what it dropped. **A review
        is read whole or it is not read** — `grep -n '^FINDING\|^RESOLVED'` over the stored file is
        the check, and the verdict script already parses every one of those lines.

        One mount defect came out of the same round and was never a security finding: `--tmpfs` sits
        after the read-only bind of `/`, so on a machine with no snapd `bwrap` cannot create
        `/var/snap` and **every review would have ended as "the reviewer exited 1"** — safe, and
        useless. Each fixed mount is conditional on the directory existing now.

        **Three of those five assertions were wrong first**, and in the same shape as the thing they
        were written to answer: a `"pwd -P" in hook` check that four sites made unfalsifiable, one
        stub trying to reach two mutually exclusive branches, and a derivation that first missed the
        caller it was for and then demanded the guard on four assertions that must not have it. A
        probe also measured nothing for the third time this round. The rule that generalises is in
        the log: **a probe that removes a thing has to be checked for having removed it**, and the
        check is a control that must fail.

        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Ledger item 41".

42. - [ ] **`TASKS_M6.md` item 8's second half: the product suite has no check that it asks about
        root at all** (owner milestone **M8**, with the brief it binds). Item 40 closed that item's
        first half — the three tests that failed as root are answered — but its finding was two-part,
        and the second is that `git grep -n geteuid` over `tests/` returned one hit, in the harness,
        "the product suite never asks". That sentence was already stale before item 40: several
        product tests probe today. What item 8 asks for is the **quiet** version of the gap, which
        is the one nobody has written: a test that fails loudly as root is the better of the two
        failures and still not a check, and nothing here would notice a test that silently passes
        for the wrong reason. **A box of its own** rather than a line inside ticked item 40, which
        is item 34's rule applied before it is broken again.

34. - [ ] **Three review findings were carried to M8 with item 25 as their only home, and ticking it
        left them in a closed box** (round 42, F2 **CONFIRMED**). Each was correctly recorded with an
        owner and with "`BRIEF_M8.md` must name it", which is the form F19 taught this ledger — and
        all three are *inside* item 25, so the tick that closed the recording closed the only place
        they live. The details stay where they are, under their findings in `.claude/REVIEW_LOG_M7.md`,
        "Ledger item 25"; this box is
        what keeps them reachable.

        - **F19's remainder**: an argument after a redirect target — `git commit > /tmp/o -am x` puts
          the `-am x` in a later segment — is not placed, because doing so needs to know *which*
          operator ended each segment and `segments()` drops operators by design. The fix belongs
          beside that function in `bash_guard.py`, where one definition serves both callers; a
          second lexer in `commit_review.py` is how two come to disagree.
        - **F29**: the swallowed-test detector sees only a test that *has* a docstring, and 41 of
          235 do not. Closing it means requiring one on every `test_` function — 41 additions, which
          are their own change.
        - **F30**: on the fresh path a carried finding keeps its grammar line and loses its report,
          as the cache path did before F25. The hazard recorded with it is that appending the
          previous round into `$VERDICT` puts that round's `FINDING` lines at column 0 inside the
          *cached* output, where a later recomputation reads them as this tree's own.

        **This is F1's defect one level down, and the ledger walked into it twice in one commit.**
        F1 was rulings pointed at a ticked box; F2 is review findings in the same position, caught
        after the fix for F1 had been written. `commit_review.py` and `attack.py` both send a reader
        to item 25 for this work. Item 32 does not cover it: its shape reads each *ruling* that names
        a future brief, and these are findings. Nor does
        `test_m8_brief_names_the_ci_reviewer_and_the_container`, which checks two subjects and would
        pass an M8 brief omitting all three — the limit its own docstring states, meeting the case it
        was written against.

        An item whose contents carry obligations cannot be ticked on the strength of its own closing
        argument; the obligations need boxes first. That is the rule this pair of findings establishes,
        and it is why items 33 and 34 exist rather than a sentence in item 25 saying they would be
        fine.

        **Nothing asserts that rule, and it is recorded that way rather than answered now.** The shape
        would be a check over each ticked item's body for work assigned to a future milestone and not
        also named in an unticked one. It is not built here for the reason two attempts in round 40
        and one in round 42 all failed: locating "work assigned to a future milestone" in prose is a
        phrasing allowlist, and a green from one reads as the obligations being reachable. What
        distinguishes a *record* of a fixed finding from a live obligation is the tense of a sentence,
        which no shape in the document carries — the same limit `TASKS_M6.md` item 25 hit on AC-11.
        A pointer into a ticked item is therefore correct when it cites a record (three cite item 25
        for F93, which is fixed) and wrong when it cites an obligation, and only a reader can tell
        which. The sweep that found all of them is `git grep -n "item 25"` from the root, no pathspec.

33. - [ ] **The reviewer can read any file this user can, reach the network, and write outside the
        repository, and until round 42 no box said so** (ruling 4's measurement, 2026-12-28; owner
        milestone **split, and the header said M8 for the whole of it until F13**: exfiltration
        through the API is **M8**'s, the same box as the CI reviewer, while the **filesystem** half
        — `--ro-bind / /` with five masked directories, and therefore every readable file outside
        them — was **M7**'s under owner ruling 2 of 2026-12-30, tracked as item 44 and **closed on
        2026-12-31**: the mounts are an allowlist and those paths answer ENOENT. A header naming
        one milestone over a body that carries two is read by whoever closes the milestone, and
        `BRIEF_M7.md` has no box mentioning ruling 2, so the work would have been skipped by exactly
        the reading F5 was about — a second time, one commit later, in the item F5 pointed at).
        Measured rather than argued, with a real
        `claude -p` on the hook's exact flags: `cat` and the `Read` tool are both refused outside the
        working directory, `curl` is refused — and a four-line Python script the reviewer writes
        **printed a planted sentinel outside the directory and fetched `example.com` for a 200**. The
        client governs the commands it recognises; nothing governs what a process those commands
        start goes on to open. So a prompt injection in a reviewed fixture can read a credential and
        send it out. `snap()` sees none of it: it watches the repository, and only its names (item
        24, F18). The one real bound is that the reviewer reads an export rather than the live tree,
        which bounds what it *reviews* and not what it can touch.

        **The gap this item closes is bookkeeping, and it is the one the ledger keeps re-teaching**
        (round 42, F1 **CONFIRMED**). Ruling 4's own entry said "the container becomes an open item
        with a milestone" and no such item was ever opened; item 25's closing paragraph then sent a
        reader to items 20, 31 and 32 for it, of which 20 is ticked and 31 is ruling 8's symlink
        fixture. An exposure described in three ticked items and promised a box in a fourth is
        exactly the "lost inside a ticked item" failure that paragraph was written to warn about —
        written while doing it. **Item 32 is not a substitute**: that one is the *assignment*
        mechanism, that nothing asserts an obligation reaches a brief that does not exist. This is
        the exposure standing until it does, and they are deliberately two items rather than one
        restated twice, since restating is what defeated round 40's assertion.

        **Most of the paragraph above is now history, and what remains open is narrower** (item 41,
        owner decision 2026-12-29). `bwrap` closed the reading and the writing: `/home` is a tmpfs,
        so `~/.ssh`, the keyring, the credentials and the live repository are not reachable *at all*
        — not by the client's tools, and not by a script those tools start, which is the half this
        item was opened for. `/run` is a tmpfs too, measured after a review found `connect()`
        reaching `/run/docker.sock` through a read-only bind, which on this machine is the `docker`
        group and therefore root on the host.

        **Egress and the abstract sockets were this item's subject and are closed**, in the commit
        that landed owner ruling 1 on 2026-12-30. This paragraph read "what is still open, and all
        this item now carries, is egress — the network is up … and abstract Unix sockets are
        reachable", with the answer deferred to "M8's first box" and the reasoning that "a proxy is
        infrastructure, M7 writes gates, and the reviewer is already outside M7's scope by owner
        admission". The owner overruled the deferral rather than the reasoning, and the mechanism is
        in item 41: `--unshare-net`, a proxy admitting `CONNECT api.anthropic.com:443` and nothing
        else, a forwarder inside over a Unix socket, and no fallback.

        **What this item carried until 2026-12-31 was exfiltration through the API itself**, said to
        be beyond a proxy's reach because it is the route the review needs — which held only while
        the proxy spliced. Item 49 closed it: the proxy opens each session and checks every request.
        **The description above was wrong
        about the channel and the review corrected it** (ruling 1 of 2026-12-31): "the staged export
        in a message" is not an exfiltration route at all — such a message lands in the owner's own
        Anthropic account and no attacker can read it. The route is anything that makes
        **Anthropic's servers** fetch a destination the request names: the server tools
        (`web_fetch`, `web_search`, `code_execution`), `mcp_servers`, a content block with
        `source.type: "url"`, and the Files and Batches endpoints. A script the reviewer runs can
        send its own request with the reviewer's key and `https://attacker/?d=<data>` in a
        `web_fetch`, and the server fetches it.

        Naming the wrong channel is not a cosmetic error: it set M8's plan, because a message
        nobody but the owner can read needs no mechanism, while a server-side fetch needs the proxy
        to open the TLS and check every request. **It was no longer deferred to M8** — ruling 1
        placed it on this branch as item 49, **which is now closed**. **The filesystem half is not
        here** — see
        below: ruling 2 of 2026-12-30 places it in M7, item 44.

        **A third gap belonged here and had no box anywhere** (round 6, F25), and **item 44 closed
        it on 2026-12-31**: a **filesystem** socket *outside* the masked directories was reachable,
        since `--ro-bind / /` showed it and a read-only bind does not stop `connect()`. Those
        directories are not in the namespace now. `pr_review.sh` records it and pointed at this
        item, which listed only the two above — and the remedy differs, so it is not covered by
        being nearby: **a proxy closes neither**, because a Unix socket never reaches a proxy. What
        would close it is binding paths in rather than binding `/` and masking, which is a different
        design for the whole mount set and not a mount to add. Recorded against the same M8 box,
        with the remedy named as its own rather than folded into the proxy's — **and moved to M7 by
        owner ruling 2 of 2026-12-30**, in its own commit after ruling 1's. It is wider than a socket:
        any readable file outside the five masked directories, `/srv`, `/opt` and `/mnt` measured
        present inside.

        **Owner ruling 3 of 2026-12-30 corrects the two sentences above, and they were wrong in
        opposite directions.** `pr_review.sh` said "both gaps close with the same instrument, a
        proxy"; `b03eec3`'s commit message said "a proxy closes neither socket case"; and the
        paragraph above says "a proxy closes neither" with *the two above* as the nearest
        antecedent, so it reads as denying the one thing a proxy does close. What is true:

        * **abstract socket + egress → `--unshare-net` plus a proxy admitting the API alone.** The
          abstract namespace is the network namespace, so unsharing removes it; the proxy is what
          keeps unsharing from making every review a no-verdict. One instrument, two gaps.
        * **pathname socket → the mount set, and nothing else.** It is a file. No proxy is involved
          at any point, because no packet is.

        The commit message cannot be corrected and is left standing; this paragraph is the record
        that it is wrong and what replaces it. The planning consequence is the part that mattered:
        this item scheduled M8's first box around one instrument for three gaps, so the box was
        sized for a proxy and would have closed with the filesystem socket still open.

        **Both are ruled to be closed in M7 rather than M8** (owner rulings 1 and 2, 2026-12-30).
        **Ruling 1 is done**: `--share-net` is gone, the abstract socket and egress with it, and item
        41 carries the measurement. **Ruling 2 is done too, on 2026-12-31**: the mounts are an
        allowlist, `/srv`, `/opt`, `/mnt` and the rest answer ENOENT, and item 44 carries the
        measurement with the two limits that remain. Each ruling is cited from here as it lands, so if a later commit slips
        this paragraph is what is left standing — and it is the paragraph a later item must not
        contradict, which one did within the same commit by writing the filesystem half "now M8's
        alone" (F5).

        The present tense was in this paragraph's first draft, and the reviewer refused the commit
        over it: a record that calls work done is read by the next person as a box they need not
        check, and the only thing contradicting it was the hook's own comment two files away. An
        entry that describes a ruling in the words of its implementation is the same defect as a
        gate reporting green having verified nothing.

        What will remain when both land is the residue neither instrument reaches: the reviewer
        talks to the API. **This sentence then named that residue wrongly** — "a prompt injection
        can put the diff in a message" — and ruling 1 of 2026-12-31 corrected it: a message lands
        in the owner's own account where no attacker can read it, while the real route is anything
        making Anthropic's servers fetch a destination the request names. It is **not** M8's any
        more either; the ruling places it on this branch as item 49. Both halves of the sentence
        were wrong, and the second followed from the first: a channel only the owner can read needs
        no mechanism, so sizing it that way is what sent it to M8.

        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Ledger item 41", "Round 6", and
        "Ledger item 43". The round is cited with the section that scopes it because 18 round
        numbers in that file name two or three records each; unscoped, round 6 named three. (The
        quoted form is the reference; prose naming a round leaves the quotes off, since nothing can
        tell the two apart and a sentence about a reference is not one.)

30. - [x] **`if _unresolvable(resolved)` was labelled "never observed firing", and review found the
        shape** (round 39, F1 **CONFIRMED**). The claim was mine, in the branch's own comment and in
        this ledger, and it came from one machine failing to build a trigger written up as none
        existing. The answer is **`PATH_MAX`**, which bounds each string handed to the kernel and
        **not** the expansion: with `d1` and `d2` in-root links to directories 18 and 6 components
        deep at 200 bytes each, `out_deep -> d1/d2/e/x` is seven bytes of text that the kernel
        follows without complaint — so `_unresolvable(link)` and `_dangling` both say no — while
        `resolve()` returns 4,849 bytes and `stat` refuses it with `ENAMETOOLONG`. Measured on 3.12
        and 3.14, identical.

        **And the branch stops a missed escape, which is why this was blocking rather than a stale
        comment.** `e` points out of the tree, so the kernel reaches a file outside it, and
        non-strict resolution keeps the unresolved tail as text — so the returned path tests
        `is_relative_to(root)`. Remove the branch and that link records `escapes_root: false`: a
        link leaving the tree, silently, which is the one thing `STACK.md` §5 makes unconditional
        and which E1 spent a milestone closing elsewhere. Now pinned by
        `test_a_resolved_path_over_path_max_is_unknown_not_inside`, which asserts both directions —
        that the early checks do not fire, and that the resolved path tests inside — and the
        mutation it was invisible to now adds exactly one failure.

        **The reasoning error is the reusable part.** "I could not construct one" and "none exists"
        are the two states H-1 is about, and the ledger had written the first as the second while
        *also* saying that failing to find one would make the branch dead code to delete — which
        pointed the next reader at removing a live defence. The safe-direction decision to keep it
        was right and the argument for it was wrong: it rested on the field's history rather than on
        a shape, and a defence kept for a reason nobody can check is one review away from being
        deleted for a reason nobody can check either.

31. - [ ] **The fixture tree has no symlink, so three mechanisms are blind to `destination`** (round
        38; owner milestone **M8**). `tests/fixtures` contains no symlink at all — which is why
        `tests/golden/recon.json` has `"symlinks": []` — so the golden, the local determinism stage
        and `ci.yml`'s cross-platform fingerprint all pass over the field without seeing it.
        Measured: deleting `destination` from `recon.py` outright left all 870 tests green,
        byte-for-byte golden comparison included.

        What covers the field today is two tests on constructed trees, which is coverage of the code
        and **not** of the artifact across two platforms — and the platform half is the one that
        matters here, since `unknown` and `outside` both give `escapes_root: true`, so one platform
        resolving a link the other could not is invisible to the boolean. A 40-hop chain on Linux is
        32 on macOS (F83), so this is not hypothetical.

        **Not done here, deliberately**: adding a symlink fixture changes `recon.json`,
        `hits.jsonl`, `closure.json` and the NFR-3 fixture tree, and the fixture tree is the one
        thing D-4 says must not be got wrong late. Slipping it in beside a field addition is how a
        determinism fixture set changes without anyone deciding to. The fingerprint already carries
        the field and the comment beside it says it compares nothing yet, so the only thing missing
        is the fixture and the four goldens that follow it.

6. - [ ] **Nothing asserts that a brief's named ledger exists** (carried from M5 through M6, still
        unfixed). `BRIEF_M5.md` §1 pointed at `TASKS_M5.md` for a full commit before the file did.
        M6 and M7 both created the ledger first, which answers the instance and not the class: the
        next brief can repeat it and nothing will say so. Harness work, so recorded rather than
        fixed. The shape of an answer is an `attack.py` assertion reading the `TASKS_M*.md` reference
        out of each brief and holding that the file is there — the same device as the
        Definition-of-done check that refuses an unticked box below the marker.

32. - [ ] **An obligation assigned to a brief that does not exist is held by nothing but a record**
        (round 41, F2 **CONFIRMED**; owner milestone **M8**, with the brief it binds). Ruling 6
        makes the CI reviewer and the container M8's first box, and until `BRIEF_M8.md` exists that
        assignment lives only in item 20 — in its own "Still open there" list since the split, and
        before it in an "Open:" paragraph now at `.claude/REVIEW_LOG_M7.md`, "Ledger item 20" —
        inside an item that is ticked `[x]`, so the obligation has no open box of its own.
        **This is M2's Q7 exactly**: assigned to a brief that did not yet exist, lost for three
        milestones.

        **It is not item 6, and saying it was is the finding.** Item 6 asks whether a brief's named
        *ledger file* exists, and its proposed answer — read the `TASKS_M*.md` reference out of each
        brief and check the file is there — would close as written while leaving this untouched.
        Two places said "the class is item 6, still open"; both now point here. A gap filed against
        the wrong open box is worse than one filed against none, because the box can be ticked and
        the gap reads as covered.

        The shape of an answer is the same device item 6 wants, pointed the other way: a check that
        reads each ruling in a closed milestone's ledger which names a *future* brief, and holds
        that the brief, once it exists, names its subjects.
        `test_m8_brief_names_the_ci_reviewer_and_the_container` is that check for this one
        obligation, written by hand; the class wants it derived, so an obligation added without an
        assertion is not silent. Harness work, recorded rather than built here.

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
        remaining **control** is `pr-reviewer`'s refusal — the staged set `commit-review.sh` prints
        is a **record** beside it, which this file says of that notice in as many words: "Both are
        records. Neither is a control." (This line said "the approval `commit-review.sh` asks at every
        commit" until 2026-12-28, and the sweep that corrected eleven other places missed it —
        a *live* claim sitting in the same file as the record of its own correction, which is why
        the owner asked for the sweep to be run again rather than taken as done. Its replacement
        then called the printout a control, which the reviewer caught in the same round: a weaker
        word for the same conflation.) Box E3 now
        requires it to land **as its own commit, before any `src/` change, with the test in the same
        commit** — ordering is what makes that record useful, since the strengthened check is then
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

20. - [x] **`pr-reviewer`, and harness work admitted outside M7's scope** (owner decision,
        2026-12-26). The harness rule above says a harness finding is recorded and not fixed unless
        M7 introduced it. **The owner set that aside by name for this one item**, approved it, and
        required it in commits separate from the rest of M7. Recorded here because a scope exception
        that lives only in a commit message stops being one — the mechanism M2's Q7 lacked.
        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Ledger item 20".
        **Still open there**, each named here so that nothing is reachable only through the log:
        `.githooks/pre-commit` is not pinned to HEAD, because git runs it from disk;
        `--no-verify` bypasses the gate and the reviewer alike, which the project permits on
        purpose, and the only real closure is the same reviewer as a required check in CI
        (M8, item 32); unreadable reviewer output passes a commit once, now bounded rather than
        unbounded; and of the five acceptance tests named for the sandbox, the two that matter
        were run on 2026-12-30 — it does not rise here, and the confinement that replaced it is
        measured in item 24 rather than assumed.

21. - [x] **The commit approval is removed: `commit-review.sh` reports and no longer asks** (owner
        decision, 2026-12-26). With `Bash(git commit:*)` now in `allow`, **a commit happens with
        nobody consulted at any point.** This is the H-10 conversion a fourth time — after
        `scope-guard.sh`, `spec-guard.sh` and `self-application-guard.sh` on 2026-11-29 — and the
        owner's reason is the same one: a dialog the owner is not present to answer is friction, not
        a control. The argument `STACK.md` recorded for keeping it (one look at thirty hunks rather
        than thirty looks at one hunk each) is still true and is not the point; the look was not
        being taken.

        **What this costs, in order of how much it costs.** `bash_guard.py`'s `git add` category
        permitted staging a protected path *because* the look moved to commit — the 2026-09-22
        decision — and a review had demonstrated the hole it closed: a test file writing into
        `threat-models/` under the auto-approved gate, since `pytest` is code execution and `tests/`
        is not protected. That hole is covered **at the commit** by `pr-reviewer`'s refusal, and
        `scripts/protected_snapshot.py` covers the *demonstrated* case only — a write made **during**
        a watched run, which is what a test writing under pytest is. It is **not** coverage for this
        item's case: a write made *before* the run is its baseline rather than a change, so the clause
        about `--fast` names a true fact that was not the reason (item 45). The second is the mechanical replacement and ~~**it has still never run**~~
        (item 20). **Superseded by item 24**: it has run, and the rounds and what each refused are
        recorded in `.claude/REVIEW_LOG_M7.md` under **"Ledger item 22"**, **"Ledger item 24"** and
        **"Ledger item 25"** — two separate review sequences, each numbering its
        rounds from one, which is why a round is cited here as "`pr-reviewer`, round *n* of item
        *m*" and never by its ordinal alone. **No total is given**: the first version of this
        sentence said "twenty-two rounds and refused twenty", the arithmetic did not fit the rounds
        the ledger records, it conflated the two sequences, and a running total is stale at the next
        review by construction. The rounds are the record. The window the next sentence describes is
        therefore closed, but only for commits it actually reviews — it still executes less than its
        specification promises, so the honest statement is that the mechanical replacement is in
        place and partial rather than absent.

        **The sweep found eleven stale references and one callerless mechanism.** `git grep -n
        "commit-review"` from the root, no pathspec, read in the order `CLAUDE.md` prescribes:
        the **printed string** in `scope-guard.sh`'s `emit_note` first, because it is read beside
        the output it describes and said "the control that remains is the approval
        commit-review.sh asks at every commit"; then the product-code comments in
        `scope-guard.sh`, `spec-guard.sh`, `bash_guard.py` and `commit_review.py`; then
        `STACK.md` §8, `CLAUDE.md` twice, `BRIEF_M7.md` box, `.claude/README.md` twice. The
        historical records in `TASKS_M5.md`, `TASKS_M6.md`, `receipts.md` and `BRIEF_M4.md` are
        **left alone** — they record what the rule was and why, which is the third category and must
        not be "fixed".

        **Run again on 2026-12-28 by owner decision, because the first run missed one**, and the one
        it missed is in this file: item 12 said "the only remaining control is the approval
        `commit-review.sh` asks at every commit" — a live claim sitting beside the record of its own
        correction. The identifier search had hit it; it was read as a record because of where it
        was. **That is the sweep's own blind spot and not a missing grep**: a ledger holds both
        categories, so position says nothing about which one a line is, and only reading the tense
        does. The re-run also swept the *concept* rather than the identifier — "the commit
        checkpoint", "one dialog per commit", "only commit asks", "asks at every commit", each from
        the root with no pathspec. **The rule applied to what survives, with no count**: a hit is
        left alone where it is a record of what the rule was, or where its claim holds of a mechanism
        that prints — *shows*, *saw*, *notice*, *more often than*, or a test group's name. A count
        was written here first and was wrong, which this same ledger has already recorded twice and
        concluded with "state the rule": it said nine, which is the figure only if the historical
        lines in `BRIEF_M4.md` and `receipts.md` are left out, and the sentence did not say they
        were. The name is the superseded one and the claims beside it are not — the second category,
        true for the old reason — and renaming them would be churn against `commit-review.sh:2`,
        which states the supersession in one place.

        **One hit did not pass that rule and is corrected**: `attack.py:2715` listed the checkpoint
        among "every decision this harness makes about a write". It asked when that was written and
        decides nothing now, so the enumeration counted a printout among the deciders — which is the
        shape the sweep is for, found by the reviewer **inside the entry that certified the sweep**.
        It is named there still rather than dropped, because a hijacked interpreter suppresses the
        record, and that is a different loss from a defeated decision.

        **And the first correction of it failed the same test**, which is why the pair is worth
        recording rather than just the fix: it dropped the commit hook from the enumeration on the
        grounds that it "decides nothing now" and left `scope-guard.sh` inside — a hook whose own
        header says it reports and never refuses, since H-10. A sentence about one hook's change
        applied to the one hook the finding named. It also overstated the silence: both report, and
        both refuse when they cannot do their job at all (H-9), which `commit-review.sh` does on an
        index it cannot read. The docstring now names `bash_guard.py` as the one hook that refuses on
        content, and says owning the interpreter defeats it while merely silencing the other two.

        **And the correction of the correction was wrong a third time**, which is worth the line
        because the error moved each round rather than repeating: the history it added said the old
        wording stood "until 2026-12-28, when all three asked". `bash_guard.py` has never asked — it
        returns 0 to permit and 2 to refuse — and the other two changed on 2026-11-29 and 2026-12-26,
        so one sentence of history contradicted the paragraph directly above it that had just got the
        distinction right. Three rounds on one docstring, each fixing the previous round's sentence,
        is what a claim about *several* mechanisms costs when it is phrased as one.

        **That sweep missed a second category of claim entirely, and no count is given for it.**
        The owner's review of PR #42 found the first on 2026-12-28; a sweep for it found two more
        and this entry then said "three"; `pr-reviewer` found five further ones in the very commit
        that claimed that number, and then found the replacement number wrong too. What is listed
        below is every place that was corrected, which is checkable by reading it; the figure that
        was here twice was not. `CLAUDE.md` still
        said `settings.json` "deliberately does not allow `git
        commit`", one paragraph away from the entry this decision had just added to `allow` — and
        `.claude/README.md` said it twice over, with the reasoning spelled out as a bullet. **Neither
        contains the token the sweep grepped for.** `git grep -n "commit-review"` searches for the
        *mechanism*, and these are claims about the **permission the mechanism justified**: the two
        halves of one owner decision, stated in different vocabularies, so no search for either
        finds both. The rule in `CLAUDE.md` says to search the replaced mechanism's old name; what
        this shows is that a decision which trades one control for another has **two** names to
        search, and the one nobody wrote down is the one that drifts.

        **The five `pr-reviewer` added, in this project's own order of who reads them.** A
        **printed string** first: `commit_review.py` printed `Commit checkpoint.` — read beside the
        staged list it introduces, by someone who is not being asked anything, which is the single
        worst place for that word and the one the sweep's own rule puts first. Then **product
        comments**: that module's opening line still said "put in front of the owner at approval",
        and `bash_guard.py` named "the commit checkpoint" as the backstop for a KNOWN LIMIT, where
        the backstop is now something to read afterwards and the live half is the dialog beside it.
        Then `.claude/README.md:52`, "**only commit asks**", twenty lines above the same file's "no
        guard in this directory asks anything any more". Then a **test docstring**:
        `test_bash_permits_staging_a_protected_path` said `settings.json` "still asks about every
        time" — and, in the same four lines, that staged content is "what the Write/Edit guards
        already saw", the claim `bash_guard.py` carries a correction for because a review disproved
        it. Two false sentences in the docstring of the test that permits the thing, which is where
        the next person hunting for this contract will look.

        And one in the category that is hardest to see: the word "checkpoint" in
        `protected_snapshot.py`'s own account of what covers the gap it cannot see. The hook does
        still print protected paths in the index, so the claim holds and its *name* is of a human
        decision that is gone — in the one paragraph written so that nobody reads more into a green
        stage than it holds.

        **`pr-reviewer` also found that paragraph overstating `protected_snapshot.py` itself**, in
        the bullet justifying the removal of the human look: it does not run at a commit, being
        pytest's wrapper under a `--fast` gate that skips pytest, and it sees only a change made
        during a watched run. Reproduced by planting a protected file and running the checker: *"no
        protected path changed during the test run"*. Naming a control that does not fire, inside
        the argument for removing one that did, is the shape H-1 is about.

        **The correction then overstated and understated in turn, two rounds running.** The first
        attempt claimed the overstatement had been "removed everywhere else" while three further
        copies stood — one of them **added by that same commit**, in `attack.py`, saying the script
        "replaced the look" four lines from a README now saying it is not part of that. And the
        reason given for deferring the remaining two was `STACK.md` being binding, which is true of
        one and false of `commit-review.sh`, a hook the same commit edited twice over. Then the new
        qualifier, "in the full gate only", was itself wrong the other way: `async-check.sh` runs
        the same checker in the background after a `.py` edit, so the sentence written to stop a
        control being overstated understated it instead. Both now say **never at a commit**, and
        name the two runs where it does fire. Only `STACK.md` is left for the owner.

        **The remaining uses of "checkpoint" are kept deliberately, and the rule is what is
        recorded, not a count.** The word may name the hook — as *a place code runs* (the
        planted-module and `.pyc` reasoning), as *the thing a wrapper would route around* (`env git
        commit`), as what *refuses* on an unreadable index, or as history — and must not imply that
        anybody is asked. Every use across the hooks, `protected_snapshot.py` and `attack.py` was
        read against that and none makes the claim; the ones that did are corrected above.

        **This entry said "six further uses" and the reviewer counted more than six**, one of
        several counts in this branch to be wrong beside something that was right — the verdict
        module's rule list and this item's own round totals are the others, and the first draft of
        this sentence numbered it "the third" while the sentence about the totals also claimed to be
        the third. A count is a second place to
        state what the rule already says, it cannot be checked without redoing the sweep, and it
        invites exactly the reading it was written to prevent: that anything unlisted was missed.
        State the rule.

        **Two claims in `STACK.md` are recorded and left for the owner** (`pr-reviewer`, this item's
        rounds 23 and 24 — item 22 has a round 23 of its own, about something else). §8 carries the
        `protected_snapshot.py` overstatement in the same words the rest of the tree has now
        dropped; and it says `scope-guard.sh` "asks, so it remains visible", which H-10 in that same
        document contradicts — the identical stale permission claim, in the text that binds the
        mechanism. **Both are corrections of a description, not of a rule**, so the safe direction
        is to raise them rather than let a binding document keep saying something measurably
        untrue. They go with decision 3's `STACK.md` §5 edit, which is already a sanctioned spec
        change, as separate paragraphs in their own commit.

        **The printed string went the other way, and the reviewer's reason is why.** The first
        version of this paragraph deferred it beside `STACK.md` "because `STACK.md` is binding" —
        a reason that does not apply to `commit-review.sh`, which is a hook, in a directory this
        same commit edited twice. A printed string is **first** in this project's sweep order, so
        deferring the one item whose placement is worst, on a reason borrowed from a different
        file, was the whole defect in one sentence. It is corrected.

        **`pr-reviewer` did not catch it, and the first version of this entry said it did.** The
        owner's external review of PR #42 found the `CLAUDE.md` line, and said in the same breath
        that this is exactly the class of finding the reviewer is for *and that it missed it*. I
        then wrote that the reviewer caught it and called that "the first evidence that the
        reviewer answers the class of defect it was built for" — a claim about a control's
        effectiveness, drawn from the one account the record contradicts, in the ledger entry whose
        subject is claims that stop being true. The reviewer found **that**, which is the only
        evidence about it worth having: it reads the ledger against itself, and what it reported
        was two incompatible attributions in one change.

        **`hook_ask.py` now has no caller at all**, `syspy_ask` with it. A mechanism with no caller
        is one this project has removed before — the per-session answer ledger, built and deleted in
        the same branch. It is **kept deliberately and recorded rather than deleted**, on two
        grounds: it is the protocol's `ask` emitter, so deleting it means rewriting it if any guard
        ever needs to ask again, and the decision that silenced its last caller is one the owner may
        reverse if `pr-reviewer` proves unreliable. **Open**, with both positions stated, and the
        deletion is a one-commit change if the owner prefers it.

        **The harness gate caught every piece of this**, which is the strongest thing to say about
        it: seven assertions failed on the first run — five `commit_review` tests parsing the `ask`
        payload (`KeyError: 'hookSpecificOutput'`), `test_the_checkpoint_does_not_run_planted_git_configuration`
        for the same reason, and `test_the_auto_approved_allowlist_is_pinned`, which refused
        `Bash(git commit:*)` by name: *"auto-approved rules added without review… add it to
        AUTO_APPROVED only after deciding it should."* The pin did exactly what C-1's discovery-in-
        code / pin-in-data split was for.

        **The inverted assertion asserts `notes()`, not `not asks()`** — the distinction M7 item 7
        was about. A hook that silently exited 0 satisfies `not asks(out)` just as well, and the
        whole content of this change is that the record survives the approval's removal, so the
        failure that matters is the hook going quiet. Measured: making it exit 0 silently adds
        **six** failures, dropping the `PROTECTED` marking adds five, removing the new `allow` entry
        adds one, and making an unreadable index exit 0 instead of 2 adds one. Four defeats, each
        caught, against an unmutated copy green first.

22. - [x] **A symlink loop stopped being recorded as escaping on CPython 3.13+, and the gate could
        not see it** (owner decision, 2026-12-27: *"you should fix all tests"*). Two tests had been
        recorded as pre-existing and environmental, to be carried rather than fixed — the milestone
        harness rule says fix only defects in what this milestone adds. The owner overrode that
        after the position was stated twice, so this is their call and not a quiet widening. ~~The
        fix is in its own commit.~~ It is **not**: the split was tried for one round and reverted,
        because this ledger and the golden each span both halves and the golden is a function of the
        ledger, so no tree exists in which one is current and the other is not. The reasoning is in
        the round-22 and round-23 paragraphs of `.claude/REVIEW_LOG_M7.md`, "Ledger item 22", and
        this sentence is struck rather than deleted because what it says was the plan for a round
        and the next reader should see that it changed.
        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Ledger item 22".

23. - [x] **`-c diff.external=` is not a disarming; it is a breakage, and the first commit through
        `pr_review.sh` is what found it.** The hook exited 128 with `error: cannot run : No such
        file or directory` / `fatal: external diff died`. An empty value does not turn the driver
        off — git tries to run the empty command. Measured both ways: `git -c diff.external= diff
        --cached --stat` succeeds, the same call without `--stat` fails, because no patch means no
        driver. So the entry is inert for every caller that summarises and fatal for every caller
        that generates a patch, and protective for neither.

        **Both files had already written down the condition that broke them, which is the part
        worth keeping.** `git_safe.sh`'s header: *"These hooks do not read worktree content… A hook
        that starts diffing content needs that mechanism, not another entry below."*
        `commit_review.py`: *"It fires only when a patch is generated, which none of the calls
        below ask for — it is here because the next person to add [a diff] with no `--name-status`
        would otherwise add an execution site."* I was that next person, and I read both paragraphs
        while writing the hook. What they predicted was an *uncovered* execution site; what
        actually happened is that the line meant to cover it is what failed. A comment that names
        the right precondition can still send a reader to the wrong conclusion.

        **Fixed as a class.** `git_safe.sh` gains `git_ro_patch`, which passes git's own
        `--no-ext-diff` and `--no-textconv`; the second closes `diff.<driver>.textconv`, which is
        name-arbitrary and so unreachable by any fixed `-c`, the same shape as
        `filter.<name>.clean`. A function rather than a fourth `-c`, because no `-c` can express
        "off". The three patch-generating calls in `pr_review.sh` use it; `git status
        --porcelain` and every summarising diff keep `git_ro`.

        **Nothing in the harness caught it — all 202 assertions held while the hook was broken.**
        `test_no_shell_hook_generates_a_patch_through_the_plain_disarming` now refuses a
        patch-generating call made through plain `git_ro`, keyed on the *absence of a summarising
        flag* rather than on the word `diff`: a reviewer reading for "did they disarm it" sees
        `git_ro` and stops, which is precisely what I did. Four defeats caught against an
        unmutated copy green first — reverting each of the three call sites, and planting a fourth
        in `session-end.sh` — and a `--stat` call through `git_ro` correctly stays green, so it is
        precise in both directions rather than only strict.

        **Still open:** the `filter.<name>.clean` exposure this hook has and the others do not.
        `git_ro_patch` does not touch it; that needs `commit_review.py`'s `GIT_CONFIG_COUNT`
        blanking. It is item 20's gap, listed in that item's own "Still open there" paragraph since
        the split rather than only in the round that found it.

24. - [x] **The reviewer's first real run: it reviewed with no prompt, and nothing it says can be
        executed here.** Commit `74468b5` went through. Three findings, two of them about this
        hook: the prompt was read from HEAD and from the index, and on the commit that *introduces*
        the agent the file is in neither, so `awk` got an empty stream and the reviewer ran with no
        appended prompt at all; the bounded no-verdict rule then refused the following commit, which
        is the mechanism working rather than a second defect.
        **The owner's decision that followed** (2026-12-27): the OS sandbox could not start — Claude's
        own seccomp step fails under this distribution's restriction on unprivileged user
        namespaces, and `failIfUnavailable: true` did not fail, so "confined" read exactly like
        "could not execute" — so it was dropped in favour of the scratch export plus `snap()`.
        **That was superseded on 2026-12-29**: `bwrap` does start here, because Ubuntu ships it an
        AppArmor profile, and the reviewer now runs under it. Measured 2026-12-30, not inferred.
        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Ledger item 24".

25. - [x] **An external review of PR #42, and eight owner decisions on it** (2026-12-28). The review
        read the branch at `f2ff362` and raised three security findings, two false claims and three
        decisions taken in code. The owner ruled on all eight the same day. Each ruling lands in its
        own commit and is recorded here as it lands, with what was measured and what the ruling does
        *not* cover; the box stayed open until all eight were here, and **all eight now are.**
        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Ledger item 25".

43. - [x] **A second external review of PR #45, and four more owner rulings** (2026-12-30). The
        review read the branch at `b03eec3`, scored six problems, and the owner merged the PR as it
        stood and ruled that everything the review raised goes into a new PR from `main`, in the
        review's own priority order. Ruling 3 is recorded in item 33, whose planning it corrects;
        ruling 4 is the entry below; rulings 1 and 2 arrive in their own commits and carry their own
        items, cited from item 33 as each lands rather than ahead of it — a forward reference to an
        item that does not exist yet is what `tests/test_ledger_references.py` refuses, and it
        refused this entry's first draft.

        **Two defects in this entry, both found by measuring rather than reading.** It was numbered
        **26**, which the ledger already defines, so the reference test's own subject — a number
        resolving to the wrong item, the `BRIEF_M7.md` "item 36" case — was one edit from happening
        inside the entry recording a review. And item 33's first draft cited "items 42 and 43" for
        the two rulings: 42 exists and is about the product suite's missing check, while the regex
        `\bitems? (\d+)\b` captures only the first number of a pair, so "43" was unchecked in both
        directions at once. **The test as written would not have caught the second number**, and
        reading the whole list is part of this commit. It took **two widenings and a correction**,
        each needed because the version before it fixed the spelling in front of it, and the third
        over-matched a date and backtracked exponentially while doing so; the four versions are set
        out above `ITEM_REF` in `tests/test_ledger_references.py`. ("Three widenings below" stood
        here for a round, pointing at a passage that is in the test file and not in this ledger, and
        counting four versions as three widenings.)

        **The deviation (owner ruling 4), approved, and the 13 lines named.** The ledger split was
        to be move-only, in its own commit, with the line counts in the message. It shipped inside
        `b03eec3` together with the sandbox, the tests and the CI change, and 13 lines left
        `TASKS_M7.md` without arriving in `REVIEW_LOG_M7.md`. The owner accepts it and does not want
        history rewritten. The count came from the review; the identities did not, and recording
        "13 lines" without saying which would be this defect one level up — so they were measured
        as a multiset difference across the two revisions, and they are three kinds:

        * **Three lines are a gratuitous wording change, and it is the one that did damage.** The
          pre-split text read *"The answer is a separate container"* and *"a container is
          infrastructure"*; the split commit made both say **proxy**. **So the deviation and ruling
          3's inaccurate claim are the same event** — a content edit smuggled into a move-only
          commit is what changed the named remedy, and M8's first box was then sized from it. This
          is the whole argument for the condition, arriving as the condition's own violation.

          **What the damage actually was, measured** (the reviewer refused the first draft of this
          sentence for asserting it instead): neither word names a complete remedy, and each leaves
          a *different* gap open. A container has its own network namespace, which closes the
          abstract socket, and its own mount namespace, which closes the pathname socket — but on a
          default bridge network **its egress is wide open**, measured from a container on this
          machine reaching `github.com:443`, `api.anthropic.com:443` and `example.com:80`.
          `--unshare-net` plus a proxy closes the abstract socket and egress and leaves the pathname
          socket, because `/` is still bound in. **Each closes two of the three.** So the edit did
          not swap a complete remedy for an incomplete one; it silently moved *which* gap stayed
          open, from egress to the filesystem socket, while the surrounding text went on claiming
          one box would close everything. Closing all three takes both instruments, which is what
          rulings 1 and 2 are, and what makes them two commits rather than one.
        * **Seven lines are cross-reference repairs**, and they could not have been avoided in a
          move-only commit. Condition 1 says move without editing; condition 2 says every decision
          keeps a resolving reference to its evidence. Moving the evidence breaks the references, so
          the two conditions cannot both hold in one commit: *"the round-22 and round-23 paragraphs
          of item 24"* had to become *"of `.claude/REVIEW_LOG_M7.md`, 'Ledger item 22'"* or dangle,
          and `tests/test_ledger_references.py` — written in the same commit — would have failed.
          **The resolution is a third commit, not an exemption**: move, then repair references, so
          each is reviewable on its own. Recorded as the rule for M8's split.
        * **Three lines are re-wrapping** carried by the two above, at the 100-column margin.

        **From here, a condition that says "separate commit" gets a separate commit.** Where that is
        technically impossible, the work stops before the commit, the reason is recorded, and the
        split goes as far as it can. The split above is the first test of that rule and it shows the
        cost of not having had it: nothing here could tell a moved line from an edited one, and the
        test that would have caught the dangling reference was in the same commit as the break.

        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Ledger item 43".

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

44. - [x] **Owner ruling 2 of 2026-12-30: the sandbox's masking is a denylist and must become an
        allowlist** (owner milestone **M7**, its own commit). **Done 2026-12-31.** `--ro-bind / /` exposes the whole
        filesystem and five `--tmpfs` entries cover known directories over it, so everything outside
        those five is readable: `/srv`, `/opt` and `/mnt` measured present inside, and a pathname
        socket under any of them is reachable because a read-only bind does not stop `connect()`.
        The remedy is to bind in only what the reviewer needs — `/usr`, `/bin`, `/lib`, `/lib64`,
        `-try` where they are symlinks or absent, claude's own directories, the CA bundle, `$PRIV`
        read-only and `$WORK` writable, with `--dev`, `--proc` and tmpfs over `/tmp` and `/home` —
        and the exact list settled **by measurement**, each addition carrying its reason. When it is
        built that way the five `--tmpfs` entries and the "mounted only where it exists" logic become
        unnecessary; the owner's test of whether the inversion went all the way is that the code gets
        **shorter**.

        **This item exists because the one that carried the work named the wrong milestone twice.**
        Item 33's header said M8 for the whole of its body (F13), and item 41 wrote this half "now
        M8's alone" (F5) while item 33's own text records the ruling that both close in M7. Both are
        corrected, and a reader who closes M7 by scanning headers now meets an unticked M7 box rather
        than two bodies disagreeing with a header four hundred lines apart. `BRIEF_M7.md` carries no
        box naming ruling 2, which is the gap this item fills until it does.

        Measured before the work, so the inversion has something to be checked against: `/srv`,
        `/opt` and `/mnt` are present inside the sandbox today; writes to `/var/tmp` and `/srv` are
        refused with EROFS and a write to `$HOME` succeeds onto the tmpfs; `/run/docker.sock` is
        absent because `/run` is masked. What has to hold afterwards is that `/srv`, `/opt` and
        `/mnt` are **absent**, not merely unwritable, with a control showing the probe can tell those
        apart — the distinction the first `$HOME` row got wrong.

        **The CA bundle is measured, not reasoned about.** `ssl` reports 112 roots inside the real
        mount set and **0** with `--ro-bind-try /etc/ssl/certs` removed, so the one entry that could
        not be settled by the `claude --version` probe — which opens no TLS connection — is settled
        by the right one. `/usr/share/ca-certificates`, where those certificates actually live,
        arrives free with `/usr`.

        **Measured after, and the control the item asked for is the errno.** `/srv`, `/opt`, `/mnt`,
        `/media`, `/run`, `/var/lib`, `/var/snap` and `/var/spool` all answer **ENOENT**; `/usr`
        answers **EROFS**, present and read-only; the work directory is writable. So absent and
        merely-unwritable are told apart by the code the kernel returns, not by a claim. Direct TCP
        is `ENETUNREACH` with `['lo']` the only interface, and `~/.ssh/id_rsa` and the live
        repository are ENOENT.

        **One row of the owner's table does not pass as written, and it is recorded rather than
        smoothed over**: "a write outside the work directory must fail" is false — `/etc`, `/home`
        and `/tmp` are writable, because `bwrap`'s own root is a tmpfs and a directory nothing binds
        over is part of it (`/etc` exists at all only as `--ro-bind-try /etc/ssl/certs`'s mount
        point). What holds is narrower and is the property that was wanted: **no write reaches the
        host.** A file written there exists for the reviewer's own processes and dies with the
        namespace. There is no `bwrap` operation that makes an existing tmpfs directory read-only,
        and binding `/etc` itself would expose every file in it, which is the polarity this commit
        inverts. Carried as a limit, with the measurement, in `pr_review.sh`'s table.

        **The code got shorter, which was the owner's test**: `pr_review.sh` 1,629 → 1,561 lines,
        and most of what was added is the recorded reasoning rather than mechanism — the five
        `--tmpfs` mounts went, with the
        "mounted only where it exists" test, the `$MASKED` list with its whitespace refusal and
        prefix de-duplication, the git-directory and worktree derivations, and **round 11's
        linked-worktree refusal**, which existed because no query distinguishes a
        `--separate-git-dir` layout and now has no subject: no checkout is bound, so a review from a
        linked worktree runs.

        **The inversion was a quiet widening in one layout and the old assertions are what found
        it.** `/usr` is bound whole, so a `$HOME` or a repository *under a bound prefix* would be
        readable — the denylist hid them by their own derived paths and so had no such hole. Found by
        taking F19's and F28's assertions seriously rather than rewriting them to match the new
        mounts: with `HOME=/usr/share/doc` they read the host's files straight through
        `--ro-bind /usr /usr`. The hook now refuses that layout, and the suite's own choice of
        "a home outside the mounts" moved to `/var/tmp`, where the allowlist leaves it absent.

        **The mount set is sufficient, measured with a real API call, and that measurement found
        the thing that blocks the commit.** `claude --version` runs inside the allowlist and a
        `claude -p` call reaches the API, authenticates and gets a **server-side** 400 — so TLS, the
        CA bundle and the launch are all fine and the inversion does not break the review. The 400
        is `You have reached your specified workspace API usage limits. You will regain access on
        2027-01-01 at 00:00 UTC`: the reviewer's separate key, with the spend cap owner ruling 1 of
        2026-12-29 required, is spent after fourteen model calls (`.git/pr-reviewer/calls`). So
        **`pr-reviewer` cannot review this commit**, and under the bounded no-verdict rule it passes
        unreviewed with a warning while the commit after it is refused until a review runs.

        Recorded rather than worked around, and the safe direction taken (standing instruction): the
        hook is left to produce its own no-verdict so the real path is exercised and the record says
        the work is unreviewed, rather than `SECREV_REVIEW_DISABLED=1`, which would be silent by
        choice instead of by circumstance. **What would make this the wrong call** is the cap not
        resetting as the message says, in which case no commit after this one can land until the
        owner raises it — the review is owed, not waived.

        **And the rule then refused the commit after it, which is the rule working.** `2bcb1a8`
        passed as a no-verdict; the CodeQL fix behind it was refused — "the previous commit also
        went unreviewed. Refusing a second in a row — a check that cannot run exits 2, never 0
        (STACK.md §8 H-1)." The hook names its own remedy, `SECREV_REVIEW_DISABLED=1` **with the
        reason recorded**, and this paragraph is that record: the reviewer cannot be fixed, because
        the cap resets at 2027-01-01 00:00 UTC and nothing here can raise it. Both commits are
        unreviewed and owed a review, and the next `pr-reviewer` run covers them, since its diff
        starts at the last commit a review passed. Using the env var is the documented escape rather
        than a bypass, and the condition on it is this sentence.

        **The three commits of 2026-12-31's rulings are unreviewed for the same reason**, and the
        attempt is recorded rather than the outcome assumed: the first was offered to the reviewer
        without the env var and came back `API Error: 400 You have reached your specified workspace
        API usage limits. You will regain access on 2027-01-01 at 00:00 UTC.` The hook read that
        exactly right in two independent ways — no finding in the grammar, **and** `review/exec-probe`
        still present, so "clean" would have meant "nothing was run" — and then refused the commit as
        the second unreviewed in a row. **Ruling 1's own commit makes it six**, offered to the
        reviewer the same way and refused the same way, with 13.0 hours left on the cap at the time
        of the attempt. One `pr-reviewer` run after the reset covers all six, because the diff starts
        at the last commit a review passed.
        What would make this wrong is a run that never happens: the owed review is an obligation on
        the next session, not a waiver, and nothing here enforces it, which is the same gap the CI
        reviewer closes (item 33). **There is a sharper form of that gap here than in the earlier
        five**: this commit is the one that writes the allowlist the reviewer's own traffic now goes
        through, so the mechanism judging it is the mechanism it changes. That is the reason
        `pr_review.sh`, the verdict module and the prompt are read from `HEAD`, and the reason it is
        not enough on its own — `HEAD` moves the moment this lands.

        The first probe of this was wrong in a way worth keeping: it granted `--share-net` without
        `/etc/resolv.conf` and failed with `EAI_AGAIN`, which reads as the mounts breaking the API
        and is instead the probe's own artifact — the hook unshares the network and the proxy
        outside resolves, which is exactly why `resolv.conf` could go. Isolating DNS turned it into
        the 400 above.

        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Ledger item 44".

45. - [ ] **A script run from Bash writes a protected path and no guard sees it** — **M8, its own
        box, which `BRIEF_M8.md` must name. Proposed by the agent, not ruled on by the owner**: the
        fix is open question 8's polarity, which `.claude/TASKS_M0.md` records as a decision for a
        human, so the milestone here is a placement and the decision is still open. The first version
        attached this to "item 33's reviewer-confinement half, because closing it is the same polarity
        decision", and item 33 splits the other way — M8 then owned exfiltration through the API,
        which is not a polarity question (and which ruling 1 of 2026-12-31 moved to M7, item 49), and
        the filesystem half, the allowlist written as a denylist, is
        **M7's** and is item 44. So the half this resembles is the one that is not M8's, and nothing
        else makes M8 reach this item: the PRD gives M8 the three overlays, ruling 6 names the CI
        reviewer and the container, and `BRIEF_M8.md` does not exist yet. Item 33 records the same
        mix-up twice before.
        Write a script, then run it: `scope-guard.sh` hooks `Write|Edit|MultiEdit` and so reports
        nothing about either link. Measured in M7 rather than argued — a reordering of
        `.claude/REVIEW_LOG_M7.md` went in through a `python3 <x.py>` whose script sat in a scratch
        directory, in a session whose whole subject was guard polarity.

        **This is not new, and the first version of this item said it was.** `.claude/TASKS_M0.md`
        records the chain under "Raised", item 6, directly below the open question this item cites,
        on the grounds that "the first link is guarded, and the execute category permits running an
        existing script, never creating one". **What M7 adds is that the first link is unguarded
        outside the protected roots** — the trigger is a test over path spellings, so a script
        written to a scratch directory is never seen going in. Only `bash_guard.py`'s own limit list
        was silent, which is the narrow claim and the one that holds.

        **Two routes permit the run, and only one is `is_execute`.** When the line names no protected
        path, `evaluate` permits at `protected_token(command) is None` before any rule runs:
        `python3 /tmp/x.py` exits 0 there, and so does `python3 -c pass`. `is_execute` decides only
        once a protected path is spelled. So **refusing the execute category would not close this**,
        which the first version presented as the costly alternative. Measured: `sh scripts/check.sh
        --fast` and `python3 scripts/self_check.py` do reach the rules and are permitted by that
        category, so that half of the cost is real; the git hooks are not, since git runs those
        rather than the Bash tool.

        **Why it is recorded rather than fixed here.** The fix is the inverted polarity of open
        question 8 in `.claude/TASKS_M0.md` — decide on what a command *is* rather than on whether it
        names a protected path — which that question already records as a decision for a human, with
        `_staging_refusal` as its one prototype. Another refusal *rule* in `bash_guard.py` would be
        the denylist answer to a polarity problem, which is what M7's round 21 spent fifteen rounds
        learning not to do. The limit itself **is** documented there, in the docstring beside the
        other three; the first version of this sentence argued against "a fourth entry in
        `bash_guard.py`'s limit list" while this same commit adds exactly that, so a reader of the
        ledger would have concluded the docstring entry was a mistake.

        **What is in place meanwhile, stated as what it is — and for one file it is nothing.** A
        write to a **tracked** protected file appears by *name* in the commit record
        (`--name-status`: that it changed, not what changed) and by *content* in `pr-reviewer`'s
        staged diff. A write to a **new** file is invisible to both until someone stages it. A write
        to an **ignored** path is invisible to both **even after `git add -A`** — and
        `.claude/.gitignore` ignores `settings.local.json`, which `protected_snapshot.py`'s own
        docstring calls "where an allow rule that auto-approves everything would be written". So the
        least visible case is the most consequential one. Measured in a throwaway repository carrying
        the real ignore file: on disk `True`, in `git diff --cached` `False`, in `git diff` `False`,
        after `git add -A` still absent. Neither layer is a guard, and `pr-reviewer` is the party
        being gated.

        **`scripts/protected_snapshot.py` is not one of them, and this item's first version said it
        was.** It snapshots, runs a child command, snapshots again and compares — so a write made
        before it starts is its baseline, not a change, which its own docstring states: "a plant made
        outside a watched run is not seen by this at all". It covers writes made *during* the pytest
        run it wraps and nothing else. The first version also located the shortfall in `pre-commit`
        running `--fast`; running the wrapper at every commit would still miss this entirely, so the
        clause named a true fact that was not the reason. A control credited with work it documents
        being unable to do is worse than no control named, because it closes the question.

        What would make this item wrong: a mechanism that sees a protected-path write at the moment
        it happens, whatever tool made it, without a human reading a diff.

        **How it was found**: not by a guard. The session that did it wrote it down, the reviewer
        then found the *citation* wrong, and two further rounds found this item's own account of the
        gap wrong in three more ways. That is the weakest possible discovery path and is the reason
        for the box.

        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Round 8 of the proxy commit".

46. - [x] **A third external review of PR #46, and three more owner rulings** (2026-12-31). Three
        fixes, given in priority order and with no numeric scores — the 8.5/5.5/3.5 scoring belongs
        to the *previous* review, of #45, and attributing it here was this entry's own first error.
        The owner's instruction was to do all three on this branch rather than on a new one, each in
        its own commit, in the review's order — **ruling 3 first, because its bound also has to
        apply to the proxy ruling 1 replaces**, then ruling 2, then ruling 1.

        The three are recorded as items 47, 48 and 49. What the review found closed from the round
        before — the cache recomputation, `CLAUDE.md`'s `git commit` sentence, the 3.13/3.14 matrix,
        `destination` in §7, and eight symlink kinds with no `stat` outside the root — is in the
        log.

        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Rulings 2 and 3 of 2026-12-31".

47. - [x] **Owner ruling 3 of 2026-12-31: the proxy had a thread per connection and no ceiling.**
        The reviewer runs on the owner's machine during its own review, so an unbounded
        thread-per-connection proxy is a load the reviewed change can ask for — and a quiet tunnel
        had no deadline at all, so a connection could be held for the life of the session.

        Done 2026-12-31. `MAX_CONNECTIONS = 32` as a `BoundedSemaphore` on both sides of the proxy,
        `IDLE_TIMEOUT = 300` on every tunnel socket, and the surplus **refused and recorded** rather
        than queued: queueing would hand over every connection the reviewer asked for, just later,
        and the log would say nothing. `BoundedSemaphore` rather than `Semaphore` so a double
        release raises instead of quietly raising the ceiling. `BACKLOG` is the same number as the
        limit, because `listen(16)` under a limit of 32 makes 16 the real ceiling while 32 is the
        one written down (H-1).

        **Measured**: 96 simultaneous connections give exactly 32 tunnels, 64 refusals in the log,
        and 64 threads — two per tunnel, at the ceiling. A tunnel carrying nothing closes and is
        recorded as `IDLE-CLOSED`.

        **And the mutation run found a defect in the unmutated code, through the test's own second
        half.** Two mutations — never releasing a slot, and shrinking the backlog to 1 — were
        *missed*, because the first version of the bound test only asked whether the ceiling held,
        which is also true of a proxy that has stopped working. Strengthening it to "close the
        surplus, then one fresh connection must establish" then **failed against the shipped
        code**: `_tunnel` waited for *both* directions, and a CONNECT tunnel has two blocking reads
        of which the peer only ever closes one, so when the reviewer's client went away the
        upstream read stayed blocked for the whole `IDLE_TIMEOUT` and the handler held its slot.
        Thirty-two closed connections took the entire bound with them for five minutes — a denial of
        the review by the reviewed change, which is the shape ruling 3 exists to stop. `_tunnel`
        now returns as soon as **either** direction ends; the caller's socket close is what ends the
        other, which is what the docstring had already claimed while the code never reached it.

        **What would make this wrong**: a review whose streaming response is silent for more than
        300 seconds would be closed as idle. The deadline is per-`recv`, not per-connection, so a
        long review is untouched; a model that streams nothing for five minutes is not something
        measured here.

        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Rulings 2 and 3 of 2026-12-31".

48. - [x] **Owner ruling 2 of 2026-12-31: claude's whole directory was exposed, not its files.**
        `--ro-bind` of the launcher's directory was a denylist remnant inside the allowlist — it
        carried in whatever else lived there, and on this machine that is nvm's `bin`: `node`,
        `npm`, `npx`, `corepack`, `pnpm`, `pnpx` and **`gemini`, another agent's CLI**.

        Done 2026-12-31. `bwrap` binds a file as readily as a directory, so `$CLAUDE_BINDS` is now
        the launcher and its target **as files**, `PATH` no longer names the launcher's directory,
        and `claude` is invoked by its absolute path — which is what makes the file bind sufficient.

        **Measured against the real install, with a file planted beside each**: with the two
        directories bound both planted files read back; with the two files bound both are ENOENT and
        `claude --version` still answers `2.1.358`. A third case settles why the launcher is bound at
        all rather than only its target — with just the target, the launcher path is `not found`.

        **Two things the first draft got wrong, both caught by running it.** It refused a script
        target with no `package.json` above it, and the harness's own stub `claude` is `#!/bin/sh`
        with none — so the refusal fired on the test suite before it could ever reach a user.
        Binding only the file is the narrower answer, and an install that then cannot start says so
        as a launch failure naming itself. And the refusal loop was fed by `printf … | while`, which
        is a subshell: `no_verdict` exits **0** on a first offence, so a refusal there would have
        ended the subshell, left `$?` zero, and carried the hook on into `bwrap` having decided not
        to run. A heredoc redirection forks nothing.

        **F14's and F23's refusal inverted rather than being retired.** A file bind cannot be above
        anything, so `claude` in `$HOME` or beside the repository is now safe by construction: both
        layouts **run**, and the assertion is that the planted credential and the planted `.env` are
        still unreadable. The refusal stays in the hook for the one bind that can still name a
        directory — an npm script target's package root.

        **Three mutations were missed, and all three for one reason: nothing could reach that
        refusal any more.** Deleting it, emptying its body, and feeding its loop from a pipe instead
        of a heredoc all left the suite green, because every layout the suite builds binds files. A
        guard nobody can trigger is a guard nobody has tested (H-8), and the pipe case is the one
        that matters most — `no_verdict` exits 0 on a first offence, so a refusal inside a subshell
        leaves `$?` zero and the hook runs on having decided not to.

        The answer is a test that builds the layout, which took a new parameter on the confined-review
        helper: the launcher is a **symlink into a package**, so `$CLAUDE_BINDS` names the package
        root. The layout is contrived and has to be — the walk stops at the directory just under
        `node_modules`, so the root is above `$HOME` only when `$HOME` is itself inside the package
        — and that is the shape of the hole rather than a plausible install. All three now fail.

        **A fourth mutation stays missed and is recorded rather than given a test**: putting the
        launcher's directory back on `PATH`. It changes nothing, because the directory is not bound —
        the entry names a path that does not exist inside, and `claude` is found at its own bound
        path either way. The control is the bind set, not `PATH`, so a test asserting the `PATH`
        string would be asserting a spelling. **What would make that wrong**: binding a directory
        again for some future layout, at which point its `PATH` entry would start resolving — which
        is what the refusal and the three mutations above now cover.

        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Rulings 2 and 3 of 2026-12-31".

49. - [x] **Owner ruling 1 of 2026-12-31: the channel through the API itself, and the proxy that
        has to open the TLS to close it.** This is the box item 33 was holding and the review
        corrected the description of: the residual route is not "a reviewer told to put the diff in
        a message" — that stays in the owner's own account and no attacker can read it. It is
        anything that makes **Anthropic's servers** fetch a destination the request names: the
        server tools (`web_fetch`, `web_search`, `code_execution`), `mcp_servers`, a content block
        with `source.type: "url"`, and the Files and Batches endpoints. A script the reviewer runs
        can send its own request with the reviewer's key, `web_fetch` and
        `https://attacker/?d=<data>`, and the proxy as it then stood spliced the TLS byte for byte
        and saw none of it.

        **Done, in one commit, and the ruling's permitted split was declined deliberately.** It
        allows "the CA and ALPN first, then the allowlist" — permitted, not required. Taking it
        would leave an intermediate commit where the proxy terminates the TLS and forwards
        everything unchecked, which is a *worse* state than splicing in one direction and no better
        in the other: the hook can read the traffic and nothing is gained by it. A bisect landing
        there would land on a state nobody wants to have shipped. **Ruling 4 of 2026-12-30 asks that
        a declined split be recorded with its reason** rather than passed over, which is this
        paragraph; what would make it wrong is a reader wanting the CA's measurements separable from
        the allowlist's, and those are separable here and in the log instead of in the history.

        **Most of the allowlist was read out of a measured run, and that is the part worth
        keeping.** ("Everything" was the wording for four rounds, and item 50's F7 is the reviewer
        finding it contradicted by item 50 itself: the block types, source types, the one tool type
        and a message's keys were *chosen*, because the run recorded `text` blocks, no `source` at
        all and top-level keys only. Each is marked where it is declared.)
        One `claude -p` through a proxy holding a throwaway leaf, with the request's
        *shape* recorded and its content never — method and path, header names, top-level keys, each
        tool's `type`, each block's `type` and `source.type`. The API documentation would have given
        the set of things the API *accepts*, which is the opposite of what an allowlist wants. Three
        routes, eleven top-level keys, twelve tools **all with no `type` at all**, `text` blocks and
        no `source` anywhere.

        **The measurement found two things nobody was looking for.** `NODE_EXTRA_CA_CERTS` *is*
        honoured by this build — which could easily have gone the other way, since the launcher is an
        ELF binary with node compiled into it and a string in a binary is not a behaviour. And
        without the non-essential-traffic variables the client sends
        `GET /api/claude_code/organizations/metrics_enabled` and two
        `POST /api/event_logging/v2/batch`, **the second carrying 268 KB**. Those variables were
        already set, from an earlier round, and the comment beside them claimed the check on them was
        "what the proxy refused during a real review" — which could never have shown anything, since
        every one of those destinations *is* `api.anthropic.com` and the proxy allows that host. A
        268 KB body the hook cannot read is an egress channel whatever it is called, and it was open
        under a proxy whose whole purpose was to close egress. Correct list, unverifiable claim.

        **A defect in shipped code, found by the live run and not by the harness.** `_rewrite`
        returned the request head *plus* the body bytes that arrived with it, while the caller
        appended the full body again, so the first bytes went twice. The API answered `400 The
        request body is not valid JSON: expected ',' or '}' at line 1 column 14975` — the duplicated
        prefix exactly. Fourteen harness rows had just reported every outcome correct, because the
        stub upstream read only as far as the blank line: a probe that cannot see the thing it is
        asked about reports success either way, which is this repository's own `/etc`-write lesson in
        a third place. The stub now reads the body and compares it byte for byte, and that comparison
        is what the fix is asserted by.

        **What was not measured when this item was written, and is now**: a review that *completes*.
        The reviewer's key was over its cap until 2027-01-01 00:00 UTC, so the live run showed only
        that a real client's requests are forwarded intact and parsed by the API — the error coming
        back was the cap, on the request's merits — and the command named here as the one that would
        settle it was "one `git commit` after the reset". **The owner raised the cap on 2026-12-31
        and that commit happened**: two full reviews ran through this proxy with no refusal in its
        log, which is item 50. This paragraph is left standing rather than deleted, because what it
        recorded was true when written and the round that closed it is a record in its own right —
        but round 2 of the owed review found it being read as current, so it says so here.

        **The `command -v openssl` branch is also unreached**, and recorded rather than given a test
        that would pass for the wrong reason: hiding a binary from `command -v` needs a PATH without
        `/usr/bin`, which takes `git`, `tar` and `python3` with it. What is measured is the branch
        beside it — a stub `openssl` that exits 1 — and `_requires_openssl` makes a Linux machine
        without `openssl` a failure of the guard suite rather than a quiet pass, which covers the
        first branch's premise.

        **CodeQL found the one thing none of the local checks looked at**, and it is the kind of
        alert worth acting on rather than suppressing: `py/insecure-protocol` on both
        `ssl.create_default_context()` calls, the proxy's upstream context and the test helper's
        client. The query reports the call as allowing TLSv1 because it does not model the floor
        `create_default_context` already sets, so the handshake was never actually weak — but a
        default is a thing that can move, and `ctx.minimum_version = ssl.TLSVersion.TLSv1_2` answers
        the alert and the underlying point in one line, where a suppression answers only the first.
        The leaf context gained the same line, which CodeQL had not flagged. Excluding
        `tests/harness/` from the scan was the other option and is the wrong polarity: it would stop
        CodeQL looking at the guard suite in order to quiet one alert. **Verified locally with
        `check.sh --sast`**, not inferred from the rewrite — the alert arrived from CI after a push
        whose local gates were green, which is what `--sast` existing and not being in the default
        gate costs.

        **One mutation measured something else, and its runtime is what said so.** The one removing
        `--leaf-cert` deleted the flags line including its trailing backslash, leaving a blank line
        inside the continuation — so the command ended at `--allow` and `--log`/`--ready` never
        reached the proxy. It measured "the proxy starts with no ready file". Every other mutation
        took about three and a half minutes; that one passed fourteen, because each confined review
        was waiting out the ready timeout, and **the clock is the only thing that reported it**.
        Re-measured with the backslash kept.

        **The hook could have stopped passing the leaf and nothing would have gone red.** Every
        assertion about the allowlist calls `serve` directly with a context it builds itself, so
        deleting `--leaf-cert` from the hook leaves all of them green while the proxy splices and
        every request reaches the API unchecked — and the CA assertion beside them still passes,
        since the certificate is still built and still bound. Noticed by deriving the mutation from
        the fix rather than from the tests, which is the rule that keeps finding these. The new
        assertion is keyed on the **invocation's own continued lines**, not on the file text, because
        `"--leaf-cert" in text` would also match the paragraph above it and the proxy's docstring —
        the substring weakness this repository has been bitten by twice.

        **A duplicated header walked past the allowlist, and the comment claiming otherwise is what
        gave it away.** `_parse_head` kept the **last** value of a repeated name, and its docstring
        said that was "what matters for refusing: a second `transfer-encoding` or `anthropic-beta`
        must not be able to hide behind the first" — half a rule, and the wrong half. `_rewrite`
        forwards *every* line of the head, so the direction it covers is the one that was never the
        problem, while `anthropic-beta: invented` followed by `anthropic-beta: claude-code-20250219`
        checked the allowed value and forwarded both. Two `Content-Length` lines are the same shape
        and worse: that pair is a request-smuggling condition at the upstream whichever one this
        process believed. A repeated name is now refused by name rather than reconciled, which is the
        polarity the rest of the allowlist uses, and **both orderings are asserted** — the reverse
        was already refused and proves nothing about the one that worked. Found reading the code for
        something else, not by a mutation, and the mutations could not have found it: every one of
        them removes a rule, and this was a rule that was there and covered the wrong half.

        **Adding the body ceiling's assertion found a status that misdescribed its own refusal.**
        `want < 0 or want > MAX_BODY` answered `413 body too large` to both, and "too large" is false
        of `-1`. Two branches now, because they are two defects meeting at one comparison — a
        negative `want` makes the read loop finish instantly with no body at all, which is not a size
        problem — and the test carries a status per case rather than a flat `403`, since **a test
        accepting any 4xx would have let it through**.

        **The cost of the beta allowlist is stated, not hidden.** A client release shipping a new
        `anthropic-beta` value makes the next review a no-verdict, with the unknown value named in the
        log so the fix is one line. That is the ruling's own wording — "a new value is refused and
        recorded, so it is added deliberately" — and a beta can switch on a server-side feature, so
        it is the right polarity. It is still a maintenance edge, and it belongs here rather than in a
        comment nobody reads until it fires.

        **Ruling 3's second clause landed here, as this item said it would**: the idle deadline
        applies "both in the tunnel and in reading the request after the TLS is opened", and until
        this commit there was no such read. `_read_inner_head` is deadlined, so it is now both.

        **What would make the whole thing wrong.** The allowlist is a snapshot of one client
        version's request shape. A release that adds a top-level key, a beta, or a block type turns
        the next review into a no-verdict naming what it did not recognise — which is the safe
        direction and is exactly what a reader should expect to see. The failure to watch for is the
        opposite one: a key added here because a review went quiet, rather than because the shape was
        measured again.

        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "Rulings 2 and 3 of 2026-12-31" and
        "Ruling 1 of 2026-12-31: the API channel".

50. - [x] **The owed review ran, and six of its ten findings were blocking.** The eight commits made
        while the reviewer's key was capped were reviewed in one run on 2026-12-31, once the owner
        raised the cap — which is what this ledger said would happen, so the obligation is discharged
        rather than waived. Every finding held up on inspection; none was answered by recording it
        as open, and the one CONFIRMED security class among them (F1 to F4) is fixed in code.

        **F1, F3 and F4 are three spellings of one mistake, and the first is the one to read.** The
        commit under review had just taught `_parse_head` to refuse a duplicated *header*, and its
        message claimed the class. `_body_refusal` called `json.loads`, which keeps the last value of
        a repeated key while `_rewrite` forwards the original bytes — so
        `{"tools": [{"type": "web_fetch_20250910"}], "tools": []}` read here as an empty tool list
        and went upstream carrying the server tool. Two places in that file parse attacker-controlled
        text and forward the original, and the fix had been applied to one. **No test written through
        `_messages_request` could have found it**: that helper serialises a Python object, and a dict
        cannot hold one key twice — which is why a table of fifteen refusal cases written the same
        week did not cover it. `object_pairs_hook` refuses at every depth now, and a mutation checks
        that "every depth" is not "the top level".

        F3 is the same shape in the head: both `_parse_head` and `_rewrite` split on `\r\n` alone, so
        a bare `\n` stayed inside a value and was forwarded, where a parser may read it as a line
        ending — past the beta allowlist, past the `Transfer-Encoding` refusal, and in the request
        line past the route check. Answered with **one rule about the bytes** rather than a branch per
        construct: no control byte in any line of the head, and every header name an RFC 9110 token.
        That is the polarity the `${ cmd; }` rule reached after six rounds of the other one, applied
        first this time. F4 is the same shape in the body: only `message["content"]` was examined, so
        a server tool under any other key of a message passed. An allowlist of a message's keys, not
        a second walk — a walk is a denylist of the shapes somebody thought of.

        **F2 is the one that cost a claim.** The docstring said headers were "checked against an
        allowlist" while three things were checked, so every other header passed — the sentence
        describing the gap was the sentence claiming it closed. And `x-api-key` is a measured header
        name, so a request under *another account's* key was forwarded: the argument that a reviewer
        putting the diff in a message is harmless rests on the message landing in the owner's account,
        it is made in four places, and it was enforced in none. The key is **compared** rather than
        required, since the reviewer already holds the owner's key — the exfiltration shape is a
        different key, not a missing one. It reaches the proxy on **stdin through a pipe**: `--key-fd 3`
        with a heredoc would put the key in a temporary file under dash, which is writing a credential
        to disk in order to stop it leaving over the network, and argv was already out for F12's
        reason. `Host` is pinned in the same change.

        **F6 was blocking its own evidence.** `_UNBOUND_HOME` was a module-level `mkdtemp` into
        `/var/tmp`, and ruling 2's allowlist is what takes `/var/tmp` away — so inside the sandbox
        this branch builds, the suite died at import and **not one assertion ran**, while
        `pr-reviewer.md` told the reviewer to run that exact command. So the reviewer could not check
        the mutation results recorded under item 49, and said so. Built on first use now, with
        `Unavailable` rather than an error where the directory is missing, because on a Linux host it
        always exists and its absence means we are inside the sandbox — a different state from the
        assertion failing. The new assertion measures the **import** inside `bwrap` rather than
        reading the source for a fixed path: a text test would assert a spelling and the next fixture
        to reach for one would walk past it.

        **F5 is the quietest and the reason this item is not just a bug list.** `pr-reviewer.md`
        still said exfiltration through the API was "open by construction … recorded, not a finding to
        re-report" — made false by the commit under review, and it would have told the next reviewer
        to skip exactly F1 to F4. Its sandbox paragraph was stale the same way, still describing
        `--ro-bind / /` with five masked directories nine lines above the allowlist paragraph that
        replaced it. A reviewer's prompt is the one document whose staleness removes checks from every
        later review while every run still reports success. See item 51.

        **The four notes, each a false claim or a one-line defect.** F7: the allowlist's header
        comment said "every value here was read out of a measured run" and the measurement recorded
        `text` blocks only, no `source` at all, and twelve tools with no `type` — so six block types,
        both source types and `custom` were *chosen*. Each set now says which it is, because a measured
        value is evidence and a chosen one is a judgment a later run may refute. F8: `x in frozenset`
        raises on an unhashable `x`, so `{"type": []}` crashed the checker rather than being refused
        by it — no 403 and no log line, while the docstring said every failure is a refusal; answered
        with `isinstance` before membership *and* a catch-all that turns any checker exception into a
        logged refusal, since the first answers the shapes that were measured and only the second
        generalises. F8 also had a false refusal in it: `_url_sources` walked a tool's `input_schema`,
        where `type` names a data type and a property may legitimately be called `source`, so an
        ordinary tool declaration would have blocked a review. F9: the comment above the `openssl`
        call says it avoids flags an older release spells differently, and the next line used
        `-noenc`, which arrived in 3.0 — on a 1.1.1 host every review would have been a no-verdict,
        and this machine runs 3.5.5, which is why nothing showed it; `-nodes` works on both, measured
        here. F10: `CLAUDE.md` still listed "claude's two directories" as a mount, which ruling 2
        replaced with two file binds.

        **What the review could not do.** The reviewer reported that the permission layer refused its
        longer scripts, including a full run through `serve()` over TLS — so CONFIRMED means "the
        proxy's own checks accept this request" and how the API would treat each one is unmeasured.
        That distinction is drawn in its own words and is the right one; it is also the second round
        running in which the reviewer could execute less than the prompt promises. Item 33's container
        is what fixes it.

        **The mutation run found three defects of its own, all in this work.** Eleven of twelve
        caught, each adding exactly one failure and the right one; the twelfth took three attempts.
        The first **measured something else**, for the second time in this branch — it added a
        raising line inside `_unbound_home()` instead of restoring the module-level build, so it
        broke the eight tests that call the function and never reproduced F6. The second restored
        the build correctly and *still* reported MISSED with zero added failures, because the
        assertion covered `/var/tmp` with a tmpfs, which leaves the path **present and empty**, and
        `mkdtemp` succeeds there — so the import worked with the defect in place. The assertion's own
        comment stated that weakness and then claimed the test checked the thing that broke; both
        halves were written at once, and the false one reads like a measurement. Covering `/var`
        makes the path answer ENOENT, which is what ruling 2's allowlist produces: the
        EROFS-versus-ENOENT distinction that ruling turned on, arriving one layer down inside a test
        written to check that ruling's effect.

        The control is what found the second, and it is worth more than the mutation it was there to
        calibrate: **the new import assertion failed in the control copy**, because it was asserting a
        property of the checkout's *location* rather than of the module. The sandbox it builds
        tmpfs-es `/tmp`, the runner copies the repository into `/tmp`, and a file under a tmpfs-ed
        path is invisible inside — so the import it measures could not be reached from anywhere but
        `/home`. Measured both ways, then fixed by binding the file to a fixed path inside the tmpfs,
        after which both locations answer identically. A test of "does this module import" that
        answers "is this checkout under /tmp" is the substring weakness in a new costume, and it was
        written in the same commit that fixed F6 by arguing a text test would assert a spelling.

        **Round 2 found F4 half fixed, and the missing half is the one its own comment argued for.**
        Round 1 allowlisted a *message's* keys with a comment saying the answer is "an allowlist of
        the keys … not a second walk looking for tools: a walk is a denylist of the shapes somebody
        thought of", and then left every other object unchecked. The reviewer forwarded a `web_fetch`
        through the real `serve()` inside a text block, a `tool_result`, a `system` block and
        `output_config`, and `mcp_servers` inside a tool and inside `context_management`. The
        demonstrated location fixed in the commit whose comment said not to — the fifth time in this
        project and the first where the comment and the gap were written together. The answer is
        **positional**: the three keys whose meaning is "the server acts on your behalf" are refused
        anywhere but the top level, at any depth, which is one rule over a location rather than a
        list of locations. It is deliberately *not* the per-block key allowlist the reviewer asked
        for — the measurement recorded top-level keys only, so that list would be invented, and an
        invented one risks refusing an ordinary review. Marked as such where the guess lives, which
        is F7's lesson applied in the round that learned it.

        **The two commits became one, and that is this item's own finding.** Ruling 4 asks for a
        commit per item, so the work was staged as two file-disjoint commits — code, then records.
        The reviewer reviews the **staged tree**, where the code cites records that land in the next
        commit: "item 50", "round 1 of the owed review", `CLAUDE.md`'s corrected mount list, and a
        prompt that no longer says the API channel is open. Four dangling citations, and F5 and F11
        are the reviewer finding all four. `tests/test_ledger_references.py` exists to catch that and
        passed throughout, because it runs against the **working tree** rather than against what is
        being committed — a test of cross-references that cannot see the commit boundary answers a
        question nobody asked. A finer split is possible only if the code carries no citation to the
        records, and in this project the comments are mostly citation. Ruling 4's own escape clause
        covers it, used rather than merely noted for the first time.

        **Round 3 found two more CONFIRMED security findings, and both were in round 2's fixes.**

        F4, third pass: the positional rule refused all six locations and still had a hole, because
        the `input_schema` exemption was granted **by name at any depth** and the sender picks key
        names — `output_config.input_schema`, a text block's `input_schema`, and a URL source under
        one, each forwarded through the real `serve()` and measured. The exemption exists for a real
        reason (a schema is where `type` names a data type and a property may be called `source`, so
        walking one refused an ordinary tool declaration — F8) and it belonged to a **position**, not
        a name: a direct key of a member of the top-level `tools` list, which is the only place the
        API reads one. Removed there, once, before either walk, and the walks now skip nothing at
        all — an exemption cannot be redirected to a key the sender named if there is none to
        redirect. The docstring said "at any depth" while that was false, the fourth claim in this
        branch corrected by the thing it described.

        **F12 is the one I would not have found.** Every refusal reason names what disqualified a
        request — a JSON key, a block type, a header name — all of them the sender's text, written in
        raw and unbounded. A newline in a key **forged a second entry** in the owner's own record of
        what a review tried to reach; one request appended about 3 MB; and a lone surrogate raised
        `UnicodeEncodeError` inside `_record`, so the request was dropped with **no 403 and no line at
        all** — the log going quiet about exactly the request most worth recording. Two claims went
        with it: the hook's table said "reasons only, no request content" and the proxy's comment said
        "The reason and never the body". `_requested` had sanitised the request line since ruling 1,
        with a docstring giving these very reasons; the body reasons were written later and skipped
        it. The sanitising moved **into `_record`**, the one place every line passes, because a
        per-caller fix is a list of the call sites someone remembered. The character filter is what
        answers the surrogate, with `errors="replace"` as the write's floor beneath it — see the
        paragraph below, which measured it, and which contradicted this sentence until round 4's F15
        pointed at the pair.

        What the log may carry is now stated rather than assumed: **reasons, key names, type names,
        beta values, the host and the query — each sanitised and capped, and never the request's
        content**. That wording took two passes. "Never the body" was F12's; "never a value" replaced
        it and was **also false** (F14), because ruling 1 names "the tool's `type`, the block type or
        `source.type`" as what a rejection records — those are values, logged by instruction, and a
        refusal that will not say which type it refused is H-9 inside the one file the owner's check
        list says to read. What made the two indistinguishable is that a `type` was interpolated with
        `{…!r}` and the sender picks the value: `server tool type {'code': 'SENTINEL …'}` reached the
        log as a whole object, so up to the line cap of body text arrived in a file three places
        described as free of it. `_as_token` keeps a `type` that looks like a type name and reports
        anything else as its Python type — a bound on the **shape** rather than a list of bad values.

        The refusal table's own assertion had said `"input_schema" not in log` and the F4 fix
        made it fail, since a refusal has to say *where* it refused and a location is built from the
        sender's key names — the log had been naming unmeasured top-level keys all along and the
        assertion simply had not collided with one.

        **A third defect was in a comment of this very commit, and measuring is what found it.** It
        said `errors="replace"` was needed because "a lone surrogate is `isprintable()` and still
        unencodable". A surrogate is category Cs, so `isprintable()` is already False and the
        **character filter** is what answers that case; the argument is unreachable while the filter
        runs first, and its mutation adds zero failures — measured, and recorded as expected rather
        than chased. It stays because the filter is the part a later pass might narrow. That is the
        "true for the old reason" category of this repository's own sweep rule, found inside a comment
        written in the same commit as the code it describes.

        **Round 4 found four more, all in round 3's fixes or in the records beside them.** F14: the
        key pinning's companion claim — see the log-contents paragraph above, which took three
        wordings. F8, which is the sharper one and is mine alone: `hmac.compare_digest` refuses two
        `str` unless both are ASCII-only and the sender picks `x-api-key`, so a non-ASCII one raised
        `TypeError` with **no 403 and no log line**, under a docstring saying every failure is a
        refusal — the pinning F2 asked for, introduced with its own hole, and the silence is about a
        request trying to use another account's key. Fixed twice over, because two things were wrong:
        the comparison is total now (bytes, not text) and the call sits under the catch-all, which is
        the floor under every header rule including ones not yet written.

        F8's other half is an **over-refusal that would have broken ordinary reviews**: a `tool_use`
        block's `input` holds the arguments the model produced for a caller-declared tool, so a tool
        with a parameter named `tools` or `container` put one of this proxy's capability names inside
        an ordinary request. It is the second model-facing payload, removed at its position before
        the walk exactly as `input_schema` is, and measured both ways — the same key name under
        `output_config/input` is still refused, because the F4 mistake was available here and taking
        it again would have been the fourth time.

        F7 and F15 are four sentences each contradicted by something on the same page: "Everything in
        the allowlist was read out of a measured run" against item 50's own list of what was chosen; a
        comment saying a message's keys "*were* measured" against the declaration that says they were
        not; round 3's false surrogate sentence standing **beside** the measurement correcting it, in
        both this file and the log; and `pr_review.sh` still calling the TLS run open after round 3
        had done it.

        **What would make this item wrong.** Every fix above refuses a shape, and three of them refuse
        a shape an ordinary client could start sending: a new header name, a message key, a block
        type. The failure to watch for is not a review that stops with a named refusal — that is the
        design — but one of these sets growing because a review went quiet, rather than because the
        shape was measured again.

        **Item 52 carries what this one could not close.** The per-block and per-tool key
        allowlists need a multi-turn measurement this round did not have, and the proxy's own comment
        cites it where the guess lives. Also: `tests/test_ledger_references.py` should answer about
        the staged tree, not the working tree.

        Rounds and evidence: `.claude/REVIEW_LOG_M7.md`, "The owed review, round 1 (2026-12-31)",
        "Round 2: the class claim was still a claim, and the split made three findings",
        "Round 3: the exemption was a name, and the log was writable by its subject" and
        "Round 4: the correction was false too, and the silence was mine".

51. - [ ] **An agent definition is not a protected path, and `pr-reviewer.md` is the case that
        matters.** H-4 protects `skills/security-review/` on the argument that the procedure carries
        the phase order and the gate, so an unreviewed edit there removes a check from every later
        review while every run still reports success. F5 is that argument arriving about
        `.claude/agents/pr-reviewer.md` — a stale paragraph in it told the next reviewer to skip the
        four findings the same branch had just made reportable. `.claude/` is *reported on* rather
        than refused, by the H-10 decision of 2026-11-29, which is right for a guard being repaired
        and is weaker than what a reviewer's own instructions want.

        Three readings, none chosen here because this is a change to a gate's scope and so the
        owner's by the bound of 2026-12-17: (a) leave it — the reporting layer plus `pr-reviewer`'s
        own refusal is the control, and the prompt is read by the reviewer every run so staleness
        surfaces; (b) protect `.claude/agents/` by name, the way `skills/security-review/` was, which
        restores a dialog on the files a session repairing the reviewer must edit; (c) an assertion
        rather than a protection — hold that the prompt's claims about the sandbox and the proxy
        match the hook's, which is the only form that catches *staleness* rather than editing. (c) is
        what F5 actually was, and it is testable: both documents already state the same facts in
        prose, so the check is that no claim in one contradicts the other. Owner milestone: M8, with
        item 33's container, since both are about what the reviewer is permitted to be.

52. - [ ] **Two things round 2 of the owed review named and this milestone did not close.**

        **A multi-turn measurement of the request shape.** The allowlist's block types, source types
        and tool type were *chosen* rather than measured (F7), and the per-block and per-tool key
        allowlists F4 asked for cannot be written without one — an invented list refuses an ordinary
        review, which is worse than the positional rule that shipped instead. What is needed is one
        review recorded through the proxy with the shape logged at every depth, which is cheap now
        that the cap is raised: a single `claude -p` that calls a tool, with `_record` extended to
        log key names per object and never values. The positional rule closes every location that
        was measured; a *new* capability key, nested, would pass it, and that is the gap this item
        carries rather than a theoretical one.

        **`tests/test_ledger_references.py` answers about the wrong tree.** It reads the working tree,
        so a commit whose code cites a ledger item landing in the *next* commit passes it — which is
        how F5 and F11 happened: four dangling citations the reviewer found and the test could not.
        The fix is to resolve references against `git show :<path>` when an index exists, falling
        back to the working tree, so the question becomes "does what is being committed hold
        together". Owner milestone: M8, with the ledger/log separation it already starts from.

        **The refusal log has no total bound.** `_record` caps each line at 2,000 characters (F12),
        and nothing caps the file: a review making many refused requests can still grow it without
        limit. The reviewer filtered this rather than reporting it, on the ground that the change
        claims only a per-line limit, which is now true — but a log the owner reads after a review is
        exactly the thing a review should not be able to bury. A rotation or a line count belongs
        with the container work, since both are about what the reviewer is permitted to consume.
        Owner milestone: M8, with items 33 and 51.
