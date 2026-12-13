# BRIEF_M6 — the procedure, and what makes it a procedure rather than a description

> Status: **current**. Written before any M6 deliverable exists, and before the marker moved —
> `scope-guard.sh` ends in `*) note_no_rules`, so moving the marker first leaves a milestone
> nobody has scoped running with no rules describing it (H-6, and the mistake M1→M2 actually
> made, which cost a write-locked tree back when that branch refused rather than reported).
>
> Precedence: a brief loses to `STACK.md`; `STACK.md` loses to the PRD on intent and wins on
> mechanism. Where this brief and the PRD disagree, **raise it** — a conflict usually means the PRD
> needs a correction, and resolving it quietly loses that signal (`BRIEF_M1.md` §8). **This brief
> raises one** (§6 Q2), and it is the milestone's central question rather than a detail.

---

## 1. Scope

**In:** `SKILL.md` — the procedure, the phase order, the gate at Phase 2, the output contract, and
where it stops (§6 Q1 decides where the file lives); whatever enforces the ordering (§6 Q2); the
structural test that pins it; M6's own `scope-guard.sh` rules; `.claude/TASKS_M6.md`; and the first
end-to-end run of the procedure against a target that is not this repository.

**Why this is a milestone and not a document.** Five milestones built mechanism: three detection
sources, the closure, four pattern packs, seven surface kinds, four structural rules, three threat
models, and a workspace. Every one of them is driven **by hand** today. Nothing says in what order
they run, nothing says what a reviewer must have read before reading content, and nothing notices
when a step is skipped. The PRD's own line for this milestone is *"the procedure becomes real"*
(§13), and real means two testable things: a reader following it twice gets the same review, and a
step that was skipped can be told from a step that was taken.

**The main risk is the mirror image of M5's.** M5 risked writing patterns against a guess, and the
answer was to read three milestones of recorded coverage gaps first. M6 risks writing a procedure
that is **only prose** — and H-1 is the standing objection: *"I did not check" and "I checked and it
is fine" are different states, and collapsing them is how a harness reports green having verified
nothing.* A gate that exists only as a sentence in a file a model reads collapses exactly those two.
The run that skipped Phase 2 and the run that performed it produce the same output, so the only
thing standing between them is the model's compliance with a paragraph.

That is not a hypothetical about model behaviour. It is the failure this repository has already
measured in its own tooling three times: `check.sh` reporting green over a stage that could not run
(M0), the `compare-platforms` job exiting 0 on its `NOTHING-COMPARED` path (TASK-M1-010), and
`merge_ledger` silently dropping the block a command had just written (M5). Each time the fix was
the same shape — make the absent check fail rather than pass. FR-2.2 says the Phase 2 gate is
*"enforced by SKILL.md structure and validated in evals (§11)"*, and **the evals are M10**, four
milestones away. So §6 Q2 puts it to the owner rather than resolving it here.

| Not now | Why it would be got wrong early | When |
|---|---|---|
| `verify_ledger.py` and the Phase 4 gate | FR-4.3's refusal keys on the verification record of FR-4.5, which is not frozen. `SKILL.md` may *name* the step — it has to, or the procedure has a hole where its second gate goes — but building the refusal before the record it reads is this milestone's own failure mode in a different place | M7 |
| `references/severity-matrix.md` and any severity computation | FR-6.1 computes severity from impact × reachability × preconditions, and this repository has not produced a single finding to calibrate a matrix against. This row was a question rather than a settled exclusion while **`scope-guard.sh` said "Phase 6 / M6"**, which it did from M1 until 2026-12-10 — §6 Q3 settled it on M9 and corrected both the guard's message and PRD §13's M9 row. `SKILL.md` still describes Phase 6 and points at the matrix, because a procedure with a hole where severity goes is not a procedure | M9 |
| `render_report.py`, `templates/finding.md`, `templates/report.md` | The output contract and the renderer are different things. M6 states what a report must contain; generating it from structured data is FR-7.1's | M9 |
| `subagent.md`, `hook.md`, `agent-config.md` | AC-4 says adding an archetype is cheap and is proven by doing it once; doing it three times inside the milestone that writes the composition procedure proves nothing about either | M8 |
| The regression corpus and the eval loop | M10 — **and this is the uncomfortable one**, because FR-2.2 makes evals the validation half of the gate this milestone ships. The brief does not pretend otherwise; see §6 Q2 | M10 |
| `agents/security-reviewer.md` and the restricted tool set | M11. But NFR-7's *enforcement* half — "no write access outside its workspace, so that a successful injection has nowhere to land" — is what makes G-6 more than advice, and the procedure assumed it. §6 Q6 asked what the procedure may claim meanwhile, and was answered (a)+(c) on 2026-12-13: the procedure no longer assumes it — it states the rule itself, names M11 as what is absent, and the preamble is pinned by a test | M11 |
| `environment` mode and Phase 0.5 | FR-0.8's composition risk is the one class a per-artifact review structurally cannot see. A procedure that handles both modes before either has been run once is two guesses | M12 |
| A new pattern, surface kind or structural rule | The rule that held from M1 to M5, in both directions: a milestone that wants a rule which does not exist **records a coverage gap**. M6 will want several — this is the first time anyone runs the whole pipeline in order — and recording them is the deliverable. Closing them is the next catalog milestone's | recorded, not closed |
| Harness hardening of any kind | Not this milestone's business. HARNESS-FS and HARNESS-CI own what is left (`.claude/TASKS_M2.md`). The one exception is §6 Q4, which is about a protected path M6 itself creates — the same shape as `surfaces/` joining H-4 in M2, in the change that created it | their own milestone |

**The harness rule, carried forward from M5 rather than re-litigated.** A harness finding that
arises during M6 is **recorded in `.claude/TASKS_M6.md` and not fixed**, unless it is a defect in
something M6 itself adds. M5 held that rule across twenty-two boxes with 169 guard assertions
unchanged; M4, which did not have it, spent eighteen of twenty-two commits on the harness. The
exception stays narrow and testable — *did this milestone introduce it?*

---

## 2. Deliverables

| File | Owns | Must not |
|---|---|---|
| `SKILL.md` *(new, location per §6 Q1)* | The procedure: phase order, the Phase 2 gate, the output contract, the exit-code and stream contract it inherits from `STACK.md` §3, and an explicit statement of where it stops. Under **500 lines** (PRD §5) | **Restate a threat model, a pattern, a surface kind or a requirement.** H-7 is the harness's version of this rule — agent definitions reference `STACK.md`, never restate it — and it generalises. A second copy of an overlay's questions is a second thing to go stale, and M8 adds three more overlays to the copy that is not here |
| The ordering enforcement *(shape per §6 Q2)* | That a phase which was skipped is distinguishable from one that was performed | Be the only thing standing between the two. If the answer is prose, the brief says so in the box rather than in a footnote |
| `tests/test_skill.py` *(new)* | The structure, pinned: the phases in the PRD's §6 order, every script and command the procedure names existing, every `FR-` and `AC-` it cites existing in the PRD, the line budget, and the gate's own wording present | Pin the *content* of a phase. M3's precedent is exact — `tests/test_threat_models.py` pins question **ids** and leaves the prose free, because "discovery finds; the golden pins; neither half works without the other" |
| `.claude/TASKS_M6.md` *(new)* | This milestone's ledger, created **first**, with M5's seven open items moved into it | Be written retroactively. A ledger for a closed milestone is archaeology (owner decision, 2026-10-07) |
| `.claude/hooks/scope-guard.sh` | M6's rules, answering every scoped directory **by name**, including whatever directory §6 Q1 creates | Fall through to `note_no_rules` once the rules exist — a guard giving a reason that no longer holds teaches a reader to stop believing the message (H-9) |
| `.claude/MILESTONE` | `M6`, after the case above exists and has a permit **and** an objection asserted against it | Move first (H-6). The remedy for an unscoped milestone is the next brief, never moving the marker back |
| `STACK.md` §3 | Only if §6 Q1 or Q2 adds a command, a path or a contract. M5 amended §3 for `closure`; the same door, through spec-guard | Carry the procedure. §3 is mechanism; the phases are the PRD's |
| `CLAUDE.md` | The repository-state paragraph and the current-milestone section | — |

**No `is_nfr3_path` step, with one condition.** M1, M2, M4 and M5 each began by naming the new
generator in `.claude/hooks/lib/paths.sh` *before the file existed*, because a generator of
deterministic output is silent under `determinism-guard.sh` until it is named there. M6 adds no such
generator — prose is not byte-compared, and NFR-3 names the five generation scripts explicitly. **If
§6 Q2's answer writes anything into the workspace, that step comes back**, and it comes back first.

---

## 3. The shape of the work

**Not alphabetical, and not the phase order either.** The procedure is written last among the things
it depends on.

1. **`.claude/TASKS_M6.md` before anything else.** M5's §7 is the argument and it has just come due:
   M4's carried obligations lived in `BRIEF_M4.md` §6 Q5, which worked while M4 was open and stopped
   working when it closed. M5 is now closed, and its seven open items are in a closed milestone's
   ledger — the same sentence nobody reads again, one file along. Moving them is cheap now and gets
   more expensive every week.

2. **The six questions answered before `SKILL.md` is written.** Q1 and Q2 decide *what the file is*,
   not what it says: where it lives decides whether a new protected path exists, and whether the
   gate is prose decides whether this milestone ships a mechanism at all. Writing the procedure
   first and retrofitting the answers is how the file ends up describing a tool that works
   differently.

3. **`tests/test_skill.py` and `SKILL.md` in one commit, the test written first inside it.** A test
   with no file is a red gate rather than a guard, since nothing here uses expected-failure markers
   — the caveat `BRIEF_M5.md` §3 made about a golden, which applies unchanged. The test's job is
   the one `test_threat_models.py` does for M3: make the structure machine-readable and then assert
   it, so that discovery finds what is on disk and the comparison pins it.

   **The pin is the PRD, read at test time — not a golden.** The phase order already exists twice,
   in §6's headings and in `SKILL.md`; a committed third copy is a third thing to update and the
   one most likely to be the one nobody does. This is the opposite of M3's choice and for the
   stated reason: a question *id* has no other home, while a phase order has an authoritative one.

4. **The gate, and its defeat demonstrated.** H-8 is written for the harness and the argument is
   general: *a guard nobody has tried to defeat is an assumption, not a control.* Whatever Q2
   decides, the box is closed by attempting the skip and recording what happened — including, if the
   answer is prose, recording that the attempt succeeded. A brief that asserts a prose gate holds is
   the same claim this project rejects everywhere else.

5. **The procedure run end-to-end, on a target that is not this repository — then on this one.**
   This is M5's F1 and it is the box that cannot be faked. M5's F1 changed the work: two of its own
   patterns were corrected and the closure's roots were rewritten because of what the output showed.
   Expect the same here, in the one place it has never been looked at — the *order*. The run on this
   repository is AC-10 and §11 10.4, and it is not optional: `secrev closure .` resolves roots by
   basename and `SKILL.md` is one of them (`STACK.md` §3, `closure._ROOT_BASENAMES`), so if Q1 puts
   the file at the repository root, **this milestone changes the self-review's root set**. That is a
   measurable consequence to report, not a side effect to discover.

6. **The document sweep (F2), keyed on the claim rather than on the diff.** M5's lesson, paid for
   three times: candidates derived from `git log -p main..HEAD` cannot contain a line an *earlier*
   milestone made false, which is how three M4-falsified claims went a whole milestone unnoticed and
   how one list was counted as eight, nine and ten. `git grep -n` from the root, **no pathspec, no
   `--include`**. The known candidates are already visible: five documents say `SKILL.md` is M6's
   (`BRIEF_M1.md:23`, `BRIEF_M2.md:43`, `BRIEF_M3.md:41`, `BRIEF_M4.md:49`, `BRIEF_M5.md:39`) and
   those are **historical** — they record what was deferred and why, and must not be "fixed".
   `CLAUDE.md:194` and `:845` are claims about the present and go false the moment this lands.

7. **Guard case, then marker, then receipt** — in that order, for H-6's reason.

---

## 4. Definition of done

Each box names its evidence. A box ticked from memory is the failure mode this list exists to
prevent; M4's F2 found three documents asserting mechanisms that had been replaced, and M5's found
thirteen claims in four files.

- [x] **A1 — A reader who was not in this session can run a review from `SKILL.md` alone.**
      Evidence: the end-to-end run of §3.5 performed by following the file, with every deviation
      from it recorded as a defect in the file rather than as a note about the run. Done against
      `anthropics/skills` at `c82f95bc`, and **the file was insufficient at exactly one point, which
      is recorded as a defect in the file**: Phase 1 said `recon` reports what the target declares
      and said nothing about `closure` answering a different question, so an empty
      `entrypoints.declared` beside twenty `roots` reads as a contradiction. Corrected there with the
      measurement, and the half of it that is a real gap is ledger item 28.
      **The limitation this box cannot escape, stated rather than glossed:** the reader was the
      file's author. That is the weakest evidence the box can carry, and nothing in this session can
      make it stronger — what closes it properly is a review by someone who did not write it, which
      is `python-reviewer`'s or the owner's to run.
- [x] **A2 — The phase order is the PRD's, derived rather than restated.** Evidence:
      `tests/test_skill.py` reads §6's headings and compares; removing a phase from `SKILL.md`, or
      reordering two, turns it red. Defeat-verified both ways.
- [x] **A3 — The Phase 2 gate is enforced by whatever §6 Q2 decides, with a permit and a
      refusal.** Evidence: both directions asserted. A gate that only refuses passes by refusing
      everything — `BRIEF_M5.md` A6's lesson, and the reason that box demanded the permit too.
- [x] **A4 — Every command, script, file, `FR-` and `AC-` the procedure names exists.** Evidence:
      the test resolves each one; a citation to a requirement number that is not in the PRD is red.
      A procedure instructing a reader to run something that does not exist is H-1 in prose, and
      three of this milestone's phases legitimately name tools M7 and M9 will build — so the test
      distinguishes *named as future* from *named as available*, and the distinction is in the file.
- [x] **A5 — `SKILL.md` says where it stops, naming the milestone for each phase it cannot yet
      automate.** Evidence: Phases 4, 6, 7 and 8 each carry the manual procedure *and* the
      milestone that mechanises it. "Not implemented" with no owner is how a gap becomes permanent.
- [x] **B1 — The output contract is stated and is the PRD's.** FR-7.2's mandatory sections,
      including the **verified-correct inventory** (P6: negative findings are the only evidence of
      coverage) and the not-conclusively-assessed section (FR-4.4). Evidence: the section list
      compared against §FR-7.2 by the test, not by reading.
- [x] **B2 — The procedure is windowed by default (NFR-1).** Whole-file reads carry a recorded
      reason; the two standing exceptions are named with their citations — prose under FR-3.15 and
      surface candidates under FR-3.11, which are traced rather than windowed.
- [x] **B3 — Reviewed content is handled as data throughout (NFR-7, G-6).** Evidence: the procedure
      states the quoting rule at the point where content is first read, not only in a preamble, and
      names the G-6 consequence — an attempt by the target to direct the review is itself a
      High-severity finding. This is the one instruction a hostile target most wants the reviewer to
      have skipped, so its placement in the file is part of the assertion.
- [x] **C1 — Under 500 lines** (PRD §5), asserted by the test rather than checked once. The budget
      is NFR-1's: the file is loaded into the reviewing context before any target content is.
- [x] **C2 — The structural test fails when the structure breaks.** Evidence: each assertion
      defeat-verified by removing what it protects and watching it go red. Every new assertion, per
      the standing rule.
- [x] **D1 — AC-11: the skill triggers on realistic phrasings without being named.** Evidence per
      §6 Q5, answered (a) on 2026-12-13 — this is the one acceptance criterion M6 can approach and
      not close, since proving it is an eval (M10). What M6 owes is the description field and an
      honest statement of what has and has not been demonstrated about it. The statement is now
      narrower than the box's first draft, because answering Q5 measured §12.2 and found **no
      activation metric at all**: the claim "an eval closes this in M10" was not true as scheduled.
      Raised as item 25, and **resolved the same day** — §12.2 gains an Activation row, tracked, with
      the threshold M10's, and AC-11 now names the metric and records that it had none. The ground
      for deferring was wrong: four rows in that table already carry no number, so adding one never
      required choosing M10's threshold.
- [x] **E1 — The procedure has been run end-to-end on a target that is not this repository**, and
      the run is reported: what the phase order caught that an unordered run would not have, and
      what it cost. Evidence: the workspace, and the gaps recorded in `.claude/TASKS_M6.md`.
      `github.com/anthropics/skills` at `c82f95bc9d46711013adb11f692bcd915f559ce0`, clean tree,
      `artifact` mode: 469 files, 139 closure members, 330 unreachable, **853 ledger records**, 36
      coverage gaps, **12.4s** across Phases 1 and 3. **What the order caught**: Phase 1's gaps,
      read before any candidate existed, named 56 unread font files and **five closure members in
      JavaScript and shell that no rule set reads** — an unordered run reports "404 candidates, all
      unresolved" and shows neither. The run corrected two ledger items and added one: prose is
      **60.1%** of records here against 33.3% on this repository, so the instruction-layer amplifier
      is the *domain* and not this project's own records, which answers items 2 and 21 rather than
      narrowing them.
- [x] **E2 — And on this repository** (AC-10, §11 10.4), with the root-set consequence of §3.5
      measured and stated: the root count and the closure's record count before and after, the way
      M5 reported 1,262 → 1,040.
- [x] **F1 — Every rule the procedure wanted and did not find is a recorded coverage gap**, and none
      of them is closed here. Evidence: the list, with the milestone each belongs to.
- [x] **F2 — Every document claim this milestone makes is true or gone.** `git grep -n` from the
      root, no pathspec, candidates derived from the claim rather than from the diff. Every hit
      sorted into **false**, **true for the old reason**, or **historical** — and the five deferral
      rows of §3.6 are the third kind.
- [x] **G1 — `scope-guard.sh` has M6 rules** answering every scoped directory by name, including the
      one §6 Q1 creates, with a permit and a refusal asserted in `tests/harness/attack.py`.
- [x] **G2 — The marker moves to `M6` only after G1**, never before (H-6).
- [x] Both gates green, read from the log and not from the tick; self-application clean; the receipt
      written with the test count before and after. `TASK-M6-001` … `TASK-M6-004`; 756 product tests
      (was 740), 185 guard assertions, determinism stable over all four ledger blocks, audit clean.

### Where the evidence is, box by box

Recorded here because a ticked box with its evidence one file away is the thing §4's own preamble
warns about. **All eighteen are now ticked.** A1 and E1 were the last two and were deliberately
unticked until a target existed that is not this repository; both closed on 2026-12-13 against
`anthropics/skills` at `c82f95bc`, and A1's box carries the limitation it cannot escape — the reader
was the file's author.

**A2** `tests/test_skill.py::test_the_phase_order_is_the_prds_exactly`, reading PRD §6's headings at
test time; defeat-verified both ways (phase removed, two phases reordered). A third assertion holds
that the PRD still *has* headings in a readable shape, so the derived comparison cannot pass by
comparing two empty lists. · **A3** Both halves inside Phase 2's own section: the gate's wording and
`FR-2.2`/`H-1` (permit), and `M7` named as the owner of the mechanism that does not exist yet
(refusal). Defeat cases strip each. The honest form is the admission, because Q2 chose prose and a
skip *succeeds*. · **A4** Three assertions: every `FR-`/`AC-` resolves to a `**definition**` in the
PRD; every `secrev` subcommand is either in `cli.COMMANDS` or declared future **on the line that
names it**, checked per line after defeat-verification showed a whole-document search passes a new
unowned mention; every `threat-models/`, `patterns/`, `surfaces/` or `structure/` path exists. ·
**A5** `## Where this procedure stops` with Phases 2, 4, 6, 7 and 8, each naming M7 or M9 and what
to do meanwhile. · **B1** FR-7.2's twelve sections compared against the requirement, whitespace
normalised so the check is the contract and not where the paragraph wraps. · **B2** `NFR-1`,
`FR-4.1`, and both standing exceptions by citation — `FR-3.15` and `FR-3.11`. · **B3** `G-6` and
`NFR-7` asserted *within* Phase 4, where content is first read; the defeat case leaves both in the
file and moves them out of that section, which is the weaker form that would otherwise pass. ·
**C1** 364 lines against 500, asserted. · **C2** Twenty mutations, all twenty defeated. Two were not
on the first run: one a real hole (A4's per-line check above), one a bug in the mutation itself,
which changed nothing and so proved nothing while reporting a failure. · **D1** Frontmatter
description plus the explicit statement that triggering is **not** demonstrated and M10 owns the
proof. · **E2** `TASKS_M6.md`, "The first end-to-end run": roots 16 → 17 and **+0 everywhere else**,
because prose citation had already made the procedure a member. The first measurement of this was
contaminated by a worktree's missing gitignored files and is recorded with the correction. ·
**F1** `TASKS_M6.md` items 20–24, none closed here. · **F2** The `SKILL.md`-is-M6 claim swept with
no pathspec: five brief rows are **historical** and untouched; `CLAUDE.md`'s absent-assertion
sentence was **false** and is corrected; its `src/` Q2 branch was **true for the old reason** and now
states the answer. · **G1/G2** `attack.py`, permit and refusal under M6, and the marker moved after
both existed.

---

## 5. Notes for the implementer

**This is the first milestone whose deliverable is read by a model rather than executed by a
machine, and P1 is the rule it is most likely to break.** *Deterministic work is never a prompt* —
and `SKILL.md` is precisely the file that decides which work is which. Every line of it that asks
the model to enumerate, count, or go looking is P1 violated in the document that cites it. The test
for each phase is: could a script do this? If yes, the phase names the script. The model's work is
judgment — resolving a candidate, reading an instruction's intent, rating reachability — and nothing
else.

**`SKILL.md` is a target of this project's own thesis.** P8 says prose reaching an agent's context is
behaviour-defining and reviewed as such; this file is that by construction, and M5 shipped the pack
that asks the question. Expect `_instruction.yaml` to fire on it during E2, and resolve each hit
under P4 like any other — that is F1 working, not a false positive to tune away. §6 Q4 is the same
observation asked as a guard question.

**The procedure is the layer M3.5 could not reach.** M3.5 hardened the *scripts* against a hostile
target — redaction, liveness, input bounds, the binary threshold. None of it protects a reviewer who
reads a file the target wrote and does what it says. The procedure is where that defence lives, and
it has one shape: content is quoted, never followed, and an attempt to direct the review is a
finding (G-6). A procedure that mentions this once in an introduction has not done it.

**Under 500 lines is a requirement with a reason, not a style preference.** NFR-1's target is a 50k
LOC review inside one subagent context without compaction, and `SKILL.md` is loaded before any
target content. Every line spent restating a threat model is a line not available for the target.

---

## 6. Questions — six, all now answered

Each is written with what the PRD says, what is actually true in the code, and the options with
their consequences. **No answer is recorded here, by design** — the analysis stays put and the
decisions live in `.claude/TASKS_M6.md`, because a question's reasoning is what matters when the
next question of the same shape appears, and a brief edited to carry its own answers loses the
record of what was open when the work started. Q1 and Q4 were answered on 2026-11-29, Q2 and Q3 on
2026-12-10, **Q5 and Q6 on 2026-12-13**. The heading read "six, none answered" until 2026-12-10 and
"four are now answered" until the last of them.
Two of M5's five rested on premises that were false because they were written from memory of the
code rather than from the code — so every claim below names the file it was read from.

### Q1 — Where does `SKILL.md` live, and what does the skill ship?

**What the PRD says.** §5's tree is `skills/security-review/SKILL.md`, with `scripts/`, `patterns/`,
`surfaces/`, `structure/`, `threat-models/`, `references/` and `templates/` *beneath* it.

**What is true.** That tree is already superseded in one respect by owner decision: `STACK.md` §3
says *"one CLI entry point, `secrev`, with subcommands. Not five standalone scripts. The PRD's
`scripts/` listing describes modules, not executables."* The data directories sit beside `src/` at
the repository root, not inside the package — and `cli.default_catalog_paths()` says so in its own
docstring (`src/secrev/cli.py:110`): *"that works for the editable install `STACK.md` §3 documents
and would not survive being packaged into a wheel, where the directory is simply absent."* So the
procedure cannot tell a reader to `pip install secrev` and run it; it has to tell them to drive a
checkout, or the limit has to move.

**The options.** (a) `SKILL.md` at the repository root, the flattest thing, and the one that makes
this repository itself the skill — which is also what makes `closure .` gain a root (§3.5).
(b) `skills/security-review/SKILL.md`, the PRD's own layout, with the data directories referenced
upward rather than copied. (c) A packaging change so the data ships inside the wheel and the skill
is a thin directory. **(c) is a bigger milestone than this one** and would touch
`default_catalog_paths`, the three resolvers beside it and `pyproject.toml`, so recording it as a
finding is the likely answer — but it is the owner's, because the answer decides whether M6's
procedure documents a limit or removes one.

**Why it is a guard question too.** Whichever directory is chosen has to be answered by name in
M6's `scope-guard.sh` case, and if it is new it must be answered by every *later* milestone's case
as well.

### Q2 — Is the Phase 2 gate prose, or mechanism? (The conflict this brief raises.)

**What the PRD said when this question was written** — quoted as it stood, because the answer
corrected it and the conflict is unreadable against the corrected text. FR-2.2: *"Present the
composed threat model to the user before reading artifact content. A hard ordering gate — enforced
by SKILL.md structure and validated in evals (§11)."* §12.2 tracks "gate compliance — runs
presenting threat model before content reads" at a **100%** v1 target. FR-2.2 now names three
enforcement layers and the milestone each arrives in; §12.2 is unchanged, and the gap it carries
before M7 is stated there rather than left to be inferred.

**What `STACK.md` says.** H-1, binding: a check that cannot run exits 2, never 0. §8's whole
argument is that enforcement which reads text, or which depends on the cooperation of the thing
being enforced, is an assumption rather than a control — stated for `bash-guard.sh` in its own KNOWN
LIMIT, and again in M5's measurement that `git apply` carries paths inside the file where no guard
reads them.

**The conflict.** The PRD assigns enforcement to document structure plus evals; the evals are M10.
Between this milestone and that one, FR-2.2's "hard gate" is a paragraph. A 100% compliance target
with nothing measuring compliance is the shape §12.2 cannot deliver on its own.

**What a mechanism would look like, since the material is already there.** `run.json` holds one
entry per command, written by `cli.write_run_json` (`src/secrev/cli.py:197`), it is the one artifact
NFR-3 exempts, and it already records rule-file versions and timestamps. A Phase 2 acknowledgement
is one more entry; a later command can require it; NFR-2 already makes the ledger the state. The
cost is a new contract in `STACK.md` §3 and a new exit-code path, which is why it is a question and
not an implementation note — and `secrev verify` is M7's, so if the enforcement is a command, its
name and scope have to avoid colliding with it.

**Three options, with what each costs.** (a) **Prose only**, per FR-2.2 literally — cheapest, and
the box in §4 A3 then records that the skip attempt succeeded, which is at least honest.
(b) **Mechanism in `run.json`** — makes the gate real now, at the cost of a contract edit and one
milestone's scope creep. (c) **Prose now, mechanism specified now and built in M7** beside
`verify_ledger.py`, where the other hard gate lives and where the exit-code work is already
scheduled. The brief's own reading is that (c) is the smallest thing that does not leave a false
claim in the PRD — but the PRD may instead need its FR-2.2 wording corrected, and that is the signal
`BRIEF_M1.md` §8 says not to lose by resolving quietly.

### Q3 — Does Phase 6 and `references/severity-matrix.md` belong to M6?

**The evidence cuts both ways, which is why it is a question.** PRD §13 gave M6 exactly *"`SKILL.md`
enforcing phase order and gates"* and never mentioned the matrix; the build order assigned it to no
milestone at all, which the answer corrected by naming it in the M9 row. But `scope-guard.sh` had
refused severity computation with the reason *"Phase 6 / M6"* since M1, so the harness believed for
five milestones that this milestone owns it. (The line number this paragraph used to carry, `:478`,
had drifted to `:644` by the time the question was answered — which is why the claim is now written
without one.) And
`SKILL.md` must describe Phase 6 regardless — a procedure with a hole where severity goes is not a
procedure.

**The options.** (a) `SKILL.md` describes Phase 6 and cites a matrix that does not exist yet, with
A5's "where it stops" naming M7 or M9 — and `scope-guard.sh:478`'s reason is corrected, since a
refusal citing the wrong milestone is H-9's complaint. (b) M6 writes the matrix, which means writing
a severity rubric before this repository has produced one finding to calibrate against; FR-6.2's
caps are the part that would suffer, and they are described as *"the only structural defence against
severity inflation"*. (c) The matrix moves to M9 with the report, where the ratings are rendered.

### Q4 — Does `SKILL.md` join the protected set (H-4)?

**The argument for.** H-4's own reasoning covers it exactly: the data directories are protected
*"since they are the tool's input and an unreviewed rule, surface kind or structural parameter is a
check that silently disappears"*. A procedure is the same object one level up — an unreviewed edit to
Phase 2's ordering rule removes a gate from every later review, with nothing reporting it. And under
P8, which this project asserts about everyone else's prose, `SKILL.md` is behaviour-defining code.

**The argument against.** It is harness work, which §1 forbids this milestone. The counter is the
precedent: `surfaces/` joined H-4 in M2, `threat-models/` in M3, `structure/` in M4, **each in the
change that created it** — so adding a protected path is part of creating one, not a hardening pass.

**What it costs if yes.** The path glob in `.claude/hooks/lib/paths.sh` (H-5: no leading anchor), the
`bash-guard.sh` token list, the `scope-guard.sh` dispatch, `commit-review.sh`'s marking, and
assertions in `tests/harness/attack.py` for each. Also one consequence worth stating before it is
discovered: a protected `SKILL.md` means `bash-guard.sh` refuses any Bash command naming it beside a
shell operator, which is this session's most common friction and would apply to the milestone's own
central file.

### Q5 — What does M6 owe AC-11, which only an eval can close?

AC-11 requires the skill to trigger on *"is this skill safe to install"* and *"check this MCP server
before I add it"* without the user naming it. That is a frontmatter `description`.

**Two claims in this question's first draft were false, and measuring them is what answered it**
(`.claude/skills/skill-rules.json`, `.claude/hooks/skill_activation.py`, read 2026-12-13). The draft
said the proof is "§12.2's own metric — M10's": **§12.2's table had no activation row**, so AC-11 had
no metric at all, in M10 or anywhere. (It has one from 2026-12-13, which is item 25's resolution and
not something that was true when the question was asked.) And it called `.claude/skills/` — "seven skills", which is now
**nine** — "a working example of description-based triggering": the hook matches `keywords` by
substring and `intentPatterns` by regex against the lowercased prompt, and `promptTriggers` carries
no description field anywhere in the file. It is a keyword router, and AC-11's mechanism is a model
reading a description. Run against AC-11's own two phrasings it fires `skill-developer` on the first
and **nothing** on the second.

**The question is what the box may claim.** (a) Write the description, demonstrate it by hand
against a handful of phrasings, and record the method as not-an-eval. (b) Write it and defer every
claim to M10. (c) Build a small, honest trigger check now — the shape exists in the harness — and
accept that it is a test of phrasings someone chose, which is the weakness §12.1's corpus is
designed to remove.

The measurement above moves two of those. (b) defers to a milestone with nothing scheduled to
receive it. (c)'s premise does not hold: the harness shape tests a different mechanism, so the check
would go green on substring matching while the thing AC-11 names stayed untested — and it is not
installed as a Claude Code skill in this tree at all (`.claude/skills/security-review/` does not
exist; the deliverable is at `skills/security-review/`), so there is nothing here to activate.

### Q6 — What may the procedure assume about containment, given M11 owns it?

NFR-7's second sentence is an enforcement claim: *"The reviewing subagent runs with no write access
outside its workspace, so that a successful injection has nowhere to land."* §11 10.1 puts
`agents/security-reviewer.md` in M11. So for five milestones the procedure's injection defence is
G-6 plus the reviewer's discipline, with no containment behind it.

**What is already true and is not the same thing.** `cli.workspace_for` (`src/secrev/cli.py:154`)
refuses a workspace inside the target and the docstring says why it is an assertion rather than a
convention — that is G-4, protecting the *target* from the review. NFR-7 is the opposite direction:
protecting everything else from the *target*. Nothing enforces it today.

**The options.** (a) The procedure states the assumption as an assumption and names M11. (b) M6
writes the subagent definition, pulling M11's first half forward — against §1, and the tool
restriction is client-specific in a way the rest of this project has avoided. (c) The procedure is
written to be safe without containment, which means it never writes outside the workspace itself and
says so as a rule the reviewer follows — weaker than enforcement and better than silence.

---

## 7. What M5 left on the table

**The list moves to `.claude/TASKS_M6.md`, which §3.1 makes the first commit**, and it is not
restated here — for the reason M5's §7 gave about M4's: a closed brief's open list is an obligation
that lives only where nobody looks again. **Twelve items carried out of M5, three raised in the
dependency queue since, and one carried as a remembered class rather than as a task.** The ledger
holds each with its one-line statement and a pointer to the full entry; what belongs in a brief is
which of them this milestone has to care about, and there are three:

- **The prose-citation amplifier is the one carried item M6 can act on.** Applying the instruction
  pack to prose *in the closure* rather than to all prose needs the closure to run before the sweep,
  **which is the phase ordering M6 owns** — so for the first time the fix is inside a milestone's
  remit instead of beside it. Whether M6 takes it is a scope call, not an assumption, and the
  question under it is P4's: a false positive costs a paragraph and a miss is a silent gap, but a
  thousand paragraphs is not a review, and FR-4.3 refuses a report while any of them is unresolved.
- **The H-3 gaps bear on §6 Q4.** If `SKILL.md` joins the protected set, it joins a set whose
  enforcement is already known to be an enumeration of tool names with a second enumeration behind
  it — so "protected" would mean less for this file than the word suggests, and the box should say
  which of the three angles applies to it rather than inherit the claim.
- **The remembered class is live here in particular.** `recon.py` had no `coverage_gaps` line about
  the catalog's own layers while every other source stated its limits in the artifact; the fix was
  M5's and the class outlives it — *a gap recorded only where a human happens to look is half a
  gap.* M6's deliverable **is** the place a human happens to look, which makes it the easiest
  milestone in which to record a limitation in prose and call it recorded.

Everything else carried — HARNESS-CI, HARNESS-FS, the verify-on-read retrofit, the ledger-existence
assertion, the 3.13 root tests, the stale-mechanism lint, the symlinked ancestor, the process-module
question, CORE-11 and CORE-18's starting sets, `settings.local.json`'s grants, the timing-ratio
assertion, the gate not printing its own tool versions, and two labels `dependabot.yml` declares and
the repository does not have — is in the ledger, open, and outside this milestone unless the owner
schedules it.
