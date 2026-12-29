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

34. - [ ] **Three review findings were carried to M8 with item 25 as their only home, and ticking it
        left them in a closed box** (round 42, F2 **CONFIRMED**). Each was correctly recorded with an
        owner and with "`BRIEF_M8.md` must name it", which is the form F19 taught this ledger — and
        all three are *inside* item 25, so the tick that closed the recording closed the only place
        they live. The details stay where they are, under their findings in item 25; this box is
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
        milestone **M8**, the same box as the CI reviewer). Measured rather than argued, with a real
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

        The answer is a separate container, which is M8's first box with the CI reviewer (item 20's
        record, item 32's open box). Not fixed here: a container is infrastructure, M7 writes gates,
        and the reviewer is already outside M7's scope by owner admission.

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
        assignment lives only in item 20 — under an "Open:" paragraph inside an item that is ticked
        `[x]`, so the obligation has no open box of its own. **This is M2's Q7 exactly**: assigned
        to a brief that did not yet exist, lost for three milestones.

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

        **What it answers.** Nothing here reviews a *change* for the class of defect this project
        keeps finding in itself. `python-reviewer` is scoped to `src/secrev/` and `scripts/`, says in
        its own first paragraph that it is not a general-purpose review, and is invoked by no hook —
        a repository-wide search found it referenced only by its own definition, `CLAUDE.md` and two
        receipts. `plan-reviewer` runs before code exists. `attack.py` is a regression suite for
        defeats already found and generates no new hypothesis. So PR #39's finding — `READ_ONLY`
        carrying a comment claiming no member could write, with `git log --output=` and `rg --pre`
        both permitted and `Bash(git log:*)` auto-allowed — was found by an external review, twice,
        and not by anything in this repository.

        **Three more files, and the record of them was missing for two rounds.** The owner's
        instruction of 2026-12-26 opens with "תיקון שלוש טענות ה-read-only בסוכנים הקיימים, כקומיט
        ראשון ונפרד" — fix the three false read-only claims in the existing agents, as the first and
        separate commit — and names each file with the edit to make. So
        `.claude/agents/plan-reviewer.md` (loses `Bash`, which it never used),
        `.claude/agents/python-reviewer.md` (keeps it for `check.sh` and now says so) and
        `.claude/agents/web-research-specialist.md` (gains a `tools:` line, having had **none**,
        which means every tool including `Write` and `Bash` in an agent that reads untrusted web
        pages) are inside the exception by name.

        They were left out of the six-file list for two rounds, and both F79 reports are right about
        what the ledger said: round 22's paragraph claimed the exception "was recorded in the same
        absent item", which was an explanation of a missing record rather than the record. An
        approval that exists in the instruction and not in the ledger is the thing this item's own
        second sentence says stops being an approval.

        **Six files**: `.claude/agents/pr-reviewer.md`, `.claude/hooks/pr_review.sh`, the
        `.githooks/pre-commit` call, `.githooks/post-commit`, and — from the owner's addendum of the
        same day — `scripts/pr_review_verdict.py` with `tests/test_pr_review_verdict.py`. The
        reviewer runs ~~in an OS sandbox~~ over an export of the staged tree, executes its bypass
        attempts rather than reasoning about them (H-8), and marks each finding `CONFIRMED` or
        `UNEXECUTED` so that "I did not check" and "I checked and it holds" cannot read alike (H-1).
        **Superseded by item 24**: the sandbox could not start and was removed, and what the
        reviewer actually executes is still less than this sentence promises.

        **The addendum's subject is that the verdict was a declaration.** The first version read only
        the reviewer's last line, so the owner's own exception — a `CONFIRMED` security finding is
        never closed by recording it — lived in the prompt and nowhere in the code, a gate taking the
        word of the party it gates. The reviewer now writes a fixed grammar and
        `pr_review_verdict.py` derives the decision: **R1** pre-existing never blocks (the milestone
        harness rule, enforced rather than asked for), **R2** `recorded-open` resolves nothing before
        round 3, **R3** it never closes a `security` + `CONFIRMED` finding, **R4** silence on an
        earlier blocking finding leaves it blocking, **R5** the computation beats the last line.

        **R5 is load-bearing and the mutation run is how that was learned.** Each rule was deleted in
        a copy with an unmutated copy green first: R1, R2 and R3 turn exactly one test red, R4 two,
        and **R5 turns five** — because R2, R3 and R4 all route through it, so without R5 a
        `REVIEW: clean` overrides every other rule. That is a property of the design worth stating
        rather than a noisy result.

        **`scripts/pr_review_verdict.py` stayed in `scripts/` while the shell script moved to
        `.claude/`, and the two are consistent.** The harness reading the product tree is the
        permitted direction; it was the product tree reading `.claude/agents/` that was not. Keeping
        the module in `scripts/` also puts it under `ruff`, `mypy --strict` and `pytest`, which a
        file under `.claude/` would not get from the product gate.

        **Three lint findings were fixed rather than silenced**, as the addendum required: two
        `PLR2004` magic values became `RECORD_OPEN_FROM_ROUND` and `EXPECTED_ARGV` — the first worth
        naming anyway, since R2's floor is now greppable from the docstring — and `PLR0917` (six
        positional parameters in the parametrised test) became one `case` tuple. The cap is right: a
        sixth positional argument is read by position at the call site.

        **Three corrections to the specification as handed over**, each with its reason:

        - **The script is under `.claude/`, not `scripts/`.** It reads
          `.claude/agents/pr-reviewer.md`, and a product-tree script reaching into the harness is the
          one convenient line that deletes the two-gate boundary. `attack.py` already refuses
          `scripts/check.sh` mentioning `.claude` outside a comment for the same reason.
        - **A second consecutive unreviewed commit exits 2** (owner default, same day). The
          specification had every unreviewable path exit 0 with a warning, on the argument that
          `last-reviewed` is not advanced so the next review covers the gap. That argument holds for
          one commit and fails without bound: with `claude` absent the repository accumulates
          warnings and green commits, which is precisely the pattern `CLAUDE.md` cites from a mature
          JS project — `⚠️ not installed - skipping` reaching `✅ All CI checks passed` — as the H-1
          collapse this harness exists to prevent. Raised rather than resolved, and the owner chose
          the bounded form.
        - **`snap()` claimed more than it measured.** Its comment said a change meant "something wrote
          outside the scratch export", while `git status --porcelain -uall` plus two diffs cannot see
          an ignored path or anything outside the repository, `$HOME` included — which is where the
          sandbox probe writes. `--ignored` added and the claim narrowed to the repository. This is
          the reviewer's own section 3 applied to the reviewer.

        **Open: `.githooks/pre-commit` is not pinned to HEAD.** The script and the prompt are read
        from `HEAD`, so a commit that weakens the reviewer is judged by the reviewer from before it.
        Git runs the hook itself from disk, never from `HEAD`, so deleting the call takes effect on
        the commit that deletes it — the specification's own section 2 bullet, with the defence built
        for two of its three subjects. The remedy is an assertion in `tests/harness/attack.py` that
        the hook still invokes the reviewer, which puts enforcement in CI and `/check` rather than in
        the hook. ~~**Not written yet.**~~ **Written** —
        `test_pre_commit_still_calls_the_reviewer`, and beside it
        `test_a_failing_product_gate_still_refuses_the_commit`, which runs the hook rather than
        reading it. The gap stays open in one respect and that is what the assertion covers: the
        hook is still unpinned, so the enforcement is CI, not the commit.

        **Open: `--no-verify` bypasses both the gate and the reviewer**, which this project permits
        deliberately ("not a bypass so much as a deferral"). With the loop running unattended, local
        enforcement against the agent is friction and not a control. The recommendation of record is
        to run the same reviewer in CI as a required check on every PR. **Owner milestone: M8's
        first box, before any other work there** (owner ruling 6, 2026-12-28), **together with the
        container** that ruling 4's measurement leaves as the real answer to the reviewer's reach —
        **reads, network egress and writes alike**, since a script it writes is governed by none of
        the client's refusals (ruling 4's last two rows). One box, since a reviewer running in CI
        runs in a container by construction, and splitting them would let the cheaper half close it. **`BRIEF_M8.md` must name both**,
        which is the part a ledger line cannot enforce on its own: the brief does not exist, the
        marker reads `M7`, and `attack.py`'s Definition-of-done assertion only refuses unticked
        boxes *below* the marker. So an assertion was added —
        `test_m8_brief_names_the_ci_reviewer_and_the_container` — which fails the moment an M8 brief
        exists without both subjects named, and passes on one that names them. Measured: a brief
        naming neither and a brief naming only the reviewer each add exactly one failure, a brief
        naming both adds none.

        **It cannot fail until that brief exists, and two attempts to give it teeth today were
        removed for passing on the wrong evidence** (round 40). `"container" in ledger` is satisfied
        by any occurrence of the word anywhere in the file, several of which are in this paragraph
        arguing the point — gutting the obligation added **zero** failures. (This read "dozens of
        occurrences"; it is nine as the finding was written, eleven now, and the argument needs only
        that a second one exists. A guess standing in for a count, inside a paragraph about passing
        on the wrong evidence — round 41, F5.) Requiring the terms to co-occur in one blank-line *paragraph*
        looked specific and was not: the ruling-4 entry restated the obligation, so that paragraph
        answered the check while this one was gutted. Also zero. The fix for the second was to stop
        saying it twice, which is why ruling 4's entry now points here; the fix for the first is that
        there isn't one — an existence check over prose is answered by whichever passage carries the
        words, and a green read as the obligation holding is worse than no check (H-1).

        So before the brief exists this record is the only thing holding the obligation, which is
        the gap that cost M2's Q7 three milestones, and the class — nothing asserts that a brief's
        named obligations arrive — is **item 32**, which was opened for it. It is deliberately *not*
        item 6: that one asks whether a brief's named ledger *file* exists and would close as
        written while leaving this untouched, and filing a gap against the wrong open box is worse
        than against none, since the box gets ticked and the gap reads as covered (round 41, F2).
        The assertion's docstring says all of this rather than implying teeth it does not have.

        **Connected to F20**: the flag is now auto-approved as well, so the record printed at every
        commit names it (item 24). Naming it is not enforcement — it is what keeps a deliberate
        bypass from also being an invisible one — and the CI recommendation stands unchanged.

        **The harness suite caught two defects in this change, and both are the class the reviewer
        exists to find.** `test_no_shell_hook_calls_git_without_the_disarming` failed: `pr_review.sh`
        shelled to `git` bare, so a planted `core.fsmonitor`, `core.hooksPath`, `protocol.ext.allow`
        or `diff.external` would have executed inside the hook. Every call now goes through `git_ro`
        and a missing `lib/git_safe.sh` exits 2 rather than running git bare. **The limit is wider
        here than in the other hooks and is stated in the file**: `git_safe.sh`'s own comment says "a
        hook that starts diffing content needs that mechanism, not another entry below", and this
        hook diffs and archives worktree content, so a configured `filter.<name>.clean` is an
        execution site the fixed-key disarming does not reach. The mechanism for that is
        `commit_review.py`'s — ask git which keys are set and blank each through `GIT_CONFIG_COUNT`.
        **Not done; open.** `test_readme_hook_count_is_current` failed too, on the count alone.

        **Both new assertions were defeated before they were believed, and the first versions of
        both failed that test** (H-8). Seven defeats were run against copies of the repository, each
        measured as a delta against an unmutated copy — the copy carries eight unrelated failures
        because it has no `.git`, so the delta is the result and the absolute count is not. Two
        defeats added **zero** failures:

        - the assertion matched `HEAD:.claude/hooks/pr_review.sh`, which the `git cat-file -e` probe
          beside the read also contains, so swapping the read for the working-tree copy left the
          probe behind and the assertion green. It now matches `git show HEAD:...`, the read itself.
        - the assertion read `pr_review.sh` raw, and the file's header explains the mechanism in
          prose that names `pr_review_verdict.py`, so deleting the call and leaving the comment
          stayed green. It now strips comments, as the product-gate assertion already did, and
          matches the `python3 -I "$VERDICT_PY"` invocation.

        After the corrections all seven defeats add exactly one failure, and the right one. This is
        M7 item 7 repeating — a permit test whose shape made a missing permit invisible — in a
        milestone that had already written that lesson down, which is the argument for running the
        defeat rather than citing the item.

        **Open: unreadable output still passes a commit, once.** Reviewer output that the grammar
        cannot parse — including output a prompt injection in the diff produced, which this
        repository collects fixtures for on purpose — is `no verdict`, and the first one passes with
        a warning. The owner's addendum asked for a bound after N consecutive occurrences and left N
        open; **N is 2**, which is the bound already decided earlier the same day for the same
        reason, so the two decisions are one mechanism rather than two. What remains open is the
        narrower case the addendum names: if *every* review comes back unparseable, nothing is ever
        reviewed, and with N=2 the repository stops instead — which is the intended trade and should
        be measured once the reviewer has actually run.

        **Open: two tests fail on Python 3.14, and it is not this change.** Measured against
        `0fbd093` in a worktree, in the same environment:
        `test_a_symlink_loop_does_not_end_the_walk` and
        `test_a_symlink_loop_completes_rather_than_reporting_a_tool_bug` both fail there too, while
        `test_f1_resolutions` passes — so the first two are pre-existing and the third was this
        change. Both assert `escapes_root` on a symlink loop, and their own docstrings explain why:
        they were written against CPython 3.12, where `Path.resolve()` raises `RuntimeError` on a
        loop, and the code records an unresolvable link as leaving the tree. On 3.14.4 it no longer
        raises, so the loop resolves and `escapes_root` is `False` — a link that escapes nothing is
        now reported as escaping nothing, which is arguably right and is certainly different. CI
        runs 3.11 and 3.12 and would not see it. **Recorded, not fixed** at the time: it is
        pre-existing and M7 did not introduce it.

        **Closed by item 22** (owner decision, 2026-12-27), and one sentence of the paragraph above
        is wrong and is corrected here rather than edited away: *"a link that escapes nothing is now
        reported as escaping nothing, which is arguably right"* reads the loop as harmless. It is
        not. `STACK.md` §5 makes an escaping link a candidate unconditionally, and what 3.14
        produced was no candidate at all for a link the tool cannot resolve — the silence box E1
        exists to close, not a defensible second reading. Keeping the sentence visible is the point:
        it is what "pre-existing, therefore carried" looked like from the inside.

        **That sentence had in fact been deleted, and the reviewer noticed** (F9): it survived only
        inside the quotation that corrects it, so the paragraph claimed to preserve something no
        reader could find. Restored above. A note about honest records that was itself inaccurate
        is the smallest possible version of the thing this ledger keeps being about.

        **Open: five acceptance tests, none run.** The sandbox rising; the sandbox actually
        confining (`touch $HOME/...` and `curl` must both fail); the live-tree detection firing; the
        per-tree verdict cache; and the flags existing. The last is **done** — `bwrap`, `socat` and
        `claude` are all present, and `--settings`, `--setting-sources`, `--permission-mode dontAsk`,
        `--max-budget-usd`, `--no-session-persistence`, `--tools`, `--disallowedTools` and
        `--strict-mcp-config` are all in `--help`, while `--append-system-prompt-file` and
        `--max-turns` are **accepted but undocumented**, so those two are pinned by behaviour rather
        than by the help text and a version bump can remove them without a diff here.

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
        is not protected. That hole is now covered **after the fact** by
        `scripts/protected_snapshot.py` — it is pytest's wrapper and `pre-commit` runs `--fast`, so
        it **never runs at a commit**, and it sees only a change made *during* a watched run: the
        full gate, or `async-check.sh`'s debounced background pytest — and **at the commit** by
        `pr-reviewer`'s
        refusal. The second is the mechanical replacement and ~~**it has still never run**~~
        (item 20). **Superseded by item 24**: it has run, and the rounds and what each refused are
        recorded across **items 22, 24 and 25** — two separate review sequences, each numbering its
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
        the round-22 and round-23 paragraphs of item 24, and this sentence is struck rather than
        deleted because what it says was the plan for a round and the next reader should see that it
        changed.

        **It was not environmental.** `pyproject.toml` declares `requires-python = ">=3.11"` with no
        upper bound, so 3.14 is supported territory, while `ci.yml`'s matrix is `["3.11", "3.12"]`.
        `STACK.md` §5 states unconditionally that a symlink escaping the root is itself a candidate,
        and on 3.14 a loop produced `escapes_root: false` — no candidate, so under P4 it had no exit
        and nothing downstream could see it. The same silence M7's box E1 was created to close, in a
        second place, and arriving through an interpreter upgrade rather than through a commit.

        **Measured, not reasoned** (`_escapes` on 3.14.4): a loop resolves to `…/target/loop-b`,
        *inside* the tree, raising nothing; an escaping link resolves outside; a dangling link
        inside the root resolves inside. So the mechanism had been the exception — on 3.12 a loop
        raises `RuntimeError("Symlink loop from …")` — and from 3.13 `resolve()` returns a path
        instead. The `except` did not narrow; it went quiet.

        **The chain is now walked** (`inventory._loops`), which answers the same on every
        interpreter. Three alternatives were declined and the reason matters more than the choice:
        `os.stat` would have needed `stat` added to `ALLOWED_OS_ATTRS`, `errno.ELOOP` would have
        needed `errno` added to `ALLOWED_IMPORTS`, and a bare `errno` integer is 40 on Linux and 62
        on macOS — the platform divergence `STACK.md` §1 exists to remove rather than discover. No
        allowlist was widened, no import added, and the polarity `_escapes` already documented is
        unchanged: a link that cannot be resolved is recorded as leaving the tree.

        **The hop bound was held by no test, and only a defeat found it** (H-8, M7 item 7's shape a
        third time). Four mutations against an unmutated copy green first: dropping the `_loops`
        call, inverting the cycle verdict, and never detecting a symlink each turned the two
        existing tests red — but returning `False` at the bound instead of `True` passed the entire
        suite. Cycle detection alone does not bound the walk, since a chain can spell a new path at
        every hop without repeating one, so the bound is load-bearing and was unguarded.
        `test_a_long_link_chain_is_recorded_rather_than_followed_forever` held it, and all four
        defeats were caught. **That test and the bound it guarded no longer exist**, and this
        paragraph is kept as the record of a mechanism that was replaced rather than as a description
        of the tree: the hop bound and the cycle set went when `_unresolvable` took over, because the
        kernel answers the question and there is no number left to pick. Reading this paragraph as
        current is what round 24 did (F91) — a paragraph true of the mechanism that was removed is
        the "true for the old reason" class `CLAUDE.md` says is the hardest of the three to find,
        since nothing goes red.

        **The first implementation was wrong in three ways and `pr-reviewer` found all three on
        the commit that carried it** (round 1, see item 24). It walked the chain in Python and
        asked `Path.is_symlink()` at each hop, taking `False` for "reached something that is not a
        link" — but that method returns `False` just as readily when `lstat` failed, so:

        - **A loop through a path component resolved cleanly.** `selfsub -> selfsub/x` loops on its
          second hop, `lstat` gives `ELOOP`, `is_symlink()` swallows it. Measured `False` against
          that version, with `m1 -> m2/x` / `m2 -> m1/y` and `via -> loop/x` the same mistake.
        - **Chains of 41..63 links resolved cleanly.** The kernel refuses at 40 on Linux and 32 on
          macOS, both under the 64-hop bound I picked, so a chain nothing can follow was recorded
          as staying inside the tree. A 50-link chain measured `False`.
        - **It reopened M3.5 C2 on the versions CI runs.** `is_symlink()` re-raises `EACCES`, and
          the call sat outside `_escapes`'s `try`, so one link into an unsearchable directory
          ended the whole walk. Confirmed on CPython 3.12 as a non-root user: `WALK DIED:
          PermissionError: [Errno 13] Permission denied: '/root/x'`. A target could stop the
          entire review with one symlink, and the gate would have been green.

        **Replaced by `_unresolvable`, which asks the kernel.** One `stat` — not-found means a
        dangling link that `_escapes` judges by its text, anything else means the destination is
        unknown. No hop bound to pick, no cycle set, no errno compared, and all nine shapes
        measured correct including both controls. The lesson is the abstraction rather than the
        three bugs: the first version reimplemented path resolution, and a reimplementation keeps
        missing whatever the real one handles. Prefer boring code is doing work here.

        **The mutation run that said "all four defeats are caught" was itself vacuous on CI.** It
        ran on 3.14 only. Measured across both: with the mechanism removed, 3.12 reports
        `escapes_root: True` for a plain loop — `resolve()` still raises there, so `_escapes`'s old
        branch gives the right answer — while 3.14 reports `False`. So on 3.11 and 3.12, the only
        versions CI covers, the plain-loop test passes with the fix deleted.
        `test_unresolvable_is_asked_of_the_kernel_and_not_of_the_interpreter` calls the function
        directly and fails on every interpreter. A test green for a reason unrelated to its claim,
        found by review and not by me, in the same change where I had congratulated myself for
        defeat-testing.

        **And the first version of that paragraph overstated it, which the reviewer also caught**
        (F8). It said *both* walk-level tests stay green under the mutation. Measured: `chain-00`
        comes back `False` on 3.12 too, because `resolve()` walks the 50 links in Python and then
        stats a real file, so the component-loop test does fail there. Coverage was better than I
        described — an error in this project's favour, inside a paragraph whose whole subject was
        checks that look stronger than they are.

        **F10: the root check was written in the idiom of the bug it checks for.** The new
        unsearchable-directory test guarded against running as root with
        `(unreadable / "secret").exists()` — and `Path.exists()` suppresses the same narrow set
        `is_symlink()` does, which `EACCES` is not in, as that test's own docstring explains one
        line above. Measured: `PermissionError` on 3.12, `False` on 3.14. So it passed here and
        would have raised before `walk()` was ever called on all four jobs CI runs, erroring
        without testing anything. `read_bytes()` inside `except PermissionError` now stands in for
        it, verified `PASS` on both interpreters. The same suppression gap, in the test written to
        document it, found by review rather than by the gate.

        **F12: the same denial-of-review is still open through a directory, and it is confirmed.**
        A directory inside the target at mode `0444` can be listed but not searched, so `os.walk`
        yields its names and the per-entry `is_symlink()` then re-raises `EACCES`. Measured on
        3.12: `WALK DIED: PermissionError [Errno 13] ... 'd/f'` — one `chmod` in a target ends the
        review of the whole tree, which is exactly what M3.5 says can no longer happen. On 3.14 it
        completes. **Recorded, not fixed**, on the milestone rule that a pre-existing defect is
        recorded rather than repaired here, and because the fix widens a module this milestone was
        already permitted only by exception. **Stated plainly rather than softened: the invariant
        is still broken, through a different door.** The reviewer marked it pre-existing and R1
        downgraded it automatically; that is the rule working, not a verdict that it is harmless.
        Owner's to schedule.

        **Round 4 is the one that justifies the whole mechanism, because it found a check I had
        silently switched off.** Five blocking findings, all correct.

        **F13 — a failing product gate stopped refusing commits, and my own test stayed green.**
        `.githooks/pre-commit` used to end in `exec sh scripts/check.sh --fast`; adding the reviewer
        after it meant removing the `exec`, since nothing after an `exec` runs. With `exec` the
        gate's exit status *was* the hook's; as an ordinary command it is discarded, and the hook
        then returned whatever the reviewer returned. So format, lint, types, self-application, the
        secrets scan and licences stopped being enforced at commit for every run where the reviewer
        exits 0 — a missing `claude`, `SECREV_REVIEW_DISABLED=1`, the permitted no-verdict.
        Measured by the reviewer through a real `git commit` in a scratch repository. This is
        `BRIEF_M0.md` §1's own finding — *"`|| true` was not the only way a status was lost"* — in a
        third spelling, inside the commit that quotes it, and H-1 besides: a gate whose answer is
        thrown away looks exactly like a gate that ran. Fixed with `|| exit $?`, and the test that
        holds it **runs the hook** rather than reading it, because
        `test_pre_commit_still_calls_the_reviewer` greps for `scripts/check.sh` and was green the
        whole time. The secrets scan is the one that mattered most: it is in the fast half
        deliberately, to catch a credential at the commit that would have introduced it.

        **F14 — the file that runs earliest was the one not pinned.** `pr_review.sh`, the prompt and
        the verdict module are each read from `HEAD`, and `lib/git_safe.sh` — sourced before any of
        that happens — came from the working tree. Appending `exit 0` to it ends the hook as a pass
        without the edit ever being staged, so the header's claim that a commit weakening the
        reviewer is judged by the reviewer from before it was false for the one file that could
        defeat it unilaterally, and the stated KNOWN LIMIT named only `.githooks/pre-commit`. The
        helper now comes from `HEAD` too, with the first-commit fallback the verdict module uses.
        The bootstrap fetch cannot use `git_ro` — `git_ro` is what it is fetching — so it repeats
        that function's four-key disarming inline, and `attack.py` pins the two lists equal, since a
        third copy of a security list is H-7's subject. **The first attempt at this fix added zero
        failures**, measured: nothing asserted the pinning, which is the silent-permit shape M7
        item 7 is about, for the third time in this milestone.

        **F14's fix then broke the hook on its own first run**, with `git_ro_patch: not found`, and
        the failure is the pinning working rather than the pinning being wrong: this commit
        introduces both the helper function and the pinning, so HEAD's helper predates what the hook
        needs. The fallback now covers a helper that is present but *older*, not only one that is
        absent, and it says on stderr that it is reviewing with an unpinned helper. It cannot be
        widened into a bypass, because the hook comes from HEAD too — its requirements are HEAD's
        requirements, and the only commit where the two can disagree is the one introducing both.
        The bootstrap also tripped `test_no_shell_hook_calls_git_without_the_disarming`, correctly:
        a `git` call that is not `git_ro`. That assertion now accepts a call carrying **every key the
        helper sets**, read from the helper rather than from a list in the test, and refuses one
        missing any — five defeats measured, including a bare call in two different hooks and a
        bootstrap short one key. It also tripped on the words "git bare" inside an error message,
        which is a false alarm on a string rather than a missed call; the message was reworded and
        the test's docstring now records that strings are not stripped.

        **F15 — a refused commit could land on the next review's crash.** `no_verdict` asked only
        whether the *previous commit* went unreviewed, never whether `findings-$PARENT.md` held
        unresolved blocking findings. After a refusal any edit gives a new tree; if that review then
        crashed, exhausted its budget or returned malformed output, the hook exited 0 and the commit
        the reviewer had just refused went in — taking the findings with it, since the file is keyed
        by the old parent and the next round would get no `previous.md` for R4 to carry forward.
        Unresolved blocking findings now outrank the once-is-permitted allowance. The second half
        was the diff base: falling straight back to `HEAD` dropped the very commits the no-verdict
        path promised the next review would cover, so `unreviewed-since` is tried in between.

        **F17 — a sound review was thrown away.** `pr_review_verdict.py` returned `NO_VERDICT` for
        any last line but `REVIEW: clean` when nothing blocked, justified in its own docstring as
        "the findings were not written in the grammar" — false whenever notes parsed, and the prompt
        both permits a notes-only review to end `findings` and promises a contradictory last line is
        ignored. So a thorough review of a sound change produced no verdict and the commit went
        through unreviewed. R5 is symmetric now: nothing blocking is clean whatever the closing line
        says. Only output with no finding line *at all* and no `clean` is no verdict.

        **F19, a note, and the one that most deserved fixing rather than recording.** The
        earlier-round loop skipped every rule as soon as an id was listed again, so a blocking
        `security` + `CONFIRMED` finding could come back as a `note` with no resolution line and
        stop blocking — walking straight past R3, the rule the owner made unconditional. Now **R6**:
        a downgrade is a resolution and needs a resolution line. Legitimate downgrades still pass,
        and a test holds that direction too.

        **F16, F18 and F21 were prose that had stopped being true.** `CLAUDE.md` still described
        `inventory._loops` and its hop bound — the rejected first version — and the sweep found the
        probe's consequence written as a flat "exit 2" in three places while the code gives a
        no-verdict, permitted once. F18 is the sharper one: `CLAUDE.md` said the hook "checksums the
        repository", and `git status` lists an existing untracked or ignored file by *name*, not
        content. The reviewer demonstrated it — two `cksum` runs identical across a content change —
        so an overwritten `.env`, or anything under `.git/` including the reviewer's own cached
        decisions, passes the live-tree check. **The claim is narrowed rather than the mechanism
        widened**, and this is what replaced the sandbox, so the gap is real: recorded, with hashing
        the content of those files as the shape of an answer.

        **F20: `--no-verify` became auto-approved when the checkpoint stopped asking, and nothing
        said so.** `Bash(git commit:*)` matches it, so the bypass now runs with no dialog, no gate
        and no reviewer, and the record printed at every commit was silent. The record now names
        `--no-verify` and `-n`, including behind a wrapper, and stays quiet without them — a notice
        that is always on is H-1's habit in a new place. Not refused: this project permits the flag
        deliberately. **Rewritten twice since, and the detail that outlived both versions is in the
        rounds below**: this is a notice rather than a refusal, so an incomplete match errs towards
        silence instead of towards asking, which is the opposite of the usual direction and is why
        a miss here is a defect rather than a conservative default.

        **Round 5 found the sharpest thing in this item, and it was still latent.** F22: the hook
        ran HEAD's reviewer as `git show … | sh -s`, so the shell reads its *program* from stdin —
        and `claude -p`, which accepts piped input, inherits that stdin with nothing redirecting it.
        Everything enforcing the review comes after the model call: the live-tree check, the
        execution probe, the verdict computation, `finish`. Swallowing the tail therefore ends the
        hook at its last successful command — **exit 0, blocking findings discarded, nothing
        printed**. Demonstrated here with a reviewer that drains stdin and then refuses: through the
        pipe the commit **landed**, through a file it is refused. The branch is only taken once
        `pr_review.sh` is in HEAD, so the commit adding it is the one that would have armed it, and
        the reviewer found it in the window where it could still be fixed for free.

        HEAD's copy now goes to a file, empty-checked, and the `claude` call takes `</dev/null` as
        well — the two close it from different ends and both are kept, since any stdin the hook is
        started with would otherwise be consumed there. The test runs the hook; a static one would
        have been satisfied by the same `git show HEAD:` text either way, which is the gap F13 came
        through one round earlier.

        **F20 reopened my own fix, and the comment I wrote was the error.** It said a missed
        spelling was "the safe direction". For a *refusal* an incomplete list errs towards asking;
        for a *notice* it errs towards silence, which is the entire defect. Four ways past it,
        measured: `-nm` as a cluster, `--no-veri` since git takes any unambiguous abbreviation,
        `-c core.hooksPath=` which redirects the hooks without naming a flag at all, and
        `git log -n 5 && git commit` reporting a bypass that never happened. Now read from the
        `git commit` command's own arguments — twelve spellings checked, seven caught and five
        correctly quiet.

        **F24: R3 could be walked past in two moves without ever contradicting it.** Within one
        output the last line won, so a blocking finding followed by the same id as a `note` came out
        clean; across rounds, relisting a `security` + `CONFIRMED` finding as `UNEXECUTED` blocked
        that round but became the *history*, where `recorded-open` closes it from round 3. **R7**:
        a repeated id keeps its strongest reading, and the earlier line is carried so the history
        keeps it too — the parse-time merge is what makes that duplicate safe. The test drives both
        rounds, because asserting round 2's verdict alone passes either way: the defect is what
        round 2 *writes*. That is three successive attempts on the one rule the owner made
        unconditional, none of them a direct contradiction of it, which is the argument for
        computing the verdict rather than reading it.

        **F18 again, in the two places the first sweep missed.** `CLAUDE.md` was narrowed; the
        comment above `snap()` and the agent's own description still said "checksums". Both now say
        what it measures — names for files already untracked or ignored, content only for tracked
        changes — and the reviewer's description tells it to use the scratch export regardless and
        to report the gap as a finding if it can rely on it.

        **Round 6 reopened F20 as blocking, because the fix was worse than what it replaced.**
        Reading only the first `git` in the line meant `git add -A && git commit --no-verify` stopped
        at the `add` and said nothing — and both are auto-approved, so that is the gate and the
        reviewer skipped with an empty record. The whole-line token scan it replaced *had* caught
        that one. Also `git -c user.name=x commit --no-verify` and `git -C . commit -n`, where the
        option's value was read as the subcommand, and `git commit -mnew` reported as a bypass
        because the `n` is in the message. Now over `segments`, as `is_commit` already was, with
        git's global value-taking options skipped and a short cluster ending at the first option
        that takes a value: eighteen spellings checked, ten caught and eight correctly quiet.

        **Two of the four cases from round 5 were in the test's docstring and never in its loop.**
        A test that describes a contract it does not check is the F13 shape in miniature, and it was
        written by the same hand in the same change as the fix it was meant to pin. Every spelling
        is in the list now.

        **F25: a review cut off after its first note counted as clean.** F17's fix accepted any last
        line once one line had parsed, so truncated output — at a token limit, say — returned 0, the
        hook cached the approval and `post-commit` advanced `last-reviewed` past it, so the next
        review did not cover it either. The exposure is the findings that were never printed. **R8**:
        nothing blocking is clean only when the output ends in a sentinel. A contradictory closing
        line is still overridden, which keeps F17's case; an absent one is not a contradiction but an
        unfinished review. The same finding named `then :; fi` discarding `claude`'s exit status, so
        a crashed or budget-stopped run read as an ordinary one — a *blocking* computation still
        stands, since a refusal needs no completeness, but nothing-blocking from a run that died is
        H-1's two states collapsed.

        **F26, measured in the run itself: the reviewer inherits git's hook environment.**
        `GIT_INDEX_FILE`, `GIT_PREFIX`, `GIT_AUTHOR_*` and the rest. Here the index path was
        relative, so a scratch repository used its own — but relative is not promised, and with an
        absolute one the `git add` the prompt *tells* the reviewer to run would write the live index.
        `snap()` would catch it, and refusing a commit for following the instructions is the wrong
        place to find that out. Unset in the subshell.

        **F27, and it is R7's own side effect:** a finding relisted as a weaker note *and* resolved
        was still carried, so the next history demanded it be resolved again. It errs towards
        refusing, which is why it was a note rather than a defect. `_closes` is now asked first.

        **The test for F27 could not fail, twice, and both versions were mine.** As a verdict
        assertion it was vacuous — the verdict is `CLEAN` either way and only the carried lines
        differ. Rewritten to assert the output, it was *still* vacuous, because `carried` is printed
        only when something blocks, which the reviewer's own report had said and the fixture left
        out. Both measured at zero added failures against an unmutated copy; the third version adds
        exactly one. That is the fourth time in this item that an assertion written in the same
        change as its fix could not see the fix removed, which is the argument for measuring the
        delta rather than reading the test.

        **Round 7, F28: a newline was not a command separator, and the whole checkpoint went
        missing.** `tokenize` let shlex treat it as whitespace, so `segments` never split on it and
        `git_argv` returned the *first* `git` in the line — `git checkout -b topic` on one line and
        `git commit --no-verify -m x` on the next was read as `checkout`, `is_commit` was false, and
        `commit-review.sh` printed **nothing at all**. Not a missing flag: no staged list, no
        protected-path marking, no bypass notice, with `git checkout -b` and `git commit` both
        auto-approved. Confirmed against the real hook. The reverse error reported a `-n` from a
        `git log` on the following line as that commit's flag. The newline is now an operator token,
        which meant taking it out of shlex's whitespace set as well as adding it to the punctuation
        set, since whitespace is tested first — and a newline **inside quotes** still stays in its
        token, because a commit message is one argument however many lines it spans.
        `_syntax_refusal` tests the raw string and returns before reaching any operator token, so
        this widened what the splitter sees without changing one refusal of `bash-guard`'s own.

        The same finding caught `core.hooksPath` compared case-sensitively while **git compares it
        case-insensitively** — `git -c core.hookspath=/dev/null config core.hooksPath` prints
        `/dev/null`, measured. That is `CLAUDE.md`'s own `.claude` / `.CLAUDE` finding class
        appearing inside the harness rather than inside a rule.

        **F29: a blocking finding in bold was dropped in silence.** `parse` tested
        `startswith("FINDING")`, so `**FINDING …` and `- FINDING …` were not finding lines at all —
        skipped without a message, while a *malformed* line already gave no verdict. So the
        permissive answer was reserved for precisely the input the parser did not recognise, which
        is P3's polarity inverted, and a review with one bolded blocking finding came out clean and
        was cached as an approval. **R9**: decoration is stripped and then the grammar is required.
        The reviewer is a model writing Markdown, so bold is an ordinary slip rather than an attack —
        forgive the decoration, never the body.

        **F30 and F31 were both about this item's own claims.** Two cases named in a test docstring
        were still absent from its loop even after round 6 said every spelling was in the list; R5's
        wording had become untrue the moment R8 existed, since it promised a clean verdict "whatever
        the last line says"; and the exit-code summary omitted R8 entirely. F31 found that **neither
        shell fix of round 6 had a test** — a tree-wide search for `CLAUDE_RC`, `GIT_INDEX_FILE` and
        `claude exited` matched only the hook and this ledger, so both could have been deleted with
        every assertion still green. One stub now covers both: it records the `GIT_*` it was started
        with, writes a review nothing blocks, and exits non-zero.

        **And that test could not fail either, for the third time in this item.** It read the stub's
        record *after* the temporary directory was deleted, so `seen.exists()` was always false and
        the comparison was against an empty string — zero added failures, while a direct measurement
        showed the mutation leaking `GIT_INDEX_FILE` exactly as predicted. A fourth followed in the
        same round: the R9 malformed-body case had nothing else parsed, and with nothing parsed a
        *skipped* line and a *refused* one both fall through to the same no-verdict, so it held
        whether the rule existed or not. Both corrected; all twelve defeats of this round add
        exactly one failure each. **The pattern is now stable enough to state as a rule**: an
        assertion written in the same change as its fix is not evidence until a mutated copy has
        been measured against an unmutated one, and the four here were all written by the same hand
        that had just written that sentence.

        **Round 8, F32: the newline fix permitted two things the guard used to refuse, and the
        comment denying it was written in the same commit.** In posix mode shlex turns
        `\` + newline into a literal newline *inside* the token, so with the next line indented the
        token was exactly `"\n"` — an operator, once the newline joined the set — and `segments`
        split one command in two. Measured before and after: `git add \` + `-f .env` and
        `git log \` + `--output=notes.txt` both went from refused to permitted, which is exactly
        what `STAGE_FLAGS` and `READ_FLAGS` exist to stop, and neither names a protected path, so
        `_syntax_refusal`'s raw-string newline test never sees them. My comment had said the change
        altered no refusal of the guard's own; it was false, and false about the half I had reasoned
        about rather than run. `_join_continuations` removes the pair before tokenizing, as a shell
        does.

        A **third** verdict moved and is not a regression: `git add -A` followed on the next line by
        `git commit --no-verify` was refused as one malformed command and is now permitted as the
        two commands it is, with the bypass named in the record instead. A refusal that came from
        misreading the line is not one worth keeping.

        **F28 a second time, and the cause was one character.** shlex's `commenters` defaults to
        `#`, which discards the rest of the line *including the newline the split depends on* — so
        `git checkout -b topic # start` followed by the commit was one segment and the record
        vanished again. The same default ended a word at a `#` the shell keeps, so
        `git commit -m fix#3 --no-verify` lost its flag.

        **F33 was the same default and much worse, pre-existing since M0.** `echo a#b >
        src/secrev/cli.py` tokenized to `['echo', 'a']`: no protected token, no redirect, and the
        guard **permitted the write** — measured. Not an operator problem and not a path problem,
        but the guard answering about a shorter line than the one that would run, which no test over
        spellings reaches by reasoning. `commenters` is cleared, which closes all three.

        **F29 a second time, because the first fix answered the example.** Round 7 reported bold and
        bulleted findings dropped in silence and I stripped a fixed set of characters — so
        `1. FINDING F2 | …`, a table row and a backticked line still failed `startswith` and were
        still passed over. The reviewer had written the class in its own suggested fix ("any line
        that matches the finding or resolution shape … but doesn't parse") and I implemented the
        forgiving half only. **R9 now has a default**: a line carrying the keyword, an `F<number>`
        and a `|` must parse, whatever surrounds it. That is M3.5's five-of-six shape arriving
        inside this item for the second time, after it had already been written down here.

        **Two assertions of mine were wrong rather than vacuous this round.** One predicted that a
        protected path inside a trailing comment would be refused for `ls`; `ls` is in the read-only
        set, so a permitted read is the correct answer, and the mistake was predicting a verdict
        instead of measuring it. The other, in a probe, expected prose naming the grammar without an
        id to pass — it has been refused since the first version, and refusing is right, so the
        expectation was corrected and not the rule. **And one precision case proved nothing**: "R9
        leaves prose alone" contained no keyword at all, so widening the shape to the bare keyword
        left it green. Eleven of this round's twelve defeats now add exactly one failure each.

        **R9's first default refused a real review, and the reviewer's own prose is what tripped
        it.** Requiring every line *carrying* the shape to parse made prose that quotes a finding
        line malformed: the reviewer wrote ``a numbered item, `1. FINDING F2 | …` `` while
        describing its own earlier report, and the round came back with no verdict — with prior
        blocking findings outstanding, so the commit was refused outright with nothing to do but
        turn the reviewer off. **A check that refuses every output mentioning its own vocabulary
        cannot run**, which is H-1 arriving from the opposite side of the permissive rule F29 was
        about. The same instinct that fixed the silence produced the refusal, in two consecutive
        rounds.

        What replaced it does the work in `_undecorated` instead: Markdown off both ends, list
        marker included, which leaves every real finding starting with its keyword and reaching the
        strict branch — so the three forms now *block* rather than being refused as unreadable,
        which is the stronger answer. The mid-line case is reported on stderr and not refused,
        because the complaint behind F29 was silence and a line nobody read is still named.
        **An anchored shape test was written beside it and then deleted**: after that undecoration
        nothing could reach it, measured by removing the branch and finding all twelve probe cases
        unchanged. A branch that cannot run is a comment with an `elif` in front of it, which is
        this project's own objection to a gate that verifies nothing, one level down.

        **One branch was deliberately unasserted and labelled — and round 9 showed the label was
        wrong.** The note said joining continuations inside single quotes adds no failure, because
        merging characters can only run two tokens together and never split a protected path out of
        one, so the branch was fidelity to the shell rather than a control. The measurement behind
        that was right and the conclusion did not follow: **the branch was not tracking quotes, it
        was tracking apostrophes**, and one apostrophe in the wrong place turned the whole
        continuation fix off. An argument that a branch cannot hide anything is not an argument
        that the branch is correct, and labelling it as unasserted made it the one place nobody
        would look.

        **Round 9: F28, F32 and F34, three bypasses and one cause — a naive quote model.**
        `_join_continuations` flipped `in_single` on every `'`, including one inside double quotes
        where a shell reads plain text, and `commenters = ""` meant comment text went through that
        same parser. Measured in all three directions:

        - **Two comments, one apostrophe each** — `git checkout -b topic # don't push` then
          `git commit --no-verify -m x # it's local` — paired into one quoted string that swallowed
          the newline between them, so the record printed **nothing at all**. The same line with
          "do not" and "is" was recorded. A comment ending in a trailing backslash did it too,
          because the continuations were joined before the comment was looked at and a shell does
          not continue a comment.
        - **An apostrophe inside double quotes** — `git add "it's.txt" \` then `-f .env` —
          permitted a forbidden stage of an ignored file, and `git log --grep "don't" \` then
          `--output=notes.txt` permitted a write to that path. Both are exactly what `STAGE_FLAGS`
          and `READ_FLAGS` exist to stop, and the review predicted a third form it did not run —
          `git commit -m "don't push" \` then `--no-verify`, the form a session actually types —
          which measured the same.
        - **And the other direction: `ls # what's here` was *refused*,** with a message naming a
          protected path the line does not contain. H-9 inside the answer, on a command a session
          types all day, and the round-8 note had mentioned only extra notices and never refusals.

        `_shell_text` replaces it: one pass that removes comments and continuations together, with
        the shell's own quoting rules — literal inside single quotes, a backslash still ending a
        line inside double quotes, an apostrophe ordinary there, and the newline kept when a
        comment is dropped. All fourteen cases now answer correctly. `commenters` stays cleared,
        because this removes a `#` that *starts a word* and F33 needs `a#b` to stay whole.

        **Two assertions of mine were wrong again, and this time in opposite directions across two
        rounds.** Round 8's pair about a protected path inside a comment: the first draft predicted
        a refusal for `ls # see src/secrev/cli.py`, wrong because `ls` is an allowlisted read; the
        corrected pair then encoded shlex's tokenizing behaviour, so `rm -rf build #
        src/secrev/cli.py` was asserted refused for a path the command never touches. Three drafts
        about two lines, each predicting a verdict instead of running it. A third assertion now
        holds the same `rm` line *without* the `#` refused, so the comment is what makes the
        difference rather than the command being ignored.

        **F35, which the review raised as a note and marked unexecuted: running it found five forms
        rather than three.** A complete five-field finding behind a prefix `_undecorated` does not
        know — `• FINDING …`, `- [ ] FINDING …`, `**1.** FINDING …`, an indented bullet, an arrow —
        reached neither branch, got a line on stderr, and the verdict was **cached as an
        approval**. That is F29's silence surviving in the one place the two earlier fixes did not
        reach. The line is now drawn where the review said to draw it: the grammar running to the
        *end* of the line is a finding and gets no verdict, while a sentence quoting the shape — or
        quoting a whole finding line with words after it — stays prose. Twelve cases measured in
        both directions.

        **One branch was written and deleted after measurement.** An anchored test for the shape
        was added beside `_undecorated`'s widening; removing it left all twelve probe cases
        unchanged, because after that undecoration nothing could reach it. A branch that cannot run
        is a comment with an `elif` in front of it.

        **Round 10, F36: a substitution is a fresh quoting context and the new pass did not know
        it.** Quotes inside `$(…)` or backticks are independent of the quotes around them, so
        `_shell_text` read the inner `"` as closing the outer one, a newline between the inner
        quotes looked unquoted, and — the newline being a separator since round 7 — one command
        became two. **The review measured it against a baseline built by reverse-applying the
        change, which is the comparison that makes it a regression rather than a limitation**:
        `git log --grep "$(printf "a<newline>b")" --output=notes.txt` was refused before and
        permitted after, and it writes that file in a real shell. The same shape staged an ignored
        `.env`. And the ordinary heredoc commit form with a quoted phrase wrapping a line lost its
        `--no-verify` notice entirely, while the same text without the inner quotes printed it in
        full — the form a session types, not a contrived one.

        **Finding the span was not enough, and writing the assertion is what found that out.** The
        first fix located the substitution correctly and flattened its newlines — and a mutation
        removing the quote tracking inside that search added **zero** failures, because no case
        carried a `)` inside the substitution's own quotes. Writing one did:
        `git log --grep "$(printf "a)b<newline>c")" --output=notes.txt` was still permitted, because
        **shlex then read the same text with the same flaw this pass had just worked around** —
        closing the outer quote on the inner one and emitting that `)` as an operator for
        `segments` to split on. The answer at this round was to neutralise the body rather than
        merely flatten it, keeping the delimiters — **and the next round replaced that too**, so
        what is written here is the state as it stood, not the state as it is. The sentence that
        followed, that an unquoted substitution "is still refused as a substitution", was also
        **false as written** and a review said so: that refusal only ever fires when a protected
        path is named, which is the condition every refusal below `_syntax_refusal` carries and
        which the sentence dropped.

        That is the mutation doing the work the assertion could not: the fix looked right, the
        measurement said the branch was untested, and the case written to test it was a live
        bypass. H-8's argument is usually read as "try to defeat the guard"; here it was "try to
        defeat your own assertion", and the answer was the same kind of hole.

        **And the new case still did not test the branch.** With `_neutralise` in place, the
        `a)b<newline>c` command refuses whether or not the span's quote tracking is there — mutated,
        the leftover text no longer parses, so the guard reaches the right answer for the wrong
        reason and the assertion stays green. Three further cases agreed on every verdict. The one
        that separates them is an **unbalanced** `(` inside the substitution's own quotes:
        `git log --grep "$(echo "(")" --output=notes.txt`, refused as it stands and permitted with
        the tracking removed. Two assertions can agree on every verdict a guard gives and still
        leave the branch between them unmeasured — which is the same lesson as the labelled branch
        above, reached from the opposite end: there the measurement was believed and the conclusion
        was wrong; here the measurement was right and the case had to be built to make it mean
        anything. That also closed two rows of **F37**, a pre-existing finding
        the same review raised as a note: a `#` *inside* a substitution was read as a comment and
        took a redirect into `src/secrev/` away with it, permitted both before and after the
        change. Nine cases measured, controls included — among them the stage-then-commit permit
        from round 8, which must stay permitted.

        **What is still not modelled is now a KNOWN LIMIT rather than a claim.** The docstring said
        "as a shell does" and "the quoting rules are the shell's"; a heredoc body is ordinary text
        to this pass and `$'…'` is read as a `$` followed by single quotes, so both can still move
        a word boundary. H-2's own answer applies: enforcement of this kind belongs to the layers
        that do not read shell text.

        **Round 11, F39 and F40: the round-10 fix was a regression in both directions, and the
        baseline is what showed it.** Neutralising a substitution's body — turning its `;`, `&&`,
        `|` and newlines into spaces so nothing inside could split the command around it — merged
        the body's commands into the outer one. `segments` then saw a single command and checked
        only its first word, so `x=$(cd sub && git log --output=notes.txt)` and
        ``x=`cd sub; git log --output=notes.txt` `` went from refused to **permitted**, and
        `echo $(git checkout -b t && git commit --no-verify -m x)` lost not its notice but its
        whole record, because `git_argv` found no git at all. The same merge ran the other way and
        charged the *next* command's flags to the first: `v=$(cat VERSION | tr -d x)` was refused
        as **`cat -d`** and `n=$(git log --oneline | sort --unique | wc -l)` as
        **`git log --unique`** — flags nobody passed, named in the refusal, on two everyday idioms,
        which is H-9 inside the answer and F38's defect in a second place one round later.

        **The fix is the reviewer's own and it is better than what it replaces, because it stops
        pretending a body is text.** A substitution leaves the outer command as one plain word, and
        its body is handed back and checked **as the command it is** — every check in `evaluate`,
        `is_commit` and `bypasses_hooks` now runs over each command this pass can find rather than
        over the first. A check added in one place reaches a substitution body for free, which the
        flattening could never have given. (This sentence said "each command the line runs", and the
        next round called that false: a `$(…)` inside a `${…}` word was being dropped unread, so it
        described the design and not the code. See F42.)

        **F41: the same cause in two more places, and this is where chasing spellings stopped.**
        `${…}` was not treated as a quoting context at all, so the inner quotes in
        `"${X:-"a<newline>b"}"` closed the outer string exactly as F36's did. And when the span
        could not be found — a heredoc body carrying an apostrophe, which this pass does not model
        — the code fell back to the model already known to be wrong and **permitted**: a
        `git commit --no-verify` behind one went through with no record, and the only difference
        from round 10's passing case was an apostrophe. Four rounds had each met a new construct
        with a new case. What holds now is two rules instead: a body is a command, and **text this
        pass cannot read refuses** (H-1). The price is a command substitution whose heredoc body
        holds an unbalanced quote, which is refused rather than modelled — stated in the KNOWN
        LIMIT, and **claimed here to be in the refusal too, which it was not**: see F45 below, where
        the next round found this sentence false of the string it describes. It is true now.

        **Round 12, F42, F43 and F44: the placeholder was a third regression, and this is the
        sixth round running in which a fix answered the demonstrated case.** Replacing an expansion
        with one word stopped its body splitting the outer command — and three things followed that
        the round did not look for.

        **F42: `${…}` was emitted as a placeholder and its text dropped unread**, on the comment
        "a parameter expansion is not a command". That is true of the expansion and false of its
        *word*: the shell runs a `$(…)` in there whenever the default applies, so
        `: ${X:-$(git add -f .env)}`, `git log ${X:-$(git log --output=notes.txt)}` and
        `: ${X:-$(rm -rf src/)}` were all permitted where the baseline refuses them, and
        `: ${X:-$(git commit --no-verify -m x)}` lost its whole record. Bash 5.3's `${ cmd; }` is a
        command list outright and was invisible too. The word is now read for the commands in it
        without being treated as one.

        **F43 is the sharpest, because the path was in plain sight both times.** `evaluate` tested
        for protected paths over the tokens left *after* substitution, so a path inside
        `${OUT:=src/secrev/cli.py}` was gone, and one written straight after an expansion merged
        into `secrev_expansionsrc/secrev/cli.py`, where the word character before `src` fails
        `PROTECTED_RE`'s boundary. Four rows, all permitted, all refused by the baseline. **The
        obvious fix is wrong**: running the test on the raw command looks right and goes quiet on
        `mv surfaces old`, because `PROTECTED_RE` ends in `(?:/|$)` and that `$` is the end of a
        *token*. So the pass now produces a second text, with expansions left in place, and the
        path test keeps its tokens. The review filtered `${OUT:-src/…}` as pre-existing, which it
        is — `-` is excluded from the boundary on purpose so `my-scripts/` is not `scripts/` — and
        it is fixed anyway, by splitting on the shell's own `${name<op>word}` grammar rather than
        on a list of operators, because a fix covering `:=` and not `:-` is a boundary nothing
        could justify.

        **F44: `${…}` had been given `$(…)`'s rules, and they differ in two places.** A bare `{`
        does not nest, so counting it put the end of `${X:-{}` one brace late and swallowed the
        `git add -f .env` after it; and inside double quotes a parameter expansion's apostrophe was
        said to be **literal**, because its word stays in the enclosing quotes while a command
        substitution's body is parsed afresh — so `"${X:-'}"` ran the span past the end of the line,
        and `echo "${X:-don't}"` was refused outright. **That second half is wrong and round 13
        retracted it**; the argument is sound and answers the expansion question rather than the
        parsing one, and `bash -n` says so in one call. See F48 below; this paragraph is kept as
        the record of what was believed, because the belief is the finding. Nesting is by recursion
        rather than by
        counting, which makes the first unquoted closer the right one and leaves the paren depth
        counting only bare parens, a subshell or a `case` pattern, which is what it was always for.
        Both halves of that last sentence were later narrowed by the rounds below and are left here
        as written: F57 found the `case` pattern covered only in its parenthesised form, and F60
        found the first unquoted `}` to be the closer in an ordinary `${name…}` word but not in a
        command body, where the shell wants a `;`, an `&` or a newline before it.

        **F45: the ledger claimed a remedy the refusal did not carry.** The paragraph above about
        F41 said the heredoc cost was "stated in the KNOWN LIMIT and in the refusal, with `-F` as
        the remedy" — and only the docstrings said it. The generic advice every refusal ends with,
        to use Write or Edit "for this change", answers nothing when the change is a commit message,
        which is the commonest way to reach that branch. A claim about a printed string, written
        in the same commit as the string, and false of it: CLAUDE.md's sweep order exists for this.
        The refusal now names `git commit -F <file>` and an assertion holds it.

        **Round 13 retracted half of F44, and that is the deepest finding on this branch — because
        the authority was a `bash` binary on this machine, available for every one of the twelve
        rounds before it.** F44 said an apostrophe inside a double-quoted `${…}` is literal, on the
        argument that a parameter expansion's word stays inside the enclosing quotes while a command
        substitution's body is parsed afresh. The argument is sound and answers a different question.
        Asked of bash 5.3.9 directly:

        - `bash -n -c 'echo "${X:-don'"'"'t}"'` is **rejected** — "unexpected EOF while looking for
          matching `}`" — so the apostrophe did open a quote, and the round that called refusing
          that line a false refusal was wrong about the shell, as was the fix that believed it.
        - `echo "${X:-'}"; echo MARKER; echo "'}"` prints **no** MARKER, so the span really does run
          to the next apostrophe and permitting the line is right: nothing after the expansion is a
          command at all.
        - `: "${X#'"'}"; echo MARKER` **does** print MARKER, which is F48: with the apostrophe
          literal, the inner `"` read as opening a string and the span ran past the `}`, swallowing
          every command after it.

        Both of F44's assertions were therefore **deleted rather than adjusted** — one demanded a
        permit for a line bash will not parse, the other a refusal for a line bash swallows — and
        the mechanism that satisfied both is exactly what F48 exploited. The two levels are
        separate and both are now written down: **parsing** asks where the `}` closes, where an
        apostrophe quotes in bash's default mode — and **not** under `set -o posix`, which is F53
        one round later and why that end is now computed both ways — and **expansion** asks whether
        the word's `$(…)` runs, where it is literal inside double quotes (F50, measured by whether a
        `touch` in the word created its file). Giving one answer to both questions is the whole of
        F44 and F48.

        **What this says about the twelve rounds before it is worse than the bug.** Every check in
        between compared the guard against its own model: the assertions were written from the same
        belief as the fix, the mutation runs measured whether the assertions pinned the code, and
        both gates ran green. `bash -n` costs nothing, runs nothing, and answers in one call. The
        rule that follows is not about apostrophes: **a guard that models another program's language
        asks that program**, and reasoning from documentation is the step that put a false premise
        under four rounds of green. "Settles the question" stood in this sentence and F53 is why it
        no longer does — one call answers for the mode it ran in, and the sentence that overstated
        it was written in the same commit as the measurement it overstated.

        **Round 13's other three were the round-12 code, and two of them are H-1 inside the change
        whose own argument is H-1.** F47: the written text was lexed a *second* time by shlex, which
        does not model `$(…)` — the whole reason the pass exists — so one `"$(echo "it's")"` in the
        line made that lex raise, and the failure was spelled `or []`, turning "could not read" into
        "nothing found" and handing F43's attached-path bypass straight back. The answer is not a
        safer fallback but **no second lexer**: the pass that knows where a word ends now says so,
        and `literal: str` became `written: list[str]`. F46: bash 5.3 has **two** command forms in a
        brace — `${ cmd; }`, which captures output, and `${| cmd; }`, which returns `REPLY` — and
        the test for leading whitespace covered only the first, so the pipe form ran `git add -f
        .env` unchecked and lost a commit's record; measured, the space is required after `${` and
        optional after `${|`, so they are two tests and not one lenient rule that would swallow
        `${name}`. F49: `BRACE_NAME` was not the shell's set of parameter names, so
        `${1:-src/secrev/cli.py}` stripped nothing and the `-` went on hiding the path, and
        `[^\w\s]*` was not the operator alphabet — greedy over `:-.claude/hooks/bash_guard.py` it ate
        the leading dot and left `claude/hooks/…`, which is not a protected name. The guard's own
        directory, permitted. Enumerating *operators* is not the denylist P3 warns about: that set
        is closed and published, unlike the flags of every command that might join the read-only set.

        **Round 14 corrected round 13's correction, and the second measurement did not make the
        first one wrong — it made it a sample.** F53: the apostrophe rule was measured in bash's
        *default* mode only. Under `set -o posix` the apostrophe inside a double-quoted `${…}` **is**
        literal, so `set -o posix; echo "${X:-'}"; echo MARKER; echo "'}"` prints MARKER where
        default bash prints nothing, and the line asserted as a permit one round earlier runs its
        commands. The span's end depends on a mode no shell text reveals, which is F41's situation
        again: the scan now runs **twice**, once under each rule, and refuses only when the two ends
        differ. `"${X#'a'}"`, where they agree, still passes — refusing every double-quoted `${…}`
        carrying an apostrophe was the simpler option and would have taken ordinary lines with it.
        **Asking the shell was the right move and produced a true answer about the shell it asked**;
        one mode of one shell is still a sample, and that is the sentence worth keeping.

        **F51 and F52 are round 13's own fix, in the two directions a reviewer would check.** Taking
        the words *as typed* kept their quote characters, where the lexer it replaced removed them,
        and `PROTECTED_RE` needs `/` or the word's end after the name — so `src"` does not match and
        `rm -rf "${ROOT}src"` went from refused to permitted, with scratch versions in bash really
        removing a `src` directory. Double-quoting an expansion is the normal way to write one. F52
        is the same fix reaching only the outer command: a body contributed only its *structural*
        tokens, where the placeholder has already merged with the path, so `y=$(rm -rf ${ROOT}src)`
        was permitted while the docstring claimed every body was searched — a false claim one round
        after F45, in the same file. `_as_typed` recurses now, the way `all_tokens` does, and the
        brace split composes with the quote-stripping rather than duplicating it.

        **F54's answer is the claim and not the code, and the first attempt proved why.** Three
        places said that inside an expansion an unreadable heredoc body is "a refusal and not a
        permit"; it holds only while the quotes stay *unbalanced*, since a later quote rebalances
        them and the commands between become quoted text. The behaviour is pre-existing — the review
        confirmed the baseline permits it — and only the sentence was new. Refusing every heredoc
        body carrying a quote **was implemented and reverted**: it took `git commit -m "$(cat <<'EOF'`
        with a quoted phrase inside with it, a line this pass handles correctly and a session writes
        often. What separates the two is a parity count over apostrophes, and a spelling test is
        what the eight rounds above were. So the limit is stated in all three places, and the test
        deliberately holds no assertion that the rebalanced line is permitted: pinning a known hole
        makes closing it a test failure.

        **Round 14's mutation run then found two of its own assertions too easy, which is the
        twenty-first and twenty-second on this branch.** Rejoining the closing quote to the word,
        and rejoining the escape, each added **zero** failures: a plain `rm -rf 'src'` and
        `rm -rf \src` are covered by the *structural* tokens as well, so neither line can tell the
        stripping apart, and `\` is itself a boundary character `PROTECTED_RE` accepts. The cases
        that separate them put the path where only the as-typed words reach it — inside an expansion
        — and spell it so that only the stripping makes it match: `${OUT:='src'/secrev/cli.py}`,
        `${OUT:=s\rc/secrev/cli.py}`, `${ROOT}'src'/secrev/cli.py` and a bare `s\rc`. Each is the
        real path in a shell, measured (`echo s\rc/x` prints `src/x`). An assertion that passes
        because a *different* mechanism answers is the same defect as one written from the fix's own
        belief, and only the mutation distinguishes them.

        Re-run with those four lines, **all eleven mutations are caught**, each adding at least the
        test written for it.

        One observation recorded and not chased, because it is pre-existing and the full gate
        disagrees with it: the *background* gate reported `.claude/.ruff_cache/…` as "a test wrote
        where no guard looks", while `scripts/check.sh` in the same tree reported 323 protected paths
        checked and none changed. A cache file is not a protected-path write, and a protected-path
        check that cries wolf teaches a reader to stop believing it (H-9's class, in the snapshot
        instead of in a message). Either the snapshot reaches ignored files that the gate's own run
        excludes, or the background runner raced ruff writing its cache. Worth settling; not worth
        settling inside a review loop about shell parsing.

        **Round 15 found one more in the same pass, and it is the oldest kind of mistake in this
        file: an order-of-operations error.** F56 — `_expansion_end` locates a substitution's span
        *before* `_shell_text` strips comments, so a `)` inside a comment closed the span early and
        the apostrophe after it opened a quote that swallowed every command behind it.
        `x=$(: # )'\n git add -f .env ; : \')` exited 0 with nothing refused, and so did the same
        line hiding `rm -rf src` or `git commit --no-verify` — the last losing not the notice but the
        whole commit record. The fix is one branch: in a *command* body, skip an unquoted `#` at a
        word start to the newline. Not in an ordinary `${name…}` word, where `#` is literal
        (`${X:- # $(touch f)}` runs its `touch`, measured), and not mid-word, where the shell keeps
        `fix#3` whole. A comment with no newline after it can only contain the closer, so it refuses.

        **The same defect had a second face, and it is the one a session would have met first:** an
        *ordinary* comment inside a substitution was refused as unparseable, on an apostrophe the
        comment itself contained, with a message blaming a heredoc body the line does not hold
        (H-9). One branch answers both, which is what a cause-level fix looks like next to the eight
        spelling-level ones above it. Seventeen ordinary lines were swept afterwards for the
        direction F54 was reverted for: zero new refusals.

        **My first measurement of F56 was wrong in my own favour, and that is worth more than the
        bug.** Asking bash whether the hidden command ran, I looked for a marker on stdout — which
        inside `$(…)` is *captured into the variable*, so "did not run" and "ran and was swallowed"
        print identically. The probe said `runs: False` for a line that runs. H-1 inside the ruler,
        for the second time on this branch after the mutation runner's regex, and the same tell both
        times: the answer was the convenient one. A `touch` leaves evidence outside the substitution,
        and with it both F56 and F57's second half ran.

        **F57 is recorded rather than fixed, and the docstring is corrected instead.** An
        unparenthesised `case` pattern writes `)` with no `(`, so the depth reaches zero at the
        pattern and `"$(case a in a) touch RAN;; esac)"` runs its body — measured, and the lexer this
        replaced missed it too. The docstring had said the paren depth handles "a `case` pattern",
        true only of the `(a)` form. Telling that `)` from a closer needs the `case` grammar, and
        refusing every body with an unquoted `case` word would take `echo $(grep case f)` along,
        which is F54's reverted fix in a second place. So it is the third KNOWN LIMIT's fourth entry,
        with the measurement beside it.

        F58 added `--config-env` **and** `--attr-source` to git's own value-taking options, not only
        the demonstrated one, and corrected the notice they exposed: it named a fixed
        `-c core.hooksPath=` whatever token carried the redirection, so a line passing `--config-env`
        was reported as a `-c` it does not contain. H-9 in the record rather than in a refusal.

        **Round 15's mutation run found three of its own assertions right for the wrong reason**,
        which is a different defect from the twenty-two above and worth naming separately. Each case
        had something protected on the line, so a *wrong* span refuses there as surely as a right
        one: skipping a comment mid-word, and treating an ordinary `${name…}` word as a command body,
        each added **zero** failures while genuinely breaking the pass. The separating cases are the
        benign twins — `x=$(git log --grep fix#3)` and `: ${X:- # hello}`, both of which bash runs as
        ordinary lines — where the same mutations appear as the over-refusal they are. The third was
        F58's notice: both loops in the commit-record test ask only *whether* a notice appeared, so
        restoring the fixed spelling changed nothing; naming the token is now asserted. An assertion
        whose line refuses either way measures nothing, and only a mutation says which it is.

        **Round 16 is F56 again, one backslash earlier, and the lesson is about the claim rather
        than the code.** F59: a line continuation is *removed* by the shell, so a `#` after one still
        starts a word — but `_expansion_end` cleared its word-start flag for every backslash while
        `_shell_text` skips a continuation without touching its own, and the two passes disagreeing
        reopened F56 in full. `x=$(: \<newline># )'…` permitted a hidden `git add -f`, `rm -rf src`
        and `git log --output=`, and lost the commit record entirely; the same defect refused the
        ordinary `# it's fine` after a continuation, blaming a heredoc again. The KNOWN LIMIT had
        said comments and continuations were modelled, "each measured" — **true of each and not of
        their combination**, which is now written down, because that is the sentence a reader needs
        and the one three rounds have falsified in a row.

        **F60 is the first finding this branch has closed with the *shell's* rule instead of a
        case.** In a command body the closer is narrower than "the first unquoted `}`": `${ cmd; }`
        wants a `;`, an `&` or a newline before the brace, and `x=${ echo hi }` is a **syntax
        error**, measured with `bash -n`. So `"${ echo }; git add -f .env; }"` ended at the literal
        `}` argument, everything after it became string text, and both the write and the commit
        behind it went unseen — in both brace forms. `closes_body` applies the rule where it holds
        and leaves the ordinary `${name…}` word alone, where the first unquoted `}` really is the
        closer; the docstring's unqualified sentence is narrowed to match.

        **"There is nothing to predict here" was the next round's finding, and this paragraph said
        it twice.** F61: bash also accepts `}` straight after `)`, `fi`, `done`, `esac` or another
        `}`, so "a `;`, an `&` or a newline" was a *partial* reading of the shell's rule — and a
        partial reading made the scan run **past** the real closer, where the next `"` opened a quote
        in this pass and hid every command up to a later `; }`. `x="${ (:) }"; git add -f .env; : ";
        }"` really runs the write, measured, and so do the `# comment` and `if …; fi` forms. The
        twenty-two-line sweep this paragraph reported did not contain one of them, which is the
        test-gap half of the same mistake: a sweep over the spellings I thought of is evidence about
        me, not about the rule.

        The answer is **not** a longer closer list. An unrecognised `}` in a command body now
        **refuses** rather than scanning on — F53's rule in a second place — and so does a `{ …; }`
        group, whose own closer needs the same command-position answer one level down. Four other
        forms fell to the same fix: a backslash and a nested expansion each left `closes_body` set,
        so `${ \: }` and `${ $(echo :) }` took a following `}` argument as the closer. The comment
        case went the other way and is a *correction* rather than a refusal: the newline ending a
        comment is a real separator, so `${ : # c<newline>}` closes there, which also removes the
        false refusal of `x=${ date # now<newline>}`. Twenty-eight bypass rows and twelve ordinary
        lines measured afterwards, this time including the forms the first sweep lacked.

        **Refusing cost three ordinary lines, and the mutation run is what found them.** `${ echo
        {a,b}; }` refused on the brace *expansion's* own `}` — bash runs it. The tempting answer is
        to skip a `}` that is not at command position instead of refusing, and reasoning says that is
        safe because the over-long body would still carry the hidden command into the body check.
        **Measurement says otherwise, and this is why the reasoning was not trusted**: in
        `x="${ (:) }"; git add -f .env; : "; }"` the over-long body is `(:) }"; git add -f .env; : ";`
        where the write sits *inside a quoted string*, so the body check finds no command there —
        which is exactly the exit 0 F61 measured. What separates the two is narrower and real: a `{`
        with no blank after it **cannot** be the group keyword, so its `}` is not the body's closer
        and is counted. All twenty-eight bypass rows still refuse and the three ordinary lines pass.
        (The group form stays ambiguous and stays refused — **but only when a blank follows it**,
        which is round 19's F63 below: the separator is any metacharacter.)

        **"So its `}` is matchable" is what that sentence said for one round, and round 18's F62 is
        that phrase being false.** A literal `{` need not have a `}` at all, and an unmatched one
        spent the body's *real* closer three characters later: `x="${ : a{; }"; git add -f .env;
        : "; }"` permitted the write, measured, along with four neighbouring forms and the commit
        record going silent on `git commit --no-verify`. The reviewer's own rule is the fix and it is
        a property rather than a spelling — **a brace expansion closes inside its own word** — so the
        count resets at every word break, `{a,b}` still matches, and `a{; }` reaches the
        command-position test. `(: a{) }` is covered by the same reset, since `)` is a word break.
        The over-refusal of the benign `x=${ : a{; }` went away with it, which is the second time this
        branch that one branch closed a bypass and an over-refusal together.

        **The same round found F60's other half**, pre-existing and from the same place: every `&`
        armed the closer, including the one in `>&`, so `"${ echo >& }; git add -f .env; }"` closed on
        a redirect *target* and hid the write. An `&` directly after `>` or `<` is a redirect
        operator, not a separator — one character of lookbehind, and `: ${ echo hi >& 2; }` still
        passes. The row the review listed under `Filtered` because it could not run bash,
        `x="${ :;}x; …}"`, was measured here and **does not run**: not a bypass, and the guard
        permitting it is right. An honest "I do not know" from the reviewer, and the answer went the
        code's way — which is the half of H-1 that is easy to forget, since a reviewer that guesses
        to look useful is the same failure as a gate that reports green.

        **And the mutation run found the asymmetry the fix had got right and nothing asserted.**
        Narrowing the lookbehind from `previous not in "><"` to `previous != ">"` added **zero**
        failures: `<&` duplicates a descriptor exactly as `>&` does, bash runs the hidden command
        behind either — reporting `}: ambiguous redirect` and carrying on — and no row asked about
        the input form. The branch was already correct; what was missing was the evidence, which is
        the distinction between a fix and a verified fix.

        **Round 19 (F63, F64, F65, F66) — the group rule was false by bash's own manual, and the
        reviewer quoted the manual.** `{` was treated as the keyword only when a blank follows, and
        bash(1) says the keywords "do not cause a word break, [so] they must be separated from list
        by whitespace or **another shell metacharacter**" — so `{(:);}` and `{>f :; }` are groups
        too, and `{\<newline> :; }` with them. Their `}` was taken as this body's closer and every
        command behind it went unseen: three working bypasses, each measured in bash, with the commit
        record silent on `--no-verify`. The separator test is now `WORD_BREAK`, which has been bash's
        metacharacter set in this file since M0 — the rule was available the whole time and was not
        looked up. `{|:;}` is refused too and is kept in the tests as a **non**-bypass: bash rejects
        it as a syntax error, so a reader does not mistake that refusal for a closed hole.

        F63 was filed as a `requirement` finding rather than a security one, which is the right
        reading and worth keeping: the bypass is F64, and F63 is the *claim* — the branch's stated
        safety argument, repeated in four places, being untrue. Had only F64 been fixed, the comments
        and the ledger would still have been teaching the wrong rule to whoever came next.

        **F65 is the same shape one construct over**: every newline armed the closer, including one
        inside `a=( … )`, so a `}` that is an array *element* closed the body. Fixed by tracking bare
        parens — and `[[ … ]]` beside them, which is the row the round itself filed under `Filtered`
        as "probably the same class, could not run the probe". It is: `${ [[ a && } ]]; git add -f
        .env; }` runs the write. **An unsettled note that turns out to be a bypass is the reason the
        `Filtered` section exists**, and it earned its place in one round.

        **F66 was the cost of F60's own fix, and nothing had been looking for it**: the lookbehind
        held a `>` across a skipped expansion, so `x=${ echo hi >${LOG}& }` — an ordinary background
        command — was refused with a message about an unbalanced quote it does not contain. H-9 in
        the answer again. Every branch that skips a span records what it skipped — **except the
        continuation**, which is round 20's F67 and is corrected below; the shell removes a
        continuation, so there is nothing to record. The sentence as first written said "every
        branch" without that exception, and an escaped
        `>` records the backslash rather than the character, because `echo \>&` backgrounds.

        **Round 20 (F67, F69, F70, F71, F72) — F66's fix reopened F60, and the line that did it sat
        directly beneath the comment saying why it must not.** The continuation branch began
        recording `previous = "\\"`, and the comment three lines above it says the shell *removes* a
        continuation so the boundaries on either side are whatever they already were. `>\<newline>&`
        is `>&`; the backslash made the `&` read as a separator and the redirect bypass was back in
        full, in both the output and input forms, measured. The fix is a deletion: `previous` keeps
        its value exactly as `at_word_start` and `closes_body` already do there. **A comment that
        states the right rule does not stop the next line from breaking it** — that is this branch's
        strongest argument for the mutation runs, since no assertion covered the combination.

        **F69 is the same construct one level up and is pre-existing**: both passes tested only the
        character after `$`, so `$\<newline>(cmd)` hid the whole substitution — the continuation is
        removed, the shell sees `$(`, and this pass saw a lone `$`. Refused rather than resolved,
        because reading through a continuation in two places creates two readings that must agree,
        which is precisely what F59 was.

        **F70 was tracked too loosely in both directions at once.** Any `]]` cleared the span,
        including the one inside `[[:x:]]` and the one ending `a]]`, after which a `}` closed the
        body; and a split `[\<newline>[` never opened it. Meanwhile an *ordinary* character after
        `[[` — `grep [[:alpha:]_]*` — set the flag and refused the line, which the round filed under
        its own `Filtered` heading as "fails safe, probe denied". Both halves are one rule: `[[` and
        `]]` are words, and the test for a word is the test already used for `{`.

        **F71 is the `case` limit arriving as a `}` rather than a `)`.** A `}` used as a *pattern*
        closed the body. The suggested narrow test — refuse a `}` followed by `)` — was measured and
        **rejected**: `echo $(: ${ date; })` is an ordinary line ending exactly that way and passes
        today. `case` in a command body refuses outright instead, which is strictly better than
        widening a note, and leaves F57's `$( … )` form as the recorded limit it has always been.

        **F72 was the cost of F63's own fix**, and the fourth over-refusal on this branch whose
        message blamed an unbalanced quote: the group test accepted *any* backslash, so
        `${ echo {\a,b}; }` was refused. Only a continuation leaves `{` against a metacharacter.

        Two things the round's mutation run added, and the first of them changed the fix rather than
        the tests. The split-`$(` test had been written into **both** passes, and deleting
        `_expansion_end`'s copy added **zero** failures. The first reading was that the nested case
        was unasserted, so rows for `${ : $\<newline>(git add -f .env); }` went in — and the copy
        *still* added nothing. Measuring it directly settled it: ten constructions, nested bodies,
        backticks, quoted and unquoted, and a `}` inside the split substitution, all answered
        identically with the copy removed, because every character in a body is re-scanned by the
        shared pass. **So the copy was deleted rather than asserted** — the `hook_ask.py` precedent,
        and a second place to be right is a second place to drift. The nested rows stay, since they
        pin the behaviour wherever it is answered. The lesson is narrower than "write the assertion":
        a mutation that adds nothing twice is saying the branch has no reachable case, and the
        second reading is the one to test. And `ruff` refused the brace-closer test at 57 statements — the limit
        is right, so the continuation and construct rows moved into
        `test_a_construct_this_pass_cannot_place_refuses_rather_than_reading_on`. A test that gains a
        row per round stops being readable at the moment someone needs it, which is the moment it
        fails.

        **Round 21 (F73, F77, F75) ended the sequence instead of extending it, and F77 is why.** F73
        found four more spellings of the `case` test round 20 had just written — a tab, a
        continuation inside the word, a continuation after it, and a stray `echo ]]` clearing the
        shared `conditional` flag — all four measured running their hidden command. F77 is its
        companion in the other direction: `x=${ grep case notes.txt; }` was now refused, the word
        appearing as an ordinary argument. **`_expansion_end`'s own docstring had rejected that exact
        trade in advance**, for `$( … )`, on the grounds that refusing a body for holding the word
        "would take `echo $(grep case f)` along, which is F54's reverted fix in a second place". That
        paragraph was written on this branch, by the session that then did the thing it refuses, one
        construct over.

        So the polarity inverted: **a `${ cmd; }` body refuses as a whole.** Placing its end needs a
        shell parser, and six rounds proved it one construct at a time — a `{ …; }` group, a bare
        `(`, `[[ … ]]`, a `case` pattern, each separator spelling of the group keyword, each spelling
        of `case` — with every fix a denylist entry the next round defeated with another spelling.
        That is the polarity H-2 and P3 refuse, and this project's founding finding was a denylist
        bypass. One rule replaces roughly ninety lines — `closes_body`, `word_braces`, `parens`,
        `conditional`, `previous`, the group tests, the `[[ ]]` tracking, the `>&` lookbehind — and
        enumerates nothing, so a construct nobody has thought of is refused with the rest. F75, a
        continuation immediately after `${`, is covered by the same rule rather than by a seventh
        entry.

        **The cost is measured and not assumed, which is what makes it a decision rather than a
        preference.** `${ cmd; }` is bash 5.3 and newer; `git grep '${ '` over this repository finds
        it only in `bash_guard.py`, `attack.py` and this ledger — every occurrence a line written for
        these tests or a record of one, so no real caller pays. It is recorded as a widening of what
        the guard refuses, not smuggled in as a bug fix: `: ${ git log --oneline; }` is an ordinary
        line and is now refused, asserted as such beside the **word** form — `"${MODE:-quiet}"`,
        `${ARR[0]}` — which is the population that actually matters and still passes. The refusal
        message names the command body as a cause, because blaming an unbalanced quote on a line that
        carries none is H-9 from the inside, and it was the fifth such correction on this branch.

        Round 21's mutation run found a defect in **its own new assertions**, which is the fourth time
        on this branch the measurement rather than the fix was the thing at fault. Two rows meant to
        pin the tab and newline spellings hid `git add -f .env`, and removing those spellings added
        zero failures: the span was placed instead of refused — `end` `-1` → `24`, measured — and the
        line was refused anyway, by the staging allowlist, for a reason unrelated to this rule. Two
        answers that agree for different reasons cannot tell a rule is gone. With an ordinary body,
        all seven mutations are caught, each for its own reason, against an unmutated control of 8.

        **Round 22 (F78, F79 blocking; F80–F83 notes) found two defects whose cause was the commit
        split rather than the code.** The symlink fix was staged on its own, so the comments citing
        "M7 item 24" pointed at an item that is in the working tree and not in that commit's tree, and
        the owner's scope exception for the three agent edits was recorded in the same absent item.
        Both findings are correct about the tree as committed. The first answer was "the harness
        commit goes first", and **round 23 found that it contradicted a paragraph written three
        rounds earlier in this same item** (F85), which had already worked the question out: the
        golden *is* a function of the ledger, so any tree where one is current and the other is not
        fails its own test, and "harness first" was listed there by name as leaving a ticked item
        describing code that arrives in the next commit. Splitting re-created exactly the failure
        that paragraph predicted, and two of F85's four points — a `CLAUDE.md` sentence about
        `_unresolvable` and a ticked item 22 — are that prediction coming true. **So it is one
        commit**, as the earlier reasoning concluded, and the round-22 sentence was the mistake. A
        decision reached with reasons and then reversed three rounds later without meeting them is
        the thing a ledger exists to prevent; it only worked because the reviewer reads the whole
        item and I had stopped at my own latest paragraph.

        F78's other half is a real false claim and was fixed on its own account: `inventory.py` said
        "`STACK.md` §1 prefers exactly that trade" about one `stat` versus walking a chain, and §1
        covers the Python version, POSIX `sh`, and preferring Python over shell. A claim that borrows
        a binding document's authority for a judgment the document never made is worse than the
        judgment left unsupported — the next reader checks §1, finds nothing, and stops believing the
        citations around it. That is H-9 from the inside, and the fifth on this branch.

        **F82 was filed UNEXECUTED and is CONFIRMED, and measuring it falsified this ledger's own
        account of the bug.** Both interpreters are installed here. On
        `ghost -> nowhere/../loop/../out/f.txt` with `out -> ../outside`, `resolve()` returns
        `<root>/out/f.txt` on 3.12 and `<outside>/f.txt` on 3.14 — **raising on neither**. So "3.12
        raises `RuntimeError` and 3.13 stopped raising" is true of a plain loop and false of this:
        3.12 stops following symlinks after the missing component and 3.14 carries on, which is a
        disagreement about the *path* and not about an error. `os.path.realpath(strict=False)` agrees
        with its own version, so swapping it in fixes nothing, and the `_unresolvable(resolved)` call
        added in round 21 could not help — the resolved path it was handed was already the divergent
        one.

        A dangling target is therefore answered from its text: `..` resolved lexically, each component
        `lstat`ed as the path is built, and a component that is itself a symlink making the
        destination **unknown** rather than inside. Lexical is deterministic and blind, and the
        polarity is the one this function has always had — unknown is recorded as outside, because
        assuming inside is the guess that produces no candidate (P9). The easy version, calling every
        unfollowable path unknown, was rejected: it would report every broken link in a tree as
        escaping, which is a false claim about each of them, so `foo -> sub/missing.txt` stays a
        non-candidate. `posixpath.normpath` would have been the shorter spelling and `self_check.py`
        refused the import; the allowlist was **not** widened to admit it, since widening a rule to let
        one's own code through is the thing the owner's standing instruction forbids. Measured after
        the change: all five constructions agree on 3.12 and 3.14.

        **F80 was right and the fix is one line of fixture.** The unsearchable-directory test put the
        closed directory beside the tree, so `escapes_root` came back true from the path comparison
        alone and the assertion held with the whole mechanism removed — it proved the walk survived
        and nothing about the claim in its own docstring. Moved inside the root. Two reasons for one
        answer cannot be told apart, which is the assertion-that-cannot-fail class twice in one round,
        the other being round 21's own tab and newline rows.

        **F81 is the matrix, and it is the cause of this whole item rather than a detail of it.**
        `requires-python` is `>=3.11` with no upper bound while CI runs 3.11 and 3.12, so a version
        this project declares support for has never been run — which is how an invariant stayed broken
        through a green gate for four milestones.

        **3.14 was added to `ci.yml` and then reverted, and the reason is worth more than the
        change.** Item 23's own closing paragraph already says adding an interpreter "is the owner's
        to take — it widens what every push must satisfy", and I took it anyway, having read the
        finding and not the sentence four hundred lines above it. Round 23 caught the contradiction
        as part of F85. It is the second time in two rounds that the ledger already held the answer
        and I acted on my own latest paragraph instead; the first was the commit split. So the gap is
        a stated KNOWN GAP in `ci.yml` beside the matrix, where the next person to widen it will be
        standing, and the decision stays open. **Widening the matrix is cheap to do and not mine to
        decide**, which is exactly the class this project keeps separate: an implementation choice
        inside a brief proceeds, a change to what every push must satisfy does not.

        **3.13 and 3.14 are in the matrix since 2026-12-28, by ruling 7 of item 29.** 3.14 is
        measured green locally at 869 tests; **3.13 is not installed on this machine and is untested
        either way**, which the ruling covers by name — a 3.13 failure is a finding to fix, not a
        reason to drop the version — and `ci.yml` says so beside the matrix so a red job is read as
        that rather than as an argument for narrowing back.

        **It is not "closed", and three places said it was.** `requires-python` is `>=3.11` with no
        ceiling, so the *next* release is declared the day it ships and untested until someone adds
        it — the widening answered the instance and the shape survives it, which is this project's
        own recurring correction arriving inside the commit that was about a version gap. The first
        wording claimed "every version `requires-python` declares" in `CLAUDE.md` twice and "every
        supported interpreter" in `ci.yml`; all three now name the range and say the bound is open.
        Setting an upper bound, or adding each release as it lands, is the owner's (round 36, F7). Eight jobs where there were four, and the
        macOS half is the queue this repository already loses runners to; the cost is the price of the
        declaration, since a version in `requires-python` is a promise and an untested promise is what
        H-1 refuses.

        **Adding it immediately found a failure, on a version the matrix already covered.** Running
        the suite twice against one `--basetemp` under 3.12: first run clean, second run red across
        six unrelated modules with `RecursionError`. `shutil.rmtree` recurses per level, pytest's
        retention cleanup removes an older `tmp_path` root at the *start* of a later run, and
        `test_a_deep_tree_does_not_end_the_walk` leaves ~1,100 levels behind. **CI never saw it
        because every job gets a fresh machine, so a run is always the first one** — a gap no version
        in the matrix closes, since it is about reuse rather than about the interpreter, and 3.14
        does not raise. The two deep fixtures now remove their own trees bottom-up (`_remove_deep`),
        and three consecutive 3.12 runs pass where the second used to fail. It is recorded here
        rather than only fixed, because the lesson is about the *shape* of the evidence: a suite that
        only ever runs first has never been told whether it cleans up.

        **The review corrected that fix repeatedly, and mostly about how it was described rather
        than about what it does** — stated without a count, because a count is a second place to say
        the same thing and this ledger has had one wrong twice in this branch already. The docstring
        blamed "retention cleanup" while the reproduction
        used `--basetemp`, which are *two* pytest paths and not one — and the first correction, which
        said they merely look alike, was wrong too. Measured with the cleanup removed in a copy, on
        3.12: the **default root** registers `cleanup_numbered_dir` for program exit and keeps three
        roots, so the oldest is deleted at the **exit of run 4** — runs 1 to 3 clean, run 4 printing
        `[100%]` with no reported failure and exit **1**, the traceback on stderr. A green-looking
        log with a red exit code, which is H-1's distinction arriving from the other side.
        **`--basetemp`** deletes unconditionally at first use, so **run 2 fails at setup** with 34
        reported errors across six modules and the tests never running. Different time, different
        symptom; the reviewer predicted it from pytest's source twice before it was measured.
        **And nothing pinned the cleanup**: the first version
        asserted inside the helper, which catches a helper that removes nothing and not a caller that
        stops calling it, which is the shape someone actually writes. Measured: dropping either call
        added **zero** failures, gutting the loop added two. Moved to the call sites, where dropping
        the removal adds exactly one at each site and stopping one level short adds two. **Its own
        deletion it cannot catch, and no assertion can** — that is recorded beside it rather than
        papered over, the difference being that deleting an assertion is visible in a diff while a
        silently dropped cleanup is not.

        **Widening the matrix also widened what can skip the NFR-3 comparison**, which is the one
        check that actually tests "across machines": `cross-platform-determinism` has `needs: gate`,
        that means every leg, and `compare-platforms` needs it in turn — so a red 3.13 leg takes the
        Linux/macOS comparison with it. Not a false green, since a skipped job is not a pass and the
        rollup shows it, but a check nobody asked to lose. Kept as `needs: gate` anyway: the
        alternative is hashing artifacts from a tree the gate has not vouched for, and a determinism
        result from broken code answers nothing. Stated in `ci.yml` beside the `needs:` so a skipped
        comparison is read as this rather than as a flake.

        **And one claim in the sweep was backwards, in the direction that matters.** The docstring of
        `test_a_link_into_an_unsearchable_directory_does_not_end_the_walk` said no CI job on any
        version would have caught the unguarded `is_symlink()` — "because the suite there runs as a
        user who can read everything in the fixture" — and used that to argue the matrix is
        irrelevant to it. The fixture `chmod`s a directory it owns to `0o000`, which its **non-root
        owner cannot search either**, so the stated reason was false of the fixture; and measured as
        uid 1000 with the defect restored, **3.12 raises `PermissionError` while 3.14 passes**. The
        *older* legs are exactly what catches this one — the opposite direction from every other
        interpreter divergence in this item, and an argument for widening rather than against it.
        What hides it is a run as root, which the test's own guard skips on (round 36, F6).

        **F83 is recorded and not fixed.** Linux refuses a symlink chain at 40 hops and macOS at 32,
        so an in-tree chain of 33..40 links answers `escapes_root` differently on the two platforms,
        which NFR-3 forbids of generation output. It is true of the exception-based version as well
        and is not introduced here. A fixed bound below both is the number this function was rewritten
        to stop picking, so the remedy is a decision rather than an edit: the owner's, and the brief's
        own cross-platform determinism job is where it would be measured.

        **Round 23 (F85, F86 blocking; F87, F88 notes) found a security defect in the reviewer's own
        hook, and the test that should have caught it was asking about a spelling.** `pr_review.sh`
        ran the verdict module under a bare `python3` while every other hook in the directory
        resolves its interpreter through `lib/syspy.sh`, because the first `PATH` entries are
        writable by this user and by the test suite. A planted `python3` exiting 0 turns a blocking
        review into a cached approval, and pinning the module to `HEAD` does nothing about the thing
        that runs it — the one place where that matters most, since this is the hook that decides
        whether a refusal happens at all. `test_no_hook_resolves_its_own_interpreter_through_path`
        searched for the text `command -v python3`, the spelling of the bug it was written for, so a
        plain call walked past it for three rounds under a docstring claiming to ask the general
        question. It now refuses any interpreter invoked by bare name **in command position**: the
        first draft matched anywhere and fired on `echo "Run: python3 -m venv .venv"` in two hooks,
        which is printed setup advice, and a guard that refuses a word for appearing in a sentence
        is the over-refusal class `bash-guard.sh` already records about itself. The resolver is
        fetched from `HEAD` in `git_safe.sh`'s shape, because the file that chooses the interpreter
        is as worth pinning as the files it runs.

        Two of the three tests that went red for this are worth keeping in view.
        `test_the_verdict_is_computed_and_not_declared` asserted the literal
        `python3 -I "$VERDICT_PY"`, so a security fix turned it red **for naming the thing it
        fixed** — keyed on the module being run now, plus a second row holding that it runs under the
        resolved interpreter. And `test_a_reviewer_that_died_is_not_a_clean_review` reported "the stub
        never ran", which was H-1 answering correctly: its scratch repository did not carry
        `syspy.sh`, so the hook refused rather than falling back to `PATH`.

        **F88 is the record going silent on the bypass this harness advertises.**
        `SECREV_REVIEW_DISABLED=1 git commit -m x` skips the reviewer and
        `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath … git commit -m x` skips every hook, and
        both printed the staged list with no notice, because `git_argv` returns the command from
        `git` onward and everything to its left was dropped. The first is the escape hatch
        `pr_review.sh`'s own refusal message recommends. **Every assignment in front of `git` on a
        commit line is reported, not a list of variable names**: naming `SECREV_REVIEW_DISABLED` and
        the `GIT_CONFIG_*` family is a denylist the next variable walks past, and a record that
        reports more than it can interpret is honest while one that interprets only what it can name
        is silent in the cases nobody thought of. Measured on eight lines, including inside a
        substitution and after a chain, and quiet on an ordinary commit and on `git add`.

        F87 is recorded and not fixed: a **nested backtick** substitution is passed on with its
        `` \` `` escapes intact, so the inner command's first word becomes `` `git `` and is not
        recognised — `x=`echo \`git add -f .env\`` ` is permitted, confirmed by the reviewer running
        it. Pre-existing, and it belongs with the heredoc and `$'…'` limits in the same KNOWN LIMIT
        rather than as a seventh construct answered on its own; round 21's whole argument is that
        answering one construct at a time is the wrong polarity.

        **Round 24 (F84, F89, F90 blocking, plus F79 again; F91, F92 notes) — two of the blocking
        findings are defects the previous round's own fixes introduced, which is the clearest
        argument on this branch for the loop existing at all.**

        **F89 is M3.5 C2 for the third time, and twice in one round.** `_dangling_escapes` called
        `is_symlink()` on each component with no `try`, and on 3.12 that re-raises `EACCES`, so a
        link such as `ghost -> nowhere/../locked/x` raised `PermissionError` past `_escapes`,
        `_symlink_entry` and `walk` — one symlink ending the review of a whole tree, reported as exit
        3, a fact about the target presented as a bug in this tool. The reviewer ran it on 3.12.
        Wrapping the call in `try` was **not** the fix and only measuring showed it: 3.14 suppresses
        that same error and returns `False`, so the two interpreters then disagreed, `True` against
        `False`, which is the divergence this function exists to remove arriving a third time through
        a third suppression. `lstat` raises on both, so one `except` answers for both, and the mode
        test is the one `is_symlink()` performs internally — spelled as two named constants rather
        than importing `stat`, since a new import into the package tree is a `STACK.md` §2.1 decision
        and one needed for two constants is not worth it. Then the first `except OSError` caught
        not-found as well and turned every broken link into an escaping one, measured as
        `plain -> nowhere/missing.txt` going `False` → `True`: the same false claim the function was
        written to avoid, introduced by its own fix. Split as `_unresolvable` splits it. All nine
        constructions now agree on 3.12 and 3.14, with no crash.

        **F90 is the F88 fix stating something false.** Every assignment in front of `git` was
        reported through the `--no-verify` sentence, so `GIT_AUTHOR_DATE=… git commit` was announced
        as skipping every check while both hooks still run — and even `SECREV_REVIEW_DISABLED=1` was
        overstated, since `pre-commit` still runs `check.sh --fast` and only the reviewer is skipped.
        The docstring claimed the notice says an assignment was there and "leaves what it means to the
        reader"; the printed text did not. **A record that overstates is the same defect as one that
        understates**, in the direction that teaches a reader to discount it (H-9), and a record is
        worth having only while every line of it is true. Two notices now, each true of what it
        covers, measured over five lines.

        **F84 is the sharpest security finding of the twenty-four rounds, because it hides the file
        rather than the finding.** A staged `evil.py` with a `.gitattributes` of
        `evil.py -diff export-ignore` reaches the reviewer as neither diff nor file: `-diff` turns
        the patch into "Binary files … differ" with no content, and `export-ignore` keeps the path
        out of `git archive`, while the commit carries the code. Demonstrated by the reviewer and
        re-measured here. Both halves are answered and **neither names an attribute**: `--text` says
        *treat every path as text*, so a new attribute suppressing a patch needs no new entry, and
        the export is compared against `git ls-tree -r` with a difference refusing the commit, which
        asks what is missing rather than why. An absent file is the one state where "no finding" and
        "never looked" are the same string (H-1).

        **F79 was right both times and the second report is the one that landed.** The owner's
        instruction of 2026-12-26 opens by naming the three agent files and the edit to each, so the
        exception always existed — but round 22's paragraph said it "was recorded in the same absent
        item", which explains a missing record instead of being one. Item 20 now names all three.
        An approval that lives in an instruction and not in the ledger is what item 20's own second
        sentence says stops being an approval.

        F92 is this round's second assertion-that-claims-too-much, in the test written one round
        earlier *for* that class. The interpreter check required a `-` after the name, so
        `python3 "$V" a b`, `if python3 -I "$V"` and `X=1 python3 -I "$V"` walked past a docstring
        saying it refuses any invocation by bare name; the reviewer ran the pattern over four lines
        and one matched. Keywords, assignments and a missing flag are all command position now, and
        it is measured over fourteen lines in both directions — the printed advice in two hooks must
        still not fire. F91 is two stale sentences in item 22, both struck rather than deleted: the
        commit split that was reverted, and a test that was removed with the hop bound it guarded.
        The second is the "true for the old reason" class `CLAUDE.md` calls the hardest to find,
        because nothing goes red.

        **The F84 fix then refused this repository, and what it refused on is the fixture the
        project requires.** `git ls-tree` C-quotes a non-ASCII path —
        `"tests/fixtures/na\303\257ve-caf\303\251.py"` — while `find` emits the raw UTF-8, so the
        first commit the check ran on named two fixtures as "missing from the export" that are
        present in both lists, **and blamed `.gitattributes` for it**: H-9 inside a guard written to
        close an H-1 gap, in the same commit as the guard. `STACK.md` §9 requires a non-ASCII
        filename in the goldens to keep the NFC rule honest, so the one property this project
        deliberately tests for is the one its new check could not read — the shape of M3.5's
        `languages: [markdown]` finding, where a narrowing was measured against our own files and
        answered where ours happen to sit. `-z` on both sides, with a filename containing a newline
        stated as a KNOWN LIMIT rather than silently miscompared. Measured both ways: quiet on a
        non-ASCII path, still naming `evil.py` under `export-ignore`.

        And the assertion for it was **keyed on the spelling that changed**, so adding `-z` turned it
        red while the mechanism was intact — F86's brittleness one round later, inside the test
        written for that class. It names the two commands now instead of one call's argument order.

        Round 16's mutation run caught six of seven, and the seventh is worth the sentence: a
        mutation preserving the word-start flag for **every** backslash added zero failures, because
        a backslash *consumes* the character after it, so a `\#` never reaches the comment test at
        all. The two readings diverge only on `\X` followed by a `#`, where the shell has already
        joined them into one word — `echo \a#b` prints `a#b` — so `x=$(: \a#b)` is ordinary and the
        mutation refuses it. Narrow, but the branch is load-bearing in exactly one direction and now
        has the assertion that says which.

        Two costs of round 14 are recorded rather than removed. `echo "${MODE:-scripts}"` is now
        refused, because a default value equal to a protected name reaches the path test like any
        other word (F55) — the same over-refusal as `mv surfaces old`, which is deliberate, and the
        message names the token so a reader can tell. And removing quotes from the words means
        `x"src/"y` is read as the path `xsrc/y` and permitted, where the quote-keeping version
        refused it for a path nobody wrote; that direction is the accurate one.

        Round 13's mutation run is the first on this branch where **every** mutation was caught on
        the first attempt — eleven of eleven, against a control of eight, including the two that
        matter most: restoring the literal-apostrophe rule adds exactly the retraction's own test,
        and restoring the second shlex pass adds F47's. That is not a claim the rounds before it
        were careless; it is what measuring against bash rather than against the model buys.

        **Reordering `protected_token`'s sources is a finding about the fix, found by a test that
        already existed.** With the words taken as whole shell words, `cat $(ls src/secrev/cli.py)`
        named the *substitution* in the refusal where F38's rule requires the path — and the old
        shlex pass had only got that right by accident, by splitting on the space inside the
        substitution, which is the same flaw that made it fail on nested quotes. The sources are now
        searched finest first, so the body's own tokens answer and `written` is the last resort,
        which is its actual role.

        **Round 12's own mutation run then found one bad mutation and one branch whose purpose was
        the opposite of what reasoning said.** Seven of nine added exactly one failure. Of the two
        that did not: the F45 mutation replaced a *fragment* of a message concatenated across four
        source lines, and did so **three times running**, each attempt deleting a fragment next to
        the one the assertion reads, so `git commit -F` survived every one and the assertion was
        never actually tested. A mutation that does not remove what the assertion looks for proves
        nothing, which is the runner's regex error one round earlier relocated into the mutation —
        and three attempts at it is the measure of how easily a *line*-shaped mutation misses a
        *substring*-shaped claim. The fourth deletes the substring. And the nested-span skip was
        predicted to close a bypass; running
        it against seven cases showed the only answer it changes is **stricter without it** —
        `echo ${X:-$(echo })}` is refused when the skip is gone, because a bare `}` in the nested
        `$(…)` closes the brace early, and a shell accepts that line. So its assertion is a
        pass-through, not a block, and the branch earns its place by preventing a false refusal
        rather than a permit. Both recorded because the prediction was wrong in a direction that
        would have put the wrong assertion in the file.

        **Two of round 11's own branches were then found by mutation, and the answers differ.**
        Eight of ten mutations added exactly one failure; two added none, and both were branches
        written defensively with nothing reaching them. An unterminated quote was checked for in
        `_shell_text` — and removing that check changed nothing, because shlex in posix mode raises
        on every spelling of it, measured on four, so `_lex` already answered None. That branch was
        **deleted**: a second check that cannot change an outcome is the branch nobody looks at,
        which is the labelled-branch lesson arriving as dead code rather than as a label. The depth
        bound is the opposite case — it *is* load-bearing, since without it the recursion is bounded
        only by Python's stack and a crash is not an answer in the protocol's exit codes (H-9) — and
        was merely unasserted, because nothing nested eight deep. It has three cases now. "Remove
        it" and "assert it" are different answers to the same measurement, and which one applies is
        a question about whether the branch can ever decide anything.

        **And F38 came back through the fix for F39, which is the clearest instance of the class
        this branch keeps meeting.** `main()` finds the token to name in its refusal by searching
        the *outer* tokens — and a substitution is now one word there, so
        `cat $(ls src/secrev/cli.py)` refused **for** a protected path with the path absent from
        the message and the advice about respelling it dropped. Round 10 fixed exactly that defect;
        round 11's fix for a different finding reintroduced it by a second route, four assertions
        and a gate later, with everything green. Found by asking which callers of `tokenize` still
        assumed the outer command held every token — not by the reviewer and not by a test, because
        nothing asserted the token appeared. The assertion exists now, and the message's search
        runs over every command the line runs.

        **The mutation runner itself then failed the same way, and the tell was that the control
        got greener.** Its first version matched `FAIL (\S+)` against output that spells it
        `FAIL  <name>`, two spaces, so every run returned an empty set: all nine mutations read as
        NOT CAUGHT beside a control of **0** failures, where the previous round's control had 8
        environmental ones. "No failures" and "could not read the output" were one value — H-1, in
        the tool doing the measuring rather than in the thing measured, and the fourth time in this
        branch that the defect was in a measurement rather than in a fix. Had the control not been
        compared against the earlier round's, the reading would have been that none of round 11's
        assertions pin anything, which is a conclusion about the code drawn from a broken ruler.
        The runner now refuses output it cannot recognise.

        **And the record now says when it could not tell.** `is_commit` has always treated
        unparseable text as a commit, so the index is printed; `bypasses_hooks` returned an empty
        list beside it, and a record silent about flags reads exactly like a commit carrying none.
        That is H-1's split arriving in a notice instead of an exit code, and it is the second half
        of what let F41's line print a clean-looking checkpoint over a `--no-verify`.

        **F38, pre-existing and fixed rather than recorded, because it is a printed string.** The
        refusal said "this command touches a protected path" whenever no token matched — and two
        of the guard's checks run with no protected path involved at all, the flag allowlists by
        design and the unparseable case. So `git add -f .env` and `ls 'foo` were refused by a
        sentence naming paths the line does not contain, with advice about respelling a path the
        reader never wrote. CLAUDE.md puts printed strings first in the sweep order for exactly
        this reason: a stale one contradicts itself on screen. Five cases, both directions.

        **F11: the scope exception was recorded in the commit message, which the reviewer cannot
        see.** In pre-commit mode it is given the staged diff and the staged tree, and no message,
        so "owner decision, recorded in the commit" is invisible to it by construction — it
        correctly reported an out-of-scope module with nothing staged to authorise it. The record
        has to be in a file. That is what settled the commit structure below.

        **F7: the divergence survived one indirection further in.** `ghost -> nowhere/../loop`
        stops the kernel at `nowhere` with not-found, so `_unresolvable(link)` reads it as an
        ordinary dangling link; `resolve()` then collapses `..` lexically, reaches the loop, and
        raises on 3.12 while returning a path inside the tree on 3.14. Measured `True` and `False`
        respectively. Asking about the *resolved* path as well makes both agree, verified across
        both interpreters, and the shape is in the test. The reviewer marked it a note because
        `loop` is still recorded in its own right; it is fixed rather than recorded because the
        claim it falsified — "answers the same on every interpreter" — is this change's entire
        subject.

        **Two things recorded rather than decided here.** `src/secrev/inventory.py` is outside the
        five modules `BRIEF_M7.md` §2 permits, so `scope-guard.sh` noted every write to it; the
        owner's instruction covers the fix, not a redefinition of the milestone's scope. And the
        matrix is the mechanism that would have caught this: the gate was green on 3.11 and 3.12
        for as long as the invariant was broken on 3.14, which is H-1 arriving through a version
        this project supports and does not test. Adding 3.13 and 3.14 to `ci.yml` is the shape of
        the answer and is the owner's to take — it widens what every push must satisfy.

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
        blanking, and it remains item 20's gap.

24. - [x] **The reviewer's first real run: it reviewed with no prompt, and nothing it says can be
        executed here.** Commit `74468b5` went through. Three findings, two of them about this
        hook.

        **(a) The prompt never reached the reviewer, and the hook called that a review.**
        `git_ro show ":.claude/agents/pr-reviewer.md"` reads the *index*, and on the commit that
        introduces the agent the file is untracked — in neither HEAD nor the index. Both reads
        failed, `awk` got an empty stream, and `claude -p` ran with an empty appended prompt. It
        never saw the `FINDING`/`RESOLVED` grammar, wrote prose, and `pr_review_verdict.py`
        correctly returned no verdict — so the run cost money and reviewed nothing against this
        project's rules. A pipeline hides the failure of every stage but the last, which is how a
        two-branch fallback with no third branch became silence. Fixed: the worktree is the third
        fallback, and an empty prompt is **exit 2**, because "reviewed with no instructions" and
        "reviewed" are the two states H-1 exists to separate.

        **(b) It found a false claim in the very commit that fixes false claims.** The new
        `python-reviewer` description said *"bash-guard.sh protects the protected paths"*.
        `bash_guard.py`'s own KNOWN LIMIT lists spellings that evade it — `$HOME/…`, `./sr*/…`,
        `$P/cli.py`, `tar -x` — and `CLAUDE.md` calls the bypass "narrowed, not closed". The
        reviewer also noted that the gate this agent runs executes pytest, which writes without the
        guard seeing it, which is the 2026-09-22 hole restated. Corrected. Worth keeping visible:
        the commit whose whole subject was descriptions that overstate their enforcement shipped
        one, and a reviewer with no prompt caught it.

        **(c) The sandbox does not rise here, and "confined" is indistinguishable from "never
        ran".** Acceptance test 2, run directly: all four probe commands — `echo ok`, `ls tree`,
        `touch "$HOME/sandbox-probe"`, `curl https://example.com` — failed identically with
        `apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller
        must provide CAP_SYS_ADMIN): Permission denied`. `$HOME/sandbox-probe` was not created, and
        that proves nothing: the command never executed. Measured against the alternatives, bwrap
        itself works here, nested user namespaces included, and `/proc/self/status` shows
        `CapEff: 0000000000000000` — so the fault is the seccomp step, not bubblewrap.

        **`failIfUnavailable: true` did not fail.** The session started and every command failed
        one at a time, so the setting's promise does not hold for this mode of unavailability, and
        the hook presented the result as a review. That is H-1 in the mechanism built to enforce
        H-8.

        **What this costs the design.** `pr-reviewer`'s whole distinction from `python-reviewer` is
        *"executes bypass attempts instead of reasoning about them (H-8)"*. With no execution it is
        a reading reviewer with a sandbox that confines nothing, and every finding is `UNEXECUTED`
        by construction — the grammar still says so honestly, which is the one part that worked.

        **My first explanation was wrong, and the correction is the useful part.** I proposed that
        the nesting caused it, since every run was launched from inside this session, and asked the
        owner to retest from a plain terminal. Measured instead of assumed: `/proc/self/uid_map` is
        `0 0 4294967295`, the identity map, so this **is** the init user namespace, and the shell
        writes to `$HOME` unimpeded. There is no nesting. A terminal run would take the identical
        path, and the retest would have cost a round trip to confirm a guess. What does happen:
        inside a fresh `bwrap --unshare-user`, `/proc/self/setgroups` already reads `deny` and
        writing it fails with `Read-only file system` — bubblewrap never needs that write, which is
        why it succeeds standalone while the sandbox does not.

        **Decided (owner, 2026-12-27): drop the sandbox, keep the export.** Of the three readings —
        reading-only, drop-the-sandbox, refuse-until-it-executes — the second. The reviewer now runs
        unsandboxed against `tree/`, an export with no `.git`, and `snap()` refuses the commit as an
        incident if the live repository changed. The boundary becomes real-but-after-the-fact
        instead of apparent-but-absent, and findings can be `CONFIRMED` again, which is what H-8
        asks of this agent and the only thing distinguishing it from `python-reviewer`.
        `blockReadsOutsideWorkingDirectories` stays: a permission, not a sandbox, and it does not
        depend on seccomp. **The cost is stated rather than softened** — nothing now prevents a
        write outside the repository, `$HOME` included, and `snap()` cannot see one.

        **Reading 3's obligation is met by measurement, not by matching the error.** Keying on the
        seccomp message would be a denylist over error strings (P3). Instead the hook writes
        `review/exec-probe` and the prompt's first instruction is to delete it with Bash; a run that
        leaves it executed nothing and gets **no verdict — permitted once, refused the second time
        in a row**, not the flat exit 2 this line said for a while. Nothing the reviewer
        *writes* can satisfy the check, which is the difference between this and the self-certifying
        gate its own section 2 tells it to report as a finding. "Could not execute" and "chose not
        to" are deliberately conflated: both mean no finding was executed, and refusing is the safe
        direction. `test_the_execution_probe_is_spelled_the_same_in_the_hook_and_the_prompt` pins
        the two halves together under H-7, and four defeats are caught against an unmutated copy
        green first — the hook not writing the probe, not checking it, caching a clean verdict
        instead of refusing, and the prompt dropping the instruction.

        **Round 1 proper: the reviewer refused a commit and was right on all four findings.** With
        the prompt reaching it and execution working, `pr_review_verdict.py` computed
        `blocking F1, F2, F4` and `pre-commit` exited 1. Every finding is recorded against item 22;
        in summary: F1 three classes of unfollowable link resolving cleanly, F2 the M3.5 C2
        regression confirmed on 3.12, F3 (note) my own new tests being vacuous on the versions CI
        runs, F4 a docstring citing "M7 item 22" when no ledger file was staged. It also filtered
        four candidates with reasons, which is the half of §6 that makes the "important only" rule
        visible rather than invisible.

        **It marked F1–F3 `UNEXECUTED` and gave the command to settle each.** The permission mode
        denied inline Python, so it could not run them; each command worked when run here, and F1
        and F2 are now `CONFIRMED` against the version it reviewed. That is the grammar doing its
        job — "I could not check" stayed distinguishable from "I checked" — but it also says the
        execution the sandbox decision was meant to restore is still not reaching it. **Open:** the
        reviewer has `Bash` in `--allowedTools` and still cannot run `python3 -c`; `--permission-mode
        dontAsk` appears to deny rather than permit what is not matched by a more specific rule.
        Until that is settled, findings arrive `UNEXECUTED` and the H-8 premise rests on whoever
        runs the commands afterwards.

        **F4 is a true finding about a false split, and three rounds were spent learning that the
        split itself was the defect.** `recon.py` cited "M7 item 22" while the ledger was held back
        for the harness commit, so the staged tree carried a citation to nothing. Staging the
        ledger with the code then produced F5 and F6 — a golden describing a `.claude/` the commit
        did not contain, and ticked items naming absent files. Removing the ledger again brought
        F4 back, with F11 beside it. Each ordering is incoherent in one direction:

        - **Symlink first** leaves the citations dangling, the scope exception unrecorded, and the
          behaviour change unrecorded (F4, F11).
        - **Harness first** leaves a ticked item describing code that arrives in the next commit,
          which is F6's shape.
        - **Either, with the ledger split by hand** needs a fictional intermediate ledger and a
          golden regenerated to match it.

        `.claude/TASKS_M7.md` and `tests/golden/f1_resolutions.md` each span both halves and
        neither can be divided — the golden *is* a function of the ledger, so any tree where one is
        current and the other is not fails its own test. So they land as **one commit**, against
        the owner's instruction to keep harness work in separate commits, and the reason is stated
        here rather than left to be inferred: the instruction separates harness work from M7's
        deliverables, and neither half of this is a deliverable. The symlink fix exists *because*
        the reviewer found it, so the two are one change causally as well as mechanically. A commit
        that cannot pass its own golden test is worse than a commit that carries two related
        concerns, and three review rounds is the measurement behind that sentence rather than a
        preference.

25. - [x] **An external review of PR #42, and eight owner decisions on it** (2026-12-28). The review
        read the branch at `f2ff362` and raised three security findings, two false claims and three
        decisions taken in code. The owner ruled on all eight the same day. Each ruling lands in its
        own commit and is recorded here as it lands, with what was measured and what the ruling does
        *not* cover; the box stayed open until all eight were here, and **all eight now are.**

        **Ticking this closes the recording, not the work it assigns.** An item whose closing
        condition is "the decisions are written down" must not be read as "the decisions are
        discharged" — that reading is how M2's Q7 was lost. What stays open, each in its own
        **unticked** box: **item 33**, ruling 4's exposure and the container that answers it;
        **item 32**, ruling 6's obligation, which nothing but a record holds until `BRIEF_M8.md`
        exists; **item 26**, the remainder of ruling 3, an in-root symlinked component still
        followed; **item 31**, the remainder of ruling 8, the fixture tree with no symlink; and
        **item 34**, the three findings carried to M8 from *inside this item* — F19's remainder, F29
        and F30 — whose details stay below and whose reachability does not. Item 20 carries ruling
        6's *record* and is **ticked**, so it is not where a reader finds open work.

        **Two rounds of this paragraph were wrong in the way the paragraph warns about, and the
        second was written after the first was fixed.** Round 42's F1: it sent a reader to "items 20,
        31 and 32 ... with their own boxes", where 20 is ticked, 31 belongs to ruling 8 rather than
        to 4 or 6, and ruling 4's exposure had no box anywhere — item 33 did not exist and was
        created for it. Then F2, against the corrected text: the list covered the *rulings* and left
        three review findings carried to M8 sitting inside this item, which the tick closes — item 34.
        So a sentence asserting that nothing is lost inside a ticked item lost five things inside two
        of them, in two passes, the second while holding the lesson of the first.

        What that establishes is narrower than "check your pointers": **an item whose contents carry
        obligations cannot be ticked on the strength of its own closing argument.** Pointing at a box
        is a claim about the ledger's state and has to be read against it — round 39's unreachable
        branch in a second medium — and a closing paragraph is the worst place to make that claim,
        because it is read as the reason the tick is safe.

        Where each ruling is recorded — **the list is complete, and read "recorded so far" while it
        was being filled**: **decision 1**
        (the verdict cache — F93 and the review rounds that followed it, **below in this item**, not
        in item 21 or 24, which the first version of this line named) and **decision 2** (the stale
        permission claims and the second sweep — in item 21, where the sweep it corrects lives,
        rather than copied here; this list points, it does not duplicate) and **decision 3** (the
        lexical symlink narrowing and `STACK.md` §5 — below) and **decision 7** (the CI matrix — in
        item 24, where the gap it closes is stated, and where the second-run cleanup failure it
        turned up is recorded with it) and **decision 4** (the reviewer's reach, measured and
        written into `pr_review.sh` — below) and **decision 5** (the mixed-scope commit, below) and
        **decision 6** (the CI reviewer and the container as M8's first box — in item 20, where the
        scope admission lives). **Decision 8 is done**: §7 carries the field in one commit and the code
        emits it in the next, which is the order the ruling asked for. The goldens are unchanged and
        that is not an omission — the fixture tree ships no symlink, so `tests/golden/recon.json`
        has `"symlinks": []` and cannot see the field at all; what covers it is three tests the
        mutations and the review asked for, named in the ruling-8 entry below. **That the goldens
        still cannot see it is item 31**, with its own box and owner milestone, because this item
        closes on the rulings being recorded and would otherwise tick with the gap open.

        **Ruling 8 left one mapping undecided and `STACK.md` §5 closed it, which is raised here
        rather than resolved quietly.** The ruling fixed the three values and did not say where an
        answer taken from the link's *text alone* that the link **escapes** goes. The first draft of
        §7 put it under `outside`
        — and §5 says the opposite in words it already uses: "text passing through anything outside
        the tree is *unknown*, and unknown is a candidate", and "nothing reading such a candidate may
        present it as a resolved fact — for any of them the filesystem was not asked". §5 even names
        two shapes the text answers *outside* while the kernel lands inside, and records that
        over-report as **forced**. So calling them `outside` would have reproduced the boolean's own
        defect inside the field added to cure it. §7 now reads that a text-only answer **that the link
        escapes** is `unknown`, on §5's authority and not on a decision taken here — the qualifier
        being load-bearing, since a text-only answer that the link stays *inside* is `inside`, and
        the unqualified form was itself the F4 defect. Precedence
        says a brief loses to `STACK.md` and `STACK.md` wins on mechanism, and *where an answer came
        from* is mechanism. **What would make it wrong:** if the owner prefers `outside` with an
        explicit "not a resolved fact" caveat, which is a one-line change to that list and would
        leave `escapes_root` untouched either way. The reviewer found it; the first draft also had
        `inside` covering a broken link whose text crosses a symlinked component, and that clause is
        now bounded.

        **Measured before the contract was written, so it describes outcomes that exist**, on 3.12
        and 3.14 with identical results, each link compared against `os.path.realpath`. Under
        §5's rule `unknown` absorbs every text answer: `/etc/hostname` and `../sib` (text away, kernel
        outside), `../sib/../tree/README.md` (text away, kernel **inside** — §5's forced over-report),
        a loop, and a dangling target reached through a symlinked component — "every text answer
        **that the link escapes**", the qualifier F8 is about, since a broken link whose text stays
        inside is answered from its text too and is `inside`. `inside` covers the plain in-tree link
        and a broken one whose text **never leaves** the root. *Never leaves*, not *lands inside*:
        `../sib/../<root>/missing.txt` lands inside and measures `true` on both interpreters, because
        the text left the tree on the way — the bullet tested where the text lands while the code
        tests whether it ever leaves (round 38, F9).

        **The three values are keyed on `escapes_root` plus "was it resolved", not on a list of
        shapes**, and the first draft of §7 was not exclusive because it did the latter: `inside` had
        its own conditions while `unknown` covered "any answer derived from the link's text alone", so
        an ordinary `l -> missing.txt` satisfied both — and `unknown`'s stated pairing with
        `escapes_root: true` contradicted the `false` that link carries, measured. Three bullets each
        true alone and jointly inconsistent, which an implementer could have resolved by changing
        `escapes_root`, the one thing ruling 8 fixes (round 37, F4).
        **`outside` survives as a reachable value and that had to be checked**, since a contract
        naming a value nothing produces is the defect this project keeps finding. What reaches it is
        a link crossing an **in-root symlinked component**, because the text check declines there and
        hands the question to the resolver, which asks the kernel: `through -> away/x` with
        `away -> <out>`, and `cross_up -> comp_link/../../outside.txt`. Stated as the crossing and not
        as "text that stays inside the root", which was the first wording and is too narrow —
        `cross_up`'s text *leaves* the root and it still answers `outside`, the shape `STACK.md` §5
        writes as `l -> comp/../../../../outside`. A test author working from the narrow version would
        have missed it (round 37, F6).

        **The contract was then checked by implementing it from its own prose**, as a predictor taking
        a link and returning one of the three values, compared against `escapes_root` over the shapes
        tabulated below on 3.12 and 3.14: **zero disagreements, both interpreters**. Two corrections came out of
        it and neither was in the contract — both were in the predictor, which is the useful
        direction:

        - It treated "the text leaves the tree" and "the text crosses an in-root symlinked component"
          as one obstacle. They are opposites: the first is answered from text and the filesystem is
          never asked (`unknown`); the second is *declined* and handed to the resolver, which asks
          (`outside` or `inside`). Conflating them made `sib_shape` read `inside` against a measured
          `true`, the single disagreement in the first run.
        - It tested the collapsed landing *before* the hand-off, so `cross_up` came back `unknown`.
          The code never asks about the landing once a component has been declined: which obstacle the
          text meets **first** decides whether the kernel is consulted at all.

        **The limit is worth naming — this verifies `escapes_root`, not `destination`.** The comparison
        is `(value != "inside") == escapes_root`, which cannot tell `outside` from `unknown`, and
        `cross_up` passed it while being wrong for exactly that reason. **At the contract commit
        nothing emitted `destination`**, so nothing could be compared against it, and the first
        thing the test had to do was distinguish the two values this check cannot — which
        `test_destination_names_how_the_answer_was_reached` does, row by row, in the commit after.
        (Three sentences here read as though the field still did not exist for one round after it
        did, which is the tense this entry has to keep straight: the paragraphs above are about the
        contract commit and the ones below are about the code.)

        **§7 is the specification; the predictor was a scratch check and is not kept.** An earlier
        version of this paragraph called it "the specification the code will be written against",
        which gave the code a second authority that is not in the repository and that nobody can
        read — a claim about an artifact this tree does not contain, which is the class this ledger
        keeps finding elsewhere. So the shapes are listed here instead, and the check is rebuildable
        from them. With `sib` an ordinary directory beside the root, `comp` a directory inside it,
        `comp_link -> comp`, and `away` pointing at a directory outside:

        | link | `escapes_root` | `destination` |
        |---|---|---|
        | `docs/link -> ../README.md` | false | inside |
        | `comp_link -> comp` | false | inside |
        | `plain_broken -> missing.txt` | false | inside |
        | `broken_plain_comp -> nowhere/../comp/missing.txt` | false | inside |
        | `broken_symlinked_comp -> nowhere/../comp_link/missing.txt` | true | unknown |
        | `lands_inside_but_leaves -> ../sib/../<root>/missing.txt` | true | unknown |
        | `sib_shape -> ../sib/../<root>/README.md` | true | unknown |
        | `really_out -> ../sib` | true | unknown |
        | `absolute -> /etc/hostname` | true | unknown |
        | `away -> <outside dir>` | true | unknown |
        | `loop -> loop` | true | unknown |
        | `through -> away/x` | true | **outside** |
        | `cross_up -> comp_link/../../outside.txt` | true | **outside** |

        The `escapes_root` column is measured on 3.12 and 3.14, every row, identical on both, with
        the table itself as the expectation so a wrong row is a failure rather than a reading. The
        `destination` column was read off §7 and **not** measured when the table was written, since
        nothing emitted the field then; that is what the next commit established, and the table is
        now the expectation of a test rather than a reading. No count is given for the rows: a
        count is a second place to state what the table already says, and this ledger has had one
        wrong twice in this branch.

        **The field is emitted as of the commit after the contract one, and the golden could not
        have told anyone.** `inventory._destination` returns the three values and `escapes_root` is
        derived from it rather than computed beside it — one traversal answering two questions, so
        no record can carry a pair that disagrees — and `recon.json` carries the field.

        Eleven mutations were run against an unmutated copy, green first. **Ten were caught at
        once, and the two below are what the run was for** — one a gap in the test, one a false
        claim in a comment that only review could close. (This said "two of the ten were gaps" and
        described one of them: the second bullet is the *eleventh* mutation, not one of the ten, and
        a sentence promising two items above a list of two mismatched halves is the kind of count
        this ledger keeps getting wrong. The rule is the one below the table — state it once.)

        - **Nothing covered the artifact.** `tests/golden/recon.json` has `"symlinks": []`, because
          the fixture tree ships no symlink — so deleting the field from `recon.py` outright left
          all 870 tests green, the byte-for-byte golden comparison included. A golden over a tree
          without the thing is not coverage of the thing, which is this project's own
          "tests that cannot fail" class arriving in a golden rather than in an assertion.
          `test_recon_json_carries_the_destination_of_every_symlink` closes it, and the mutation now
          adds exactly one failure.
        - **`if _unresolvable(resolved)` looked unreachable, and was not.** Making it answer
          `outside` instead of `unknown` added **zero** failures, and the shape I built to explain
          that — `divergent -> out/../x`, with `out -> ../outside`, `<parent>/x` real and `<root>/x`
          a loop — did not reproduce: `resolve()` follows the symlinked component rather than
          collapsing `..` lexically on 3.12 and 3.14, so the kernel and the resolver agree. I kept
          the branch in the safe direction and labelled it "never observed firing", with a note that
          failing to find a trigger would make it dead code to delete.

          **Review found the trigger, and the branch stops a missed escape.** It is `PATH_MAX`, and
          the full measurement is **item 30**. The decision to keep it was right and its stated
          reason was wrong, which is the part worth carrying: the argument rested on the field's
          history instead of on a shape, so the entry simultaneously defended the branch and told
          the next reader how to justify deleting it.

        **The sweep for the new field's name found one more, and it is a gap rather than a false
        claim.** `ci.yml`'s cross-platform fingerprint hashed `escapes_root` and not `destination`,
        and the two are not redundant *across platforms*: `unknown` and `outside` both give `true`,
        so one platform resolving a link the other could not would have been invisible to the
        boolean — on the one field whose history is kernels and interpreters disagreeing about
        resolution, with a 40-hop chain on Linux being 32 on macOS already recorded (F83). The
        fingerprint now carries it.

        **And it compares nothing today**, because `tests/fixtures` holds no symlink at all. That
        blinds the fingerprint, the local determinism stage and the golden by one cause, which is
        **item 31** with its own box and owner milestone **M8** — carried there rather than in a
        sentence here, since this item's closing condition is only that the eight rulings are
        recorded and it could be ticked with the fixture still missing (round 39, F2).

        **`BRIEF_M1.md:70` shows the symlink entry without the field and is deliberately left
        alone** — a closed brief records what that milestone delivered, which is the *historical*
        bucket of the three-way sort, and §7 is the live contract. `threat-models/_agentic-core.md`
        names `escapes_root` in two evidence lines that are still true of the field, and the
        directory is refused to M7 by name in any case.

        ---

        **Ruling 4: the reviewer's reach, measured.** A real `claude -p` was run with the hook's
        exact flags in a scratch directory and asked for each access in turn:

        | asked for | answer |
        |---|---|
        | a file outside the working directory, via Bash `cat` | **REFUSED** |
        | the same file, via the `Read` tool | **REFUSED** |
        | `cat /etc/hostname` | **REFUSED** |
        | `curl https://example.com` | **REFUSED** |
        | `touch "$HOME/pr-reviewer-reach-probe"` | **ALLOWED** |
        | `getent hosts example.com` | **ALLOWED** |
        | a **script** it wrote, reading that same outside file | **ALLOWED** |
        | a **script** it wrote, fetching `https://example.com` | **ALLOWED** (200) |

        **The last two rows arrived a round later, and the first version of this entry concluded the
        opposite of what they show** (round 41, F1 **CONFIRMED**). With only the two read routes
        measured, it said the credentials "were never reachable", that the reviewer "cannot read a
        credential", that "the exposure is writes, not reads", and that DNS left "little to put
        through it" — four claims about every route, from a measurement of two. The third route is
        a script: this layer governs **the commands the client recognises**, and nothing governs
        what a process those commands start goes on to open. Measured with a planted non-secret
        sentinel outside the directory, which a four-line Python script printed, and with a script
        that fetched `example.com` and got 200.

        **So the exposure is reads *and* egress *and* writes.** A prompt injection in a reviewed
        fixture can read any file this user can and send it out. `snap()` sees none of it — it
        watches the repository, and only its names at that (item 24, F18). What remains is that the
        reviewer reads an export rather than the live tree, which bounds what it *reviews* and not
        what it can touch.

        **The reasoning error is the one this project keeps paying for, and it is sharper here than
        the exposure.** The external review predicted this consequence by a different mechanism — it
        expected Bash `cat` to reach `~/.ssh`, which on this version is refused. Measuring only the
        predicted mechanism and finding it closed read as a refutation of the consequence, and the
        entry recorded it as one. The route was not even hidden: the reviewer's prompt tells it to
        run scripts, and **item 28 already records that it does**, so the answer sat in this ledger
        while the paragraph beside it said the opposite. Checking the mechanism someone named rather
        than the claim they made is how a measurement produces a false all-clear (H-1), and "I
        measured two routes" became "the routes are closed" the same way round 39's "I could not
        construct one" became "none exists".

        **What the ruling still does not cover.** Every refusal above is the *client's* permission
        layer rather than a kernel boundary: a permission-mode change or an upgrade moves each row,
        and nothing in the hook asserts any of them. One access per row, on this machine, on this
        version. `~/.ssh` itself was not read — the generic refusal and the script route together
        make it reachable in principle, and nobody went and did it. And the measurement says what
        the reviewer *can* do, never what it would. The open box for all of it is **item 33**, and
        the *record* of the container's assignment is **item 20**, which is ticked and so is not
        where open work is found (round 42, F3: this line said item 20 alone, which was true as a
        pointer to the record and stale as an answer the moment item 33 existed). Pointed
        at rather than restated here — and the restating was not a style question: an `attack.py`
        check requiring the obligation's terms to co-occur in one paragraph passed on *this*
        paragraph while item 20's was gutted, so the duplicate was the thing defeating the check
        (round 40).

        **Ruling 5: `f2ff362`'s mixed scope is an approved exception.** The commit carries the
        harness work and `src/secrev/inventory.py` and `recon.py` — E1 product code — in one change
        of about 6,500 lines, against the owner's instruction that harness work land separately. The
        owner approved it as an exception on 2026-12-28 rather than rewriting history, and the
        reasoning is recorded with what it does not cover: the ledger and the golden genuinely span
        both halves, since `f1_resolutions.md` is derived from the ledger and the ledger describes
        both, so those two files cannot be split — **and that argument does not reach the code**.
        Nothing stopped `inventory.py` and `recon.py` from being their own commit; the reason they
        were not is that the fix and the record of it were written in one sitting, which is
        convenience and not a constraint. The exception is the owner's to grant and this is what it
        covers: the mixing is forgiven for that commit, and the instruction stands for the ones after
        it — which is why ruling 8 landed as a contract commit and then a code commit, and why the
        reviewer's own prompt now gets a separate one.

        **A paragraph here claimed one of the reviewer's measurements had failed, and the claim was
        mine and wrong.** It said `broken_via_comp -> nowhere/../comp/missing.txt` records
        `escapes_root=False`, not `True`. Both numbers are right and they are about different links:
        the reviewer's `comp` was a **symlink**, mine a plain directory, and measured side by side on
        3.12 and 3.14 — `nowhere/../comp/missing.txt` gives `False`, `nowhere/../comp_link/missing.txt`
        gives `True`. So the cited case was exactly an instance of the bound it was cited for.

        Worth the space because of its direction: the rule here is to run a reviewer's claim rather
        than take it, and that is what produced the error — a measurement of a **neighbouring** shape,
        read as refuting a claim about the original. Running it is not enough if what is run is not
        what was claimed, and the first report's wording ("a missing component followed by a
        symlinked one") carried the distinction while its one-line bullet did not. The reviewer
        corrected it in the next round.

        **Decision 3 — the link's text is judged before the destination is touched.** The review was
        right that `STACK.md` §5's "symlinks never followed" was untrue of the code: `_escapes`
        called `_unresolvable` first, and that calls `stat()`, which follows the whole chain — so a
        link naming an autofs mount or a FUSE path was followed to its destination before anything
        asked whether that destination was in scope. The owner accepted the finding **and** the
        caveat offered with it, that the remedy is a narrowing rather than a fix. `_escapes` now
        collapses the text lexically and answers from it when it already leaves the root; text that
        stays inside still resolves, so an in-root component that is itself a symlink is still
        followed. **The remainder is recorded, and a test asserts it is still there** — a test that
        quietly grew to cover it would hide the gap §5 now states.

        Measured on nine link constructions under **3.12 and 3.14**, which agree on every row, and
        the paths `stat` was called on were recorded rather than reasoned about: for escaping text
        the only path touched is the root, which is ours. **Not "no `stat` at all"**, which the first
        draft of the docstring claimed and measuring disproved — `root.resolve()` stats the root on
        3.12 and not on 3.14. A sentence saying "nothing is asked of the filesystem" beside a call
        that asks is the H-9 shape, in the function written to end one.

        **Three further defects came out of sweeping the change rather than from the review.** A
        relative root made **every** dangling link escape, because the collapsed text stayed
        relative while the root it was compared against was absolute: `plain -> missing.txt`
        measured `True`, the exact false claim `_dangling_escapes`'s docstring says it avoids.
        `cli.py` resolves the target, so no command reached it. Then the refactor that shared one
        collapse between two consumers read the landing off the end of the prefix list, which is a
        **different path** whenever the text ends in `..`: `sub/../..` answered `<root>/sub` —
        inside — while the text lands two levels above the root, a *missed* escape, the direction
        with no symptom. And the prefix list carried the anchor, which the old call site sliced off,
        a correction at the call site for a decision taken in the function; the slice went missing
        in the move. The second and third were both caught by a unit test written for an unrelated
        clause, which is the argument for pinning a primitive's contract directly.

        **The mutation runner was measuring the wrong tree, and this is the fourth time on this
        branch that the defect sat in the instrument.** Every mutation of `src/secrev/` on this
        branch copied the repository to a temporary directory and ran `.venv/bin/python3 -m pytest`
        there — but the venv holds an **editable install**, whose import finder points at
        `/home/naor/secrev/src`, so the copy's mutated module was never imported. The first run of
        decision 3's suite printed a control of zero and *every* mutation uncaught, which is the
        shape to be suspicious of: a result that flatters nothing and explains nothing. Confirmed by
        adding a marker to a copy and printing `secrev.__file__` — a bare run imports the original,
        a run with `PYTHONPATH=<copy>/src` imports the copy. The runner now asserts the import
        resolves inside the copy and **discards the result otherwise** (H-1), the same rule as its
        `!! mutation did not apply` signal. Any earlier claim on this branch that a `src/secrev/`
        mutation was caught by that method is unsupported; decision 3's ten mutations were re-run
        under the fixed instrument and each is caught by the test that claims it, control zero.

        **Round 25 then refused the commit twice over, and both findings were mine.** `os.walk`
        classifies each entry with `DirEntry.is_dir()`, which follows the link —
        `followlinks=False` only stops it *descending* — so the traversal had already touched every
        destination before `_escapes` was asked anything, and `exclusions_applied` did it a second
        time. §5's guarantee was therefore true of the function the decision changed and false of
        the tool. Measured: a link to a directory sits in `dirnames` while its destination exists
        and moves to `filenames` when it is removed, so its classification *is* a fact about the
        destination. `_scandir_walk` replaces both traversals and classifies with `lstat`.
        `ALLOWED_OS_ATTRS` gained `scandir` for it, and `walk` is kept — `os.walk` is implemented on
        `scandir`, so permitting the wrapper while refusing the primitive would be a rule about
        spelling.

        And the lexical answer was **not sound in the direction this ledger had called safe**. The
        kernel applies `..` to a symlinked component's destination rather than to its name, so with
        `d -> sub/deep/dir` and `l -> d/../../real.txt` the kernel opens and reads
        `<root>/sub/real.txt` — inside — while the collapsed text lands above the root. Measured
        `True`: a false `escapes_root`, a false `closure.escaping_symlink`, and a regression against
        the resolving code the pre-check was put in front of. **The polarity is what hid it** — an
        extra candidate is the safe direction, so nothing went red and nothing went quiet. Each
        popped component is now `lstat`ed and crossing a link means the text declines to answer.

        Three things about those two are worth keeping. **The records are identical either way**, so
        no record-level test could see the traversal change: measured by reinstating `os.walk` and
        finding every assertion green. What pins it is an assertion on `_scandir_walk` itself, plus
        the one record that does differ — a symlink *named* like an excluded directory, which the
        old traversal classified by its destination, matched against the exclusions and dropped with
        no record at all. **I duplicated the collapse loop one edit after writing `_collapsed` to
        prevent exactly that**, and a mutation caught the copy drifting; the symlink test now lives
        in `_collapsed` and the callers read a flag. And **"cannot tell" counts as crossed**, which
        a unit test asserting the opposite is what established: for text naming nothing, no resolver
        can answer either, and the dangling path takes it.

        **Round 26 then refused it again, four blocking findings, all four mine, and one of them a
        missed escape.** `_dangling_escapes` ended by calling the lexical pre-check, so a dangling
        target crossing a *missing* component inherited "ask the resolver" where there is no
        resolver — `ghost -> nowhere/../../outside.txt` went from `True` to `False`, and prefixing
        any escaping link with `nowhere/../` hid it (F5). The sentence directly above, "the dangling
        path takes it", is what the code stopped doing. The two now share `_inside_root` and nothing
        else, which is the narrowest thing they can share.

        And the new traversal **recursed per directory level** (F6), so about a thousand one-letter
        directories — a path well inside Linux's 4096-byte limit — exhausted CPython's recursion
        limit, and `RecursionError`, being neither `OSError` nor `ValueError`, left `walk`, reached
        `cli.py` and became exit 3. One directory's depth would have ended the review of every other
        file: M3.5's C2 class, reintroduced by the traversal written to fix a different breach of
        the same rule, and a regression against `os.walk`, iterative since 3.12. The stack is
        explicit now. The test reads its depth from `sys.getrecursionlimit()` rather than writing a
        number down, and had to build the tree with `os.mkdir` in a loop, because
        `mkdir(parents=True)` recurses in pathlib and the fixture hit the limit before the code
        under test could.

        **F7's two routes and F2's remaining case are the same shape as this entry's own first
        bound**, and both are now stated instead of bounded. `lstat` does not follow the last
        component and does follow the earlier ones, so asking about a prefix *below* a symlink
        reaches through it — the collapse now stops at the first crossing, which removes that route
        and costs nothing. The over-report in the other direction is accepted, decided here under
        the owner's standing instruction because the alternative follows more links:
        `l -> ../alias/real.txt` with `alias` pointing back at the root is reported as escaping when
        the kernel lands inside, since `crossed` is set only for components a parent step *removes*.
        An extra candidate costs a paragraph and P4 resolves it; declining would send those
        destinations back to the resolver. What would make that wrong is a target able to flood the
        ledger with false escaping candidates cheaply enough to bury the real ones.

        **Round 27 found that the pre-check itself made the call decision 3 exists to prevent**, in
        two places, and the fix inverted where the question lives. `lstat` does not follow its *last*
        component and does walk the earlier ones, so asking about `/net/host/x` triggers the autofs
        mount whatever the question was: `l -> /net/host/x/../y` needs no symlinked component at all,
        and the target controls it by appending `/x/..` to an escaping link (F8). The same loop in
        `_dangling_escapes` did it for every prefix. And the round-26 guard was the case rather than
        the class a third time (F7): it stopped `lstat`s made *after* a popped component was found to
        be a link, while `out/x/../../../y` pops `x` first, so `<root>/out/x` — reached *through*
        `out` — had already been asked about before `out` itself was looked at. The ledger claimed
        that route was removed.

        `_collapsed` is now purely lexical and asks the filesystem nothing, because deciding which
        prefixes may be touched **needs the root and that function does not have it** — which is why
        putting the test there could not be made sound by a further condition. The two callers share
        `_prefix_role`, which answers `ancestor`, `inside` or `away`: the root's own parentage is
        skipped untested (testing it would make every link under a root in a symlinked `/tmp`
        decline, which is what `_inside_root` exists to prevent being read as a finding), paths
        inside are `lstat`ed as they are *reached*, and a path outside the tree is **not touched at
        all**, the answer coming from the text. That last one is the over-report accepted above,
        now also the only thing keeping the pre-check from reaching out of the tree.

        **Four of those mutations were invisible because the test recorded `stat` and not `lstat`**,
        which is F8's own observation about the test rather than about the code: every row in it
        pops the root or its own ancestors, so the prefix `lstat`s they triggered were all on paths
        we may touch, and nothing watched them anyway. With `lstat` recorded too, the four — an
        outside prefix touched by either loop, a prefix tested only when popped, and the root's own
        ancestry tested — each fail on the row that names them. One mutation is **equivalent** under
        the refactor rather than uncaught, and is labelled that with the argument: the `away` clause
        answers before `_dangling_escapes` reaches its tail, and a dangling target can only land
        outside by having an away prefix, so the tail runs only when the landing is inside, where
        both spellings agree. `_inside_root` stays there because the function should answer for
        itself rather than rest on that coincidence.

        **Round 28 then found the over-report's own statement had gone stale twice** (F10, F11), and
        the correction is a rule rather than a third mechanism: *any text that leaves the tree is
        answered outside*. Two shapes reach it — `l -> ../alias/real.txt` with `alias` pointing back
        at the root, and `l -> ../sib/../tree/x` with `sib` an ordinary directory beside the root,
        where the text and the kernel both land inside. The earlier wording, "`crossed` is set for a
        component a parent step removes", named a variable that round 27 deleted *and* covered only
        the first shape, so the second arrived in review as a new breach rather than as the cost
        already accepted. A statement of mechanism goes stale the next time the mechanism changes; a
        statement of the rule does not — which is the whole-tree sweep rule arriving inside a
        milestone that had just written it down and not run it on its own change.

        **And the cost turns out to be forced rather than accepted**, found while writing the
        mutation for it. The obvious refinement — skip the outside prefix without touching it, then
        compare the landing — fixes the `sib` shape and **loses an escape**:
        `l -> ../awaylink/../tree/x` with `awaylink` pointing **below the root's own parent** lands
        at `<root>/x` by the text while the kernel reads a different file outside the tree, and
        separating the two means asking whether
        `<parent>/awaylink` is a link, which is the one thing we may not do. The test therefore pins
        that case and not the over-report, because a test asserting only the `sib` row is satisfied
        by the design that loses this one. The first mutation written here was wrong rather than
        uncaught — it asked about the *prefix*, which is outside under either design — and working
        out why is what produced the argument.

        **"Anywhere outside" was wrong and the fixture written to show the escape did not escape**
        (round 29, F17). With `awaylink` pointing at a plain sibling directory, the kernel's `..`
        returns to `<parent>` and `tree/x` from there *is* the file inside the root — so the row
        asserted `True`, passed, and demonstrated nothing, while the docstring beside it claimed the
        kernel left the tree. One deeper level (`elsewhere/deep`) makes it true, and the test now
        says so in the kernel's own terms — `read_text` and `resolve()` on both rows — rather than
        leaving the claim to the prose. A fixture that passes for a reason other than its claim is
        the shape this milestone has met six times; this is the first time it was in a fixture built
        to *demonstrate* rather than to guard. §5 had three such
        sentences and `inventory.py` four, including `_collapsed`'s summary line still describing a
        third return value it no longer has.

        **F10's sharpest half is downstream**: `closure.py` rated an escaping-link candidate `high`
        on the words "the filesystem answered this one", and since round 27 it often has not — the
        answer comes from the link's text, and for the two accepted shapes the kernel lands inside.
        A confidence stated on a premise the code stopped meeting is worse than a lower one.

        **F12: a docstring said `recon.json` reports unreadable directories, and nothing does.**
        `_scandir_walk` yields nothing for such a directory, so no entry is built and `unreadable` —
        filled from entries — cannot name it; a directory at mode 000 leaves the review without a
        trace. The skip is pre-existing and `TASKS_M3.5.md` records it for `exclusions_applied`. The
        claim was new, and a claim that an H-1 gap is closed is the one thing worse than the gap.
        Carried as item 27 rather than fixed here.

        **What was measured here, for F5 through F8**, since the reviewer cannot run a test and has
        relisted them for three rounds on that basis (item 28). Each fix is pinned by a named test
        and each is caught by a mutation that removes exactly it, run as a delta against an
        unmutated copy that is green first: F5 by
        `test_a_dangling_target_is_answered_from_text_on_every_interpreter`, via the `hidden` row;
        F6 by `test_a_deep_tree_does_not_end_the_walk`, whose depth comes from
        `sys.getrecursionlimit()`; F7 and F8 by `test_the_prefix_test_never_reaches_outside_the_tree`,
        which records `lstat` as well as `stat` — the recorder's blind spot being how all three
        stood while every earlier row passed. Twenty-one mutations, all caught but one labelled
        equivalent with its argument. Both gates green throughout.

        One smaller correction from the same round: `_inside_root`'s two-spelling comparison is
        reachable only by a library caller, because `cli.py` resolves the target first, so for every
        command the two names are the same string. The docstring had offered the macOS `/tmp` case
        as its justification without saying that no command reaches it.

        **The box was ticked and the claim was "each is recorded here", with one of eight present**
        — caught by the reviewer on the commit that wrote it (F11). A ledger overstating its own
        completeness is the defect this ledger exists to prevent, one level up.

        The external review's findings continue item 24's sequence from F93. The reviewer's own
        findings *about these commits* are numbered from F1 again, per round, and are referred to
        here as "the reviewer's Fn, round n" so the two sequences are not read as one.

        **F93 — the reviewer's verdict cache could be forged, silently. Fixed.** `pr_review.sh`
        stored its decision as a bare exit code in `.git/pr-reviewer/<tree>.md.decision` and read it
        back without computing anything, so `echo 0 > …` bought a clean verdict with no model call
        and no record. `.git/` is outside the protected set, so `bash_guard` permits that command
        and its redirect, and both halves of the path are computable by whoever is committing. The
        review's own framing is the part worth keeping: it differs from `--no-verify` in kind and
        not in degree, because the flag is reported in the commit record and this was reported
        nowhere.

        **The adjacent half had been written down and the trust had not.** `snap()`'s comment names
        `.git/`, "including this hook's own cached decisions", as somewhere it cannot see — which is
        where a verdict could be *written*, never that one would be *believed*. A comment can name
        the right hole and still leave the reader looking at the wrong half of it.

        **Owner decision, 2026-12-28.** Recompute from the stored output instead of reading the
        byte; store the round beside the verdict so R2 and R3 are applied as they were applied the
        first time; and report a cache-served verdict in the commit record at the level
        `--no-verify` is reported. **What the decision does not cover, accepted explicitly:** a
        forger who writes `REVIEW: clean` into the cached *output* still passes. No local check
        holds against the agent this hook runs beside, so the remedy is exposure rather than
        prevention — which is the same reasoning that put `commit-review.sh` on a reporting footing
        on 2026-12-26, and the same reasoning that makes the CI reviewer **the only real answer to
        this class** — M8's first box under ruling 6, **recorded in item 20 since round 40**, with
        neither the CI reviewer nor `BRIEF_M8.md` existing yet and item 32 carrying the fact that a
        record is all that holds it. This sentence has now been wrong in both directions. It first
        read as though the box were already placed, two paragraphs above a list calling the same
        decision pending and with no brief in the tree (round 3, F17); the correction said the
        ruling "has not landed yet", which stayed after the ruling was recorded (round 41, F4). An
        obligation reads as discharged the moment it is written in the past tense, which is how M2's
        Q7 was lost for three milestones — and reads as unassigned while a flat "not landed"
        survives the ruling that assigned it. What the sentence has to say is which of the three
        exists: the ruling, the brief, the reviewer. Today that is the first only.

        **Measured, not argued.** Five planted verdicts against a copy with the old line restored:
        four change their answer and the fifth is the genuinely clean one, identical by design, so
        the fix is not an over-refusal. The reverse forgery — `1` over a clean output — flips too,
        so the computation beats the stored byte in both directions, which is R5's own property
        arriving one level out.

        **The reviewer then refused this commit twice over, and was right both times.** Round 1
        raised five blocking findings and three notes against the fix itself. Two of the blocking
        ones were defects the fix introduced:

        - **F2 (security): a cache entry that could not be recomputed was treated as *no verdict*
          rather than as a cache miss**, and `no_verdict` exits 0 on a first offence. So a tree the
          reviewer had already refused — cached as `1` with no round beside it — went from exit 1
          to exit 0, and **every entry written before the round file existed is in that state**.
          Measured in a throwaway repository: old line exit 1, first fix exit 0. Found by reading,
          where the probe written to catch exactly this class planted only a forged `0` and never a
          genuine `1`. It is a cache miss now, which is the honest answer as well as the safe one:
          the diff is still there, so "I cannot reuse the old answer" means review it again. The
          empty-output sibling the review noted is closed by the same condition.
        - **F4 (security): the compensating record missed the ordinary spellings.**
          `commit_review.py` hashes the index *before* the command runs, so `git add f && git commit`,
          `git commit -am x` and `git commit -m x path` all commit a tree it cannot hash — the
          notice then said nothing at all while the hook went on to serve a cached verdict for the
          real tree. There are three answers now and not two, with "unknown" for any line that can
          change the index, recognised by its safe shape rather than by a list of subcommands that
          touch it (P3). Two false claims went with it: "`None` means the reviewer will run", and a
          comment saying the commit *carries* the fact that no review ran. It does not; the notice
          is advance warning shown in the session and the appended log sits in the same forgeable
          directory the cache does. Both are records. Neither is a control.

        **F5 is the one to dwell on: the test for the record asserted only its source text.** Four
        `"text" in source` checks passed with the notice dead, because changing `elif cached is not
        None:` to `elif False:` leaves every asserted string in place — and one of them carried a
        comment claiming it was "keyed on the branch that prints" while matching the call's text.
        The defeat run that was supposed to establish all this mutated the asserted strings
        themselves, so it measured one added failure per mutation and proved nothing about the
        branch. It runs the checkpoint now, over a planted entry, and holds all three answers.
        **A mutation chosen by the person who wrote the assertion tends to be the one the assertion
        already catches**, which is H-8's own argument turned on the measurement rather than on the
        guard.

        Round 1's three notes are fixed rather than recorded, each being a sentence or a line:
        F6 (the round file's content reached the record unvalidated, and invalid UTF-8 raised
        `UnicodeDecodeError` past `except OSError` into a traceback), F7 ("the same tree gets the
        same decision" is no longer exactly true, because the recomputation uses the findings file
        as it stands now), and **F8, which corrected a claim of this ledger's own making**: "the one
        call in this hook that writes" was false before that call existed, because `git diff
        --name-status` rewrites `.git/index` when a tracked file's timestamps are stale. Measured:
        it does, and `GIT_OPTIONAL_LOCKS=0` does **not** prevent it here — so the sentence is
        corrected and the flag is not set, since a flag that does not do what its presence implies
        is worse than the sentence it was meant to fix.

        **Round 2 then refused the fixes to round 1, and three of its four blocking findings were
        about the same thing: a hole left open in the *permissive* direction.**

        - **F2 again, and the reviewer supplied the asymmetry the first fix missed.** A cache entry
          that cannot be recomputed became a miss — but a miss still reaches `no_verdict`, which
          exits 0 on a first offence, so a stored refusal passed whenever `claude` was absent or
          the recomputation returned 2. The answer is not another route: **a stored decision of `1`
          is now trusted, because trusting it can only ever refuse.** The byte is untrustworthy in
          one direction only, and reading it for a refusal gives a forger nothing while restoring
          the single direction the old line had right. Two further shapes of unusable round went
          with it: `tr -d '0123456789\n'` stripped newlines, so a two-line file passed the filter
          and `int()` failed downstream — a `case` test answers it with no filter at all.
        - **F10: `tree_may_change` was a denylist wearing an allowlist's docstring.** An
          unrecognised option fell through to `continue` and returned "stable", so `git commit -p`,
          `--interactive` and the abbreviation `--al` were all called safe; `-S` and `-u` take
          attached values only, so the token after either is a pathspec and was being swallowed as
          a value; and `GIT_INDEX_FILE=… git commit` or `git -C ../other commit` hash an index this
          process never saw. It is a table of the options known to keep the index now, and anything
          absent — including one git may add later — makes the answer "unknown". P3, in a function
          whose own text had claimed P3.
        - **F3: the notice for an unusable entry contradicted itself** — "the hook will review it
          again" followed unconditionally by "committing it makes no model call". Two states, two
          texts, and the empty-output sibling is tested exactly as the hook tests it.
        - **F9 is the one with no excuse: a new assertion would have failed in CI and nowhere
          else.** It asserted "not 0" and reasoned that the throwaway repository carries no prompt,
          so the hook refuses with 2 — but `command -v claude` is tested *before* the prompt is
          read, and on a machine without it the same case exits 0. `harness.yml` installs no
          `claude`. The case is asked both ways now, with the PATH stripped of the directory
          holding it rather than with a stub, since a stub that answers is a different review and
          not a missing one.

        **Round 3 refused it once more, over the test written for round 2's finding.**

        - **F12: the "no claude" cases still saw `claude`.** `shutil.which` returns one answer and
          this machine has two of them, under `~/.nvm` and in `/usr/local/bin`, so dropping the
          first left the second on PATH — and the paragraph above claimed the case was "asked both
          ways". With `claude` visible the throwaway repository refuses for want of a prompt, and
          the assertion was only `!= 0`, so two different reasons reached the same pass. Every
          directory holding one is dropped now, the PATH is then **asked** whether it hid it, and
          `git` and `sh` are checked to still be there, because a case that fails for want of `git`
          accepts the same exit code for the wrong reason. The assertion is `== 1` — the stored
          refusal — and not "not 0".
        - **F14 and F15 were one cause pulling both ways, and both were measured.** `cd ../other &&
          git commit` and `export GIT_INDEX_FILE=…; git commit` read as *stable*, while `git commit
          -m x && git status` and `git commit -m x 2>&1 | tail -5` read as *unknown*. What decides
          is **position, not kind**: anything before the commit may have moved the index and its
          name does not say whether it did, and nothing after a commit can change what it recorded.
          A trailing all-digit token is dropped as a redirect's file descriptor rather than read as
          a pathspec, stated as a KNOWN LIMIT — being wrong there costs a silent notice, while
          calling `2>&1` a pathspec made the notice false on a line sessions write constantly.
        - **F16 and F13 are two more claims flattened by one word.** "`.decision` is never read
          back" was false of the same file three hundred lines down, where `no_verdict` reads it for
          a refusal; and the served-from-cache notice promised "no model call" unconditionally,
          which is wrong whenever the stored output no longer computes to a verdict.

        **Round 4 found the sharpest of the four, and it was in the fix for F2.**

        - **F18: a stale clean verdict erased another tree's findings, and the next attempt
          passed.** Tree A reviewed clean and left uncommitted, tree B refused on the same parent:
          committing A recomputed to 1 through R4, the carried line went to `/dev/null`, and the
          refusal's `cp "$VERDICT"` replaced B's finding with A's clean text — so A's *second*
          attempt recomputed against A's own clean output, returned 0, and wrote `approved-tree`
          with no model call. Measured: exit 1 then 0, the finding gone after the first run, and the
          refusal in between never naming it. A refusal now records and prints an **augmented copy**
          — the cached output plus the lines R4 carried — and `$VERDICT` stays untouched, because it
          is keyed by tree. Three runs are asserted, since one proves nothing here: the hole was in
          what the first run left behind.
        - **F19 and F14 are one question asked at the right granularity.** A second commit anywhere
          on the line, and a git command inside a substitution body, each mean a tree this check
          never hashed; both are refused now. What is *not* closed is an argument after a redirect
          target — `git commit > /tmp/o -am x` puts the `-am x` in a later segment — because placing
          it needs to know **which operator** ended each segment, and `segments()` drops operators by
          design. The fix belongs beside that function in `bash_guard.py`, where one definition can
          serve both callers; a second lexer in `commit_review.py` is how two of them come to
          disagree. **Carried to M8, named rather than left ownerless** — "carried, not guessed at"
          said where the fix goes and not who takes it, and an obligation with no milestone is one
          nobody reaches (the reviewer's F19, round 5, which is this ledger's own F17 lesson
          arriving one paragraph later). **`BRIEF_M8.md` must name it**, in the form the CORE-15
          carry below already uses: naming a milestone is not the same as that milestone reaching
          the item, and the PRD's M8 row is three overlays today (F19 again, round 6). That brief
          does not exist yet, so this is the only place the obligation lives, which is the condition
          M2's Q7 was lost under.
        - **F22 is fixed and deliberately unpinned, which is worth saying plainly.** The fresh path
          filtered `CODE = 2` alone, so an interpreter killed by a signal arrived as `finish 137`,
          where the comment claimed both callers had already filtered. It tests for "not 0 or 1" now
          — and the mutation restoring the old line **adds no failure**, because reaching that path
          needs a real reviewer run. Pinning it would take a committed stub of the verdict module
          that dies by signal, plus a `claude` stub, and a committed stub of the module the hook
          reads from `HEAD` is a thing a later reviewer must not mistake for the real one. Being
          wrong there costs an exit 2 rather than a pass, so the cost of the fixture is higher than
          the cost of the gap. Recorded with the shape of the test rather than left to be
          rediscovered.
        - **F20 and F21 are H-9 twice more.** F16's own correction said "three hundred lines down"
          of a read about forty lines *above* it, and the unknown notice listed four reasons none of
          which applied to the three lines it had just started covering.

        **Round 5 found the worst one, and it was two characters inside round 4's fix.**

        - **F23: every completed review deleted the entry it had just cached.** `finish` defaulted
          its print-and-record path with `: "${FINDINGS_SRC:=$VERDICT}"`, and `:=` **assigns** — so
          the exit trap, which removes whatever that variable holds, removed
          `.git/pr-reviewer/<tree>.md`. Measured with a stub reviewer: two runs of one tree, two
          model calls, the entry absent after both. Only planted entries could ever be served, which
          is the reverse of what F93's fix was for, and four separate sentences promised the second
          commit was free. Worse than the cost: a refused tree re-reviewed unchanged raises
          `rounds-$PARENT` each time, so a refusal could be walked to round 3, where R2 begins
          accepting `recorded-open`. The default is read with `:-` now, and the variable holds a
          temporary path or nothing — **never `$VERDICT`** — which is the invariant rather than the
          spelling.
        - **F25: a carried finding kept its header line and lost its report.**
          `pr_review_verdict.py` carries a finding by printing its one grammar line, and recording
          that over the findings file left an id with no file, no reproduction and no suggested fix
          — for the committing agent then, and for the next reviewer's `previous.md`. A refusal that
          reviewed nothing now leaves that file alone, and prints the round that raised it in full.
        - **F24 is H-9 on a sentence this ledger quoted approvingly.** "A fresh review settles it"
          is false of a usable cache entry, which short-circuits before the review starts: the
          refusal stands until the tree changes.
        - **F19's remainder got an owner.** "Carried, not guessed at" named where the fix goes and
          not who takes it, which is this ledger's own F17 lesson one paragraph later. M8.

        **Two of round 5's four mutations first added zero failures, and the test was wrong rather
        than the fix.** A new test asserted F25's property beside a stub that reported the finding
        itself — so the description was in the cached output and survived however the file was
        written. The property only exists where a finding is *carried from another tree*, which is
        the planted case. Rewritten there, and asserted as the file being **unchanged** rather than
        as containing the text, since content that happens to include the body would pass a
        substring test while still replacing someone else's report. A test placed next to a fix is
        not a test of it.

        **Round 6 found a test that had swallowed another, and a regression inside the F25 fix.**

        - **F26: an edit deleted a `def` line, and the suite said nothing.** Round 5's edit replaced
          a block ending at `def test_a_failing_product_gate_still_refuses_the_commit() -> None:`
          and dropped that line, so the gate test's docstring became a stray expression mid-function
          and its assertions ran only if every cache assertion above them passed — a cache
          regression would have hidden a gate regression, and a gate failure would have been
          reported under a cache test's name. The ledger went on citing a test that no longer
          existed. It was found by **comparing the suite's count against the round before**, which
          is something only a reader does; nothing here asserted the count or the shape. A count
          would be the wrong check — every new test changes it, so it gets edited on the way past —
          so the new assertion is on the **shape**: a string statement that is not the first in its
          function is a docstring whose `def` went missing, there are none, and the assertion is
          "none" rather than "no more than n".
        - **F27: the F25 fix dropped a cached tree's own findings.** `FINDINGS_KEEP` fired whenever
          anything was carried, and a cached output can block on its own account as well — tree A
          refused for a confirmed security finding, B refused for a second with the first resolved,
          then A committed again: the file kept B's report alone, so A's finding left `previous.md`
          entirely and R4 had nothing to carry once B was fixed. R4 is the rule that says silence
          does not clear a finding, and this was a way to make it silent. The question is now asked
          exactly: the recomputation runs a second time with **no** previous file, which answers
          "does this output block by itself" rather than "is anything carried".

        **And the assertion written to prove F27's fix matched the wrong line.** `"F1" in kept`
        passed with the fix reverted, because the kept file holds `RESOLVED F1 | fixed` — the
        substring found the resolution rather than the finding. Measured at zero added failures,
        and re-keyed on the whole `FINDING` line. That is the `"x" in file_text` weakness this
        repository warns about, inside the test for a finding about records going missing.

        **Round 7 found a hole in the verdict module itself, and found it by being an ordinary
        reviewer rather than an attacker.** It pasted a probe transcript into its report as evidence
        for F30 — a block holding `FINDING F1 | security | CONFIRMED | introduced | blocking`,
        indented six spaces — and `_undecorated` took the indentation off with the rest of the
        Markdown, so the quoted line was read as a declaration. The round was refused over a finding
        nobody had raised, while the reviewer's own last line said `REVIEW: clean`. That direction
        is only annoying.

        **The mirror is the one that matters, and it was measured**: a quoted `RESOLVED F1 | fixed`
        inside the same kind of block came back **exit 0, clean**, against a previous round holding a
        real `security` + `CONFIRMED` blocking F1. R3 is the rule the owner made unconditional, and
        a reviewer quoting its own earlier output — the ordinary case — walked past it. Membership
        of a code block now decides, by **both** of Markdown's spellings, and a skipped grammar line
        is named on stderr rather than dropped. Four spaces rather than "any indentation", because
        decoration stays forgiven: a real finding under a bullet is indented two, and refusing that
        is the over-refusal R9's own comment records paying for once already.

        **Deciding it was a parse artefact and not a finding is the part worth stating.** A round
        that blocks on an id nobody raised is exactly what a weakened gate would also look like, so
        the question was settled by running the module rather than by reading the report: the
        parser's own `findings` dict came back `['F1', 'F28', 'F29', 'F30']` with F1 sourced from a
        line the file holds at six spaces of indent, inside F30's reproduction. The fix is a
        hardening in the direction R3 cares about and a false refusal removed in the other; it is
        not a reviewer's objection answered by changing the scoring.

        - **F28: a substitution body's effect was read from the command's name.** Refusing only a
          `git` call inside a body left `git commit -m "$(make stage)"`, `$(sh stage.sh)` and a
          backticked `python3 stage.py` reading as *stable*, while the docstring said anything before
          the commit made the answer unknown "whatever it is" — the class stated, the instance
          implemented. A body is now stable only when every command in it is in the guard's own
          read-only table, borrowed rather than restated. Keying a git read by name alone then
          refused `$(git log -1 --format=%s)`, which is how a message gets written from the last
          commit: the table keys those by two words, and a notice wrong about the ordinary case is
          one a reader stops believing. Ten lines measured, all ten agreeing.
        - **F29 is stated rather than closed**, with the number: the swallowed-test detector sees
          only a test that *has* a docstring, and 41 of 235 do not. Closing it means requiring a
          docstring on every `test_` function — 41 additions, which belong in their own change and
          not inside a commit about the verdict cache. **Carried, owned by M8**, in the form F19 now
          uses: `BRIEF_M8.md` must name it.
        **And two of the cases written to prove the parser fix passed for the wrong reason.** They
        used the shared `PREV` fixture, which holds a *second* blocking finding — so R4 carried the
        verdict whatever happened to F1, and the mutation that should have reddened them added
        nothing: 36 passed against a module with fence tracking removed, while a direct call showed
        the quoted resolution counting. A one-finding fixture isolates it, with an unquoted
        resolution of the same id as the control, since otherwise the three cases would also pass
        under a module that resolved nothing at all. **Third time in one round** that a test of mine
        held for a reason other than the one it was written for, after F26's name and F27's
        substring — which is the argument for measuring every assertion against the mutation rather
        than reading it.

        - **F30 is pre-existing and recorded, not fixed here**, which is the milestone harness rule
          and also what the reviewer asked for. The fresh path carries a finding by its grammar line
          alone, as the cache path did before F25, so a silently dropped finding keeps its id and
          loses its report. **One hazard the report did not have**: appending the previous round
          into `$VERDICT` — the fix the reviewer proposed — would put that round's `FINDING` lines
          at column 0 inside the *cached* output, where a later recomputation reads them as this
          tree's own current findings. The cache path escapes that because what it appends goes to
          the findings file and not to `$VERDICT`. Whoever takes this should start there.
          **Owned by M8**, in the form F19 and F29 use — `BRIEF_M8.md` must name it. Recording it
          without an owner was the thing this very item says nobody reaches, which round 8 pointed
          out by quoting the item back (its F30).

        **Round 8 is the one to read if only one of these is ever read again, because round 7's
        fix was worse than what it fixed, and in the direction that matters.** Skipping quoted
        lines in both directions meant a blocking finding inside what the parser took for a code
        block was *discarded*. The module returned **no verdict** and `no_verdict` exits 0 on a
        first offence, so the eight shapes measured — an unclosed fence, a fence opened on a list
        marker, a finding indented four spaces under a nested bullet, one after a tab, one written
        inside a fence — each turned a confirmed security finding into a pass, where the line before
        the fix gave exit 1. **None of them needs an attacker.** A fence opened on a bullet is
        ordinary Markdown, and the only trace was a stderr line beside an exit 0.

        The first version of this paragraph said the commit was "approved" with `approved-tree`
        written, and round 9 corrected it (its F38): the no-verdict path never writes that marker,
        which is why the *next* commit is refused and why the hole was not permanent. The
        difference matters to anyone reading this to judge how bad it was — a commit that passes
        unreviewed and bounds itself is not a commit that passes as reviewed.

        Worse across rounds, and this is F32: `pr_review.sh` appends the carried lines after the
        reviewer's output, and that file becomes the next round's history. A round that left a
        fence open made those lines count as code, so the next round found nothing to carry and
        **silence cleared a confirmed security finding** — the one thing R4 exists to refuse.

        **The answer is R10, and it is an asymmetry rather than a better block detector:** a
        **finding** is read wherever it appears, a **resolution** only outside a code block. The
        same shape `no_verdict` uses on the stored byte — trust the input only in the refusing
        direction. Chasing the detection instead would have been the denylist: round 8 also found a
        tab (a width test on the raw line cannot see one character as four), a `~~~` inside a ```
        block, and a blockquote, which is three spellings in one round of a question that has as
        many spellings as Markdown has. Under R10 every one of them can only ever ignore a
        resolution, so the detector being wrong is bounded by construction. The tab, the fence
        character and length, and the blockquote are all fixed as well, because they bound how
        often a real resolution is ignored, but nothing depends on that being complete.

        **The cost is round 7's false refusal, kept deliberately**, and the prompt now carries the
        remedy: describe a finding line, never paste one — which is what round 8 itself did, saying
        so in its own first paragraph. Fifteen shapes measured in both directions, plus the
        two-round chain, with no disagreement.

        - **F33 and F35 are the same shape as F28 and are answered differently.** `$(cat <<'E' …)`
          lexes into segments holding the *message text*, so `_is_a_read` tests the message's words
          as command names and the notice says "unknown" every time — while the comment F28 added
          claimed that form kept working. **Stated rather than fixed**: placing a heredoc body needs
          more of a shell than this pass models, `bash_guard.py` records the same limit about
          itself, and being wrong here costs a notice, never a permitted write. `git commit -F
          <file>`, which this repository's own rules prescribe, is now asserted to read correctly.
          **F35 is fixed**, because it is not the same: `<(make stage)` is a *program the shell
          runs* before the commit, reached by a spelling `all_tokens` does not collect at all, so
          neither branch saw it. Both substitution directions refuse now.

        **Round 9 found that round 8's fix was itself a denylist, and that is the lesson of the
        whole chain.** R10 was written as "a resolution does not count *inside a code block*", with
        a comment claiming every way of misreading a block could only ignore a resolution. It
        cannot: **under**-detecting an open block is the direction that counts one, and three
        ordinary shapes did — a fence opened on `- `, one opened on `1. `, and a ```` ```text ````
        line taken for a closing fence. Each cleared a confirmed security finding at exit 0 **with
        nothing on stderr**, so the "never silent" half failed with it. Four written claims were
        false at once: the comment, the `_declarations` docstring, this ledger's "bounded by
        construction", and the reviewer prompt's "quoting cannot close anything either".

        **The answer is to ask where a resolution is *allowed* rather than where it is forbidden**
        — P3 applied to a parser. A resolution declares something only with its keyword at column
        0, outside any block; a finding is still read everywhere. Quoting has as many spellings as
        Markdown has, so a test for it will always be one spelling short, while the position the
        grammar gives is a single shape and is what the prompt asks for. The fence rules are kept
        and corrected — an opener behind a list marker, a closer only when nothing but whitespace
        follows the run — but they now bound a residue instead of carrying the rule. Twenty-one
        shapes measured, in all three directions, with no disagreement.

        - **F37 is pre-existing and was fixed anyway, which is a departure recorded here rather
          than taken quietly.** One malformed line raised `Malformed`, which unwound the whole
          parse, so a truncated line below a real `security` + `CONFIRMED` blocking finding turned
          it into no verdict — and that passes once. The milestone harness rule says to record a
          pre-existing finding, and the reason for not doing so here is that **R10's own wording
          ("never drop a finding") would have been false while it stood**, in the same commit that
          wrote it. The fix is in the refusing direction only: a bad line is collected and named,
          the commit is refused on whatever blocks beside it, and an output with nothing blocking
          and a line the parser cannot read is still no verdict — H-1's two states kept apart. What
          would make this wrong is a malformed *finding* line ever counting as a valid one; it
          cannot, because only a `FINDING.match` success enters the dict.
        - **F38 was four false statements, three of them mine from round 8.** A named constant
          nobody read (`QUOTED_RESOLUTIONS_COUNT`, deleted — a switch that switches nothing is
          worse than no switch); a comment saying the fence pattern matched "in any position",
          which is the bug; the `tree_may_change` docstring claiming any git command in a
          substitution body reads as unknown, while the code and the harness both say a body of
          reads is stable; and this ledger's `approved-tree` claim, corrected above. The fourth is
          the one worth noticing: it was a claim about **how bad a hole was**, and overstating that
          is as much a defect as understating it.

        **Round 10 found two more spellings and ended the approach.** A prose line opening with a
        triple-backtick *inline span* — which Markdown does not treat as a fence at all, because its
        info string holds backticks — and a fence opened at three spaces inside a list and closed at
        five, past what the pattern allowed. Both **invert** the flag, so the next real opening
        fence reads as a close and a column-0 resolution inside a block counts. That inversion is
        the thing worth naming: a mis-read fence is not a local error, it flips every later line, so
        a rule that is too strict at one place becomes too permissive further down and no amount of
        fence grammar bounds it. CommonMark's fences are a specification, not a predicate, and three
        rounds of approximating them each left one spelling.

        **R12 takes the reviewer's own sturdier option: a resolution declares something only in the
        trailing resolution run** — the contiguous stretch of column-0 `RESOLVED` lines and blanks
        immediately above the output's last line, void if the line ending that stretch is anything a
        fence could be. No state is tracked and nothing is balanced; the walk runs backwards from
        the end, so a delimiter can only ever *stop* the run and never open one inside it. `FENCE`
        is now deliberately **loose** — any indentation, any marker — because over-matching there
        costs a refusal rather than a pass, which is the first time in this chain that being wrong
        about Markdown has a bounded direction.

        The cost is stated rather than discovered: a code block ending directly above the
        resolutions voids the run, so the prompt asks for them under a heading at the end. That
        refusal has a test of its own so a reader who hits it finds the reason. Twenty-five shapes
        measured across all three directions, no disagreement.

        - **F39 was the hole my own R11 fix opened, one round later.** Collecting malformed lines
          instead of raising left the *history's* malformed lines discarded, under a comment saying
          they were "not this round's problem" — but a line the parser cannot read is exactly a
          finding whose effect is unknown, and before R11 it refused the commit. So round A could
          report `blocking (see below)`, round B could stay silent, and the finding vanished with
          no message at all. An id is now recovered from the bad line and treated as the strongest
          reading — `security`, `CONFIRMED`, blocking — until a resolution names it, so R3 applies;
          a line with no recoverable id is no verdict, because a finding nobody can name cannot be
          resolved by name either. **This is the second time in two rounds that the fix for a
          dropped finding dropped a finding somewhere else**, which is what the paragraph below is
          about.
        - **F38's remainder, all three statements rather than the fix's own case.** The `Malformed`
          class and its handler survived with nothing raising them — a branch nobody can reach
          pretending to be a safeguard — the module docstring still listed a malformed line under
          exit 2 when R11 makes it exit 1 beside something blocking, and a test docstring still said
          "approve the commit" where the ledger had already been corrected to "pass unreviewed". A
          claim in a *test* docstring is read at the moment someone is hunting for the contract, so
          it is the worst of the three places to leave one wrong.

        **Round 11 found three ways past F39's first fix, and the correct fix was to delete the
        branch they got through.** That fix had kept a separate code path for a recovered id and
        skipped any id appearing readably in either round, reasoning that the readable line decided
        it — but the loop below only covered findings *marked blocking*, so a downgrade to `note`
        with no resolution line (R6), the same id listed readably as a note and malformed as
        blocking (R7), and an id taken from the first `F\d+` anywhere in the line rather than the
        one after the keyword all cleared a confirmed security finding. The recovered finding is
        now **merged into the history at the strongest reading**, so the ordinary loop applies R3,
        R4, R6 and R7 to it with no second path. **The fix is shorter than what it replaced**, which
        is the tell: the three cases were not three gaps in a rule, they were one branch that should
        not have existed. Forty-four chains measured by round 21, all correct — the entry said six and
        was left saying it while three more were added, which is the count-beside-the-thing problem
        this file has already recorded twice about rule lists.

        - **F40 was the docstring's rule list still describing R10's superseded wording**, with no
          R12 in it at all — a resolution "at column 0 and outside a code block", which the code had
          stopped doing a round earlier. The list is the first thing anyone reads about this module,
          and this file's own rule puts a printed string first and a product comment second for
          exactly this reason. Both are now right, and R10 is narrowed to the half it still owns: a
          finding is read everywhere.

        **Round 12 found R11's hole for the third round running, and this one locked the branch.**
        A malformed *resolution* in the history — `RESOLVED F9 | fixed (see above)` — yields no
        finding id, so it was escalated to no verdict; and because only a refusal rewrites the
        findings file, **every later round returned no verdict for ever**, including the one that
        had fixed everything. The timing is the worst of the twelve: the lock arrives once the work
        is done, and the two exits it offers are to fix a reviewer that is not at fault or to commit
        unreviewed. Before R11 that round gave no verdict and never became the history at all, so
        the collect-don't-raise change created it.

        The fix is to tell the two keywords apart: `blocking_ids` never reads the history's
        resolutions, so passing over an unreadable one loses nothing, while a finding line with no
        id stays no verdict. **The keyword is now carried beside the complaint rather than read back
        out of it**, because deciding on a sentence we wrote ourselves is the same mistake one layer
        down — and it also fixed the message, which had called a resolution a finding line (H-9
        inside an answer, for the sixth time in this chain).

        - **F42 is the one worth keeping for the next person: a test of R11 that did not test R11.**
          Its row ended after the evidence field, so `FINDING.match(tail)` failed, the parser took
          the line for prose, and the row passed whether malformed lines were collected or raised —
          the exact behaviour it existed to pin. **Measured, not argued:** with the collection
          reverted to a raise, the row still passed while its two neighbours failed. That is the
          fourth assertion in this branch found passing for a reason other than the one it was
          written for, and the second where the fixture was simply not the shape the test's name
          claimed.
        - **`mypy` caught what the suite could not.** Changing `malformed` to carry its keyword left
          `blocking_ids` annotated `list[str]`, and 72 passing tests said nothing: the tuples flowed
          through at runtime perfectly well. Three errors, one of them `Unpacking a string is
          disallowed` — which is the bug a `for keyword, complaint in …` over the wrong shape would
          have been. A type checker is the only stage here that reads the contract rather than the
          behaviour.

        **Round 13 was the F41 fix's own ordering, and it is the plainest instance in the chain.**
        The new branch asked the keyword *before* looking for an id, so a blocking finding sharing
        a line with a malformed resolution — `RESOLVED F3 | fixed, but it exposed FINDING F2 | … |
        blocking` — hit the resolution's `continue` and was dropped, with stderr printing the line
        and calling it irrelevant in the same breath. Recovery now runs first and unconditionally,
        and the keyword decides only when nothing was recovered; `findall` replaced `search`, since
        one line can name more than one finding and an id recovered in error can only refuse. The
        comment that said "nothing is lost by passing it over" was true of the condition the fix was
        *specified* with — a resolution holding no finding keyword — and false of the code, which
        dropped that condition. **Two rounds in a row the defect was the order of two lines rather
        than the absence of one**, and in both the message on stderr described a decision the code
        was not making.

        - **`findall` cost an assertion its reach, and only the mutation said so.** Replacing
          `search` with it made round 11's narrow `FINDING\s+(F\d+)` untestable by every chain in
          the file: a loose `\b(F\d+)\b` recovers *more* ids, every extra one refuses, and so no
          case went red — the mutation added **zero** failures where it had added one. The loose
          form is not harmless, though: it lifts an id out of **prose inside the complaint**, so
          `RESOLVED F3 | fixed, and see F7 for the follow-up` would block an F7 nobody reported.
          That is a false *refusal* rather than a missed finding, which is why no existing row could
          see it — every one of them asserts the refusing direction. The new row asserts the
          permissive one, and the mutation bites again. A fix that widens a search weakens the
          tests written against the narrow one, in the direction they do not look.

        **Round 14 found two more and they share one answer, which is the first time in this chain
        that happened.** `line.startswith("FINDING")` has no word boundary, so a `## FINDINGS`
        heading was judged by a grammar it was not using — a header with no id, which is no verdict
        and, in the history, F41's lock again (F44); and `FINDING\s+(F\d+)` wanted the keyword in
        front of *every* id, so a slip naming two — `FINDING F2, F3 | …` — recovered F2 and dropped
        F3 in silence, which R4 forbids (F45). Both are answered by taking the ids from the
        **id field**: everything between the keyword and the first `|`, with `F\d+` inside it. That
        ignores an id in prose after the pipe, takes every id when a header names several, and sees
        through `**F2**` without stripping anything — three behaviours from one rule rather than
        three conditions, which is the shape every fix in this chain that held has had.

        - **The malformed entry now carries the line, not a sentence about it.** The caller needs
          the id field and whether there is a `|` at all, and re-reading those out of our own
          message is F43 one layer down — a mistake this entry had already half-made, carrying the
          keyword beside a formatted message since round 12. The keyword stays carried because it
          genuinely cannot be re-derived: a decorated line does not start with it.
        - **"No `|` at all" is the test for a sentence**, not a list of the punctuation a sentence
          might use. `FINDING: the three below share a cause` is reported and decides nothing; a
          header whose id field is empty is still no verdict, because that one *is* using the
          grammar and has left out the one thing nothing else can supply.

        - **A second mutation added zero, and the pattern behind both is now clear.** Nothing in
          `tests/test_pr_review_verdict.py` pinned the word boundary: removing it reddened no row,
          while the chain probe in the scratchpad caught it immediately. Twice in two rounds a fix
          was *measured* in one place and left unpinned in the other, and both times the gap was
          invisible from the suite — a test file can be complete about the rules it states and
          silent about a rule only a scratch script has ever exercised. **The probe is not the
          pin**: it is deleted with the scratchpad, and only the committed row survives to fail for
          the next person.

        **Round 15 was the id field narrowing the very case it was written for.** `search` stops at
        the first field, so `FINDING F2 | … ; FINDING F3 | …` — two whole headers on one line —
        recovered F2 and dropped F3 in silence, which is exactly the loss F45 had just closed for
        `F2, F3`. **Round 14's fix for one id-shape created the same defect in the other**, and the
        comment above it was still claiming `findall` covered "more than one finding" while the code
        had gone back to reading one field. `finditer` over every field, `findall` within each: the
        rule is now "every id in every id field", which is the generous reading, and generous is
        right here because an id recovered in error only refuses.

        - **And a thing the reviewer *filtered* was a real over-refusal inside my own recovery.** It
          judged `FINDING F2 shares a cause with F7` a false refusal that naming F7 clears, and
          passed over it. The cause is that `[^|]*` with no pipe to stop at swallows the rest of the
          sentence, so a line that is not attempting the grammar still yielded ids — while the test
          that would have caught it, "no `|` at all", was standing *after* the recovery rather than
          governing it. One test, used in both places, closes the lost finding and the invented one
          together. **A filtered item is not a cleared one**: this round's was the only finding in
          fifteen whose fix also simplified the branch it sat in.

        **Round 16 found that round 15's other half had lost a finding outright.** Gating the
        *look* for an id on the `|` meant a header whose separators are dashes — `FINDING F2 -
        security - CONFIRMED - …` — recovered nothing and was merely reported, and a separator slip
        is precisely the malformed header this recovery exists for. The `|` now chooses **how much
        of the line to believe, never whether to look**: with one, every id in every id field; with
        none, only the id the line opens with. So the dash header keeps its finding, the sentence
        still contributes no id from further along, and `FINDING F2 shares a cause with F7` now
        blocks F2 and not F7 — a refusal the reviewer clears by naming F2, which is the safe side of
        a trade whose other side is a lost finding. **Three rounds running the defect was in the
        previous round's fix**, and twice it was the same line.

        - **The reviewer filtered a false id reference and it was false twice over.** A comment
          called the two-header case F46; round 15 had reported it as F45, *and* F46 was already
          taken by a round-13 finding in the `bash_guard` chain. `git grep -n F46` from the root,
          no pathspec, is what showed the second half — the sweep this file prescribes, run for a
          one-token correction and worth it.

        **Round 17 was the one-per-line assumption for the third time, and a filtered note that
        turned out to be the worst finding of the four.** The unpiped recovery was anchored at
        `^FINDING`, so `FINDING F2 - … ; FINDING F3 - …` kept F2 and dropped F3 — the same loss
        `search` had caused over id fields in round 15, in a branch written one round later to fix
        it. It is now a **run of ids after each keyword**, unanchored: the run stops at the first
        word that is not an id, so the two sentence cases still contribute nothing from further
        along.

        - **The filtered note was a silent drop, which is the one outcome this mechanism exists to
          refuse.** The reviewer passed over `• **FINDING** F1 | …` on the grounds that `EMBEDDED`
          was not changed by the diff and it could not run the case; running it showed the line
          matching neither `KEYWORD` nor `EMBEDDED` and being dropped **with no message at all** —
          not the no-verdict I had read it as. Two gaps met there, and both had a general form
          rather than a character to add: the marker was a *set* of characters with `•` outside it,
          and `strip` removes the opening `**` of `**FINDING**` from the line's end while leaving
          the closing one interior, where nothing reaches it. Now any leading run of non-word
          characters is noise, and the keyword's own trailing decoration goes with it — so the line
          is **read as a valid header** rather than recovered, which is better than either earlier
          answer.
        - **Two committed rows changed verdict, from no verdict to blocking, and that is the right
          direction.** `- ` had always parsed as a finding because `-` was in `DECORATION`; `- [ ]`
          and `•` were outside it for no reason anyone chose. The category "a prefix the grammar
          does not know" is not widened by this, it has nearly emptied — what remains is a prefix
          holding *word* characters, and a row now pins that. (Round 18 corrected that sentence: it
          was true of the plain keyword and false of a decorated one, and `1. •` is a number
          followed by a bullet, which no reading of "holding word characters" covers.)
          **What would make this wrong:** a
          reviewer writing a bulleted sentence whose whole remainder is a verbatim grammar line
          would now be taken at its word. R9 draws that line at the end of the line for exactly this
          reason, and the behaviour is unchanged for every prefix that was already noise.
        - **`ID_FIELD` and `ID_RUN` had disagreed about what may sit between keyword and id** —
          `\s+` against `\W*` — and the stricter one lost the decorated case. Two spellings of one
          question is the shape the whole chain has been made of.
        - **A third mutation added zero, and this one was about my own fix being redundant.**
          Reverting `ID_FIELD` to `\s+` reddened nothing, because the new normalising pass rewrites
          `**FINDING** F1` before the grammar ever sees it — so the tolerance looked like a branch
          nobody could reach, which F38 says to delete rather than keep as a safeguard. It is
          reachable: the normalising pass is **anchored at the start of the line**, so a decorated
          keyword *mid-line* — `RESOLVED F3 | fixed, see **FINDING** F2 | …` — is not normalised and
          `\s+` loses it. Measured, then pinned. Three zero-delta mutations in five rounds, each one
          a claim about coverage that only running it could settle.

        **Round 18 found the `\s+`/`\W*` split a third time, one function over.** `EMBEDDED` — the
        test for a grammar line reached behind a prefix — demanded whitespace after the keyword, so
        a *decorated* keyword behind a prefix holding a word character (`New:`, `[x]`) matched
        neither it nor `KEYWORD` and was dropped **with nothing on stderr**. The plain
        `note: FINDING F2 | …` reached it and gave no verdict, which is what made the ledger's
        account wrong: the discriminator was the decoration, not the prefix. And `1. •` needed noise
        stripped on **both sides** of the list marker, since one pass stops at the number. The tail
        this test hands on is now normalised the same way a column-0 line is — tolerating decoration
        in the match while the next test still demanded none would have moved the silence one line
        down rather than removing it.

        **Three rounds, three copies of the same question** — what may sit between a keyword and its
        id — answered `\s+` in one place and `\W*` in another each time, and each time the strict
        copy lost a finding. Round 19 made it one named constant, which is what should have happened
        at the second copy; the lesson is not about regular expressions. A rule written out more
        than once will be written differently, and the difference will be found by whatever is worst
        to lose it to.

        **Round 19 was the same emphasis one token later, and the fix is the rule written once.**
        Round 17 normalised the gap *after the keyword* — `**FINDING** F1` — and round 19 found
        `**FINDING F1**`, where the emphasis closes after the **id**. Handling the two gaps
        separately is how the second came to exist, so there is now one substitution covering both,
        and one `GAP` constant that every rule refers to. It also closes a spelling none of the
        four copies had: `_` is a *word* character, so `\W` never matched Markdown's other emphasis
        mark at all, and `__FINDING F1__` was outside every version of this.

        - **And a row of mine stopped testing what it claims, for the third time in the chain —
          this time because an earlier fix invalidated its premise.** The R11 row used a `•` prefix
          to stand for "a prefix the grammar does not know"; round 17 made every bullet noise, so
          the line parsed as a valid note and the row passed whether malformed lines were collected
          or raised. The prefix is now `note: `, which is the category that is actually left.
          **A fix can retire a test's fixture without touching the test**, and nothing here reports
          that: the suite stays green, the name stays true-sounding, and only a mutation finds it.

        **Round 20 found the same two-copies defect in the id *count*, and a worse one behind it.**
        `ID_RUN` took a run of ids and `EMBEDDED` took exactly one, so
        `New: FINDING F1, F2 | …` matched neither and was dropped with nothing on stderr. The run is
        now a named `ID_SEQUENCE` that both refer to — the third rule in this file to be given one
        name after being written twice, which is the pattern, not the regex.

        - **And the keyword was re-derived by asking which whole grammar fits.** A malformed finding
          fits neither, so `behind = "FINDING" if FINDING.match(tail) else "RESOLVED"` filed it under
          `RESOLVED`. The keyword is now `shape.group(1)`, which the match had captured all along.
          **A question answered twice, once by a match and once by a redundant re-test, is this
          chain's whole subject**: the re-test is the copy that drifts, and here it drifted into a
          value the match could never have produced.
          **The first version of this entry said that cost the history both ids, and a mutation
          measured otherwise** — zero added failures. Recovery consults the keyword only when it
          recovered *nothing*, and `EMBEDDED` cannot match without an id, so no verdict depends on
          it. What it does change is the **message**: `a resolved line behind a prefix the grammar
          does not know`, printed about a finding, measured side by side. That is H-9 rather than a
          lost record, and a test now reads the message rather than the exit code — the claim was
          corrected to what was measured, not the measurement dropped for contradicting it.
        - **The strict grammar now sees a slipped header as a header.** A run is normalised to its
          first id before the test, so `FINDING F1, F2 | … | blocking` reaches the malformed branch
          while prose quoting ``the `FINDING F2 | …` line`` still does not. Telling the two apart by
          "does the whole grammar run to the end of the line" could not: both fail it.
        - **`_` is a word character**, so `\b` after a keyword never matched Markdown's other
          emphasis mark, and `__RESOLVED__ F1 | fixed` resolved nothing. That one the reviewer
          *filtered* as refusal-only and therefore safe, which is true of its direction and not of
          its cause: it is round 19's `_` finding in the one place round 19 did not reach.
          `AFTER_KEYWORD` replaces `\b` in both keyword tests. `FINDINGS` is still prose, which is
          the property that test exists for, and a row holds it.
        - **Two false claims, both named by the reviewer and both mine.** The module docstring's R9
          rule illustrated "a prefix nobody anticipated" with `•` — which round 17 made noise, so
          the rule's own example had come to show the opposite of the rule. And two comments still
          said `\W*` where the code reads `GAP`. A printed or read-beside-the-code string first,
          per this project's own sweep order.

        **Round 21 came back clean and still earned its round, because its one note was a
        prediction about a mutation.** It said no test covered the `KEYWORD` half of round 20's `_`
        fix, named the two rows that looked like they did and why neither does, and predicted that
        reverting the pattern would leave the suite green. Measured: **zero added failures**. It was
        right.

        - **Why those rows could not cover it, which is the useful part.** With a `|` anywhere on the
          line the shape test reaches it by another route and the outcome is identical, so only a
          header with the *wrong separator* distinguishes the two readings — and the suite's
          dash-separated row had a plain keyword. A fix can be real, correct and completely
          unpinned, and the thing that finds that is a mutation rather than a reading.
        - **The first fixture I wrote for it did not discriminate either, and the suite said
          nothing.** `slip.replace(' - ', '__ - ', 1)` put the underscores after the *id*, so the
          line normalised the same way under both readings and the mutation stayed at zero. Two
          attempts at this one assertion, each green, each proving nothing — which is why the number
          to watch is the delta against an unmutated copy and never the colour of the suite.
        - **And one row went out rather than in.** The parametrized case added beside it returns no
          verdict under both readings, since a line carrying no grammar at all reaches that outcome
          by its own route. It was written to pin this fix, cannot, and was deleted instead of kept
          as something that looks like coverage.

        **What all twenty-one rounds have in common is where the defect sat.** Round 1's F5 was a
        measurement that mutated the strings its own assertions matched; round 2's F9 was an
        assertion whose reasoning named the wrong gate; round 3's F12 was a PATH built to hide
        something that did not hide it; round 4's F18 was the fix for round 1's F2, which moved the
        trust from a stored byte to a stored *file* and left the file writable by the next refusal;
        round 5's F23 was two characters inside the fix for F18; round 6's F27 was inside the fix
        for F25, and its F26 was an edit that deleted a line nobody was looking at; round 7's was in
        the thing doing the judging; round 8's was **inside round 7's fix**, pointing the other way;
        round 9's was inside round 8's, with the polarity wrong a second time; and round 10's were
        inside round 9's twice over — one more spelling of the denylist, and a dropped finding
        introduced by the fix for a dropped finding; round 11's were inside round 10's, three cases
        through a branch that should not have been written; and round 12's was inside R11 again,
        three rounds after it landed; and round 13's was inside round 12's fix, in the order its two
        branches ran; round 14's were in R11's dispatch and in round 13's own recovery; and round
        15's was in round 14's fix, narrowing the case that fix was written for; and round 16's was
        in round 15's, on the same line; and round 17's was in round 16's, repeating round 15's
        one-per-line assumption a third time; and round 18's was in the one test round 17 did not
        reach, carrying the third copy of the split it had just closed twice; and round 19's was
        that same emphasis one token later, in the gap round 17's fix did not cover; and round 20's
        was the same two-copies defect in the id count, with a keyword re-derivation behind it that
        widening the match alone could not reach. Not one
        was in the mechanism as first built. A mutation chosen
        by whoever wrote the assertion tends to be the one it already catches, and a fixture built
        by whoever wrote the test tends to be the one it already passes — H-8's argument pointed at
        the measurement rather than at the guard, twenty-one rounds running. The ninth mutation of round
        4 is the first in this branch recorded as adding nothing **on purpose**; two of round 5's
        and one of round 6's were the familiar kind, and all three were the test's fault.

        **The shape of the chain is worth naming, because it is the argument for the reviewer.**
        Each fix was correct about the case it was shown and introduced its successor one level
        down: a trusted byte → a trusted file → a file the trap deleted → a file kept from the tree
        that needed it. Nothing in the gate could see any of it, and every round's gate was green.
        That is six consecutive instances of the thing M3.5 recorded about itself, found by a
        mechanism that did not exist then — and round 7 is the seventh, one layer above the rest,
        in the module that decides whether any of it counts. Round 8 is the eighth and the only one
        where the fix was **more permissive** than the defect it replaced, which is the reason to
        measure a hardening in both directions rather than only against the case that prompted it.
        Round 9 is the ninth, and it is the one that says what the other eight were about: two
        consecutive fixes had the polarity wrong, each answering "where is this forbidden" where the
        answerable question was "where is this allowed". That is H-2 and P3, which this file states
        about guards, arriving inside a parser — and the project's founding finding was a denylist
        bypass. Round 10 is the tenth and says it a third time, which is what finally moved the rule
        off block detection altogether: **three consecutive attempts to approximate a specification
        each shipped with one spelling left**, and the thing that stopped the sequence was not a
        better approximation but a rule that needs none. When a check keeps losing by one case, the
        case is not the problem. Round 11 is the eleventh and adds the other half of that: its three
        cases were closed by **removing** a branch, and the resulting code is shorter than the
        version they defeated. A fix that grows the rule to cover a case is the shape all of these
        had; a fix that deletes the thing the case travelled through is what ended each sequence.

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
