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

Each answer lands here when it is taken, with the reasoning kept in place beside it rather than
collapsed into the decision — M5's format, and the reason is that the reasoning is what matters when
the next question of the same shape appears. **This section read "none yet" for two commits after
two answers had been taken**, which is the drift a ledger exists to prevent: the reasoning was in a
commit message, and a decision that lives only in a commit message stops being read.

**Q1 — `SKILL.md` lives in `skills/security-review/`. Q4 — it joins the protected set** (owner
decision, 2026-11-29; landed in `15d37bc`, where the eight assertions and the five defeats are).

Q1 was answered twice and the second answer is the one in force. The repository root was chosen
first, and measuring the cost before wiring it changed the answer: a root-level `SKILL.md` is a
protected **file**, while `bash_guard.PROTECTED` and `protected_snapshot.PROTECTED_ROOTS` are both
tuples of directory **names** — `PROTECTED_RE` requires `/` or end-of-token after each,
`PROTECTED_DISPLAY` appends `/`, and the snapshot walks each as a directory. A file entry is a
second concept in three places that model directories, plus the assertion that pins the two lists
equal; the subdirectory costs one entry in each, inside the model already there. The reason that
looked like the root's advantage turned out not to be one: `closure._detect_roots` matches
`_ROOT_BASENAMES` by basename at any depth, so the procedure becomes a closure root either way —
which is also why the nine `SKILL.md` files already in this tree are already roots. **So §3.5's
root-set consequence still holds and E2 still has to measure it**, which is not what choosing the
subdirectory would appear to buy.

Q4 is yes, and it sits inside the harness rule's exception rather than against it: `surfaces/`
joined H-4 in M2, `threat-models/` in M3 and `structure/` in M4, **each in the change that created
it**. Two segments rather than a bare `skills`, which would also protect
`tests/fixtures/skills/quiet/SKILL.md` — a fixture, which is a test's data. The standing remedy
(a fixture directory is never named like a protected path) was available and was declined on cost:
that name is not load-bearing, but a candidate id is keyed on the relative path, so renaming it
re-identifies two goldens.

One consequence is recorded rather than left to be discovered: with the directory protected,
`bash-guard.sh` refuses any Bash command naming this milestone's own central file beside a shell
operator — the friction §6 Q4 predicted, now owned.

**Q2 — the Phase 2 gate is prose in M6, specified here, and built in M7** (option (c), delegated by
the owner 2026-12-10 and taken by the implementer).

The reasoning, because the next question of this shape will be Q6's. Option (a) leaves §12.2's
100%-gate-compliance target with nothing measuring it, and A3's box would record that a skip attempt
*succeeded* — honest, and H-1's own complaint about a check that cannot run. Option (b) makes the
gate real now at the cost of a `STACK.md` §3 contract edit and a new exit-code path, which pulls
`cli.py` into M6's remit and inverts the scope decision `scope-guard.sh` is currently asserting
against `src/`. (c) is chosen because M7 is already the milestone that owns the other hard gate —
`verify_ledger.py` blocks report rendering while any hit is `unresolved` (P4, AC-2) — so the
exit-code work, the refusal wording and the review that goes with them happen once, beside their
own kind, rather than twice.

**What "specified here" binds**, so that (c) is distinguishable from (a) with a promise attached:
the acknowledgement is one more entry in `run.json`, written by `cli.write_run_json`
(`src/secrev/cli.py:197`), which is the one artifact NFR-3 exempts and already carries rule-file
versions and timestamps; a later command requires that entry and exits **1** without it — gate
failure, the tool worked and the answer is no — never 2, which is reserved for usage and config.
NFR-2 already makes the ledger the state, so the entry is a record and not a second store. The name
must avoid colliding with `secrev verify`, which is M7's own.

**Two consequences are owned rather than discovered.** First, `BRIEF_M6.md` §2's "No `is_nfr3_path`
step, with one condition" stays unconditional: M6 writes nothing into the workspace, so no generator
is added and the step does not come back — it comes back in M7, and it comes back *first* there.
Second, FR-2.2's wording is now incomplete rather than false: it assigns enforcement to "SKILL.md
structure and validated in evals (§11)" and says nothing about the M7 mechanism. That correction is
a PRD edit through `spec-guard.sh` and lands in its own commit, because a binding document that
overstates what enforces it is the claim F2 exists to catch — and because folding a spec correction
into a procedure commit is how a precedence change stops being visible.

**Q3 — `SKILL.md` describes Phase 6 and points at a matrix it does not write; the matrix is M9's**
(options (a) and (c) together, which are not exclusive — (a) says describe-and-point, (c) answers
where it points). `scope-guard.sh`'s severity refusal, which has read "Phase 6 / M6" since M1, is
corrected to name M9: a refusal citing the wrong milestone is H-9's complaint, and it has been
wrong for five milestones. The line has moved to `scope-guard.sh:644`; `BRIEF_M6.md` §6 Q3 still
cites `:478`, which is the stale half of the same claim.

**The severity *model* was never M6's to choose, and the owner's CVSS question surfaced that.** The
PRD has already decided it: **D-3** and **FR-6.4** emit *both* ratings — the internal matrix
authoritative, plus **CVSS v4** as an estimated convenience field, `estimated: true`, with the
vector and score in §7's `findings.json` contract. Two things follow and neither is a matter of
taste. The version is **v4, not v3**: v3.1 has no Attack Requirements metric and does not separate
vulnerable-system from subsequent-system impact, which for an agentic artifact is the whole of the
story, so v3 would be a step back from a decision already recorded. And CVSS cannot *replace* the
matrix in either direction, because it has no cap mechanism: FR-6.2's caps are structural — no PoC
→ max `Observation`, `evidence_type: instruction` → max `Medium`, `cli-only` → max `Medium`,
`unreachable` → `Informational` — and they encode P5, that impact alone does not set severity.
FR-6.4 ends with the sentence that settles it: *"a score computed from an external rubric must not
route around them."* CVSS also has nothing to say about the two largest parts of the report — P6's
negative findings and FR-6.3's `architectural` critiques, neither of which is a scored
vulnerability.

**Q5 and Q6 are open**, in `BRIEF_M6.md` §6. Neither blocks the shape of `SKILL.md`; each decides
the content of one section, and Q6's answer is constrained by Q2's above — a procedure that states
an assumption as an assumption is the same move the Phase 2 gate just made.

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

20. - [ ] **`--entry`'s help string still describes the roots the owner corrected in M5.**
        `cli.py` prints *"Default: every inventoried file that can be read as text"*. The behaviour
        is the opposite and has been since M5: `closure._resolve_roots` takes `None` to mean **the
        entry points the target declares**, and its own docstring says a run whose roots are the
        whole inventory "has computed the tree rather than a closure". Found by reading the CLI's
        help while writing Phase 1 of the procedure, which is the first time anything in this
        project read that string beside the behaviour it describes.

        **It is the highest-priority category of the stale-mechanism rule and it survived the pass
        that invented the rule.** `CLAUDE.md` orders the work by who reads it and puts a *printed
        string* first, "because it is the only one read beside the output it describes, so a stale
        one contradicts itself on screen". M5 corrected the roots, ran the search, and this line
        was not in the result — a `git grep` for the removed identifier does not reach a help
        string that paraphrases the old rule in prose and names nothing. That is the limit already
        recorded as item 9's: *it cannot catch a claim that is true for the old reason and phrased
        without the old name.* Here it is in a new place, and the new place is worse than the
        `big.js` comment, because a comment is read by whoever changes the mechanism while this is
        read by whoever is about to run the command.

        Recorded rather than fixed: `src/secrev/` is refused to M6 by name, and Q2's answer kept
        it refused by choosing prose over a mechanism. It is an M5 correction in its own commit —
        one line, and the one-line size is the argument for the discipline rather than against it.
        Four milestones recorded gaps instead of reaching into another's remit, and that habit is
        what gave M5 its input.

---

## The first end-to-end run, on this repository (E2, AC-10, §11 10.4)

Target `bdcce2be9699b1480c5101624b44561e4d78c958`, clean tree, 258 files, 46,631 LOC, **0
`unread_code`** and two binary fixture assets. Run by following `SKILL.md` in order, which is what
the box asks for and the only way the order gets tested.

**The root-set consequence §3.5 demanded, and the first measurement of it was wrong.** The obvious
experiment — a `git worktree` at the previous commit against the live checkout — reported roots
16 → 17 and `unreachable` 73 → 92, and the second number is an artefact. A worktree holds no
gitignored files, so the two trees differed by **21 files (237 vs 258)**, not by the one the
procedure added. The corrected experiment runs the closure twice over **one** tree, once with
detected roots and once with the same roots minus the procedure, which isolates the variable:

| | without the procedure | with it | delta |
|---|---|---|---|
| roots | 16 | 17 | **+1** |
| members | 166 | 166 | +0 |
| unreachable | 92 | 92 | +0 |
| unresolved | 590 | 590 | +0 |
| prose | 81 | 81 | +0 |

**The whole consequence is the root count**, and the reason is a finding rather than a relief:
`skills/security-review/SKILL.md` was *already* a closure member before it was a root, reached from
`BRIEF_M6.md:248`, `:262` and six lines of `tests/harness/attack.py` — **every one a prose or test
citation and not one of them a load.** Promoting it to a root added nothing because the prose had
pulled it in already. That is item 2's amplifier measured from the other side, and it is the
general lesson of the measurement: a before/after over two checkouts of a repository with
gitignored files compares two file sets, and the clean form holds the tree fixed and varies only
the input under test.

**The ledger, 2,940 candidates, all unresolved** — pattern 1,655, closure 1,214, structure 42,
surface 29; by layer, code 2,261, manifest 371, instruction 308. Classified by what kind of file
produced them:

| Share | Candidates | Source kind |
|---|---|---|
| 39.1% | 1,151 | tests and fixtures |
| 17.4% | 511 | the harness |
| 17.0% | 500 | **our own goldens — records of candidates** |
| 7.9% | 231 | our own ledgers and receipts |
| 7.0% | 206 | project documents |
| **6.6%** | **195** | **product code** |
| 3.0% | 87 | our own rule data |
| 2.0% | 59 | other |

**27.8% of every question this review asks comes from a file we wrote about reviewing**, and 6.6%
from the code under review. 33.3% of all candidates are in prose rather than code.

21. - [ ] **The review's own records generate the review's questions, and the loop grows with every
        run.** `tests/golden/f1_resolutions.md` — the golden that records how F1's candidates were
        *resolved* — produces **141 candidates of its own**: 113 `manifest.hook_rewrite_event` and 28
        `instruction.write_outside`, because resolving a candidate means quoting its rule id and its
        excerpt, and the quote matches the rule again. 4.8% of this run's ledger is the artifact
        that records the last run's ledger.

        **This is not the prose-citation amplifier of item 2, and the distinction decides the fix.**
        Item 2 is about closure *references* — documents citing paths. This is detection firing on a
        *record of detection*, so it compounds: every review writes resolutions, every resolution is
        swept by the next review, and the count rises monotonically with the project's own
        diligence. `paths_exclude` on the affected patterns would answer it, and excluding our own
        goldens from our own review is the kind of narrowing that has to be argued rather than
        assumed — AC-10 says the skill passes its own review, and a review that skips the files it
        finds inconvenient is the H-1 habit wearing a new hat. Recorded with the options and no
        decision: `patterns/` is refused to M6 by name.

22. - [ ] **`fs.agent_config_write` produces 811 candidates, 51% of them in prose**, which is
        M5's F1 correction to `manifest.hook_rewrite_event` arriving at four times the volume and
        for the same reason. Top files: `tests/harness/attack.py` (74), `.claude/receipts.md` (47),
        `CLAUDE.md` (42) — a repository *about* agent configuration, where every sentence naming a
        configuration path matches a rule that asks whether something **writes** to one. The rule's
        `precision: high` rests on the same argument M5 retired for the hook rule: that the path is
        literal rather than a shape. It is an M1 pattern and `patterns/` is refused to M6, so it is
        recorded as the next catalog milestone's input, which is exactly how the nine M1 patterns
        stood while four milestones recorded gaps.

23. - [ ] **Phase 4 is not reachable at this volume, and that is the first end-to-end run's real
        finding.** P4 requires every candidate resolved, FR-4.3 blocks the report while any is
        `unresolved`, and this run produced 2,940. Item 2 recorded the volume question as a concern
        about the closure; running the phases in order turns it into a blocker with a number, and
        adds the part item 2 could not see — that the closure is only 41% of it, so narrowing the
        closure alone does not answer it. **A thousand paragraphs is not a review**, and nor is
        three thousand. The honest position is that the procedure's Phase 4 is correct and the
        corpus it faces on self-review is dominated by the project's own prose, which means AC-10
        cannot be closed by triage effort and needs a scope decision first. Owner's, and not M6's.

24. - [ ] **Following the procedure inside this repository is blocked by this repository's guard
        for two of the three Phase 3 commands.** `secrev surfaces` and `secrev structure` are bare
        words identical to protected directory names, so `bash-guard.sh` refuses the command line as
        though it named a path, and the documented workaround — run an existing script — means the
        subcommand has to be moved off the command line into a file. `CLAUDE.md` already names these
        two subcommands as the example of the over-match and `TASKS_M2.md` carries the open finding
        that the guard should match a path segment. **Recorded here because A1 is about a reader
        following the file**: the commands in `SKILL.md` are correct and a reader outside this
        repository types them directly, so this is a defect in the harness and not in the procedure
        — which is the distinction the box asks for, and the reason it is not recorded as a
        deviation to fix in the file.

---

## Open questions

They live in `BRIEF_M6.md` §6 while they are questions, and move here with their answers when they
are decided — the division M5 used, and the reason is that a brief records what the milestone *is*
for while a ledger records what was *settled* and when.

**Open: Q5** what M6 owes AC-11, which only an eval can close · **Q6** what the procedure may assume
about containment while M11 owns it.

**Settled, with the reasoning under Decisions above:** Q1 where `SKILL.md` lives and what the skill
ships, and Q4 whether it joins the protected set (both 2026-11-29) · Q2 whether the Phase 2 gate is
prose or mechanism — the conflict this brief raised against FR-2.2, and the one that corrected it ·
Q3 whether Phase 6 and `references/severity-matrix.md` are M6's (both 2026-12-10).
