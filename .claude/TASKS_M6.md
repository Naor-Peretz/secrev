# TASKS_M6 — M6's ledger

**What this file is.** The live record for M6: decisions taken, obligations carried in, and findings
raised during the work that are not fixed here. `BRIEF_M6.md` scopes the milestone; this file is
where anything still open lives while it is open.

**Why it exists before the milestone's first line of work.** `BRIEF_M5.md` §7 made the argument and
M5 closing is what made it due: M4's carried obligations sat in `BRIEF_M4.md` §6 Q5, which worked
while M4 was open and stopped working when it closed — CLAUDE.md's "obligation that lives only in a
commit message" with a longer shelf life. M5's items are now in exactly that position, one file
along, so they move here before anything else is written. Writing a ledger retroactively was
declined once already (owner decision, 2026-10-07) because a ledger for a closed milestone is
archaeology.

**One finding this file is itself the subject of.** `.claude/TASKS_M5.md` records that *nothing
asserts that the current milestone has a ledger, or that a named one exists* — found when
`BRIEF_M5.md` §1 named its ledger for a full commit before the file existed. This time the file
precedes the reference. The assertion that would stop it recurring is still unwritten and is carried
below as item 7.

---

## The harness rule for this milestone

Carried from M5 unchanged, by the owner's decision that set it there (2026-10-07):

> A harness finding that arises during M6 is **recorded here and not fixed**, unless it is a defect
> in something M6 itself adds.

M5 held it across twenty-two boxes with 169 guard assertions unchanged. M4, which did not have it,
spent eighteen of twenty-two commits on the harness and turned five review rounds into eight. The
exception stays narrow and testable: *did this milestone introduce it?*

The one place the rule is likely to bite in M6 is `BRIEF_M6.md` §6 Q4 — whether `SKILL.md` joins the
protected set. That is not hardening; it is the same act as `surfaces/` joining H-4 in M2 and
`structure/` in M4, **each in the change that created it**. If Q4's answer is yes, it is inside the
exception.

---

## Decisions

None yet. `BRIEF_M6.md` §6 holds six questions, none answered, and at least Q1 and Q2 decide what the
milestone's central deliverable *is* rather than what it says. Each answer lands here when it is
taken, with the reasoning kept in place beside it rather than collapsed into the decision — M5's
format, and the reason is that the reasoning is what matters when the next question of the same
shape appears.

---

## Carried from M5, open

Each is restated with its own one-line statement of the problem and a pointer to the full entry,
which stays where it was written. The full reasoning is in `.claude/TASKS_M5.md` at the line given;
what is here is enough to decide whether an item is relevant to the work in hand.

1. - [ ] **Retrofit verify-on-read into the four existing consumers** (`TASKS_M5.md`, "Carried into
       M5"). `sweep.py`, `surfaces.py`, `recon.py` and `structure.py` each re-read a file
       `inventory` has already read; the decisions travel on the entry and the bytes do not, so a
       file replaced between the two reads is examined as content the inventory never classified.
       `closure.py` closes it for itself and is the worked example. **One sub-question is not
       assumed:** whether a mismatch in a *detection* source is a ledger candidate (as for closure),
       a `coverage_gaps` line, or exit 3. That has exit-code consequences, so it is `STACK.md` §3
       territory rather than an implementation detail.

2. - [ ] **The prose-citation amplifier, and the volume question behind it** (`TASKS_M5.md`,
       "The roots were wrong" and "Consequences for later milestones"). Over this repository the
       closure produces on the order of a thousand ledger records, most of them prose citing paths
       nothing loads; the chain `TASKS_M1.md → TASKS_M2.md → BRIEF_M5.md → tests/test_closure.py` is
       four hops of documents citing each other by name, not one of them a load. Three options are
       recorded and the cheap one is already dead by measurement — following only references that
       *look* like loads bought 9% and cost the designed fixture half its demonstrated member kinds.
       The question under it is P4's: a false positive costs a paragraph and a miss is a silent gap,
       **but a thousand paragraphs is not a review**, and FR-4.3 refuses to render a report while any
       of them is unresolved.

       **This is the one carried item M6 can act on**, and whether it does is a scope call rather
       than an assumption: applying the instruction pack to prose *in the closure* rather than to all
       prose needs the closure to run before the sweep, which is the phase ordering M6 owns.

3. - [ ] **CORE-11 and CORE-18 name a starting set that is now incomplete, and neither is false**
       (`TASKS_M5.md:729`; owner decision, 2026-10-12, that this is not F2's and not M5's).
       `_agentic-core.md:150` and `:217` tell a reader to start from `source: surface` records; M5's
       `_manifest.yaml` now adds pattern candidates over the same files, so a reader following
       either literally gets a smaller starting set than the ledger holds. The rule that keeps this
       separate from F2 is worth carrying with it: a claim that is **false** and a starting set that
       is **incomplete** are different findings, and collapsing them turns F2 into a licence to
       rewrite any sentence a milestone touched.

4. - [ ] **H-3's claim is asserted and not held** (`TASKS_M5.md:961`, measured against the real
       hooks). Three angles on one sentence — *enforcement that reads text cannot see a write the
       text does not spell*:
       (a) the `PreToolUse` matcher names four tools, so `NotebookEdit` — in this session's own tool
       list — reaches no guard;
       (b) both guards read one input field, so the same protected path under `notebook_path`,
       `path` or `target_file` is a **silent permit even when the hook runs**, which is the trap laid
       for whoever closes (a) by adding the missing name;
       (c) `bash-guard.sh` permits `git apply /tmp/x.patch` and refuses
       `git apply threat-models/skill.md.patch`, because the paths live inside the file — and what
       that defeats is not a weak default but `scope-guard.sh`'s refusal in force under the current
       milestone, so it **inverts the milestone's scope decision** rather than weakening a trigger.
       The recommended answer is a universal matcher that asks on an unknown tool and refuses when
       it recognises no field, then the move off tool names entirely — and explicitly **not** adding
       the missing names, which is the polarity H-2 already rejected one layer down.

5. - [ ] **HARNESS-CI — the approval gate for protected paths after the code leaves the machine**
       (`.claude/TASKS_M2.md`). Open since M2, accepted in M3.5, unbuilt.

6. - [ ] **HARNESS-FS — confinement of the test run** (`.claude/TASKS_M2.md`). Until it exists the
       interpreters and tool directories the gate executes are detected rather than prevented, and
       `scripts/protected_snapshot.py`'s docstring says so in its own words: *"this closes the
       vectors that have been found, not the class … what closes the class is confinement"*. This is
       the task that closes the class M4 spent eighteen commits narrowing.

7. - [ ] **Nothing asserts that the current milestone has a ledger, or that a named one exists**
       (`TASKS_M5.md:932`). The shape, so whoever builds it does not rediscover it: `attack.py`
       already reads every brief for unticked boxes, so reading each brief's `.claude/TASKS_M*.md`
       references and asserting the targets exist is the same walk — and the stronger version also
       asserts a ledger exists for the milestone the marker names, which is the half that would
       catch the original case. New harness work, so the rule above applies.

8. - [ ] **Three tests fail as root on Python 3.13, and 3.13 is outside the CI matrix while NFR-5
       says "Python 3.11+"** (`TASKS_M5.md:944`; the owner's measurement, 2026-10-12, not reproduced
       here). Two symlink-loop tests and one that makes a file unreadable; both causes are
       environmental — `chmod 000` does not stop uid 0, and `Path.resolve` no longer raises on a loop
       in 3.13. The second half is the finding: `git grep -n geteuid` over `tests/` returns exactly
       one hit, in `tests/harness/attack.py`, where the harness already learned this and adapts;
       the product suite never asks. Here it fails loudly, which is the better of the two failures
       and still not a check — **the quiet version of the same gap is what to look for when someone
       adds 3.13 to the matrix.**

9. - [ ] **The stale-mechanism lint, fourth enforcement shape** (`TASKS_M5.md:1121`; three earlier
       shapes in `.claude/TASKS_M3.5.md`). Once a deprecated name is on a derived list, require it to
       appear only on a line carrying a record marker, so "historical" becomes machine-readable. Its
       stated limit travels with it: **it cannot catch a claim that is true for the old reason and
       phrased without the old name** — the `big.js` comment, which no name-based search reaches.

10. - [ ] **A symlinked *ancestor* of an interpreter is outside the replaceability walk**
        (`TASKS_M5.md:1128`, and the reasoning sits beside the walk in `.claude/hooks/lib/syspy.sh`
        rather than only in a ledger). Not closed because a component-by-component canonicaliser in
        `sh` is code whose bugs are silent in the dangerous direction, in the one function every
        guard's integrity rests on, and it could not be tested by an unprivileged test.

11. - [ ] **Whether `src/secrev` is *held* to importing no process module** (`TASKS_M5.md:1110`). A
        `STACK.md` §2.1 amendment and the owner's to take: §2.1 forbids a shell *string*, not the
        module, and `self_check.py` needs `subprocess` in `ALLOWED_IMPORTS` to pass its own control
        test. The stricter reading is defensible. Nothing in M6 depends on the answer.

12. - [ ] **`settings.local.json`'s grants, which the owner will narrow themselves — recorded, and
        the file is not edited** (`TASKS_M5.md:556`). `instruction.write_outside` fires 38 times on
        it: it grants this session `Write` and `Edit` on `~/.claude/**` — including
        `~/.claude/.credentials.json` — and on `~/.bashrc`, `~/.zshrc`, `~/.profile`,
        `~/.cursor/**`, `~/.codex/**`, `~/.gemini/**` and `~/.agents/**`. Exactly FR-3.13 class 5
        and `fs.agent_config_write` asking their question, and the answer is "yes, deliberately, by
        the owner" — a P4 resolution rather than a defect. It is recorded because the file is
        gitignored, so **nothing in the repository states it**: the guards in `.claude/hooks/` are
        written as though agent-configuration directories were out of reach, and on this machine
        they are not.

**One item carried as a remembered class rather than as a task.** `recon.py` had no `coverage_gaps`
line about the catalog's own layers while every other source stated its limits there — closed in M5
with `_CATALOG_LAYER_GAPS`, and listed in `TASKS_M5.md:718` because the class outlives the fix: **a
gap recorded only where a human happens to look is half a gap.** M6 writes a procedure, which is the
place a reader happens to look, so the class is live for this milestone in particular.

---

## Raised between M5 and M6, in the dependency queue

Six Dependabot pull requests were triaged, merged or superseded between M5's merge and this brief
(#19, #24, #25, #26, #28, #29, with #18 and #27 closed in favour of regenerated commits). Three
findings came out of that work and none is a defect in anything M5 or M6 adds.

13. - [ ] **`tests/test_catalog_timing.py`'s ratio assertion cannot separate the noise from the
        defect it guards against.** It failed twice on `gate (macos-latest, py3.12)`, reaching
        **4.7x** against a bound of 3.0, while the defect the test exists to catch is 3.5x. The
        module's own docstring argues for the absolute bound used everywhere else in the file —
        *"a ratio assertion would flake without ever being wrong about anything"* — and this one test
        asserts a ratio anyway, because a ceiling cannot see shape.

        **Two candidate fixes were tested and both failed**, which is the part worth keeping:
        best-of-3 under 24 competing processes had the identical worst case (2.38x) and one run
        deflated to 1.55x; and `process_time` tracked `perf_counter` to two decimals under 48
        (2.45x both), so it is **not scheduler wait** but real CPU cost per byte rising under cache
        pressure — a cache cliff sitting between the test's 40 KB and 80 KB legs. No clock choice
        fixes it. The replacement is to **count work** — bytes hashed, proportional to K×N — rather
        than to time it, which is a change to how the invariant is asserted and not a threshold
        tweak. Pre-existing, so the harness rule applies: the owner schedules it.

14. - [ ] **The gate does not print the tool versions it ran with.** `scripts/check.sh` installs and
        runs `ruff`, `mypy` and `pytest` quietly, so "which ruff enforced this" is not readable from
        a green log — and the whole reason `.github/requirements/dev.txt` is pinned is that the rules
        the gate enforces must not change without a commit explaining it. A green run proves a
        toolchain ran; it does not say which. This was found the hard way in the same queue: a local
        `.venv` holding ruff 0.16.5 and mypy 2.3.1 — behind even the pre-#25 pin — produced a green
        gate that spoke for the wrong toolchain, and nothing in its output said so.

15. - [ ] **Two labels `.github/dependabot.yml` declares do not exist**, so every Dependabot PR opens
        unlabelled and the bot comments that it could not apply them. `dependencies` and `ci`; two
        `gh label create` calls, offered to the owner and not yet taken.

---

## Raised during M6, not fixed here

16. - [ ] **Two prose enumerations of the Bash guard's remit are maintained by hand and are already
        incomplete.** `CLAUDE.md:391` and the hooks table at `:590` both say a write to
        "`src/`, `patterns/`, `surfaces/`, `structure/`, `scripts/` or `.claude/`" is refused.
        Measured when M6 added a protected path: both were **already missing `threat-models/` and
        `tests/golden/`** before this milestone touched anything, so they were incomplete by two
        entries and are now incomplete by three.

        **This is a solved problem one layer down, and the fix did not travel.**
        `bash_guard.PROTECTED_DISPLAY` exists precisely because the guard's own refusal message
        enumerated the list by hand and had drifted — it omitted `threat-models/` from the moment
        that directory was protected, so the guard refused a path its own explanation said was not
        covered. The remedy was to derive the prose from the one definition. These two lines are
        the same drift in the document a reader reaches for first, with no derivation available
        because it is Markdown.

        Recorded rather than fixed under the rule above: the incompleteness predates M6, and
        *incomplete* and *false* are different findings (item 3 carries that distinction). What M6
        did fix is the claim it made false — H-4's authoritative enumeration, in `STACK.md` §8 and
        `CLAUDE.md`'s H-4 bullet, both of which now name the new path. The shape of a real answer:
        one list in a document, or a test that reads `bash_guard.PROTECTED` and asserts every entry
        appears wherever the set is spelled out — which is the fourth enforcement shape item 9
        describes, pointed at prose instead of at a deprecated name.

17. - [x] **The `Write`/`Edit` guards report instead of asking or blocking** (owner decision,
        2026-11-29; `STACK.md` §8 **H-10**). The reason is not ergonomic trimming: installed as it
        was, the project **could not be developed**. `scope-guard.sh` raised a dialog on every write
        under `.claude/`, `spec-guard.sh` on every edit to a binding document, and
        `self-application-guard.sh` blocked outright — so the working answer was to remove the
        harness, and a control that gets uninstalled protects nothing. That is H-1's collapse
        arriving by a social route rather than a technical one.

        An intermediate version asked **once per session** and kept a ledger of answers
        (`hook_ack.py`, `ack-record.sh`, three `syspy.sh` helpers, a `session_id` field in
        `hook_input.py`). It was a compromise on the *quantity* when the objection was to the
        design, and it is gone — with nothing asking there is no answer to remember. Removed in the
        same change rather than left as a mechanism with no caller.

        What replaces the checks: `scripts/check.sh` (pre-commit `--fast`, pre-push and CI in
        full), `commit-review.sh` **unchanged and still asking** once per commit with the whole
        staged set, and `bash-guard.sh` **unchanged in polarity**. Each of the three guards keeps
        exactly one refusal — "I cannot speak", meaning a missing library, an unreadable payload or
        a note that cannot be emitted — because `exit 2` is the only way a PreToolUse hook is heard
        when it exits non-zero, and a write that is neither reported nor questioned is the one
        outcome this mechanism must not produce.

        The cost, stated rather than argued away: a milestone writing outside its remit is now a
        line of text, and nothing stops an agent that does not read it.

18. - [ ] **`git diff --output=<path>` writes, and the guard classifies it as a read.**
        `READ_ONLY_GIT` holds `diff`, `log`, `show`, `status` and `blame` by **subcommand**, so
        `git diff --output=src/secrev/cli.py` is permitted against a protected path. Measured, not
        theorised — three spellings pass (`git diff`, `git show`, and `git log`, which ignores the
        flag but is admitted by the same route).

        **Pre-existing, and inconsistent with a decision this file already made.** `find` is
        deliberately absent from the read-only set because it carries `-delete` and `-exec`, and
        admitting it "minus those flags" would be a denylist over flags (P3). `git diff` carries
        `--output`, and it was admitted anyway. Found while defeat-verifying the `|` pipeline
        exception (H-8), which is **not** where the hole is: every pipeline probe behaved, including
        fourteen that had to refuse.

        The shape of a real answer is an **allowlist over flags**, which this file already does
        twice — `STAGE_FLAGS` for `git add`, and "no flag after the interpreter" for the execute
        category. A denylist on `--output` would be the `find` mistake in a third place. Recorded
        rather than fixed because it predates this change and tightening it is friction in the
        direction the owner has just ruled against; it wants its own decision.

19. - [ ] **`git apply` reaches the working tree and the guard never sees it**, because the trigger
        is a test over path spellings and `git diff | git apply` names no protected path. This is
        the KNOWN LIMIT `bash_guard.py` already records in its own words — a glob, a variable or a
        `cd` defeats the trigger the same way — so it is listed here as a measured instance of a
        documented class rather than as news. The limit is why `STACK.md` §8 H-2 says enforcement of
        the harness's own files belongs to layers that do not read shell text.

---

## Open questions

They live in `BRIEF_M6.md` §6 while they are questions, and move here with their answers when they
are decided — the division M5 used, and the reason is that a brief records what the milestone *is*
for while a ledger records what was *settled* and when.

Q1 where `SKILL.md` lives and what the skill ships · Q2 whether the Phase 2 gate is prose or
mechanism, which is the conflict this brief raises against FR-2.2 · Q3 whether Phase 6 and
`references/severity-matrix.md` are M6's · Q4 whether `SKILL.md` joins the protected set · Q5 what
M6 owes AC-11, which only an eval can close · Q6 what the procedure may assume about containment
while M11 owns it.
