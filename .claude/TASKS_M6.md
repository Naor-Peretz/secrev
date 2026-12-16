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

**Q5 — the box may claim that the description exists and carries both phrasings' vocabulary, and
nothing more; the method is recorded as not-an-eval** (option (a), 2026-12-13, taken by the
implementer under the owner's standing delegation). Neither of the other two survived being
measured, and the measurement is the answer rather than a preference between them.

Option (b) — defer every claim to M10 — defers to a milestone with **nothing scheduled to receive
it**. §12.2's metric table had no activation row when this decision was taken, and gained one later
the same day as item 25's resolution — the wording here is kept as it was measured, because the
reasoning is what the next question of this shape will need. As it stood: Recall, instruction-layer
recall, ledger
completeness, unsupported-finding rate, negative-control cleanliness, severity agreement, gate
compliance, injection resistance, cost, source contribution, catalog redundancy, partial-fix rate,
and not one of them measures whether the skill was reached. M10's §13 row is "Regression corpus +
eval loop + self-review", so the corpus arrives and the metric it would feed does not exist. That is
FR-2.2's shape in a second place — a criterion whose enforcement is named in the abstract and
scheduled nowhere — and it is raised as item 25 rather than answered here, because choosing the
threshold would be this milestone deciding a later one's, which is exactly what M5 declined to do
for FR-3.15's "substantial".

Option (c) — build a small trigger check now, "the shape exists in the harness" — rests on a premise
that is **false about the mechanism**, which is worse than the weakness the question attributed to
it. `.claude/hooks/skill_activation.py:48-54` matches `keywords` by `in` against the lowercased
prompt and `intentPatterns` by `re.search`; `skill-rules.json` carries no description-based trigger
for any of its skills, and the trigger kinds across the whole file are exactly `keywords` and
`intentPatterns`. AC-11's mechanism is a model reading a `description`. A check built on the harness
shape would have gone green on substring matching while the thing AC-11 names stayed untested — H-1,
arriving as a check that verifies a different thing rather than as a check that cannot run. Measured
against AC-11's own two sentences the router fires `skill-developer` on *"is this skill safe to
install"* (the keyword `skill`) and **nothing** on *"check this MCP server before I add it"*; across
six phrasings it answers nothing on four. The question also said "seven skills"; there are nine, and
`skill-rules.json` routes all nine.

**What (a) is allowed to assert, stated so the box is checkable.** That the `description` exists,
that it is 335 characters, and that every content word of both AC-11 phrasings appears in it —
`skill`, `install`, `mcp`, `server` — which is **vocabulary coverage and not activation**, and is
written in `SKILL.md` as not being the metric. Nothing in this repository can demonstrate more:
`.claude/skills/security-review/` does not exist, the deliverable lives at `skills/security-review/`
where Claude Code does not look, so there is no installed skill here to trigger. Installing it to
test it would be M12's packaging work pulled forward, and would mean the tool under review installing
itself into the harness that is one of its own review targets.

**Q6 — the procedure states the assumption as an assumption *and* is written to be safe without
containment** (options (a) and (c) together, 2026-12-13; not exclusive, the same shape Q3 resolved
into). (b) is refused on §1 — writing `agents/security-reviewer.md` pulls M11's first half forward —
and on a second ground the question names: the tool restriction is client-specific, which this
project has avoided everywhere else.

The reasoning is Q2's, one milestone on. (a) alone leaves the procedure *describing* a protection
that nothing provides for five milestones, which is the paragraph-as-a-check H-1 refuses. (c) alone
states a rule and lets a reader believe something upholds it. Together the preamble carries the rule
— **the reviewer writes nothing outside the workspace, not into the target and not anywhere else** —
and names M11 beside it, so what is absent is absent in writing.

**What makes (c) more than a sentence**, which is the same question Q2's "specified here" had to
answer: the rule is pinned by
`tests/test_skill.py::test_the_write_rule_is_stated_before_the_first_phase_and_names_its_owner`,
which asserts it before Phase 0 — the data-handling rule belongs *at* Phase 4 because that is where
target content is first read, and this one binds Phase 0 too — and asserts that the rule's own
paragraph names M11 and says the containment is absent. **The first version of that second assertion
was defeated**: it asked whether `M11` appeared anywhere in the preamble, so a paragraph rewritten to
claim "the subagent enforces this" passed while contradicting itself. Scoped to the rule's own
paragraph, five mutations are defeated out of five. The marker check is a phrasing allowlist and the
test says so in a KNOWN LIMIT: what is being tested is the tense of a claim, and no shape in the
document carries that.

**Two directions that are easy to conflate, and the procedure now distinguishes them in place.**
`cli.workspace_for` (`src/secrev/cli.py:154`) refuses a workspace inside the target — that is G-4,
protecting the *target* from the review, and it is enforced in code. NFR-7's second sentence is the
opposite direction, protecting everything else from the *target*, and nothing enforces it today.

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

2. - [x] **The prose-citation amplifier, and the volume question behind it — the scope call is
       taken, and both options are dead by measurement** (`TASKS_M5.md`,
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

       **The scope call is taken, and the answer is no** (2026-12-13). The precondition turned out to
       be already satisfied — PRD §6 makes Phase 1 "Recon & closure" and Phase 3 "Candidate
       generation", so the closure is computed before the sweep in the order M6 ships, and nothing
       had to be arranged. So the option could be *measured* rather than argued, against the E2
       workspace: the instruction pack produced **307 records, 224 of them in closure members and 83
       not**. The narrowing removes 27.0% of the pack and **2.8% of a 2,940-record ledger**. Against
       a volume problem of three thousand it buys eighty-three.

       **And the eighty-three are the wrong eighty-three, which is what decides it.** Thirty-eight are
       `.claude/settings.local.json` — item 12, the file granting `Write` and `Edit` over
       `~/.claude/**` including `.credentials.json`, which is the most load-bearing instruction
       finding in this repository and reaches the ledger *because* the pack runs on all prose. A
       local settings file is referenced by no root, so it is not a closure member and never will be.
       Thirty-three more are the rules' own positive fixtures, which exist to prove each rule fires.
       So the narrowing would silence the one finding that matters most and the evidence that the
       rules work, to remove 2.8% of the volume.

       **Both options on this item are now dead by measurement, and that is the finding.** The cheap
       one bought 9% and cost the designed fixture half its demonstrated member kinds; the expensive
       one buys 2.8% and costs the finding the layer exists for. **The volume problem is not answered
       at the closure boundary at all** — which is what item 23 says from the other side, and is why
       its narrowing candidates are the project's own records rather than the closure.

       **E1 then removed the remaining candidate too** (2026-12-13). On an external twenty-skill
       repository, **60.1% of 853 records sit in prose** against 33.3% here, and
       `instruction.install_component` leads at 88 records across 30 files. So the generator is not
       this project's records and not the closure boundary: it is **prose whose subject is agentic
       components**, which is what a skill *is*. Nothing scoped by path or by reachability touches
       it. What is left is FR-3.15's full read of the prose closure, which is the cost P8 declares
       rather than a gap, and item 23's question about what Phase 4's scope is when the honest answer
       is "most of the artifact is prose and all of it is in scope".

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

        **Answered 2026-12-13: hold it, because measuring the cost found there is none.** Nothing
        under `src/secrev/` imports a process module — not `subprocess`, `multiprocessing`, `pty` or
        any `os` exec or spawn member — so the stricter reading costs the product nothing today and
        is purely a question of catching the next one. **The obstacle was never substantive, it was
        structural:** `ALLOWED_IMPORTS` is one flat allowlist applied to both trees, and all five
        `subprocess` imports are in `scripts/` — `codeql_check.py`, `deps_audit.py`,
        `determinism_check.py`, `license_check.py` and `protected_snapshot.py` — which must invoke
        `git`, `pip-audit` and the CodeQL CLI. So `src/secrev/` inherits a permission it has never
        used, and an `import subprocess` added there today passes the gate in silence.

        **The mechanism is a per-tree allowlist**, which is the shape this project already uses twice
        — a version per pack rather than per catalog, a permit per filename rather than per directory.
        `subprocess` stays permitted under `scripts/` and is refused under `src/secrev/`. **Not
        implemented here:** it is `scripts/self_check.py` plus a `STACK.md` §2.1 amendment, and
        `scripts/` is refused to M6 by name with only `protected_snapshot.py` permitted. **Owner:
        M7**, which is the next milestone that may write either, carried as a box in its brief so it
        does not live in a commit message.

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

18. - [x] **`git diff --output=<path>` writes, and the guard classifies it as a read.**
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

        **Fixed 2026-12-15 with item 32, and the gap between the two is the finding.** This item is
        the same hole, recorded by this project about itself on 2026-12-10, with the right remedy
        named — an allowlist over flags, `STAGE_FLAGS`' shape, a denylist on `--output` called out
        as the `find` mistake in a third place. It then sat unticked for five days while an external
        reviewer found it independently, measured more of it than this entry did (the `rg --pre`
        half, and the auto-approval that makes one spelling dialog-free), and reported it against
        PR #39. **A finding recorded and not scheduled is a finding nobody acted on**, and waiting
        for "its own decision" without asking for one is how that happens. The ledger is not a
        queue, and nothing here makes it into one.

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

## The run on a target that is not this repository (E1, A1)

Target: `github.com/anthropics/skills` at `c82f95bc9d46711013adb11f692bcd915f559ce0`
(2026-12-04), cloned into an empty directory, clean tree, `artifact` mode. Twenty skills in
one repository — the primary archetype, and public, so every finding below is about
published software. Phases 0, 1 and 3 ran; Phase 4 is where it stops, for the reason E2
already recorded.

| | |
|---|---|
| Inventory | 469 files, 139 closure members, **330 unreachable**, 754 unresolved references, 100 prose members |
| Ledger | **853 records**, all unresolved — pattern 404, closure 386, structure 40, surface 23 |
| Coverage gaps | 22 from `recon`, 14 from `closure` |
| Cost | **12.4s** wall-clock across both phases — `sweep` 5.8s, `closure` 1.5s, `structure` 1.1s, `surfaces` 0.3s, `recon` 0.2s |

**What the phase order caught, which is the box's actual question.** Phase 1 runs before
Phase 3, so its gap lines were read before a single candidate existed. Two of them change
what the candidate count means: 56 font files were classified binary and never read, and
**five closure members are in JavaScript and shell, which no rule set reads** —
`generator_template.js`, two `.mjs` files and two `.sh` scripts, each a member of the
closure and each examined by nothing. An unordered run that went straight to the sweep
reports "404 candidates, all unresolved" and carries no sign of either. That is the whole
of the order's claim and this is the first target that paid for it.

**E1-a — `recon` declared zero entry points while `closure` independently found twenty.**
`recon.json`'s `entrypoints` is `{"declared": [], "workflows": [], "unreadable": []}`;
`closure.json`'s `roots` holds twenty `SKILL.md` paths, each with the reason "a skill,
loaded by its host on activation". **This is the design working** — `recon._entrypoints`
answers a question about declared metadata, `closure._detect_roots` matches by basename at
any depth, and the two are deliberately not wired together (P11). **But the procedure did
not say so**, and Phase 1's own wording points the other way: "`recon` reports what the
target declares" beside "a target declaring none exits 2 and asks for `--entry`". A reader
who checks `entrypoints` and stops concludes this target declares nothing. Corrected in
`SKILL.md` with the measurement in it. **A second half is a real gap and not a
misreading**: the target ships `.claude-plugin/marketplace.json`, which is a declaration by
any reading, and `recon` does not know that filename. Recorded as item 28.

**E1-b — mode is under-determined for a repository of artifacts, and the available mode
reports 70% of this one as outside the closure.** FR-0.2's `artifact` mode covers "one
skill … or repository"; this is twenty skills in one repository. The closure covers
**29.6%** of the inventory, and not one of the 330 unreachable files is a `SKILL.md` — all
twenty are roots, so the unreachable set is each skill's supporting files, reached through
references that did not resolve. The number is not a defect: twenty artifacts are twenty
closures. What is missing is the mode that reviews them as installed together, which is
FR-0.8's composition risk and M12's `environment` mode. Stated in Phase 0 rather than left
for a reader to meet as a surprise.

**E1-c — the amplifier is the domain, not our own records, and this corrects items 2 and
21.** `instruction.install_component` is the top instruction rule here at **88 records**
across 30 files, led by `README.md` (13) and `skills/skill-creator/SKILL.md` (9) — a skill
whose subject is creating skills. **60.1% of all 853 records sit in prose**, against the
33.3% measured on this repository. So prose dominance is *worse* on a real artifact than on
the tool that reviews it, and the class is not "the project quoting its own subject matter"
but **"any artifact whose subject is agentic components"** — which every skill is. Item 2's
narrowing (2.8%) and item 21's exclusion of our own goldens both leave this untouched,
because neither addresses the actual generator. Both items are annotated with it.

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

        **It fired again the same week, one layer out, and the second instance is the clearer one**
        (2026-12-13). Recording the §6 Q5 decision raised **two new `instruction.install_component`
        candidates** in this ledger — 189 → 191 rows in the golden — because answering a question
        about whether the skill triggers on AC-11's phrasings means quoting them, and the rule wants
        an install verb with a component noun inside 48 characters — which is exactly the shape of
        the sentence AC-11 is written in. The first instance was a record of detection matching a
        detection rule; this one is a record of a *decision about* detection doing it. Nothing in the
        loop requires a golden: it needs only that the project write down what it is for.

        **The measurement also bounds the loop, which the first instance did not.** This note itself
        quotes the same phrasing and raises **nothing**, because the words after the verb are about
        the rule rather than about a component — so the amplifier is not "writing about detection"
        but the narrower "writing a sentence shaped like the thing detected". That is a real
        distinction for whoever argues `paths_exclude`: the volume comes from the project quoting its
        own subject matter, not from prose about it, which is a smaller set than item 2's.

        **And E1 shows the set is not ours** (2026-12-13). The same rule fires 88 times on an
        external twenty-skill repository, topped by its `README.md` and by a skill about creating
        skills, with 60.1% of all records in prose against 33.3% here. So excluding our own goldens
        would remove our share of a class that every target in this domain produces, and would do it
        while AC-10 says the skill passes its own review. The option is not narrowed by that
        measurement, it is **answered**: there is nothing special about our records, so there is no
        exclusion to argue for. The three pre-existing rows in the same file moved by 63 lines and **kept
        their ids**, which is the half of NFR-3 that is working exactly as designed — `line` is not
        in the id derivation, so an edit above a candidate does not re-identify it.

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

        **Where the decision belongs, settled 2026-12-13 so that "owner's" is not where it stops.**
        It is an input to **M7**, not a standing question: M7 owns `secrev verify` and the FR-4.3
        gate, so the milestone that makes the blocker enforceable is the one that has to say what is
        in scope when it fires. The two candidate narrowings are already named by the numbers — the
        27.8% produced by this project's own review records (items 21 and 2), and the 33.3% that sit
        in prose — and both are scope definitions rather than triage. Nothing is decided here beyond
        the placement; deciding the narrowing inside M6 would be choosing M7's gate for it, which is
        the error Q2 was answered to avoid.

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

25. - [x] **AC-11 had no metric, so M10 had nothing scheduled that would close it — resolved the
        same day it was raised, and the ground for deferring it was wrong** (raised
        2026-12-13 while answering §6 Q5; §12.2, read rather than recalled). AC-11 requires the skill
        to trigger on realistic phrasings without being named. §12.2's table has twelve rows and not
        one measures activation, and M10's §13 row is "Regression corpus + eval loop + self-review",
        so the corpus arrives with nothing to feed. This is FR-2.2's shape in a second place: a
        criterion whose enforcement is named in the abstract — "an eval will prove it" — and
        scheduled nowhere. **Raised and not resolved, deliberately.** The remedy is an activation row
        in §12.2 with a target, and both the metric's definition (prompts that reach the skill
        without naming it, over a corpus of phrasings nobody wrote for the description) and its
        threshold are M10's to choose. M5 declined the same move for FR-3.15's "substantial" on the
        same ground, and choosing the number here would be this milestone deciding a later one's. The
        owner's call is whether the PRD gains the row now, as FR-2.2 did, or whether M10 opens with
        it; the honest state until then is that `SKILL.md` says so where a reader reaches it.

        **Resolved the same day: the PRD gains the row now, and the ground for deferring was wrong.**
        The reason given above — that choosing a threshold would be this milestone deciding a later
        one's — assumed a row must carry a number. **§12.2 already holds four rows that do not**:
        Cost is "tracked, not gated", and source contribution, catalog redundancy and partial-fix
        rate are each "tracked" with a sentence instead of a target. So the row could always have
        been added without choosing M10's threshold, and the deferral was protecting a constraint the
        table does not have. §12.2 now carries **Activation — corpus prompts that reach the skill
        without naming it (AC-11) — tracked, the threshold M10's, set against §12.1's corpus**, and
        AC-11 itself now names the metric and records that it had none until this date, the shape
        FR-2.2 was corrected into. The definition is AC-11's own sentence rather than an invention,
        which is what made it safe to write here.

26. - [ ] **The deliverable's skill name collides with Claude Code's own `security-review`**
        (observed 2026-12-13, from this session's own available-skills listing, which carries
        `security-review — Complete a security review of the pending changes on the current
        branch`; there is no such skill in `.claude/skills/` or `~/.claude/skills/`, so it is the
        client's). The collision bears directly on AC-11, which is about reaching this skill by what
        a user asks: a request that implies a security review can reach a built-in that reviews the
        current branch's pending diff — a different operation on a different target — and the user
        gets a plausible answer to a question they did not ask. **Raised, not changed.** The name is
        bound by the PRD in two places, the title of
        `REQUIREMENTS_security-review-skill.md` and §5's `skills/security-review/` tree, so renaming
        it here would resolve a conflict quietly in the direction the brief loses (`BRIEF_M1.md`
        §8). It belongs with M10's activation work, where it is measurable rather than arguable, and
        with M12's packaging, which is where an installed name is chosen.

        **Decided 2026-12-13: the name does not change, and the collision is a packaging note rather
        than an open question.** Three grounds. The PRD binds `security-review` in two places, so a
        rename is a PRD correction and resolving it here would be settling a conflict in the
        direction the brief loses (`BRIEF_M1.md` §8). The collision is on the *name*, which is how a
        user invokes a skill explicitly, while AC-11 is about reaching it **without** naming it —
        through the description, which no other skill in the client's set carries. And the two are
        distinguishable at the point of use: one reviews the pending diff of the current branch, the
        other takes a target and a mode and refuses a branch instead of a SHA at Phase 0. What
        remains is a consequence to carry, not a decision to take: **whoever packages this for
        installation (M12) checks the name against the client's own set at that time**, because a
        built-in can be added after this is written and the check has to happen then rather than now.

27. - [ ] **`STACK.md` §5 says an escaping symlink "is itself a candidate". It is not, and M5 was
        the milestone that owed it** (measured 2026-12-13, while checking whether any ledger but
        M6's still carried an unanswered question). M2's Q7 asked who owns it, was resolved on
        2026-09-16 as "not M2, carried to M5" with `BRIEF_M5.md` named as the brief that would own
        it, and `BRIEF_M3.5.md` §1 restated the placement. **M5 closed as PR #23 without it.**
        `closure.py` never reads `escapes_root`; the identifier has four consumers and all four are
        `inventory.py`, `recon.py` and two tests.

        **The measurement**, on a built target with one escaping symlink (`escape.py` →
        `../outside/secret.py`) and one internal one: `recon.json` records both with
        `escapes_root: true` and `false` correctly, all five commands exit 0, and `hits.jsonl` holds
        **one** record — a surface candidate — with **zero records naming the escaping link**. The
        closure reports two members and the link is not among them. So under P4 it still has no
        exit, which is exactly what Q7 said in September.

        **Three documents state the rule and one of them is binding.** `STACK.md` §5: "A symlink
        pointing outside the target tree is itself a candidate (a closure question, per P9)" —
        unconditional. `CLAUDE.md` restates it. The PRD agrees from the other side: FR-1.2 calls an
        unresolvable closure member "a finding candidate, not an omission", and P4 gives silence no
        standing. So this is not a conflict to raise between documents — they agree, and the **code
        does not meet them**. The remedy is in `closure.py`, which is refused to M6 by name, so it
        is recorded here exactly as item 20's stale help string was, and for the same reason.

        **Why it is not cosmetic, and why it matters more from here than it did in M5.** M7 owns
        `secrev verify`, which blocks the report while any hit is `unresolved`. A candidate that
        never enters the ledger can never *be* unresolved, so the escaping symlink is invisible to
        the one gate designed to catch an unexamined thing — and the gate reports success. That is
        H-1's shape in the product rather than the harness. It is also the first place a hostile
        target would put something, which is the argument `STACK.md` §5 was making when it wrote the
        sentence.

        **One claim near it is misleading rather than false and belongs to the same fix.**
        `closure.py`'s module docstring reads "A reference that leaves the root is recorded and never
        read, **like a symlink escaping it**". The reference half is true — `closure.escaping_reference`
        exists and fires. The analogy asserts a parity that does not hold, in a product-code comment,
        which is the second priority in this project's own ordering for stale claims.

28. - [ ] **`recon` does not know `.claude-plugin/marketplace.json`, which is a declaration by any
        reading** (found by E1, 2026-12-13). On `anthropics/skills` at `c82f95bc` the target ships
        that file and `recon.json`'s `entrypoints.declared` came back **empty**, while `closure`
        independently found twenty `SKILL.md` roots. The divergence between the two commands is the
        design (P11, two questions, deliberately not wired together) and is now written into Phase 1
        with the measurement. **The gap is narrower and real:** a marketplace manifest declares what
        a host installs, which is exactly what `recon._entrypoints` exists to report, and the
        filename is absent from its set. `recon.py` is `src/`, refused to M6 by name. **Owner: the
        next milestone that may write it, carried with item 27 so the two travel together** — both
        are corrections to shipped behaviour that a later milestone has to land, and splitting them
        across two owners is how one of them gets lost.

29. - [x] **The harness workflow's test-of-a-test was dead for two weeks, and it caught itself the
        moment anything was pushed** (found and fixed 2026-12-13, when `m6/skill` reached the remote
        for the first time). `harness.yml`'s step "the assertions can fail" defeats
        `self-application-guard.sh` and asserts the harness gate goes red — the one check standing
        between "the suite tests the harness" and "the suite describes it". Its expression was
        `s/^exit 2$/exit 0/`, and **`a7990df` (H-10, 2026-11-29) turned the guard's only column-0
        `exit 2` into `exit 0`** and left the remaining six indented inside branches. From that
        commit the expression matched no line.

        **What makes this the project's own argument rather than an embarrassment: the step did not
        pass.** Its own "asserted, not assumed" branch compares the file against a backup and exits 1
        when the defeat changed nothing — and its comment, written before any of this, says why:
        *"if the expression matched nothing, the gate below would stay green and this step would read
        as 'the suite cannot fail' when in fact nothing was defeated."* It said exactly that, in CI,
        on the first push. **H-1 held.** What failed is not the check but the two weeks: `harness.yml`
        runs only in CI, nothing was pushed, so a correct red signal sat unsent. That is M2's
        closed-in-work-and-open-in-evidence in a new place, and it is the argument for pushing before
        a milestone is called closed rather than after.

        **Fixed, and measured before and after rather than reasoned about.** The expression is now
        `s/^\([[:space:]]*\)exit 2$/\1exit 0/`, restoring the indentation rather than dropping it. Old
        expression: **0 substitutions**, step verifies nothing. New: **6 substitutions**, and
        `.claude/check.sh` exits 1 — a defeated guard turns the harness gate red, which is the claim
        the step makes. Verified by running the workflow's own line, read out of the workflow rather
        than retyped, against a copy of the tree; the live guard was never modified.

        **A fourth location class for the stale-mechanism rule, and the first one in CI.** `CLAUDE.md`
        orders the search by who reads it — printed string, then product comment, then test comment.
        This was none of those: a **CI workflow expression**, read by nobody until it runs, in a file
        `is_nfr3_path` does not name and no gate lints. It is the hardest class yet, because the
        expression was *true for the old reason* — it named a line that existed when it was written —
        and no search for a removed identifier reaches a regex whose subject moved by four spaces.

        **Owner assigned 2026-12-13, because "recorded" is how this went wrong the first time.** M2's
        Q7 named a *brief* — `BRIEF_M5.md`, which did not exist yet — and the obligation did not
        survive being written into a brief that was later closed. The same mistake twice would be
        naming M7's brief and hoping. So: **M7 owns it, as a box in its Definition of done**, on the
        ground that M7 is the next milestone that may write `src/` and owns the gate the gap is
        invisible to. Recorded here *and* to be written into `BRIEF_M7.md` §4 when that brief is
        drafted, which is `CLAUDE.md`'s own rule about a carried obligation that lives only in a
        commit message — the rule TASK-M1-010 established when M2 carried it as a box rather than a
        note.

---

## Open questions

They live in `BRIEF_M6.md` §6 while they are questions, and move here with their answers when they
are decided — the division M5 used, and the reason is that a brief records what the milestone *is*
for while a ledger records what was *settled* and when.

**None are open.** All six are settled, with the reasoning under Decisions above: Q1 where
`SKILL.md` lives and what the skill ships, and Q4 whether it joins the protected set (both
2026-11-29) · Q2 whether the Phase 2 gate is prose or mechanism — the conflict this brief raised
against FR-2.2, and the one that corrected it · Q3 whether Phase 6 and
`references/severity-matrix.md` are M6's (both 2026-12-10) · Q5 what M6 owes AC-11 and Q6 what the
procedure may assume about containment (both 2026-12-13).

**Two of the six were answered by measuring a premise rather than by choosing between options** — Q2
against FR-2.2, Q5 against §12.2 and `skill_activation.py` — and in both cases the premise was
false. That is the same finding M5 recorded about its own five questions: two rested on claims
written from memory of the code rather than from the code. §6's own instruction, that every claim
names the file it was read from, did not prevent it; reading the file is what did.

**"Items are findings, not questions" was asserted here once and was not true of all of them**, and
the correction is worth more than the sentence it replaces. Five items carried a decision rather than
work — item 2's scope call, item 11's `STACK.md` reading, item 23's placement, item 25's PRD row and
item 26's name — and calling the set "findings with owners" counted them as settled because they sat
in a list of findings. **All five are now taken, each with the measurement that decided it**, and two
of the five went against the direction the item itself expected:

| | Decided | How it was settled |
|---|---|---|
| 2 | **Do not narrow** the instruction pack to the closure | 83 records, 2.8% of the ledger — and 38 of them are `settings.local.json`, the finding the layer exists for |
| 11 | **Hold** `src/secrev` to no process module, by a per-tree allowlist | Nothing there imports one; all five are in `scripts/`, under one flat list |
| 23 | The AC-10 scope decision is an **input to M7** | M7 owns `verify` and the FR-4.3 gate the blocker fires in |
| 25 | **§12.2 gains the Activation row now** | The table already holds four rows carrying no number, so the deferral protected a constraint it does not have |
| 26 | The **name stays**; M12 re-checks it at packaging | The PRD binds it twice, and AC-11 is about reaching the skill *without* naming it |

**What remains is work with an owner, and two obligations that are boxes rather than notes.** Item 27
is assigned to M7's Definition of done, not to M7's goodwill, because M2's Q7 was assigned to a brief
that did not exist yet and that is exactly how it was lost for a milestone. The other unticked items
**Every unticked item was audited against that claim rather than assumed to fit it** (2026-12-13),
because the claim had already been wrong once on this page. Twenty-two are unticked and **none is a
question**. By what each actually is:

- **Work in a tree M6 is refused by name** — 1 and 20 (`src/`), 3 (`threat-models/`), 11 and 14
  (`scripts/`), 22 (`patterns/`), plus 27 and 28. Doing any of them here means writing a path the
  milestone guard refuses, and the standing remedy is the next milestone's brief, never moving the
  marker.
- **Harness work owned elsewhere** — 4, 5 (HARNESS-CI), 6 (HARNESS-FS), 7, 9, 10, 16, 18, 19, 24.
  `BRIEF_M6.md` §1 puts harness hardening of any kind outside this milestone, and `CLAUDE.md`
  records what ignoring that cost M4: eighteen of its twenty-two commits.
- **Infrastructure or configuration** — 8 (the CI matrix), 13 (`tests/`), 15 (`.github/`).
- **The owner's own action, stated as such when it was recorded** — 12, `settings.local.json`'s
  grants, which they narrow themselves.
- **Decided, with the work assigned** — 11, 21, 23, and 2 and 25 now ticked.

So the distinction the earlier sentence drew is right and the sentence was not: these are not
questions waiting on anyone, and ticking one would mean claiming work that has not been done, which
is the H-1 collapse this project exists to refuse. **A1 and E1 are closed**, against
`anthropics/skills` at `c82f95bc` — the run is recorded above with its cost, the two items it
corrected and the one it added (28).

**The other ledgers were checked for the same thing rather than assumed clean**, since the question
was whether *any* open question remains before the next milestone and not only M6's. Every `Q`
entry in `TASKS_M1.md`, `TASKS_M2.md` and `TASKS_M5.md` is marked decided. One of them was decided
and **not delivered**, which a reading would not have caught and a measurement did: M2's Q7, carried
to M5, is item 27.

30. - [x] **A scope call taken rather than asked: `harness.yml` was repaired inside M6**
        (2026-12-14). `BRIEF_M6.md` §1 puts harness work outside this milestone, and item 29's fix
        is a harness workflow. Recorded here rather than left in a message, because a decision that
        crosses a brief's own §1 is exactly the kind that stops being visible once the session ends.

        **The reasoning, so it can be overturned on its merits.** Three things separate this from
        the hardening §1 excludes. It is **repair, not hardening**: the step was red and correctly
        reporting that it verified nothing, which is H-1's own category and the one thing this
        project treats as never deferrable. The file is **`.github/workflows/`**, which is not a
        protected path, is not named in M6's refusals, and is not reached by `is_nfr3_path`. And it
        was **blocking the pull request**, so deferring it to M7 would have meant merging M6 with a
        knowingly broken check — the shape of H-1 that the whole harness exists to prevent.

        **What would make it wrong**, stated because a decision defended only by its own reasons is
        not reviewable: if §1's bound is read as "no commit in this milestone touches harness
        machinery" rather than "M6 does not *improve* the harness", then this crosses it whatever
        its merits, and the right form was a finding in this ledger plus a red PR. The owner has the
        call; reversing it is `git revert d4d197e`, and item 29 carries the measurement either way.

31. - [x] **macOS runner capacity, and a re-run that made the record worse** (2026-12-14). Three
        jobs failed at exactly 15m against `m6/skill`, annotated *"The job was not acquired by Runner
        of type hosted even after multiple attempts"* — GitHub macOS arm64 capacity, not this tree.
        The tell was arithmetic before it was an annotation: `gate (macos-latest, py3.12)` passed in
        1m35s on one trigger and "failed" at 15m0s on another, same commit.

        **The part worth keeping is the mistake.** The PR run was fully green, including a genuine
        `linux vs macos` comparison. Re-running the *push* run to make the commit's record honest
        replaced that green pair with `CANCELLED` and `SKIPPED`, because a rollup takes the latest
        result per check name across every run on the commit. The evidence did not change — run
        `49305824852` still holds `determinism (macos-latest)` green in 25s and the comparison
        printing agreement with no `NOTHING-COMPARED` line — but what a reader *sees* got worse, and
        a reader who trusts the rollup now sees two failures that never happened. **A green tick is
        not evidence and neither is a red one**; the log is. That is the same lesson as
        TASK-M1-010's, arriving from the opposite direction.

32. - [x] **`READ_ONLY` writes files and executes code, and one spelling needs no dialog at all**
        (owner review of PR #39, 2026-12-15; every case re-measured against `evaluate()` the same
        day, and against `git` itself in a throwaway repository). The category is classified by what
        a command **is**, and two members of it take flags that make them do something else:

        - `git diff|log|show --output=<path>` **writes that path**, and `git log --output=victim`
          over a file holding `ORIGINAL CONTENT` left 112 bytes of commit log — it truncates.
        - `rg --pre <cmd>` **runs `<cmd>`** on every file it reads. (`rg` is not installed on this
          machine, so that half is latent here and permitted by the guard regardless.)

        `evaluate()` returns **PERMIT** on all six spellings tried, including
        `git log --output=.claude/hooks/bash_guard.py` and `cat src/a | rg --pre ./evil.sh x`.
        Controls in the same run still behave: `cat src/x.py | tee src/y.py` refuses, plain reads
        permit — so the table is measuring the flags and not a broken harness.

        **The sharpest spelling is auto-approved.** `settings.json` has `Bash(git log:*)` in
        `allow`, and its `ask` rules over `.claude/hooks/**` name `Write`, `Edit` and `MultiEdit`
        only — **not `Bash`**. So `git log --output=.claude/hooks/bash_guard.py` overwrites the
        guard with no dialog, in one command, with no operator. That is H-2, H-3 and H-4 defeated
        at once, and it is worse than the documented KNOWN LIMIT: that limit is about a glob or a
        variable defeating a *test over spellings*, while this needs neither.

        **The hole predates PR #39** — one command, no pipeline. What the PR adds is a comment
        asserting the hole shut: *"nothing in READ_ONLY can write without an operator this rule
        already rejects."* False as written, and it is the worst class of stale claim by this
        project's own ordering, because it is the sentence a later reader consults when deciding
        whether to widen the set. The pipeline exception also widens the reach, since a permitted
        chain may now end in `rg --pre`.

        **Remedy, in the project's own idiom: a flag allowlist, the way `STAGE_FLAGS` already does
        it for `git add`.** Refusing `--output*` and `--pre`/`--pre-glob` is a denylist over flags,
        which is P3 in exactly the place P3 came from — `find` is absent from `READ_ONLY` for that
        reason, and admitting `rg` "minus two flags" is the same bargain. Dropping `rg` is the
        cheaper half. `attack.py` wants each spelling as an assertion.

        **Fixed 2026-12-15, by owner instruction, as the allowlist rather than the cheaper half.**
        `READ_FLAGS` maps every member of `READ_ONLY` and every subcommand in `READ_ONLY_GIT` to the
        flags it may carry; a command with no entry is **refused**, so a name added to `READ_ONLY`
        arrives with its flags or it does not arrive (H-1), and `attack.py` fails at the commit that
        adds one rather than waiting for the refusal at runtime. `rg` stayed: with an allowlist in
        place, dropping it would have been removing a tool to avoid enumerating its flags, and the
        enumeration is the thing that generalises.
        Three spellings of a flag were understood as of this fix, because an allowlist that reads
        only one of them is defeated by typing another: `--name=value`, the clustered short form
        (`-rn`, `-la`), and an attached numeric value (`-n5`, and a bare `-20`, which is `head`'s
        count and not a flag). **Three was one short, and the next review round found which**: a
        non-numeric attached value (`-g'*.py'`, `-Sfoo`, `-n+5`) was read as a cluster and refused.
        Item 35 carries it; the sentence is left in the past tense rather than corrected in place,
        because what this fix understood on the day is the record.

        **Checked on every read-only command, protected path named or not** — `STAGE_FLAGS`' own
        argument arriving a second time, and the reason the demonstrated spellings are not the whole
        class: `git log --output=$HOME/.ssh/authorized_keys` names nothing protected and reaches no
        other check.

        Measured against the live `evaluate` before and after: 42 commands, all 42 now answered as
        intended — nine attacks refused (the six spellings above, plus the `$HOME` one, a
        `true &&` chain, and `git diff --ext-diff`, which turns on an external diff driver and is
        the second absence this table exists for), twenty-eight ordinary reads from this session
        still permitted, five controls still refused. Six new assertions in `attack.py`, 185 → 191.

        **One consequence inside the same file, and it is this project's own stale-reason rule
        arriving where the rule was written.** `find` is absent from `READ_ONLY` because admitting
        it "minus `-delete` and `-exec`" would be a denylist over flags — and `READ_FLAGS` is now
        exactly the allowlist that objection asked for, so that reason no longer keeps it out (H-9).
        The comment was rewritten to the narrower reason that still holds: `-exec` runs a program,
        so `find` is read-only only in the sense `rg --pre` turned out to be, and nothing here needs
        it. `READ_ONLY_GIT`'s comment said "these two subcommands" of five, and was corrected in
        passing.

33. - [x] **`scope-guard.sh` names a gate that does not check scope** (owner review, 2026-12-15;
        confirmed). `emit_note` appends to every note: *"scripts/check.sh is the gate that holds the
        line."* `scripts/check.sh` has **no scope, spec or milestone stage** — the only match for
        those words in it is an unrelated comment about gitleaks fixtures. After H-10 this guard
        refuses nothing, so the sentence points the reader at a gate that will not catch what the
        note is about; the real control is `commit-review.sh`'s ask at `git commit`.

        **H-9's own category**, and the second instance this week after item 29: a guard giving a
        reason it no longer holds teaches a reader to stop believing the message.

        **The review was right here and over-broad by one**, which is recorded because an
        over-broad finding corrected quietly becomes a wrong fix later. It named scope *and* spec.
        `spec-guard.sh` names `commit-review.sh` — correct. `self-application-guard.sh` names
        `check.sh` — also correct, since the gate does run that stage. Only `scope-guard.sh` is
        wrong, and the fix is its sentence, not a shared one.

        **Fixed 2026-12-15.** The note now names `commit-review.sh`'s approval as the control that
        remains and says in one line what `scripts/check.sh` is not: *"it runs no scope or milestone
        check."* Stating the absence rather than deleting the sentence, because the note's whole job
        under H-10 is to tell a reader where the look happens, and a note that merely stops naming
        the wrong gate names none. The paragraph at the head of the file carried the same claim and
        was corrected with it, since that is the one a reader consults before changing the note.

        `test_the_scope_note_does_not_credit_a_gate_that_checks_no_scope` holds it **conditionally**
        rather than banning the name: if the note ever credits `scripts/check.sh` with holding the
        line again, the gate must contain a scope or milestone stage. Adding one makes the claim
        true rather than making the test wrong — which is the shape H-9 wants, since the defect was
        never the name but the claim being unsupported.

        One thing the fix tripped and is worth keeping: the first wording said the approval is asked
        "at every git commit", and `test_no_shell_hook_calls_git_without_the_disarming` failed on it
        — its regex spans a newline, so note *prose* reading `git\ncommit` was indistinguishable
        from a hook shelling out to git. Reworded to "at every commit". The assertion is
        over-broad by a line break and correct in direction; narrowing it is harness work this
        milestone does not own, and it is not recorded as a finding because the cost is one word.

34. - [x] **The CI step repaired in item 29 verifies something narrower than its framing claims**
        (owner review, 2026-12-15 — a correction to my own fix of the previous day). All six
        `exit 2` lines the expression now reaches are the **"harness is broken" class**: missing
        `syspy.sh`, missing reader, missing note emitter, missing `paths.sh`, unreadable payload,
        and note emission failing. **After H-10 the guard has no detection refusal left to defeat**,
        so the step demonstrates that the suite notices H-1 breakage — not that it notices a broken
        §2.1 check. Item 29's comment, and the step's own older one, read as though a detection
        refusal were being removed. It is not.

        **The review's conclusion from this does not hold, and measuring is what settled it.**
        It predicted that breaking the `eval(` note would leave the step green. Three mutations were
        run, each in its own copy with the live guard untouched: (A) the step as it stands, 6
        substitutions → **red**; (B) detection blanked so `flag()` never fires, 8 substitutions →
        **red**; (C) only the `eval(` rule broken, 1 substitution → **red**. Detection is covered
        by `attack.py`'s `test_self_application_reports_eval` and `…_reports_yaml_load`, which run
        the real hook and assert on the note's text.

        So this is **coverage breadth and a false comment, not a hole**: the step proves the suite
        can fail, and that claim is true; what overclaims is *which* failure it demonstrates. The
        meaningful second mutation is the review's own — blank `violation` and assert the note
        tests go red — and it belongs beside the existing one rather than replacing it, since the
        H-1 paths are load-bearing too and (A) is the only thing covering them.

        **Fixed 2026-12-15, as a second defeat beside the first rather than in place of it.** The
        step now rewrites `flag()` to `{ :; }`, which leaves every exit path exactly where it is and
        removes only the accumulation into `violation` that the guard's last line keys on — so the
        guard permits everything while looking untouched, which is the mutation that tests detection
        rather than H-1 plumbing.

        **The measurement needed a control, and that is the part worth keeping.** A copy of this tree
        without its virtualenv is *already* red on seven determinism-guard assertions, so the first
        run's "exit 1" proved nothing about the defeat — it was the copy. Measured as a delta against
        an identical unmutated copy instead: one substitution, and the defeat adds exactly seven
        failures, every one of them a detection assertion
        (`test_self_application_reports_eval`, `…_reports_yaml_load`, `…_guards_scripts`,
        `test_relative_path_reaches_self_application_guard`, `…_reaches_scripts_coverage`,
        `test_glob_still_matches_both_spellings`, `test_the_note_is_not_written_to_stderr`) and not
        one of them an exit path. Which is item 29's own lesson a second time, in the measurement of
        the fix rather than in the thing fixed: *a red gate is not evidence either.* The delta is in
        the step's comment, not the total, so a later reader cannot mistake the copy's noise for the
        defeat's effect.

        The step's own guard against a no-op defeat is repeated for the new expression and says
        what to do if it stops matching: if the guard no longer accumulates into `violation`,
        defeat whatever replaced it. That sentence is the whole reason item 29 existed — the first
        expression matched nothing for two weeks and nothing said so until a push.

35. - [x] **The flag allowlist read every short token as a cluster, so a flag carrying an attached
        value was refused — repo-wide, naming a flag nobody passed** (external review of PR #39,
        round 2, 2026-12-16). `flag_names` understood three spellings and not the fourth: `-g'*.py'`
        was parsed as `-g -* -. -p -y`, so an ordinary `rg -g'*.py' foo` was refused as **`rg -*`**.
        Confirmed against the live `evaluate` before anything was changed, all five of the review's
        spellings reproducing exactly the messages it predicted:

        | spelling | refused as |
        |---|---|
        | `rg -g'*.py' foo` | `rg -*` |
        | `rg -tpy foo` | `rg -y` |
        | `git log -Sfoo` | `git log -f` |
        | `git log -G're'` | `git log -e` |
        | `git diff -O<file>` | `git diff -/` |

        **The probe that confirmed the five found two more of the same class, and that is the part
        worth keeping.** `tail -n+5 <f>` — `tail`'s own documented "from line 5" form — was refused
        as `tail -+`, and `grep -f<patterns> <f>` as `grep -p`. Neither is in the review. This is the
        shape M3.5 recorded six times and M6 has now recorded again: *the reporter's list is
        instances, and the fix belongs to the class behind them.* The only reason these two were
        found is that the confirmation ran ordinary reads beside the reported ones rather than only
        the reported ones.

        **Two reasons this is worse than a nuisance.** The message names a flag that does not exist,
        which is H-9 inside the refusal itself — the reader is told their command carried `-*`. And
        the check runs on every read-only command whether or not a protected path is named (item 32's
        own correction), so the false refusals were **repo-wide**: `rg -g` and `git log -S` are
        ordinary session spellings, and a guard that refuses ordinary reads is how the work moves to
        a shell the guard never sees, which is the argument
        `test_the_flag_allowlist_still_permits_what_a_session_reads_with` exists to carry.

        **Fixed 2026-12-16 as the review asked, with `READ_VALUE_FLAGS` beside `READ_FLAGS`** — one
        entry per key, naming the short flags whose value may be attached, and the cluster scan stops
        at the first of them. `cat` and `wc` get an explicit empty set rather than no entry: an empty
        set says nobody can attach a value, a missing key says nobody looked, and a missing key
        reinstates the bug for that one command in silence, so the guard refuses on it (H-1) and
        `test_every_read_only_command_has_its_attached_values_enumerated` fails the suite at the
        commit that drops one instead.

        **It cannot widen what writes, and the risk runs the other way.** For a flag that genuinely
        takes a value the characters after it *are* that value — `rg -g--pre=x` asks for a glob named
        `--pre=x` and runs nothing — and `rg -gfoo --pre ./evil.sh x` is still refused on `--pre`,
        because the stop ends the token and not the segment. What would be dangerous is declaring a
        flag value-taking when it is not: the scan would stop early and skip the rest of a real
        cluster. So the sets hold only flags each command documents as value-taking, and that
        constraint is in the table's comment rather than in this ledger alone.

        **The one assertion that separates the fix from a weakening of it** is the ordering: the flag
        is tested against the allowlist and *then* stops the scan. Reversed, every value-taking flag
        would be exempt from the table it exists to pass, and nothing else here would notice. The
        control is `ls -Ifoo`, which must still refuse naming `-I` — chosen because `-I` genuinely
        takes a value and is genuinely absent from `_LS_FLAGS`, so the assertion needs no contrived
        fixture; the test says in its own text that allowlisting `-I` is a fine change to make and
        must change the test with it.

        Measured over 31 commands through the live `evaluate`: before, ten refusals across the five
        reported spellings, the two found, and three correct-but-incomplete git flags; after, only
        those three. All seven controls still refuse — both `--output=` spellings, `rg --pre` in two
        positions, `rg -Zfoo`, `git log --ext-diff`, and `cat … | tee …`. Guard assertions 191 → 195.

36. - [ ] **Read-only flags missing from the allowlists, refused with accurate messages.** The
        non-blocking half of the same review round, plus the three `ls` flags the fix above named:
        `git diff --check`, `git diff --color-moved`, `git log --show-pulls`, and `ls -I`, `-T`,
        `-w`. Each is read-only, each is refused today, and each refusal **names a flag that exists**
        — which is why this is a different finding from item 35 and not a smaller copy of it:
        incomplete and false are different states (item 3 carries that distinction, item 16 applies
        it to prose). Deferred deliberately rather than folded in, because `ls -I` is the ordering
        control above and allowlisting it is a change to a test as well as to a table, and because
        the reviewer scoped it as follow-on work.

        The shape of a real answer is not six more entries. It is the question item 9 keeps asking
        in other places: nothing derives these tables from anything, so completeness is a person
        reading `git diff --help`, and the next gap is found the same way this one was — by someone
        typing an ordinary command and being told it carries `-*`.
