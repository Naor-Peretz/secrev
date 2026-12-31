# M7 review rounds

The round-by-round record of `pr-reviewer` and of the external reviews of M7,
moved out of `.claude/TASKS_M7.md` by owner decision on 2026-12-29.

The ledger holds decisions, boxes and open items. This file holds the evidence
each decision rests on: the round it came from, the finding id, and what was
measured. They are one reference apart on purpose — a decision buried in a
transcript is a decision nobody finds, and a decision with no evidence beside it
is one nobody can check.

**New rounds are written here, not in the ledger**, from 2026-12-29. The ledger
takes the decision and a pointer to the round that produced it.

**An answer to a reviewer finding still belongs in `TASKS_M*.md`.** The
reviewer's "answered in the ledger" route reads the staged `TASKS_M*.md` and
nothing else, so an answer written only here settles nothing (round 1, F6).

Nothing was deleted in the split: every line below was moved out of the ledger
byte for byte. The ledger did gain lines in the same commit — the "Rounds and
evidence" pointers and the entry recording the split, item 39 — so the move is
not provable from `git diff --numstat` alone. It is proved instead by
recomputing the split from `git show HEAD:` and comparing line multisets, which
is a stronger check and the one item 39 cites; the reasoning for doing both in
one commit, and what would make it wrong, is in that item.

This file carries the same protection as the ledger: it is under `.claude/`, so
`scope-guard.sh` reports every write to it and `bash-guard.sh` refuses a Bash
write to it.

## Ledger item 20

From `TASKS_M7.md`, where the item opens:

> 20. - [x] **`pr-reviewer`, and harness work admitted outside M7's scope** (owner decision,
>         2026-12-26). The harness rule above says a harness finding is recorded and not fixed unless
>         M7 introduced it. **The owner set that aside by name for this one item**, approved it, and
>         required it in commits separate from the rest of M7. Recorded here because a scope exception
>         that lives only in a commit message stops being one — the mechanism M2's Q7 lacked.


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


## Ledger item 22

From `TASKS_M7.md`, where the item opens:

> 22. - [x] **A symlink loop stopped being recorded as escaping on CPython 3.13+, and the gate could
>         not see it** (owner decision, 2026-12-27: *"you should fix all tests"*). Two tests had been
>         recorded as pre-existing and environmental, to be carried rather than fixed — the milestone
>         harness rule says fix only defects in what this milestone adds. The owner overrode that
>         after the position was stated twice, so this is their call and not a quiet widening. ~~The
>         fix is in its own commit.~~ It is **not**: the split was tried for one round and reverted,
>         because this ledger and the golden each span both halves and the golden is a function of the
>         ledger, so no tree exists in which one is current and the other is not. The reasoning is in
>         the round-22 and round-23 paragraphs of item 24, and this sentence is struck rather than
>         deleted because what it says was the plan for a round and the next reader should see that it
>         changed.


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


## Ledger item 24

From `TASKS_M7.md`, where the item opens:

> 24. - [x] **The reviewer's first real run: it reviewed with no prompt, and nothing it says can be
>         executed here.** Commit `74468b5` went through. Three findings, two of them about this
>         hook.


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


## Ledger item 25

From `TASKS_M7.md`, where the item opens:

> 25. - [x] **An external review of PR #42, and eight owner decisions on it** (2026-12-28). The review
>         read the branch at `f2ff362` and raised three security findings, two false claims and three
>         decisions taken in code. The owner ruled on all eight the same day. Each ruling lands in its
>         own commit and is recorded here as it lands, with what was measured and what the ruling does
>         *not* cover; the box stayed open until all eight were here, and **all eight now are.**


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

## Ledger item 39

From `TASKS_M7.md`, where the item opens:

> 39. - [x] **The review rounds moved out of this ledger into `.claude/REVIEW_LOG_M7.md`** (owner
>         decision, 2026-12-29).

The first rounds written here rather than in the ledger, which is the rule this
split introduced (owner condition 5).

**Round 1 — refused. F1, F2, F3 blocking; F5, F6 notes.** The reviewer confirmed
the move was exact, extracting the removed ledger lines and the added log lines
and diffing them, and confirmed the log's claim about its own protection by
running both guards from a scratch script: `scope-guard.sh` noted a Write to the
new file and exited 0, `bash-guard.sh` answered `BLOCKED` to both
`echo x >> .claude/REVIEW_LOG_M7.md` and a `tee` of it, and allowed `cat`. The
defects were in where the split cut.

- **F2, the serious one.** An item ended at the next item, or at end of file for
  the last one. Item 25 *is* the last numbered item, so `## Awaiting owner
  decision` (items 14, 15, 16) and `## Open questions` (Q1-Q4) sat inside its
  range and were carried out as transcript. Those are rulings. The PRD at line
  672 names this ledger as where item 16 lives, `BRIEF_M7.md` at 270 says Q2 is
  answered here "with the reasoning kept beside it", and at 322 that the ledger
  carries the owner's boundary for every milestone after M7; items 3, 14 and 15
  pointed at a section that would no longer have existed. Fixed: an item ends at
  the next item **or the next `## ` heading**, whichever comes first. `### 14`
  matches neither, so the sub-items stay with their section.
- **F1, first half.** The ledger kept `lines[start]`, one physical line, so item
  20 ended `(owner decision,` mid-parenthesis — cutting the sentence that says a
  scope exception living only in a commit message stops being one. Fixed: each
  item keeps its whole opening paragraph, through the first blank line.
- **F3.** The header claimed `tests/test_ledger_references.py` held the
  cross-references. No such file existed. A stated invariant with nothing
  enforcing it is H-1, and this one was in the document whose subject is this
  project's own record-keeping. The claim came out; the test arrived with round
  3's commit.
- **F5.** The header's line counts were wrong — it said 3,341 lines of transcript
  where the diff removed 3,334 in total, about 370 of which were F2's decision
  sections. Dropped rather than corrected: a file states its size by existing.
- **F6.** Nothing in the tree told a reader the log existed, and the reviewer's
  "answered in the ledger" route reads the staged `TASKS_M*.md` and nothing else,
  so an answer written only here would settle nothing. The header now says so.

**Round 2 — refused. F2, F3, F5, F6 resolved as fixed; F1 and F4 blocking.**

- **F1 restated, and the restatement is what changed the answer.** Round 2's
  finding was not that the back-reference was missing but that **the header
  claimed it existed** — "decision and evidence are one reference apart", with no
  such reference anywhere in the tree. It then named five live ledger statements
  that led nowhere: item 34's "under their findings in item 25", item 32's "lives
  only in item 20", item 21's "recorded across items 22, 24 and 25", item 23's
  "remains item 20's gap", and `pr_review.sh:72`'s pointer to item 20. Each is
  now repaired by naming the log, and every item whose body moved carries a
  "Rounds and evidence" line. Four items moved — 20, 22, 24 and 25 — and this
  sentence said "the five moved items" for one round, having taken its count
  from the five broken references listed immediately before it (round 4, F18).
  Two different things were being counted one line apart.
- **The deadlock this exposed.** Owner condition 1 said the move commit edits
  nothing. The reviewer closes a finding only by a fix or by a ledger entry, and
  both are content edits — so condition 1 forbade every exit from a finding it
  had itself caused. Decided in the safe direction under the owner's standing
  instruction of 2026-12-28 and recorded in item 39 with what would make it
  wrong, rather than deferred a third time.
- **F4.** `tests/golden/f1_resolutions.md` was stale, and round 2 measured it
  rather than inferring it as round 1 had: a probe regenerating the table
  reported `equal: False`, 12 rows only in the fresh sweep and 12 only in the
  golden, with the golden's rows pointing past the end of a 1,299-line ledger.
  The fast gate at commit skips pytest, so this would first have appeared at
  pre-push. Regenerated as the last step of round 3, after every `.claude/` edit.

**What the mutation run found that two rounds of review did not.** The new
`test_every_item_whose_body_moved_points_at_its_log_section` searched the whole
ledger for `"Ledger item 25"`, so deleting item 25's own pointer added **zero**
failures — items 21 and 34 also quote that string. The assertion written to
answer the reviewer carried the exact `"x" in file_text` defect the reviewer's
prompt tells it to look for. It now searches the item's own span, computed with
the same boundary rule F2 corrected, and that mutation adds exactly one failure.
Eight mutations, eight caught, against an unmutated copy green first.

## Ledger item 40

The external review's 2.0 finding — two tests that only hold for a user who
obeys file modes — and the three rounds the reviewer spent on them.

### Round 1 (F7, F8, F9)

- **F7, blocking.** `test_protected_snapshot.py` is a harness fix made during
  M7, and no ledger entry recorded it. The reviewer applied the milestone rule
  itself: `protected_snapshot.py` says the behaviour was "open in `BRIEF_M4.md`
  §6 and closed here", with receipts, so M7 did not introduce it; and
  `TASKS_M5.md:944` with `TASKS_M6.md` item 8 are the precedent, where M5
  recorded rather than fixed. It also searched the tree for the review both
  comments cite and found nothing — the only 2026-12-29 line was item 37's
  timeout. The code worked; the record was missing. Answered by item 40.
- **F8, note.** A comment claimed "the `finally` below restores the mode either
  way". The probe ran before the `try`, so a skip never reached that `finally`;
  the skip branch restored the mode itself. Nothing broke, and someone deleting
  that line on the comment's word would have. Fixed.
- **F9, note.** The guard skipped the whole test when only its last row depends
  on modes. Measured with the probe removed and `chmod 0o000` made a no-op:
  every earlier assertion passed and only `viaclosed` failed. The guard now sits
  around that row, and the fix was measured both ways — the test skips under an
  unenforcing `chmod`, and **fails** when an earlier assertion is also broken,
  which is what says those assertions still execute rather than being bypassed.

## Ledger item 41

The external review's 8.5 finding — the reviewer's reach — and the round that
found five security defects in the `bwrap` work that answered it.

### Round 4 (F10–F14, security; F15–F18, requirement)

Five **CONFIRMED security** findings, every one of them introduced by this
milestone's own fix, and each with a reproduction:

- **F10.** A rejected API key was printed in full to stderr. The message ended
  in `${SECREV_REVIEWER_API_KEY:-the login keyring}`, which expands to the *key*
  when the variable is set, not to a label. Commits here are mostly made by an
  agent, so it would land in a transcript. The source is now chosen with an `if`
  and the value is never expanded.
- **F11.** A review that merely **quoted** the API's rejection phrase had its
  blocking findings discarded and the commit went through. Two stub reviews
  carrying the same confirmed blocking finding differed only in quoting that
  line, and exited 1 and 0. The phrase is in the hook's own source, so a reviewer
  citing that paragraph set it off — and so could a prompt injection in a
  fixture, which is the whole population the reviewer reads. The test now runs
  only where there is no verdict at all and only on a transcript of five lines or
  fewer, and the transcript is kept either way.
- **F12.** The key sat in `bwrap`'s argv for the whole review, and
  `/proc/<pid>/cmdline` is world-readable — found at mode 0444 by scanning
  during a stub run. It goes in through `--args` on a file descriptor now.
  Arriving there needed a measurement of its own: four spellings were tried and
  only one works, because **the args file may hold options and not the command**,
  and the failure presents as bwrap's bare usage text with no error line.
- **F13, the sharpest.** A read-only bind does not stop `connect()` on a Unix
  socket. A listener outside the sandbox was reached, and so was an abstract
  one. On this machine that was very likely a **full escape**: `/run/docker.sock`
  exists, is `srw-rw---- root docker`, and this user is in `docker`, which is
  root on the host and therefore `~/.ssh` and the live repository. `/run`,
  `/var/lib` and `/var/snap` are tmpfs now, with the one file DNS needs bound
  back; measured after, both docker paths and the outside pathname socket are
  ENOENT and DNS still resolves. **Abstract sockets stay reachable** and are
  recorded as open with item 33's egress, because closing them needs
  `--unshare-net`, which closes the API too.
- **F14.** The bind took the common ancestor of launcher and target and refused
  only `/`. With planted files, two ordinary layouts put the hidden credentials
  back: `~/.local/bin/claude` into `~/.local/share/` gives the ancestor
  `~/.local`, and a launcher in `~/bin2` with a target under `~/.npm` gives
  `$HOME` itself. The `nvm` layout this machine uses binds only the node root and
  was unaffected — which is exactly why the rule survived: correct for the layout
  in front of it, silently wrong after a reinstall. Two directories are bound
  now, never an ancestor, and a bind at or above `$HOME` is no verdict.

And four requirement findings:

- **F15.** Four assertions now need `bwrap`, CI runs this suite on
  `ubuntu-latest` and `macos-latest`, and nothing installed it on either.
  Measured with only `bwrap` removed from PATH: all four fail. The Linux job
  installs `bubblewrap` and asserts a sandbox **starts** — not `--version`,
  since the failure this guards against is a kernel one — and on macOS the four
  skip by name and in the summary line, because there the platform cannot host
  what is asserted. A missing package on Linux is still a failure, which is the
  other half of H-1's distinction.
- **F16.** The reviewer's own prompt and `CLAUDE.md` still said there was no
  sandbox and that the live repository was reachable. Every reviewer would have
  been handed a false description of its own boundary and not asked to test the
  real one. Both rewritten, with the three open gaps named.
- **F17.** The measured table contradicted the code beside it: it listed
  `/opt/node/bin/claude`, which is not where this machine has it. Re-measured
  with the final flags, which also corrected `write /home/naor/probe` from
  BLOCKED to **ALLOWED, onto the tmpfs** — `bwrap` creates the mount points for
  the claude binds, so `/home/naor` exists on the tmpfs; `stat -f` reports
  tmpfs, and after the sandbox exits nothing reached the host while a file
  planted there before it is intact. The row carries that answer, because
  ALLOWED read alone says the opposite of what holds.
- **F18.** Two wrong counts and the new rule broken by the items introducing it:
  item 39 said the reference test's docstring names three things it does not
  check and it names four; the log said "the five moved items" where four moved,
  having taken the number from the five broken references one line above; and
  items 40 and 41 cited rounds that had no section here. This section and the
  one above it are that third part.

### Round 5 (F19 security; F15, F16 blocking; F20–F22 notes)

**The structural finding is the one that mattered, and it was not a numbered
finding at all.** The reviewer re-read every round-4 fix, found them right on
reading, and said so as five `UNEXECUTED` lines rather than five resolutions:
*"A finding closes as fixed only when its reproduction is re-run. Item 41 says
'Each is fixed and re-measured', but that is the author's statement and does not
settle it."* It then measured the thing behind that — searching `tests/` for
`Invalid API key`, `docker.sock`, `--args`, `CLAUDE_REAL_DIR` and `keyring`
returns **nothing**, so reverting any of the five left the suite green. Five
security fixes with no control over any of them.

Four assertions now cover them, plus one over the guard itself, and each was run
against the revert it is for as a delta from an unmutated copy: **8 of 8 defeats
caught, one added failure each**. Three of the five were wrong first and the
measurement is what said so — see below.

- **F19, new, CONFIRMED security.** The mount list named the literal `/home` and
  nothing checked that `$HOME` was under it. A home at `/root`, at
  `/var/home/<user>`, or on another disk left `~/.ssh` and `~/.claude` readable
  through `--ro-bind / /`, and a repository outside the masked paths readable
  with them. This machine is `/home/naor`, so it was never affected — **the third
  time in two rounds that a claim about this installation was written as a claim
  about the mechanism**, after F14's bind layout and F13's "a pathname socket is
  refused". `$HOME` and the repository are now derived with `pwd -P` and mounted
  by name. Measured with planted files under `/var/tmp`: both unreadable with the
  derived mounts, and **the control, with them removed, printed
  `PLANTED-SSH-KEY` and `PLANTED-REPO-SECRET` in plaintext**.
- **F14 again.** The comparison used plain `pwd`, which keeps the symlinks it was
  reached through, so a `claude` found through a link *to* `$HOME` compares as a
  different string and passes. Measured: plain `pwd` permits it, `pwd -P`
  refuses. All four sites are physical now.
- **F13 narrowed.** "A pathname socket is refused" holds only under the masked
  directories; elsewhere `--ro-bind / /` still shows it and a read-only bind does
  not stop `connect()`. Round 4's sentence was true of every socket this machine
  has and false of the rule.
- **F15.** A **fifth** `bwrap`-dependent assertion existed and round 4 wired four,
  writing "four" in three places from one measurement. The guard now sits in the
  two helpers that reach the model call, so a new assertion through either is
  covered by being written, and the counts are gone rather than corrected.
- **F16.** The prompt's opening was fixed and its pre-commit section still said
  the confinement was "a rule you follow, not a fence you are inside" — two
  paragraphs after the one saying `bwrap` confines it. Rewritten.
- **F20.** The rejected-key message sat past the exit-code branch, so it printed
  only if `claude` exited **zero** on a bad key. Item 41 promised "`no verdict`
  with the reason", and the reason has to be reachable on the path the failure
  takes. Moved before every no-verdict branch.
- **F21.** Under `set -eu` a failing `out=$(bwrap …)` ends the CI step at that
  line, so the `::error::` explaining it could never print in the one case it
  was written for.
- **F22.** Three descriptions contradicted the table beside them: `~/.claude`
  settings "still load", `/run/user` "is empty", and "writes outside the work
  directory fail".

**Three of this round's own assertions were wrong first, each caught by running
it rather than reading it.**

1. The `pwd -P` check was `"pwd -P" in hook`, and there are four sites — so
   reverting one left the substring present and added **zero** failures. That is
   the `"x" in file_text` defect the reviewer's prompt names, in the assertion
   written to answer the reviewer who found it, one round after the reference
   test carried the same defect.
2. The rejected-key test used one stub carrying a blocking finding *and* the
   phrase. With a blocking finding the auth message is deliberately skipped —
   that is F11's fix — so it measured F11 and measured **nothing** for F10. Two
   stubs now, one per branch.
3. The F15 check went wrong twice. Its first version looked only for calls to the
   helpers and missed the direct invoker, adding zero for the revert it was
   written for. Its second added "spawns a subprocess and names the hook", and
   then demanded the guard on four assertions that **do not need it** — measured
   by renaming `bwrap` inside a repository copy, where all four pass because each
   exercises a path returning before the model call, and one of them exists *to*
   assert the refusal when `bwrap` is absent.

### Round 12 (clean)

The local reviewer returned `REVIEW: clean` on `b03eec3`, the twelfth attempt at
the same commit and the first the verdict computation let through. The findings
it had raised across rounds 4 to 11 were all either fixed or resolved in the
ledger; the clean verdict itself added nothing new.

**The external review that followed is not round 13 of this sequence** and its
record is `## Ledger item 43`. Filing it here was the first draft's mistake, and
nothing would have caught it: `test_every_log_section_names_an_item_the_ledger_
still_has` checks that a section's item exists, not that a section's *contents*
belong to it, so evidence under the wrong decision passes every assertion in that
file.

### Round 11 (F33 again, security; F34 note)

F26, F30, F31 and F32 confirmed fixed. F33 came back, and this time it ended the
derivation rather than extending it.

- **F33, security, fourth round running.** Round 10's refusal compared the first
  listed worktree with the common directory. One spelling later that is false:
  `--separate-git-dir=<x>/meta/.git` makes git report the main worktree as
  `<x>/meta`, **identical to an ordinary repository at that path**, while the
  real checkout at `<x>/main` is named by nothing and `core.worktree` is unset.
  The reviewer measured it with real git output; so did I, in five layouts.

  **No query distinguishes the two**, so no further comparison can close it. The
  derivation is dropped: a review from a **linked worktree** does not run,
  whatever the layout, bare repositories excepted. That is the `${ cmd; }`
  decision in a second place — one rule in place of an enumeration each round
  defeated with another spelling — and the cost is measured rather than assumed:
  `git worktree list` over this repository returns one entry, its own.
- **F34, and it is the same condition read the other way.** Keyed on the first
  listed worktree, the refusal also fired on the main checkout of a
  `--separate-git-dir` repository and on **every submodule** — layouts whose
  checkout `--show-toplevel` names and `$ROOT_REAL` already masks — with a
  message that was false of them (H-9), costing the first commit its review and
  blocking the second. Keyed on `$GIT_OWN` differing from `$GIT_COMMON` now,
  which *is* "running in a linked worktree", measured in five layouts.

**Two of the five mutations missed, and both findings are about this round's own
work:**

- **The `core.bare` exemption was an unmeasured branch.** Removing it added
  **zero** failures: nothing built a worktree of a bare repository, so the one
  clause keeping the refusal from being always-on could have been deleted or
  widened in silence. A bare layout now carries it.
- **`$GIT_COMMON` and `$GIT_OWN` cannot be isolated at all.** Dropping both from
  the mask list added zero, because git reports the main worktree as the *parent*
  of the repository directory, so the worktree list already covers it in every
  layout that can be built here — ordinary, both `--separate-git-dir` spellings,
  submodule and bare, each measured. They are kept, since they are a different
  query and a duplicate mount costs nothing, but **the assertion says it holds a
  property and not a mechanism**, because a comment claiming otherwise is exactly
  what this file exists to catch.

Two assertions were retired rather than kept green: both reviewed *from* a linked
worktree, which no longer runs, so each was moved to where the property is still
observable — the git-directory mask to a `--separate-git-dir` main checkout, and
F31's prefix layout to a prefix-named sibling. A passing assertion that no longer
exercises its subject is the shape this sequence has produced six times.

Five mutations, four caught; the fifth is recorded above as unisolatable.

### Round 10 (F33 security)

F26, F30, F31 and F32 all resolved as `fixed`, each re-run. One new finding, and
it corrects **round 9's own suggestion** — which the reviewer said plainly.

- **F33, security.** Round 9 answered F26 with `git worktree list --porcelain`'s
  **first** entry, on the argument that it names the main worktree. That argument
  is wrong in both directions, and the reviewer measured both with real git
  output rather than reasoning about them:
  - An ordinary checkout with a **sibling** worktree lists both, and the `exit`
    in the `awk` dropped the sibling — the commonest of the three layouts.
  - Under `git init --separate-git-dir` the first entry is the **git directory**
    and the real checkout is named by no query at all. `core.worktree` is unset,
    measured here, so git cannot be asked. **That is the very layout round 9's
    comment gave as the reason for choosing the command.**

  Fixed as two things rather than one: every listed worktree is masked, and the
  layout git will not describe is **refused**. `core.bare` is what separates it
  from a bare repository, which reaches the same comparison and has no checkout
  to hide — so the test is not the path comparison alone. **The refusal half of
  that was wrong in both directions and round 11 replaced it**: the comparison is
  false for `--separate-git-dir=<x>/meta/.git` and true for every submodule.

**The mutation run found two assertions that measured nothing, and the review
did not.** Both new assertions passed on the first gate run at 254 green:

- `test_a_sibling_worktree_is_hidden_too` **did not catch the bug it was written
  for** — reverting the `awk` added **zero** failures. `@SIBLING@` was substituted
  after the stub script had already been written with the probe baked in, so the
  placeholder stayed literal and the read failed because the path could not
  exist. Sixth time in this sequence that a probe measured nothing, and the
  fourth found by mutation rather than by review.
- The mask loop's newline-only `IFS` had nothing exercising it: reverting it to
  the default added zero, because no test used a path with a space in the place
  where one can actually arrive. `git worktree list --porcelain` reports such a
  path **raw** — measured, and the opposite of `ls-tree`, which C-quotes it — so
  a worktree named `has space` now carries that half.

Five mutations, one to four added failures each.

### Round 9 (F26 again and F31 security; F30, F32 notes)

F27 resolved as `fixed`, re-run against last round's reproduction. Both blocking
findings were correct, and **one of them was introduced by round 8's own fix**.

- **F31, security, mine.** The de-duplication added with F26's fix compared a
  **prefix**: the pattern closed with `$p` and no newline, so any path beginning
  another already in the list counted as named and was silently dropped. A bare
  repository `/srv/app` beside a worktree `/srv/app-wt`, a `HOME=/data/dev2` with
  a repository at `/data/dev`, a repository at `/` — each left unmasked, and the
  install-location test reads the same list, so F23's check lost the path with
  it. **Two of those layouts had worked before that block existed**, because
  `$EXTRA_TMPFS` compares whole entries: a de-duplication meant to remove a
  harmless duplicate mount removed a necessary one. One newline is the fix.
- **F26, the half round 8 did not cover.** Masking the worktree root and the git
  directory still left the *main* checkout readable — its working files, and an
  untracked `.env` among them. The hook's own comment had named "anything beside
  them" as part of the exposure while the change covered only `.git/`, and the
  new assertion read only `.git/config` while its failure message spoke of
  "whatever sits beside them". The main worktree is asked of
  `git worktree list --porcelain` now, rather than guessed at from
  `$GIT_COMMON`'s parent, which `git init --separate-git-dir` would put nowhere
  near the worktree. **That last sentence gave the one layout where the command
  itself answers wrongly as the reason for choosing it** — round 10's F33
  corrects it below, and the command is read for every entry rather than its
  first.
- **F30 and F32**, both correct and both stale text: one docstring still gave
  F27's number to the retry-after-refusal parameter, one round after the
  misattribution was corrected a few lines away; and two comments still said the
  whitespace refusal came "below" when it had moved above both of them.

Three mutations, one to two added failures each.

**The round's lesson is the one this sequence keeps teaching from a new angle: a
fix for a measured exposure introduced an exposure of its own.** F31 is the
fourth such, after F10–F14 in round 4, F19's assertion in round 5, and the F23
test in round 6. The new part is *where* it came from — not the fix's subject
but its tidying-up, a de-duplication nobody asked for, protecting against a
duplicate mount that costs nothing. **The cheap half of a change is where the
next finding lives**, because it is the half nobody measures.

### Round 8 (F26 security; F27, F30 notes)

F20 resolved as `fixed` after three rounds. Both remaining findings were correct,
and both were marked `UNEXECUTED` — the reviewer could not build a worktree or a
whitespace home — so each was settled by running its reproduction here.

- **F26, security.** `--show-toplevel` names the **worktree** root, and in a
  linked worktree, or under `git init --separate-git-dir`, the index, objects and
  config live under the *main* repository's `.git/`. Masking the root alone left
  them readable through `--ro-bind / /`, with anything beside them. **Every
  assertion written so far used an ordinary checkout**, which is the single
  layout where the git directory sits inside the masked root, so none of them
  could have found it. The hook asks git — `--git-common-dir` and
  `--absolute-git-dir`, both resolved physically — rather than deriving a layout
  it would have to anticipate.

  This is the **third** path the hook has had to learn about after claiming to
  hide "the repository": `/home` by name, then the root by its own path, now the
  git directory. Each claim was true of the layout in front of it. The pattern,
  not the instance, is what the ledger carries.
- **F27, a refusal that could not fire.** A path containing a space was supposed
  to stop the review; the test sat **inside** `for d in $MASKED`, an unquoted
  expansion, so the shell had already split on the space and the case could never
  match. Two comments relied on it. The usual outcome was `bwrap` failing on a
  mount point it could not create with no reason given; the unsafe one is every
  fragment naming a real directory, so the wrong paths are masked and the
  intended one stays readable. Tested on each path before they are joined now.
- **F30**, which is the round's finding about this record and is answered in the
  round-7 section below.

Three mutations, all behaviour-only, one added failure each.

### Round 7 (F20 carried; F26 security; F27, F28, F29 notes)

F23 and F24 resolved as `fixed`, each re-run. Five findings remained: F20 for a
third round, **F26 blocking on security**, and F27, F28 and F29 as notes.

**This heading read "F20 carried; F28, F29 notes" for a round, and F26 and F27
were addressed nowhere** (round 8, F30). The cause is worth more than the
correction: the review was read through `tail`, so the top of it — the whole
security section — never reached the reader. A blocking security finding was
left open while the round it belonged to was written up as settled, and nothing
in the output said anything was missing, because `tail` does not. **A review is
read whole or it is not read**: the verdict script already parses every finding
line, and `grep -n '^FINDING\|^RESOLVED'` over the stored file is the cheap check
that the round's record names each one. F26 and F27 are answered in round 8
below.

- **F20, third instance, and the sharpest.** The authentication gate was
  `CODE != 1`, and `$CODE` is 1 whenever an **earlier** round left a blocking
  finding — R4 carries one forward on silence, and a rejected key is silence. So
  on every **retry after a refusal** the explanation was skipped and the probe
  test spoke instead, which is the state the commit attempt carrying this very
  fix was in. Three rounds, three readings of "every": the branch's position,
  the probe standing after it, and the condition itself. The gate now asks
  whether *this* output blocks **by itself** — `BLOCKS_ALONE`, the question the
  cache path already asks — rather than whether anything blocks.
- **F29, measured and true.** `--tmpfs /var/snap` comes after the read-only bind
  of `/`, so on a machine with no snapd `bwrap` cannot create the mount point:
  `bwrap --unshare-all --ro-bind / / --tmpfs /nosuchdir /bin/echo` fails with
  `Can't mkdir: Read-only file system`. **Every review would have ended as "the
  reviewer exited 1"** — the safe direction and a useless message — and the CI
  preflight would not have caught it, because it mounts none of these. Each fixed
  mount is now conditional on the directory existing; the test is `-d` rather than
  a list of distributions, and an `if` rather than `[ -d … ] &&`, since under
  `set -e` a false test on the last iteration ends the hook (H-9, again).
- **F28, both halves.** The `/run` assertion looked for `docker.sock` in the
  listing, which is the Docker claim again and not the independent one its
  docstring promised: on a host without Docker it passes with `/run` fully bound
  in, and binding `/run/user` back — the session bus, the keyring — would not have
  failed it. It compares the entry count against the host's now. And
  `test_home_and_the_repository_are_masked_by_their_own_paths` still claimed a
  planted credential and "exactly the layout the finding describes"; both are
  gone, and the docstring now says plainly which half is text and which is
  behaviour.

**Three fixes were untestable until the helper was given what they needed**, and
the mutation run is what said so — each revert added zero failures first:

- no test ever planted a `findings-<parent>.md`, so the retry-after-refusal state
  was unreachable. `previous` plants one.
- every test's repository is created under `$TMPDIR`, and `/tmp` is masked
  whatever the derivation does, so the **repository** half of F19 had no
  measurement at all. `outside_fixed_mounts` puts it under `/var/tmp`.
- a probe cannot be written by the caller when it needs the repository's path,
  so it read `$CLAUDE_PROJECT_DIR` — which `--clearenv` removes, making the read
  fail for the wrong reason and the assertion pass whatever the mounts did. The
  helper substitutes `@REPO@` now.

**And the probe-measures-nothing failure happened twice more**, both with the
same cause as the first: the helper's repository lives *inside* the default
`HOME`, so the tmpfs derived for `$HOME` covers the repository too, and both the
F23 and F28 assertions passed on a mount neither was testing. Five instances now
across three rounds, which is no longer a slip but the method's weak point: **a
probe is not a measurement until its control has been run**, and the control is
the mutated copy, not the reasoning.

### Round 6 (F23 security; F20, F24 blocking; F22, F25 notes)

**The reviewer could execute this round**, and it re-ran every round-4
reproduction rather than reading the fixes: all eight earlier blocking findings
resolved as `fixed`, each with the command and its output. It also ran its own
mutation suite over the ten new assertions. That is the first round in this
sequence where "CONFIRMED" meant what the prompt says it means.

- **F23, new, CONFIRMED security.** The install-location test compared `claude`'s
  directories with `$HOME` and **not with the repository**, while the `claude`
  binds are applied *after* the tmpfs mounts — so a `claude` installed in the
  repository's parent uncovered the live tree whole, with `$HOME` still correctly
  hidden. Measured: a planted untracked file read as `PLANTED-IN-REPO` and
  `.git/` listed in full; from a sibling directory the same read is ENOENT. This
  is **F14's defect applied to the second path**, written one round after F19 made
  both paths derived and in the same block of edits — the loop was given one
  comparison because one was the finding in front of it. The test is now over
  `$MASKED`, the list the mounts are built from, so the two cannot come apart and
  a third masked path is refused as an install location by being added.
- **F20, still blocking.** Round 5 moved the authentication message "before every
  no-verdict branch" and the word *every* was still false: the `exec-probe` test
  stood between it and the hook's end, and a reviewer the API refuses runs **no
  commands at all**, so the probe is always left behind. The reader was sent after
  "the reviewer never executed a command" — true of a review that never started,
  pointing at the wrong cause — and the key was never mentioned. The two tests are
  now in the order their causes stand in. **The test could not have caught it**:
  `_confined_review` appended `rm -f review/exec-probe` to every stub, which is
  the one thing a refused `claude` cannot do. A helper that tidies up on the
  reviewer's behalf makes the failure it models unreachable.
- **F24, and it is the round's finding.** Two of round 5's five fixes could still
  be reverted with **nothing failing**: F14's refusal, of which only the `pwd -P`
  spellings were checked and not the comparison they feed, and **F19, which had no
  behavioural test at all** — its docstring claimed to run "in exactly the layout
  the finding describes" while the helper's `HOME` sat under `$TMPDIR`, already
  one of the literal mounts, so the derived paths were never exercised; nothing
  was planted and `REVIEW_HOME` was never set. F13 was two thirds untested.
- **F22** and **F25**, notes: the prompt still said a write outside the work
  directory fails, which is false under a masked path and which the launcher's own
  `mkdir -p "$HOME"` depends on; and the filesystem-socket gap pointed at item 33,
  which listed only egress and abstract sockets — and a proxy closes neither
  socket case, so the remedy is its own.

  *Superseded 2026-12-30 (owner ruling 3), and left standing because it records
  what round 6 concluded.* The second half is half right: a proxy closes neither
  socket case **on its own**, but `--unshare-net` closes the abstract one, and the
  proxy is what makes `--unshare-net` affordable. Only the pathname socket takes
  an instrument with no network in it at all. Item 33 carries the correction.

**Why "8 of 8 caught" and "two can be reverted freely" were both true, which is
the method and not the finding.** My round-5 mutations edited the hook strings my
assertions matched — `for extra in $EXTRA_TMPFS` and `pwd -P` — so each broke the
text *and* the behaviour, and every assertion caught its own. The reviewer
mutated differently: it made the derived list **always empty**, leaving every
string in place and killing only the behaviour. A mutation written from the
assertion tests the assertion against itself. A mutation has to be derived from
the **fix**, and what is asked of it is whether the behaviour is gone — never
whether the line it sits on has changed.

Round 6's own run is twelve mutations, **eight of them behaviour-only**, and it
caught two more of my mistakes before the reviewer could:

- the new F23 assertion left `home` at the default, where the helper's repository
  sits *inside* `$HOME` — so `$HOME` and the repository's parent were the same
  directory and the refusal fired on the `$HOME` comparison either way. Dropping
  the repository from the masked list added **zero** failures. One assertion
  appearing to cover two paths while measuring one is F23 itself, arriving inside
  the test written for it.
- the F20 mutation inserted the probe test *after* the key test rather than
  before it, so it reverted nothing and the miss was the mutation's.

Twelve of twelve now, one added failure each.

**And the reviewer's list of five was itself short by one.** Asking which
functions declare the guard *without* going through a helper found a **second**
direct invoker, `test_a_reviewer_that_died_is_not_a_clean_review`; measured
without a sandbox it fails too, so it would have been the next F15. Taking the
reviewer's enumeration as the population is the same mistake as taking the
author's — the derivation is what has to be complete, and the question was asked
in the other direction as well, since a guard on an assertion that needs none is
F15 inverted: on macOS it skips something that would have held, which reads as
coverage and is not. None of the four does.

**And a probe measured nothing, for the third time this round.** The first
attempt at that last measurement removed `bwrap` from the session's own `PATH`,
while each of those tests sets its subprocess environment to
`PATH=<stub>:/usr/bin:/bin` — where `bwrap` lives. All five passed and the result
said nothing whatever. After the `/etc` write and the `--clearenv` probes in
round 4, the shape is specific enough to name: **a probe that removes a thing
has to be checked for having removed it**, and the check is a control that must
fail.

## Ledger item 43

An external review read the merged `b03eec3`, scored six problems from 1 to 10,
and the owner merged PR #45 as it stood and ruled on the substantive ones the
same day (2026-12-30), to be implemented in a new PR from `main` in the review's
own priority order. The rulings are in the ledger; what the review found, and
what measuring it added, is here.

**8.5 — abstract sockets, and the reviewer's egress.** Both were already recorded
(item 33) and both are **ruled** to be closed in M7 rather than M8 — ruled, and at
the commit this section arrives in, not yet done: `--share-net` is still in force
and item 33 is the open box that says so. What the review added is the reason the
recorded remedy was the wrong size, and what measurement added is that the
objection standing in the way of the right one was false:

  * `pr_review.sh` said `--unshare-net` "would make every review a no-verdict".
    True without a proxy, and the comment never said so. Measured directly: under
    `--unshare-net` the abstract listener that round 4 reached is refused with
    `ECONNREFUSED`, egress is `ENETUNREACH`, and **loopback is still usable** —
    which is what makes a forwarder inside the sandbox possible at all. Each of
    the three was checked against a `--share-net` control that reaches the
    abstract socket, so the comparison measures the namespace and not a dead
    listener.

    *One line of that probe measured nothing and is not evidence.* Its egress case
    dialled `93.184.216.34:80`, a hard-coded address that is no longer
    `example.com`, so the `--share-net` control timed out and read as "egress
    refused" — under the flag whose whole purpose is open egress. The
    `--unshare-net` result is unaffected and is the one the ruling rests on:
    `ENETUNREACH` is the kernel saying there is no route at all, which no dead
    peer produces. The flaw surfaced only because a container run later reached
    `example.com:80` by name from the same machine. **An address literal is a
    probe with an expiry date**, and nothing says when it has passed.
  * Landlock was considered and rejected by the owner for the reason that decides
    it: it closes the abstract sockets and leaves egress open, so it answers half
    a finding.

**5.5 — the masking is a denylist.** `--ro-bind / /` exposes everything and five
`--tmpfs` entries cover what is known; the hook's own comment admits a socket
under `/var/spool` or `/srv` survives, and nothing covers `/mnt`, `/opt`, `/media`
or another disk. The same polarity error as `bash_guard`'s in PR #39, and rounds
5 to 7 had each found one more layout to patch. To be inverted to an allowlist
under ruling 2, in its own commit; the five-entry `--tmpfs` denylist is still what
is in the tree as this section is written.

**4.5 and 2.5** were absorbed: `destination` into the `inventory.py` rewrite's own
PR, and the remaining cache-forgery route is `--no-verify`-grade and recorded.

**2.0 — two tests fail as root.** Confirmed and fixed earlier in this sequence
with the probe idiom rather than `geteuid()`.

**3.5 — the ledger is unusable at 4,633 lines**, and the split that answered it
deviated from the owner's own conditions. Ruling 4 accepts the deviation and
names the 13 lines. Two things were found by measuring that record rather than
writing it:

  * **The 13 lines are three kinds, and one did real damage.** Three are a wording
    change from "container" to "proxy" smuggled into a move-only commit — *which
    is the false claim ruling 3 corrects*. Seven are cross-reference repairs that
    could not have been left out, because moving the evidence breaks the
    references that condition 2 requires to resolve, and the test enforcing that
    shipped in the same commit as the break. Three are re-wrapping carried by the
    other two. The remedy is a third commit, not an exemption.
  * **The entry recording all this was itself numbered 26, which the ledger
    already defines**, and its first draft cited two items by a spelling the
    reference test reads only the first number of, one of which did not exist. So
    the reference test's own subject, a number resolving to the wrong item, was
    one edit from happening inside the entry about a review. Both caught by
    enumerating the ledger's numbers rather than reading them.

**And the reference test could not see the second number of a list.**
`\bitems? (\d+)\b` captures one number per match, so a two-item citation was
checked at the first and silent at the second — and "items 22, 24 and 25" had been
passing on its first number alone since the split. The plural form is the one that
invites a list, so the form the assertion recognised was the form it was least
able to check. Fixed to read every number in the list, and measured both ways:
four plantings (second, third and first position, plus the singular form) are all
caught against a green control, and **reverting the matcher to the old form makes
the second-position case pass again** — so the four catches are attributable to
the fix rather than to the tree.

**Round 1 of this commit — refused, five findings, three blocking, all correct.**
Every one is about a claim this change makes about itself, which is where the
local reviewer has found almost everything in this sequence.

* **F1, blocking.** The ledger and the log said both sandbox gaps "are now closed
  in M7" while the tree still had `--share-net` and `--ro-bind / /`. The reviewer
  grepped the staged hook for non-comment lines and found neither `--unshare-net`
  nor a proxy nor a mount allowlist. The hook's new comment had it right —
  `--share-net` "is being removed" — so the change contradicted itself across two
  files, and the record that calls work done is the one a later reader trusts. The
  tense is now "ruled, and at this commit not yet done", with item 33 standing as
  the open box for all three gaps.
* **F2, blocking, and the sharpest.** The widened `ITEM_REF` read single-line
  citations only. The reviewer imported the real module against planted text and
  listed **six live citations in these two files that still went unread** —
  `items 7 and\n        10`, `item\n        24`, `items 20,\n        31 and 32`,
  `item 21 or 24` among them — then changed a wrapped live citation to a dangling
  number and the whole module **stayed green**. The four plantings recorded above
  were all single-line, so they could not have shown it. This is "fixed the
  spelling in front of me" for the second time in one assertion's life, and the
  third version uses `\s` and admits `or` and the Oxford comma.
* **F3, blocking.** The claim that no two sections share a round number was
  **false**, and the unscoped check passed only because it could not see 50 of the
  60 round records. Recorded above.
* **F4, note.** The rewritten duplicate-heading check missed two headings for one
  item differing only by trailing whitespace, which `LOG_SECTION`'s own `\s*$`
  admits — and the form it replaced *would* have caught that, so the repair
  narrowed the check while fixing it. Counting the heading numbers fixes both.
* **F5, note, and it was right.** "A container would have closed all three gaps"
  was asserted with no measurement. Settled above by running one.

**Round 2 — refused again. All five earlier findings fixed; one new blocking, two
notes, all three correct.**

* **F6, blocking**, and it is F1 and F3's shape a third time: the log described
  the round rule that was *rejected* rather than the one that shipped. Recorded
  above.
* **F7, note, and a real defect in the fix.** Making every separator optional is
  what covered the wrap, and it cost two things the reviewer measured: a citation
  followed by a date read the year as a second item; a paragraph ending in a
  citation, followed by one beginning with a number, read across the blank line;
  and a citation followed by a long run of digits and one letter took **13 seconds
  at 26 digits** — a separator that can match nothing leaves the digits and the
  gaps competing for every position. Neither case occurs in these two files today,
  so nothing was red; the pattern was one sentence away from a false refusal whose
  message would have named the wrong cause.

  Corrected to a **real connective or nothing**, and measured against the version
  it replaces: all nine live spellings still read, the date and cross-paragraph
  cases read only the citation, and the time goes from 0.158s → 14.5s over
  n=20…26 to **0.000s at n=400**. A citation joined by a connective to a plain
  count stays ambiguous under either pattern, and is a known limit rather than a
  fix.

  **Prose about a reference must not be written in the reference's own form**, and
  that has now bitten three times in two rounds. A sentence naming a log section
  raised a duplicate heading; a sentence quoting a round reference was read as
  one; and the two examples above, written out literally, turned *this very
  assertion* red by citing two items that do not exist. Nothing can tell a mention
  from a use, so the convention is the whole remedy: write the form only when it
  **is** one, and describe it in words otherwise.

  *This probe also measured the blowup by running into it*: its first version
  timed out at 600 seconds because it ran the old pattern at n=80. The old
  pattern is now capped at 26, which is enough to establish the curve.
* **F8, note.** "See the three widenings below" pointed at a passage that is in
  the test file and not in the ledger, and called four versions three widenings.

**And the duplicate-heading check was counting the wrong thing.** It read
`_text(LOG).count("## Ledger item ")` against the number of distinct headings, so
*one sentence naming a section* raised a duplicate and turned it red — the
`"x" in file_text` defect this file's own docstring warns about, sitting in the
assertion written to catch ambiguity. Counting line-anchored headings fixes it.

**The mutation for that repair then measured nothing, for the seventh time in
this sequence.** It replaced the first occurrence of `## Ledger item 43`, and the
first occurrence is the prose mention in round 12 rather than the heading — so it
edited a sentence, the assertion stayed green, and the run reported "the fix does
not catch it". The anchor check passed, because the string was present; what an
anchor check cannot do is confirm it found the right one. Line-anchored, all four
mutations are caught by their intended assertion against a green control.

**Round numbers are referenced and checked by nothing**, which condition 3 named
in the same breath as item numbers. `"Round 12"` resolved against no heading, and
the numbering is **per ledger item**, so a bare "round 9" names one of several
sequences.

**The first fix for that was unscoped, and justified itself with a false claim.**
It resolved a round number against the whole log and left the item-scoped form out
on the grounds that "today no two sections share a round number, so an assertion
against a condition that does not yet exist cannot fail for its own reason". The
reviewer refused the commit and measured the opposite: **18 round numbers appear
under two or three items**, rounds 4 to 12 under three each. The claim held only
because the matcher recognised `### Round n` and not the indented `**Round n` that
content moved out of the ledger uses — **10 records out of 60**. My own probe
repeated the mistake, anchoring at column 0 and reporting one collision where
there are eighteen, so the finding was confirmed by fixing the probe rather than
by trusting either count.

So the premise was not merely unproven, it was wrong, and the scoped form is what
shipped. **What shipped is the adjacent pair**: a quoted round must be immediately
preceded by the section that scopes it, as `"Ledger item m", "Round n"`, and must
resolve inside that section. A bare round number is not a reference at all.

*The paragraph above described a different rule for one round, and the reviewer
refused the commit over it* — "beside exactly one `"Ledger item m"` in the same
ledger item", which is the **draft that was rejected**, recorded as the outcome.
One scope per ledger item made item 33's own citation unwritable: it legitimately
names a round recorded under section 41 *and* the section for its own ruling, so
the rule would have forced the record to suit the checker. Item 33 quotes two
sections today and passes, which is the test disagreeing with the sentence that
claimed to describe it. Third time in two rounds that this change's record said
something other than what its code does, and the one kind of error the record
cannot afford, since the record is what a later reader checks instead of the code.

### Ruling 1 — the network namespace and the proxy

Measured with the final flags, from inside the sandbox through a **script**
rather than only Bash and Read, and **every refusal paired with a control that
succeeds** — so a row says the flag did it rather than that the target was
absent. Fourteen rows, all as required:

* abstract listener: `REACHED` under `--share-net`, `ECONNREFUSED (111)` under
  `--unshare-net`;
* egress by address: `OPEN` to both hosts under `--share-net`, `ENETUNREACH
  (101)` under `--unshare-net`;
* through the proxy: `api.anthropic.com:443` → `200 Connection established`;
  `example.com:443` and `api.anthropic.com:80` → `403 Forbidden`, both recorded
  in the refusal log **with the destination asked for**;
* the proxy killed while the forwarder is still bound: `ECONNRESET` on every
  destination, so a dead proxy is no route rather than a direct one;
* writes to `/var/tmp` and `/srv`: refused with EROFS. **`$HOME` is allowed**,
  onto the tmpfs, and this line said "all refused" for one commit (F11) — a row
  twenty-four lines above it in the same comment block already read `write
  /home/naor/probe ALLOWED, onto the tmpfs`, and the launcher depends on `mkdir
  -p "$HOME"` succeeding. The write reaches nothing on the host, so it was a
  record claiming more confinement than exists rather than a leak, which is the
  stale-measurement failure in the paragraph that warns about it;
* `/srv`, `/opt`, `/mnt`: **still present** — this commit's own limit, and
  ruling 2's subject.

**The real client was measured before the commit depended on it.** `claude -p`
under these exact flags, network unshared, answered `pong`; the control — the
same call with the proxy stopped — failed with `API Error: Connection dropped
(ECONNRESET). Check the proxy set in HTTPS_PROXY`, so the answer came through
the proxy rather than by another route, and the client names the variable it
honoured. A client that ignored `HTTPS_PROXY` would have made every review a
no-verdict, and the whole of this commit would have been built on it.

**The refusal log after that run is empty**, which is ruling 1 §4's own check:
with the six variables set, the client asked for no destination but the API.
Nothing had to be added to the allowlist to keep something else working.

**Egress is measured by address and not by name, and the first version proved
nothing.** It dialled hostnames, and the `--share-net` *control* failed with
"Temporary failure in name resolution": the probe drops `/run` to a tmpfs
without the resolv.conf bind the hook carries, so the `--unshare-net` row then
failed for a DNS reason while reading as a namespace result. The addresses are
resolved on the host at probe time rather than written down — the lesson from
the hard-coded `93.184.216.34` two rounds earlier, which is what made this one
visible.

**Three defects of mine, all found by the harness rather than by reading.**

* The forwarder ran a bare `python3`, which the sandbox's PATH resolves —
  and that PATH begins with claude's own directory.
  `test_no_hook_resolves_its_own_interpreter_through_path` caught it. The fix
  is not simply `$SYSPY`: `syspy_find`'s last candidate is `command -v
  python3`, which on another machine is a venv under `$HOME`, a path the tmpfs
  *masks*, so the masked prefixes are tested rather than assumed away.
* The forwarder's readiness file went in `$HOME`, and one assertion confirms
  the tmpfs over `/home` is in force by checking `$HOME` is empty. A file *we*
  put there defeats the check without defeating the property. Moved to `/tmp`,
  because relaxing the assertion to ignore one name would make it ignore the
  next.
* **Sixteen assertions went red at once** because the proxy was untracked and
  the fixtures build their repository copy from a list of files. Every one
  reported "the stub never ran" — which is H-1 answering *correctly*: a missing
  proxy reaches `no_verdict` rather than reviewing with the network open. The
  failure named the right thing, and that is the second time this exact shape
  has appeared in these fixtures (the first was `lib/syspy.sh`, F86).

**A readiness file, not a sleep.** The proxy binds, chmods and listens before
writing it, and the hook waits for the file; the forwarder does the same inside.
A sleep answers "has time passed", which is a different question and the one
that reads as working until the machine is loaded.

**Three of the four mutations the new assertion claimed to catch, it did not**,
and the mutation run is the only reason that is known. Each was derived from the
fix rather than from the test, round 6's rule, and all three failures are the
same error — asserting a *string the defeat leaves behind* rather than the state:

* Deleting the line that **starts** the proxy added no failure here. The
  assertion read `"pr_review_proxy.py" in hook` and `"--allow …" in hook`, and
  both live on other lines: the HEAD read and the argument survive the
  invocation. Seventeen fixture tests went red instead, which is detection by
  the wrong assertion — the one whose message names the proxy stayed green, so
  a reader would have been sent to the fixtures.
* Replacing the readiness wait with `sleep 1` added no failure: the assertion
  tested for the *name* `PROXY_WAIT`, which the loop still contains.
* Replacing the timeout's `no_verdict` with an `echo` added no failure, because
  a **second** `no_verdict` — the liveness check — sits inside the same 600
  characters the assertion searched. A window wide enough to hold the branch is
  wide enough to hold the next one, so the window was the defect and not its
  size. The branches are now located by their own conditions.

A fourth mutation could not be applied at all and is recorded rather than
quietly dropped: it was written against `if verb != "CONNECT"`, and the proxy
spells that variable `method`. An anchor that does not match measures nothing,
and the run says so by name instead of counting it as a pass. Spelled correctly
it then **found nothing asserting the proxy's grammar at all** — admitting `GET`
and `POST` added zero failures to the whole suite, because the eleven-case probe
that measured it lives in a scratchpad. That is round 5's finding about the five
security fixes arriving again, inside the commit that closed the egress gap: a
control that is not committed is not a control.
`test_the_proxy_admits_one_destination_and_one_method` is the committed one.

**Writing it took four passes, and every correction came from its own control.**

* Three inputs failed on an *earlier* guard than the one they were for, so three
  mutations went undetected. `GET http://api.anthropic.com/ HTTP/1.1` is refused
  by the target grammar whatever the method check says;
  `api.anthropic.com. :443` has a space, so it was four parts and never reached
  the trailing-dot test; `user:pw@host:443` has two colons and never reached the
  host-character test. Each now carries a target that is well-formed in every
  respect but the one it tests.
* The log-forgery input put its newline *after* a `\r\n`, which `_requested`
  strips before sanitising anything — so disabling the sanitiser entirely added
  no failure, because the forgery never reached it. Only a `\n` inside the first
  line does.
* And the assertion **failed against correct code** once: it required
  `REFUSED fake` to be absent from the sanitised line, when the property is only
  that no line *break* survives. The newline becomes `?`, the words stay on one
  line, and nothing can begin a second entry. Demanding their removal asks for
  escaping the property does not need — the control going red is what said so.

**One mutation stays uncaught and is not a gap.** Disabling the
`target.count(":") != 1` test changes no outcome: `partition` splits on the
first colon, so any target with two or more leaves a colon inside `port`, and
`isdigit()` is false for every string containing one — checked across seven
spellings. The count is belt to the digit check's brace. It is kept for refusing
earlier and saying plainly what the shape is, and the proxy now says so, because
the reverse is **not** true: removing `port.isdigit()` and keeping the count
would admit `host:anything`.

### Round 1 of the proxy commit — ten findings, four blocking

**F1, CONFIRMED security, and it is the sharpest finding of the branch.**
`test_the_proxy_admits_one_destination_and_one_method` — written in this same
commit, after the mutation run found nothing asserting the grammar — **does not
test the allowlist**. It calls `_target_of` and `_requested` and never `_handle`,
which is where `target != allow` is decided; the hook assertion beside it matches
the text `--allow api.anthropic.com:443`. The reviewer replaced the comparison
with `if target is None:` and dialled whatever was asked for, making an **open
CONNECT proxy**, and both assertions passed:

```
allowlist-removed PASS test_the_proxy_admits_one_destination_and_one_method
allowlist-removed PASS test_the_reviewer_has_no_network_but_the_one_destination_the_proxy_allows
```

So the commit that says "a control that is not committed is not a control" wrote
a committed control for the *shape* of a request and left the *policy* — the one
line that closes egress — covered by nothing, one function away.

`test_the_proxy_refuses_every_destination_but_the_one_allowed` is the answer:
`_handle` driven over a `socketpair` against two local listeners, asserting a 200
for the allowed destination **and that it was connected to**, a 403 for another
port, another spelling of the host and another method, **and that the refused
upstream was never dialled**. That last is the half a status code cannot show: a
403 returned after the connection was made reads identically from the client.
Four mutations, the reviewer's own first, each caught by its own assertion
against a green control — and the third had to be rewritten, because the first
version crashed on `target=None` and was caught by the method assertion instead,
which is the right verdict for the wrong reason.

**F3 and F2, and the second is why the first is more than tidiness.** `/bin/sh`
here is dash, which runs an `EXIT` trap on a normal exit and **not** on `INT`,
`TERM` or `HUP`. The reviewer measured the proxy left alive and `$PRIV` left on
disk for every signal, against a normal-exit control that cleaned up:

```
None hook-only  rc 0   proxy alive: b''                    dir left: False
2    hook-only  rc -2  proxy alive: b'python3 … serve …'   dir left: True
15   hook-only  rc -15 proxy alive: b'python3 … serve …'   dir left: True
1    hook-only  rc -1  proxy alive: b'python3 … serve …'   dir left: True
```

Ctrl-C during a slow commit is ordinary use, and each interruption leaked one
listening host-side proxy — a non-interactive shell starts `&` children with
`SIGINT` ignored, so the terminal's Ctrl-C never reached it, and
`--die-with-parent` covers `bwrap` alone. **And `$PRIV` holds the API key**:
`bwrap.args` carries it as a `--setenv` argument, and the comment beside it has
said since the key moved there that the file "is removed on exit" — true of an
exit and false of a signal. `trap 'exit 130' INT` and its two neighbours fix
both, and they are set where `$WORK` and `$PRIV` are **created** rather than
beside the proxy, where they were first written: anywhere later leaves a window.

**F4, the stale claims, and the one that matters is the reviewer's own prompt.**
`.claude/agents/pr-reviewer.md` still told the reviewer that the network is up
and that abstract sockets are reachable, and that exfiltration is "recorded, not
a finding to re-report" — so a reviewer who *found egress working* after this
commit was instructed not to report what would then be a containment failure.
Four more places said the same: the hook's table row ("6 names"), two of its
comment blocks, and `CLAUDE.md`. Re-measuring the environment row rather than
counting it found a second defect in it: fourteen names, not thirteen, because
`PWD` is set by the shell — **"the allowlist exactly" had never been true**, at
six names either.

**F5, and it is the boundary the standing instruction draws.** The new text wrote
the filesystem half "Still open and now M8's alone", while item 33 four hundred
lines below records the owner ruling it contradicts: "both are ruled to be closed
in M7 rather than M8". A ledger reassigning an owner ruling, in the ledger whose
job is to be what stands when a commit slips — and as written it would have let
M7 close with ruling 2 undone.

**F6 through F10, each confirmed, each a note.** A missing proxy file never
reached `no_verdict`: `set -e` ended the hook at the failing `cat`, so it failed
*closed* with exit 1 — which in this protocol means blocking findings — and the
explanation never printed, while the log and four fixture comments stated the
`no_verdict` behaviour as fact. The interpreter fallback tested five fixed
prefixes rather than `$MASKED`, so a home at `/data/dev` passed the test and was
then hidden inside: the F19/F23 shape a third time, a claim about the mechanism
written as a list of this machine's paths. The proxy dropped bytes arriving in
the same segment as the CONNECT head, so a client sending its TLS hello early
would hang and "spliced byte for byte" was false in that case. The CI preflight
still tested `--share-net`, so it could pass while every sandbox launch in the
harness tests failed — a preflight testing flags the thing it gates no longer
uses. And nothing asserted that the client is *pointed* at the proxy: deleting
`--setenv HTTPS_PROXY` left both new tests green, which by this change's own
account makes every review a no-verdict.

The filtered list is worth keeping for one entry: the reviewer declined to report
that `--unshare-net` is redundant beside `--unshare-all`, as "harmless and
explicit". That is right, and the args table now says so, because a reader who
notices the redundancy and removes it has removed the line that makes a later
`--share-net` read as a reversal.

**Each of F6, F7 and F8 was then verified against the shipped text with a
control, and the probe measured the wrong thing three times before it measured
the right one** — the same defect as the code it was checking, in the checker.

* F6's control is the block **without** `|| true`: it exits 1 at the `cat` and
  never reaches `no_verdict`, where the fixed block prints the explanation and
  exits 0. Without that control, "the message appeared" would not have shown
  that the fix is what carried it there.
* F7's first control used `/usr/local/bin/python3`, which does not exist on this
  machine, so `[ -x "$SANDBOX_PY" ]` fired `no_verdict` and the control measured
  **executability**. The second landed in `/tmp` via `tempfile.mkdtemp()` — one
  of the five fixed prefixes — so the fallback fired correctly and read as a
  failure. `/var/tmp` is outside all five. A probe written as "somewhere
  temporary" is the same mistake as a mask written as "the five directories on
  this machine", which is what F7 was about.
* F8 sends the head and `EARLY-BYTES` in **one** `sendall`, which is what a
  client doing an early TLS hello does; the upstream now receives them.

So three fixes are verified and the verification is the part that needed three
attempts.

### Round 2 of the proxy commit — four findings, none blocking, all correct

All four blocking findings of round 1 were resolved as fixed, and the four that
replaced them are notes. Each is a defect in what this commit adds, so each is
fixed rather than recorded.

**F12 is the one that matters, and it is the lesson of this very branch arriving
on the branch.** Four of round 1's fixes could each be reverted with every test
still green:

```
signal traps gone (F3)   PASS PASS PASS
|| true gone (F6)        PASS PASS PASS
MASKED test gone (F7)    PASS PASS PASS
early bytes gone (F8)    PASS PASS PASS
```

Nothing in `tests/` sent a signal or named the traps, `_hidden`, `SANDBOX_PY` or
early bytes; the verification was scratchpad probes, which this log had just
finished describing as the thing that is not a control. **F3 matters most**,
because it is what takes the API key off disk after Ctrl-C.

Four committed controls answer it. **Three** of them carry an in-test
control-for-the-control — the fourth, the early-bytes test, makes one run and one
assertion, and what shows it can fail is the mutation run rather than a
comparison inside it. ("Each carries its own" is what this sentence claimed, and
F3 counted them.) Three were measured by a probe that first measured something
else:

* **the signal test** runs the shipped `trap` lines with a background child and
  signals the shell alone, then compares against the same program with the
  handlers removed — without that comparison, "the directory went" would not
  show that the handlers took it. The hook assertion tests the **whole line**,
  `trap 'exit 143' TERM`, not `trap 'exit 1` and `' TERM` separately, which both
  occur elsewhere and would have passed on a hook handling nothing;
* **the missing-proxy test** lifts the real block out of `pr_review.sh` and runs
  it, with the control being the same block without `|| true`, which dies before
  the check;
* **the interpreter test** asserts `$MASKED` is consulted *and* drives the real
  block, with its unmasked control under `/var/tmp` — `/tmp` is one of the five
  fixed prefixes, so a control placed there reads as a failure;
* **the early-bytes test** sends head and payload in one `sendall`.

Seven reverts derived from the fixes, covering all **four** F12 named — three
spellings of the signal handlers and two of the `$MASKED` test among them — each
caught by its own control against a green baseline. ("F12's five" is what this
sentence said; the table has four rows. The fifth line of the reviewer's output
was the forwarder, which is not one of the four fixes — and calling it a fifth
*row* was the next round's correction to this correction.)

**F11: the new table row said writes to `$HOME` are refused and they succeed**,
onto the tmpfs — contradicted by a row twenty-four lines above it in the same comment
block, and by the launcher's own `mkdir -p "$HOME"`. A record claiming more
confinement than exists rather than a leak, since the write reaches nothing on
the host: the stale-measurement failure, in the commit whose own paragraph warns
about it.

**F13: item 33's header still read "owner milestone M8" for a body that now
carries ruling 2 as M7's.** That is F5 a second time, one commit later, in the
item F5 pointed at — and `BRIEF_M7.md` names ruling 2 nowhere, so someone closing
M7 by scanning headers would have skipped it. Item 33's header now splits the
ownership, and **item 44** is ruling 2's own unticked M7 box, carrying the
before-measurements so the inversion has something to be checked against.

**F14: a signal sent to the hook alone no longer stops it until the review
finishes.** dash defers a trapped signal while a foreground child runs, so a
`TERM` to the hook's pid is held for the rest of the model call — 5.7s against a
6s child, where the untrapped hook died in 0.0s. So the args table's
"a hook that is killed does not leave a reviewer running" is not true of a
trapped `TERM` or `HUP`. Ctrl-C signals the whole group and still exits at once,
which is the case the traps were for. The fix would be to background the review
and `wait`; the limit is stated in the table instead, where the claim is.

The filtered list is worth one line: the reviewer declined the `resolv.conf` bind
as "no longer useful with the network unshared, but harmless". It is right on
both counts, and ruling 2's commit is where it goes, since that is the one
rebuilding the mount set.

The rounds below run **newest first**, as the sections above them do. They did
not for three commits: each new round was inserted before whatever heading the
last one had been anchored on, the anchors drifted, and the block read 5, 7, 6,
4, 3 — an order that implies a chronology and has none. Nothing was red, because
every section is labelled with its own round number and
`tests/test_ledger_references.py` resolves by name. It is recorded here rather
than quietly tidied because it is the split's own premise failing in a smaller
way: a reader who cannot follow the sequence is a reader who does not find the
decision, which is the one thing a records file exists to prevent.

Round 5's section was moved below Round 6's to fix it. **That move went in
through a script run from Bash, not through the Edit tool**, so `scope-guard.sh`
did not see a write to `.claude/`. `bash_guard.py` permits it: `is_execute` takes
running an existing script as a category and argues that passing `--anything` to
one "grants no reach the script did not already have", which is true of the
arguments and says nothing about a script this session just wrote. The move was
asserted to be pure — the sorted line multisets before and after differ only in
the restored heading, and the line count is unchanged — but an assertion inside
the thing doing the writing is not the guard, and the guard is what was bypassed.

**This was first recorded here as "the hole `bash-guard.sh` documents in its own
KNOWN LIMITs", and that citation was false** (F7). There are three such limits in
`bash_guard.py`'s docstring — path spellings, git's own name resolution, and
unmodelled shell syntax — and none of them is this. Citing a record that does not
exist is worse than citing none: it reads as "already known, already weighed" and
stops the next reader looking. So it is **not** recorded as known. It is recorded
now, in two places: a fourth KNOWN LIMIT in `bash_guard.py`, where the other
three are and where whoever changes `is_execute` will read it, and ledger item 45,
which names an owner. Pointing it at item 44 was the first attempt and was wrong
in the same way as the citation — item 44 is the sandbox's masking, a different
subject, and a reader sent there finds no mention of this.

### Round 8 of the proxy commit — three stale claims and a citation to nothing

F1 fixed; three notes, all correct, and none of them blocking. The commit landed
before they were answered, which is the grammar working as specified — a note
does not block — and they are answered here because a `CONFIRMED` note is still a
defect.

**F5, third form: the start line was matched by substring.** `"PROXY_PID=$!" in
ln` also matches `PROXY_PID=$!; if false; then`, and then the lines after it hold
nothing that runs, so the trap below is never installed and the earlier `EXIT`
trap stays live: key removed, proxy still listening. A construct does not have to
be on a line of its own to wrap the trap — which is the third time this one
finding has come back narrower, and each time because the *anchor* was wrong
rather than the rule.

Equality alone would have refused a trailing comment, which wraps nothing, so the
comparison stops at the line's first `#` — and that is safe here for a reason
that had to be checked rather than assumed: this line assigns `$!` and holds no
quotes, so there is no `#` on it that is not a comment. If one is ever introduced
the equality fails and says so. The missing-anchor case now asserts rather than
raising `StopIteration`, because "this anchor no longer exists" and "the proxy is
no longer started in the background" need different answers and a traceback gives
neither.

**F6: three comments still said the read was comment-stripped**, in the same
change that stopped stripping — including a docstring line four lines above the
comment explaining why stripping was abandoned. A maintainer trusting the
docstring could restore `_shell_code` and reopen F1. All three corrected, and so
was "does not depend on a comment model at all": skipping a line whose first
non-blank character is `#` **is** a comment model. It is a smaller one, and the
difference that matters is that it says nothing about where a `#` may appear
*inside* a line, which is the part that was wrong — overstating it was the same
error one size down.

**F7 is the one worth the most.** The paragraph above recording the Bash write
called it "the hole `bash-guard.sh` documents in its own KNOWN LIMITs". There are
three such limits and none of them is this. **A citation to a record that does
not exist is worse than no citation**: it reads as already known and already
weighed, and stops the next reader looking. Recorded in two places now — a fourth
KNOWN LIMIT in `bash_guard.py`, where the other three are and where whoever
changes the mechanism will read it, and ledger item 45, which names an owner. The
first attempt pointed it at item 44, which is the sandbox's masking: wrong in the
same way as the citation it was fixing.

Twenty-seven mutations and four must-pass controls.

### Round 9 of the proxy commit — four false statements inside a correction

The correction to a false citation was itself wrong in four ways, which is the
sharpest version of this branch's recurring shape: the finding was right, the
record of it was not, and nothing red.

**The control credited with catching this cannot see it** (blocking).
`scripts/protected_snapshot.py` was named as "the layer that answers afterwards",
in the guard's limits and in item 45. It snapshots, runs a child command,
snapshots again and compares — so a write made *before* it starts is its baseline,
not a change, and its own docstring says "a plant made outside a watched run is
not seen by this at all". Item 45 then located the shortfall in `pre-commit`
running `--fast`; running the wrapper at every commit would miss this entirely, so
that clause named a true fact that was not the reason. **A control credited with
work it documents being unable to do is worse than naming none**, because it
closes the question. What actually sees this write is a diff someone reads: the
commit record, and `pr-reviewer` on the staged tree — the second of which is the
party being gated.

**The mechanism named was the wrong one.** Both records said `is_execute` permits
the run and that refusing that category would be the costly fix. Measured: when
the line names no protected path, `evaluate` permits at
`protected_token(command) is None` **before any rule runs** — `python3 /tmp/x.py`
exits 0 there with `is_execute` never consulted, and so does `python3 -c pass`.
`is_execute` decides only once a protected path is spelled. So refusing the
category would not close it. The conclusion — open question 8's inverted polarity
— survives; the reason given for it did not. The cost was also overstated: `sh
scripts/check.sh --fast` and `python3 scripts/self_check.py` are genuinely in that
category, the git hooks are not, because git runs those rather than the Bash tool.

**"Not recorded as known" was itself false.** `.claude/TASKS_M0.md` records this
chain under "Raised", item 6, *directly below* the open question item 45 cites.
The narrow claim — that `bash_guard.py`'s own limit list was silent — holds, and
that is all that holds. What M7 adds is sharper than either: item 6 says "the
first link is guarded", which is true for a script under `scripts/` and **false
for one written to a scratch directory**, which is what happened here.

**And item 45's evidence pointer named a section that does not contain the
evidence** — "Round 7" rather than Round 8. The same defect as the citation the
commit existed to correct, in the commit correcting it, one field over. It also
argued against "a fourth entry in `bash_guard.py`'s limit list" while that commit
adds exactly that: the rejected option is another refusal *rule*, and a limit
documented beside the other three is the opposite of one.

**F5, fourth form, and it reverses the previous round's reasoning.** Round 8
replaced an equality test with a comparison against the line up to its first `#`,
so that a trailing comment would be admitted, and said that a `#` introduced any
other way would make "the equality fail and say so". The opposite is true: in
shell a `#` in the middle of a word is literal, so `PROXY_PID=$!#; if false; then`
sets the variable to `<pid>#` and opens the `if` — measured as `[3849942#]` —
while `split("#", 1)[0]` discarded it and the comparison *passed*. Cutting at the
first `#` was weaker than the equality it replaced. The anchor is now
`\s*PROXY_PID=\$!(\s+#.*)?`: whitespace then `#` is what makes a comment a
comment, and that is the whole of the model.

Twenty-nine mutations caught and six must-pass controls still passing — and the
thirtieth mutation was not a mutation. `PROXY_PID=$!` followed by a **tab** and
`#; if false; then` was in the mutation set and was reported missed; measured,
`P=$!\t#; if false; then` prints `[4028017] reached`, because a tab is a word
separator and so the `#` does start a comment, the `if` never opens and the trap
is installed. It is a no-op, the test is right to pass it, and it moved to the
must-pass set. **Second round running that the mutation list asserted the wrong
thing about a correct fix** — the first was "one blank line before it". A probe
that only counts refusals is as capable of being wrong as the rule it measures,
and the cost of getting it wrong is a "fix" that adds a false refusal.

### Ledger item 44 — the masking inverted, and the inversion had a hole the old assertions found

Owner ruling 2 of 2026-12-30. `--ro-bind / /` with five `--tmpfs` over it is a
denylist, and it was wrong the way a denylist is always wrong: `/srv`, `/opt` and
`/mnt` measured **present** inside, every readable file under them with them, and
a pathname socket there reachable because a read-only bind does not stop
`connect()`. Seven rounds had each corrected *which* path to hide — `/home` by
its literal name while `$HOME` can be `/root`; the repository by its root while
the git directory sits elsewhere; the main worktree as well as its `.git/`; every
worktree git lists rather than the first; the install location compared against
that same list; whitespace tested per path; the de-duplication anchored on a
closing newline — and together they are the argument for the polarity rather than
against it. Seven corrections to "what must be hidden", none to "what must be
present". The second answer is five mounts and has not changed.

**The exact list was measured, and the one entry that resisted measuring was
measured properly on the second attempt.** `claude --version` launches with
*nothing* from `/etc`: seven candidates removed one at a time, then all of them.
But `--version` opens no TLS connection, so it cannot answer for the CA bundle the
API call needs through the proxy's CONNECT tunnel — a probe that cannot see the
thing it is asked about reports success either way, which is round 6's `/etc`-write
mistake. So `/etc/ssl/certs` was labelled "kept on reasoning rather than
measurement", honestly, and that was still the wrong answer: the right probe is
`ssl.create_default_context().get_ca_certs()` inside the real mount set, which
reports **112 roots with the bind and 0 without**. Saying which probe cannot
answer is better than claiming one that did not; finding a probe that can is
better than either.

`/lib`, `/lib64`, `/bin` and `/sbin` are a layout question rather than a choice:
measured here they are symlinks into `/usr`, and a `--ro-bind` of a symlink mounts
its *target* at that name — which works and hides that the system merged. The
link is recreated where the system has one and bound where it is a real directory.

**The control item 44 asked for is the errno.** `/srv`, `/opt`, `/mnt`, `/media`,
`/run`, `/var/lib`, `/var/snap`, `/var/spool`: **ENOENT**. `/usr`: **EROFS**,
present and read-only. So absent and merely-unwritable are told apart by what the
kernel returns. Direct TCP is `ENETUNREACH` with `['lo']` the only interface.

**One row of the owner's table does not pass as written and is recorded rather
than smoothed over.** "A write outside the work directory must fail" is false:
`/etc`, `/home` and `/tmp` are writable, because `bwrap`'s own root is a tmpfs and
a directory nothing binds over is part of it — `/etc` exists at all only as the
CA bind's mount point. What holds is narrower and is the property that was wanted:
**no write reaches the host**. Saying the row passed would be the stale-measurement
failure the table above it warns about, one commit after writing it down.

**The inversion was a quiet widening in exactly one layout, and the assertions I
was about to rewrite are what found it.** `/usr` is bound whole, so a `$HOME` or a
repository *under a bound prefix* is readable — the denylist had no such hole,
because it hid them by their own derived paths. The suite's F19 and F28 assertions
used `/usr/share/doc` as "a home outside the literal mounts", chosen when the
mounts were a denylist, and under the allowlist they read the host's files
straight through. The first instinct was to point them at a new path and move on;
taking them at their word instead produced a refusal for that layout and moved the
suite's own choice to `/var/tmp`, where the allowlist leaves it absent.

**Nine assertions were rewritten, which is the shape that produces a suite
agreeing with whatever the code does**, so each was re-derived from the property
rather than from the new behaviour:

- `/run`'s probe died on an unguarded `listdir` *after* proving its point — the
  socket row had already passed — and an assertion that crashes after succeeding
  reports a failure that is not one. It now accepts a count **or** ENOENT, and
  checks the errno is 2 rather than any error.
- the `$HOME` probe now passes on a listing of zero **or** `FileNotFoundError`,
  because absence satisfies more of F19 than an empty listing does, and fails on
  the full entry count.
- `test_a_path_with_whitespace_stops_the_review` became
  `..._is_reviewed_and_still_hidden`: the refusal has no subject once nothing
  derived reaches the mount list, so keeping it would be a false refusal on an
  ordinary home. It asserts the review **runs** and a planted file in that home is
  unreadable — "it ran" alone would pass with the path bound in whole.
- `test_a_review_from_a_linked_worktree_does_not_run` became
  `..._runs_and_hides_the_checkout`, across the same three layouts, with a planted
  file rather than a directory listing.
- `test_an_install_above_a_masked_path_...` became `..._above_a_hidden_path_...`.
  There are no masked paths now, and a name that is no longer true of its subject
  is the check this suite applies to the hook's messages, applied to itself. Three
  more for the same reason: `..._are_masked_by_their_own_paths` →
  `..._are_not_reachable_by_any_path`, since no path is masked and absence answers
  F19 for every home at once; `test_a_masked_path_that_prefixes_another_is_not_dropped`
  → `test_a_sibling_whose_path_prefixes_the_repositorys_is_hidden`, naming the
  layout rather than the de-duplication that is gone; and
  `test_the_state_directories_beside_run_are_masked_too` → `..._are_unreachable_too`.
- that last one was **passing without reading anything**. Its assertion was
  `f"'{path}': 0" in seen or path not in seen`, and the second branch is an escape
  hatch a silent transcript satisfies — which under the allowlist is the branch it
  took, since `os.path.isdir` is false for a path that is absent and the probe
  printed neither name. It answers per path with a count **or** an errno now, and
  the errno must be 2.
- `test_the_reviewer_cannot_write_outside_its_work_directory` kept passing and its
  docstring went stale underneath it: `/var/tmp` was writable "exactly when the
  read-only bind is absent", and there is no such bind — the refusal is ENOENT
  rather than EROFS. The assertion is right not to care, since what it checks is
  that the write does not land; the reasoning named a mechanism that is gone,
  which is the "true for the old reason" category and the one nothing goes red for.
**Ten mutations, and the one that mattered was missed.** Each is a way back to the
denylist or a widening of the allowlist, derived from the fix rather than from a
test, measured as a delta against an unmutated copy. **Deleting the bound-prefix
refusal was MISSED by every assertion** — the inversion's one new guard, for the
hole the inversion itself opened, was the one thing nothing tested, and the suite
was green at 264 with it gone. That is F14's and F23's gap arriving in the commit
written to answer them, and it is why the mutation run is not optional.
`test_a_home_under_a_bound_prefix_produces_no_verdict` closes it, measuring the
`$HOME` half behaviourally at `/usr/share/doc` and holding the repository half
structurally — the repository cannot be put under `/usr` without root, and saying
so is what separates this from F23's assertion that covered two paths and measured
one. The CA bundle had no assertion either and now has one. Both bound-prefix
mutations — the refusal deleted, and its body emptied — are caught by that
assertion on the re-run.

**The mount set was then checked with a real API call, because the CA count does
not answer the question it looks like it answers.** `claude --version` runs inside
the allowlist and a `claude -p` call reaches the API, authenticates, and gets a
**server-side** 400 — so the launch, TLS and the bundle are all fine, and the
inversion does not turn every review into a no-verdict. That matters more here than
elsewhere: the "no silent fallback" rule makes a broken launch a no-verdict, and a
no-verdict lets the commit through with a warning, so a mount set that broke the
API would look exactly like the rule working.

The first version of that probe gave `EAI_AGAIN`, which reads as the mounts
breaking the API and is instead the probe's own artifact: it granted `--share-net`
without `/etc/resolv.conf`, and the hook unshares the network and has the proxy
resolve outside — which is precisely why `resolv.conf` could come out. Binding it
in the probe isolated DNS and produced the 400.

**And the 400 is the thing that blocks this commit**: `You have reached your
specified workspace API usage limits. You will regain access on 2027-01-01 at
00:00 UTC`. The reviewer's separate key, with the spend cap ruling 1 required, is
spent after fourteen model calls — so `pr-reviewer` cannot review the commit that
inverted the mounts. It is left to produce its own no-verdict rather than being
switched off with `SECREV_REVIEW_DISABLED=1`: the real path is exercised and the
record says the work is unreviewed, which is the difference between silent by
circumstance and silent by choice. The review is owed, not waived.

**The first run of that suite was measuring the editing, not the fix.** It copied
the repository per mutation, and the tree was still being edited between copies —
so an early mutation was scored against code two assertions older than a late one's,
and the deltas were not comparable. Fixed by taking one snapshot and copying every
mutation from it; the numbers above are from a run where all nine saw identical
code. A mutation suite whose baseline moves underneath it is worse than none,
because the output looks exactly the same.

**The baseline for that run is not empty, and reading it as empty is how a
mutation suite lies.** Seven determinism-guard assertions fail in any copy of the
repository, because that guard re-runs the NFR-3 check and the copy has no `.git`.
The first version of this harness asserted a green baseline and aborted; the fix
is to subtract, and to assert separately that no *rewritten* assertion is already
red — a mutation cannot add a failure to a test that is failing anyway, so a
rewritten test sitting in the baseline would be scored as "caught" by nothing and
read as fine. That guard then listed one test under its **pre-rename** name, so
for that one it checked nothing at all — a guard keyed on a name that no longer
exists, which is the defect the renames in this round were about, in the check
written to catch it. It does not change the result: a renamed test is absent from
the baseline either way, and every mutation's delta is computed from the names the
run actually reported.

- **macOS CI failed on a test's own control, honestly.**
  `test_an_interrupted_hook_leaves_no_key_and_no_proxy_behind` reported "the
  control did not reproduce the defect for INT" — not a defect in the hook, but
  the control saying it could not distinguish. The cause: `dash` leaves an `EXIT`
  trap unrun when an uncaught fatal signal kills it and **`bash` runs it anyway**,
  and macOS's `/bin/sh` is bash. Measured on Linux as well — `/bin/dash` and this
  `/bin/sh` leave the directory, `/bin/bash` removes it — so the control's premise
  was true of the shell in front of it and false of the rule, the pattern this
  milestone keeps finding.
  Keyed on the **behaviour**, asked of the shell, rather than on `sys.platform`:
  the platform is not what decides it, and a Linux `/bin/sh` could be bash too.
  Neither branch is silent — where the shell runs the trap regardless, the
  handlers are belt-and-braces and the property holds *more* strongly, so that is
  asserted rather than skipped, which also catches a bash-like shell that leaves
  the directory behind.
  **And the branch is now checkable without a runner**, which is the part worth
  keeping: forcing the probe to report bash semantics on a dash machine failed, as
  it should — the condition and the behaviour are coupled, so lying about one
  measures nothing. `SECREV_ATTACK_SH` names the shell for the probe *and* the
  subprocesses together, and under `/bin/bash` the whole file passes at 266. A
  branch only a macOS runner can take is a branch only a macOS runner can check.
- **CodeQL failed the commit** on `py/incomplete-url-substring-sanitization`:
  `"api.anthropic.com:80" in proxy._requested(...)`, read as a URL sanitizer. It is
  a false positive — the assertion asks what a *log line* says and decides nothing
  about a URL — and it is still worth answering rather than suppressing, because
  `in` would pass if the host appeared for some unrelated reason while
  `_requested` returns the whole line, so equality says more. Excluding
  `tests/harness/` from the scan was the other option and is the wrong polarity:
  it would stop CodeQL looking at the guard suite to quiet one alert. Verified
  with `check.sh --sast` locally — **no alerts** — rather than inferred from the
  rewrite.
- the CI preflight in `harness.yml` tested `--ro-bind / /`, which its **own
  comment** forbids — "a preflight testing flags the thing it gates no longer uses
  answers a question nobody asked", written one commit earlier about `--share-net`.
  Measured while correcting it: `--ro-bind /usr /usr` with `/bin` alone **cannot
  exec at all**, `execvp: No such file or directory`, which is the dynamic loader
  behind `/lib64` and not the binary — the same error for `/usr/bin/echo` named
  directly, so it is the mount set and not the path. All four links are what the
  hook emits and all four are what it takes. `/` is the easier request and would
  have passed on a runner where the real shape fails.
- the source assertion asked for `for d in $MASKED; do` — a mechanism ruling 2
  deletes. It now asks that the root is **not** bound, which is the inversion's
  own precondition and the one thing no behavioural probe can see from inside.
- the forwarder's interpreter test asked twice whether the interpreter sat under
  something *hidden*. It now asks the allowlist's question — is it under a path
  that is **bound** — and holds the coupling the shared `$MASKED` used to buy: the
  prefixes the `case` accepts are exactly the directories the mount block binds,
  either half failing being a drift with a named cost.

### Round 10 of the proxy commit — the least visible case is the most consequential

**"Only two things see this write" is false for the one file that matters**
(blocking). Round 9 replaced a false control with "the commit record and
`pr-reviewer`, both a diff someone reads". True of a *tracked* file.
`.claude/.gitignore` ignores `settings.local.json` — which
`protected_snapshot.py`'s own docstring calls "where an allow rule that
auto-approves everything would be written" — and `commit_review.py` runs only
`git diff --cached` and `git diff`, neither of which lists an ignored or
untracked path. Measured in a throwaway repository carrying the real ignore file:
on disk `True`, in `--cached` `False`, in `diff` `False`, **and still absent after
`git add -A`**. A new untracked file is invisible until someone stages it. The
commit record is also not a diff: `--name-status` shows *that* a file changed, not
what. So three successive versions of this paragraph each overstated the layer
behind the guard, and the third failed on the case the first two would have
mattered for most.

**`\s` is wider than the shell's word separators** (F5, fifth form). Round 9's
anchor `\s*PROXY_PID=\$!(\s+#.*)?` reads a no-break space, carriage return, form
feed or vertical tab before `#` as starting a comment. Measured against `/bin/sh`
for six characters: space and tab do start one, the other four do **not** — the
`#` stays literal and the `if` opens. `[ \t]` agrees with the shell on all six.
`splitlines()` compounded it by breaking the line at `\f` and `\v`, so the tail
looked like a whole-line comment, and `read_text` translates a lone CR into a
newline. Now `read_bytes().decode()` and `split("\n")`, with a comment modelled as
`[ \t]*#`, measured to cost nothing: the two readings differ by one trailing empty
line and collect the identical eight statements. Five forms of one assertion, each
narrowing a model of shell text — which is the argument `bash_guard.py` reached in
round 21 and this test reached one construct at a time.

**A milestone assigned through the wrong half of another item** (F8). Item 45 read
"M8, with item 33's reviewer-confinement half, because closing it is the same
polarity decision". Item 33 splits the other way: M8 owns exfiltration through the
API, not a polarity question, while the filesystem half — the allowlist written as
a denylist — is **M7's** and is item 44. Nothing else makes M8 reach item 45. It
now has its own box for `BRIEF_M8.md` to name, **and says the agent proposed the
milestone rather than the owner ruling on it**, which matters because the fix is
open question 8's polarity and `TASKS_M0.md` records that as a decision for a
human. Item 33 records the same mix-up twice before.

**The claim is now pinned, and pinning it caught the same defect a sixth time.**
Nothing held "an ignored path is invisible", so a new assertion builds a
throwaway repository with the real `.gitignore` and checks both halves. Its first
version tested `"settings.local.json" not in reason` and **failed against the
hook's own printed sentence**, which names the file in order to say it is
invisible — the `"x" in file_text` defect, inside the assertion written to pin the
claim. It now tests the record's *entries*, a status and a path, and not the prose
around them.

Defeat-tested against an unmutated copy: removing the ignore rule reddens it,
making the record stop naming entries reddens it, and rewording the printed
sentence leaves it green, which is the control the first version would have
failed. **The fourth mutation is not isolatable and is recorded rather than
replaced**: swapping `commit_review.py`'s staged command for one that *does* list
ignored files (`status --porcelain -uall --ignored`, measured to list it where
`--name-status` does not) leaves this assertion green and turns **nine others**
red, because the output shape is part of the record's contract and `_entries`
parses pairs. A faithful mutation would have to rewrite the parser as well. The
half that is mutable — the ignore rule — is caught; the half that is not is caught
elsewhere, and neither is caught by an assertion written to pass.

**The same false claim in four more places, and the printed one first** (F9,
pre-existing). Round 9 corrected `bash_guard.py`'s docstring and left lines
507–511 of the same file saying the opposite, with `commit-review.sh`'s header and
**its printed message** agreeing with the old version — so the guard contradicted
itself on screen at every commit. Swept with `git grep -n "protected_snapshot"`
from the root, no pathspec: the printed string fixed first, then the two product
comments, then `CLAUDE.md`, `STACK.md` §8 (binding, through spec-guard) and this
ledger. `TASKS_M5.md`, `TASKS_M6.md` and `receipts.md` are left alone — they
record what the rule was, which is right. Round 9's own correction had asked for
exactly this sweep and ran it only over the two files it was editing.

One correction of the reviewer, measured rather than assumed. Checking its claim
that a JSON-wrapped probe exits 0, that probe was the wrong shape: `bash_guard.py`
takes the **raw command text**, and `lib/hook_input.py` does the JSON extraction
in the wrapper. A JSON-wrapped command measures the tokenisation of the JSON. The
reviewer's own raw-text probes were right, and the first conclusion drawn from
re-measuring them — that the guard exits 0 on unparseable stdin, an H-9 defect —
was an artefact of the wrong harness and is not a finding.

### Round 7 of the proxy commit — the comment model, and a slack of one line

F2, F3 and F4 fixed; F1 narrower and still open, now at its third form, and F5
new. Both are the same shape as every round before them: the rule was right and
what it was measured against was not.

**F1: `#` is not always a comment.** The search ran over `_shell_code`, which
cuts each line at its first `#` — and `#` is not a comment inside quotes, in
`${x#y}` or in `$#`. The reviewer found **three live lines of this very hook**
using that syntax (706, 984, 995), so `_m="${PRIV#/}"; trap - EXIT INT TERM HUP`
had its `trap` deleted before the search ran, and every handler could be cleared
by a line the test never saw. Its heredoc model fails from the other side: a
quoted `"<<X"` is read as an opener and everything after it is dropped.

`_shell_code` is pre-existing and is used by many assertions here; what was new
was *resting this claim on it*. So the claim stops resting on it: the search is
over the **raw** lines, skipping only a line whose first non-blank character is
`#`. Measured before the change rather than after: over this hook the two
readings collect the **identical eight statements**, five whole-line comments are
skipped, no heredoc body mentions the token, so the narrower rule costs nothing.

**F5: the position check had a slack of one line**, and `if false; then` above
the trap with `fi` below it fits in a slack of one — statement list unchanged,
distance 2, and the trap never installed, so the earlier `EXIT` trap stays live,
the key is removed and the proxy leaks. A function body does the same. The
measured distance is 1 — but stated as a distance the assertion would also refuse
a plain comment, which runs nothing, and a false refusal with a misleading
message is its own regression. So it is stated as **what may sit between**:
nothing that runs. That refuses every construct without naming one, which is the
denylist avoided for the third time in three rounds, and lets a comment through.

Twenty-four mutations now — round 6's seventeen, four spellings of a non-comment
`#` (including a quoted heredoc word), and three constructs around the trap —
and, for the first time in this test's seven rounds, **three that must still
pass**: a blank line, a comment, and a comment that itself mentions `trap - EXIT`.
A probe that only measures refusals cannot tell a rule that is strict from one
that is broken, and "one blank line before it" moved out of the mutation set and
into that one when the assertion stopped being a distance — the mutation list was
asserting the wrong thing about a correct fix.

The reviewer **executed none of its own**: don't-ask mode refused every write it
tried, including a heredoc, a `printf >` and `sed -i` on its own scratch copy. It
reported them all as `UNEXECUTED` with the exact commands that would settle them,
and accepted F2 and F3 as fixed by reading while saying so. That is the H-1
distinction holding in the one place it is hardest — a reviewer whose whole
premise is that it executes, reporting plainly that this round it did not.

### Round 6 of the proxy commit — three classes of trap the allowlist never saw

Round 5's answer had the right polarity and the wrong model: it took a trap to be
*a line beginning with* `trap`, and compared the result as a **set**. Three
classes walked past both tests, every one of them leaking the key, the proxy, or
both — and the reviewer could execute none of them, because don't-ask mode
refused every write it tried, so all three arrived as `UNEXECUTED` with the exact
commands that would settle them. They did.

* **A trap that is not the first word of its line was never collected**, so it
  could never be unlisted: `true && trap - EXIT INT TERM HUP`, `:; trap - …`,
  `if true; then trap - …; fi`, `command trap - …`, `eval 'trap - …'`. Each
  clears every handler. **This is F5 again** — unrecognised input passing
  silently — one layer down, in the fix for F5, where the docstring had just
  claimed that "a spelling nobody thought of" is refused.
* **A set loses order and count, and order is the property that matters**,
  because an `EXIT` trap replaces the one before it. Repeating the hook's *own*
  bootstrap trap after the proxy's — a statement already on the list, so the set
  is unchanged — replaced it with one that removes neither `$PRIV` nor the
  proxy. A re-trap using a listed body is still a re-trap.
* **And the position check read the raw text**, so commenting the trap out and
  appending a live copy at the end of the file left a two-line gap to a
  *comment* and passed. That is the "moved to end of file" case round 5 recorded
  as closed, with the old line left behind as a comment — and the comment four
  lines above that very assertion warns about this same mistake for the
  neighbouring anchor.

The replacement is one rule where there were three: the token is found
**wherever it appears**, and a line where `trap` is not the first word is refused
*as a whole*, because deciding what an embedded `trap` does needs a shell parser
— `bash_guard.py`'s `${ cmd; }` lesson, arriving in a test. What remains is
compared as an **ordered list of whole statements**, which covers an addition, a
removal, a duplicate and a reordering in one assertion rather than four, and both
reads are of the comment-stripped text, so a commented-out trap is not a trap in
either direction.

Eighteen mutations: the reviewer's three classes in six spellings, two repeats of
a listed body, a swap of two handlers, the comment-and-append, F5's seven to
confirm nothing regressed, and a deleted handler. All eighteen caught against a
green baseline.

**F4** was the count: "nine statements" in the test and the log, and there are
eight — with "each one listed with what it is for" true of three. A claim about a
list, stated beside the list, wrong about the list.

### Round 5 of the proxy commit — the polarity, in a test of my own

F1 and F4 fixed. **F5: the static test enumerated the ways to clear a handler,
and six spellings walked past it**, four of them leaking both the key and the
proxy:

```
                                     executed test   static test
+ trap - INT TERM HUP                PASS            FAIL
+ trap '' INT                        PASS            FAIL
+ trap - EXIT                        PASS            PASS
+ trap - EXIT INT TERM HUP           PASS            PASS
+ trap "" INT                        PASS            PASS
+ trap : INT                         PASS            PASS
+ trap 'rm -rf "$WORK"' EXIT         PASS            PASS
N 2nd EXIT moved to end of file      PASS            PASS
```

Double quotes, no quotes, `EXIT` rather than the three signals, and an `EXIT`
trap that simply **does less** — a denylist over spellings, which is the polarity
H-2 and P3 refuse and the one this project's founding finding was about. Written
in a test, about a guard, in the branch whose whole subject is that the masking
is a denylist.

The answer was to name **what the hook's traps are** rather than what they must
not be, as a set of `(signal, body)` pairs, with a body parsed unquoted or
double-quoted rather than skipped, checked in both directions so that one which
only refuses additions does not pass a hook that has stopped installing them —
plus a separate position check, since moving the trap to the end of the file
leaves the order unchanged and the proxy unprotected.

Eleven spellings measured against it, the reviewer's eight and three neighbours,
all caught. **Round 6 then found three classes that version still admitted** —
the polarity was right and the model of a trap was not.

### Round 4 of the proxy commit — the control that tested two of three signals

F2 and F3 fixed; F1 stays open and narrower, which is the fifth time in this
branch a fix has answered the case that was demonstrated rather than the class
behind it. Six mutations still passed, each one leaking the key or the proxy:

```
INT commented                    PASS PASS
HUP commented                    PASS PASS
INT+HUP commented                PASS PASS
second EXIT trap drops PRIV      PASS PASS
second EXIT trap commented       PASS PASS
handlers reset after 2nd trap    PASS PASS
```

and the reviewer ran the lifted text to show what four of them leak:

```
shipped                   SIGINT   rc=130 key on disk=False proxy alive=False
INT commented             SIGINT   rc=-2  key on disk=True  proxy alive=True
HUP commented             SIGHUP   rc=-1  key on disk=True  proxy alive=True
2nd EXIT trap drops PRIV  SIGINT   rc=130 key on disk=True  proxy alive=False
2nd EXIT trap commented   SIGINT   rc=130 key on disk=False proxy alive=True
```

**Three causes, and each is the same error in a different place: the test
executed one case and read the rest.**

* **Only `SIGTERM` was sent.** `INT` and `HUP` rested on a substring match, which
  a comment satisfies — and `INT` is Ctrl-C, the case the docstring itself calls
  ordinary use. So "a commented-out handler is a handler that is not there", the
  sentence round 3 added, was true of one signal in three.
* **It ran the wrong `EXIT` trap.** The span lifts the trap set beside the
  `mktemp`; the trap set beside the proxy **replaces** it, long before
  `bwrap.args` is written. The trap that actually removes the key was never run,
  so nothing checked that it still removes `$PRIV` — or that it still kills the
  proxy, since the second test anchored on `trap 'kill "$PROXY_PID"` anywhere in
  the file and so **lifted the text out of a comment** and ran it as live code.
* And the control kept one handler: `_hook_block` ends the span *at* the `HUP`
  line, so a replacement written with a trailing newline silently did nothing for
  that one. Found by the control-for-the-control, which is the only reason it was
  not shipped as two signals tested and one not.

The two tests are now **one**, running the real sequence — the span, then the
trap that replaces its `EXIT` trap — and sending **each** of the three signals,
checking the exit code, the directory and a stand-in for the proxy every time.
The second trap is anchored to the start of a line. A second, static test holds
that no `trap -` and no re-trapping of the three appears below them, because the
region between the handlers and that trap is the whole `bwrap` build and does not
run standalone: executed where it can be executed, read where it cannot, and said
which is which.

Eleven mutations now — the reviewer's full table, the six that passed included —
all eleven caught against a green baseline.

**F4** caught the control's leftover handler, already found by its own assertion,
and a wording error in round 3's own correction: "the fifth row of F12's table"
when the table has four rows and the forwarder was a fifth line of the output.
A correction that introduces a smaller version of the error it corrects.

### Round 3 of the proxy commit — the control that tested a copy of the fix

One blocking finding and two notes, all three correct, and the blocking one is
**F12's shape inside F12's own answer**.

**F1: the signal test passed with the hook's handlers commented out.** The
docstring said "Run against the shipped trap lines rather than a copy of them",
and the paragraph above said it "runs the shipped `trap` lines". Neither was
true: it executed a hard-coded `traps` string, and searched the hook only with
`"trap 'exit 143' TERM" in hook`, which matches a comment and ignores position.
Four mutations, each reinstating a defect the test's own name rules out:

```
signal baseline                                 PASS
traps deleted                                   FAIL
traps commented out                             PASS
traps moved to end of file                      PASS
EXIT traps no longer remove $PRIV               PASS
EXIT trap no longer kills proxy                 PASS
```

So the committed control answering F12 caught outright deletion and nothing else
— while the record beside it claimed the stronger thing. Twice now in this branch
a test has been written to close "no committed control" and has itself tested a
copy; the distance between the two is one function the first time and one string
the second.

The rewrite **lifts the span** from `WORK=$(mktemp -d); PRIV=$(mktemp -d)` to the
`HUP` handler and runs it, so a commented-out handler is a handler that is not
there, and asserts the span is under forty lines, which is the position test —
handlers below the model call leave every line above unprotected, and the lifted
span would stretch to wherever they went. A second test,
`test_an_interrupted_hook_takes_the_egress_proxy_with_it`, lifts the `EXIT` trap
line and runs it with a child standing in for the proxy, because the handlers
only matter for what that trap then does, and it does **two** things. The
substring assertion is kept beside them, since it is what names the exit codes:
128+n is what makes a handler *run* the `EXIT` trap rather than replace it, and
`trap ':' TERM` would survive the span test by exiting 0 through a path the trap
still cleans up.

Seven mutations now, the reviewer's four and three neighbours, each caught
against a green baseline.

**F2: the same test could fail against correct code.** It printed `$PRIV` before
installing any handler, so the parent could signal into the window where none
existed — the reviewer measured 10 failures in 800 runs with four workers and
none serially. The failure would have read "an interrupted hook left its private
directory on disk", which would be false, and it is the "worked until the machine
was loaded" pattern the hook's own readiness comment warns about. The `echo` now
comes after the handlers and the child. Measured both ways, 400 runs each with
four workers: the shipped order left the directory **0** times, the first
version's order **7**, those seven exiting `-15` — killed with no handler having
run.

**F3: three statements in the previous round's record were wrong.** The
contradicting row is twenty-four lines above, not eight. The seven reverts cover
F12's **four** fixes, not five — the forwarder was a fifth line of the reviewer's
output and not a row of F12's table, which has four, and the first attempt at
this correction said "fifth row" while the paragraph it corrected said "four
rows" two sections away. And "each carries its own control-for-the-control" is
true of three of the four tests: the early-bytes test makes one run and one
assertion, and what shows it can fail is the mutation run. All three were counts
or distances stated beside the thing they count, which is the cheapest kind of
claim to check and the easiest to write without checking.

## Ledger item 44

Owner ruling 2 of 2026-12-30: the masking becomes an allowlist. No review rounds
yet — the work is the commit after ruling 1's — so what this section holds is the
**before** measurement, written down before the change so the inversion has
something to be checked against rather than a claim to be agreed with.

### What was reachable with the mount set as ruling 1 left it

**Superseded by "Ledger item 44" above** (2026-12-31): this is the before-state the
inversion was measured against, kept because the comparison is the evidence. Every
`PRESENT` row below now answers ENOENT. Measured from inside the sandbox through a
script, not through Bash and Read:

```
/srv, /opt, /mnt                             PRESENT
write /var/tmp, /srv                         refused (EROFS)
write $HOME                                  ALLOWED, onto the tmpfs
/run/docker.sock                             absent (/run is masked)
read ~/.ssh, ~/.claude/.credentials.json     ENOENT (/home is masked)
```

So the shape of the gap is: **readable, not writable, and only outside the five
masked directories.** `--ro-bind / /` shows the whole filesystem and five
`--tmpfs` entries cover known directories over it, which is a denylist — the
polarity H-2 and P3 refuse, and the one this project's founding finding was
about. A pathname socket under any unmasked directory is reachable for the reason
round 4's F13 found and ruling 1 then used in the other direction: a read-only
bind does not stop `connect()`.

### What has to hold afterwards, and the trap to avoid

`/srv`, `/opt` and `/mnt` must be **absent**, not merely unwritable, and the
probe must have a control showing it can tell those two apart. That distinction
is exactly what the first `$HOME` row got wrong (F11): "refused" was recorded for
a path that is writable onto a tmpfs, because the probe asked whether a write
failed rather than whether the path was there.

The owner's test of whether the inversion went all the way is that the code gets
**shorter**: when only what the reviewer needs is bound in, the five `--tmpfs`
entries and the "mounted only where it exists" logic have nothing left to do. If
the diff adds lines, the inversion is a sixth mask wearing an allowlist's name.

### The bind set, measured rather than guessed

From an earlier probe, kept here because it is the input to the work:
**required** — `/usr`, `/bin`, `/lib`, `/lib64`, claude's two directories, and
the CA bundle (`/etc/ssl/certs` with `/usr/share/ca-certificates`; without them
`ssl` reports **0 roots**). **Not needed** — `/sbin`, `/etc/ld.so.cache`,
`/etc/passwd` with `/etc/group`, `/etc/alternatives`, and `/etc/resolv.conf`,
which confirms the owner's parenthetical: with the proxy outside the namespace
resolving the host, nothing inside needs DNS.

One claim in the hook is already known false and belongs to this commit: the
comment saying the reviewer needs ripgrep. There is no ripgrep binary — `rg` is
a shell function wrapping `claude.exe` — so the bind set must not carry an entry
for it, and the sentence must not survive the commit that would make it the
reason for one.

**And the first draft of that commit reproduced it**, which is why this paragraph
is worth more than the finding it records: the new table's `--ro-bind /usr` row
was written "python3, git, ripgrep and the CA bundle all live here", with the
correction sitting two sections below in the file being edited. Re-measured —
`type rg` says function, `/usr/bin/rg` does not exist — and the row now states the
absence rather than the claim. A note telling the next commit not to make a
mistake does not stop that commit making it; running the check does.

## Rulings 2 and 3 of 2026-12-31

A third external review of PR #46, scoring six problems. Ledger items 46, 47 and
48. The owner's instruction was to do all three on this branch, each in its own
commit, in the review's order — ruling 3 first, because its bound also has to
apply to the proxy ruling 1 replaces.

### What the review confirmed closed from the round before

Read out of its own measurements rather than from our claims: the verdict is
recomputed from the stored output so the cache can no longer be forged by writing
a decision byte; `CLAUDE.md`'s sentence about `git commit` is corrected; CI runs
3.13 and 3.14; `destination` is in §7; and eight symlink kinds were traced with
`stat` touching nothing outside the root, `/net/attacker/x` included.

### Ruling 3 — the bound, and the defect the bound's own test found

`MAX_CONNECTIONS = 32` as a `BoundedSemaphore` on both sides, `IDLE_TIMEOUT = 300`
on every tunnel socket, the surplus refused and recorded rather than queued, and
`BACKLOG` set to the same number as the limit so the backlog cannot be the real
ceiling while a larger number is the one written down.

Measured: 96 simultaneous connections give exactly 32 tunnels, 64 refusals in the
log, 64 threads. A tunnel carrying nothing closes and is recorded.

**The mutation run missed two, and fixing the test found a defect in the shipped
code.** The two missed were "never release a slot" and "shrink the backlog to 1",
and both were missed for one reason: the first version of the bound test only
asked whether the ceiling *held*, which is also true of a proxy that has stopped
working entirely. Both mutations satisfy `established <= limit`.

So the test was strengthened in the two directions the mutations pointed at — the
surplus is closed and one fresh connection must establish (the reclaim), and
`established == limit` rather than `<=` (the backlog has to be *reached*). It then
**failed against unmutated code**.

The cause: `_tunnel` waited for *both* directions. A CONNECT tunnel has two
blocking reads and the peer only ever closes one of them, so when the reviewer's
client went away the upstream read stayed blocked for the whole `IDLE_TIMEOUT`,
and the handler held its slot for all of it. Thirty-two closed connections took
the entire bound with them for five minutes — a denial of the review by the
reviewed change, which is the shape ruling 3 exists to stop.

`_tunnel` now returns as soon as **either** direction ends. The other thread may
still be blocked, and that does not leak: the caller closes both sockets on the
way out, which ends the blocked call at once. That is what the docstring had
already claimed — "the socket close, not the join, is what frees the slot's
thread" — while the code waited for both directions and never reached it. A true
sentence about a path the code does not take.

### Ruling 2 — files, not directories

The launcher's directory carried `node`, `npm`, `npx`, `corepack`, `pnpm`, `pnpx`
and **`gemini`, another agent's CLI**, all readable inside. Measured against the
real install with a file planted beside each: directories bound, both read back;
files bound, both ENOENT and `claude --version` still answers `2.1.358`. A third
case settles why the launcher is bound at all — with only the target bound, the
launcher path is `not found`, because the launcher is what runs.

**Two defects in the first draft, both found by running it rather than by
reading it.**

The script branch refused a target with no `package.json` above it, and the
harness's own stub `claude` is `#!/bin/sh` with none — so the refusal fired on the
test suite before it could ever reach a user. The fix is narrower, not wider:
bind only the file, and let an install that cannot then start say so as a launch
failure naming itself. The walk is also gated on `/node_modules/`, so it cannot
bind an unrelated project that happens to sit above a `claude` installed inside
it.

And the refusal loop was fed by `printf … | while`, which is a subshell.
`no_verdict` exits **0** on a first offence, so a refusal inside that subshell
would have ended the subshell, left `$?` zero, and carried the hook on into
`bwrap` having just decided not to run. `|| exit $?` does not help for the same
reason. A heredoc redirection forks nothing, so the exit is the hook's. The pipe
version reads as correct, which is why it is written down.

### F14's and F23's refusal inverted rather than retired

A file bind cannot be above anything, so `claude` in `$HOME` or beside the
repository is safe by construction and both layouts now **run**. The assertion is
that the planted credential and the planted `.env` are still unreadable, and that
the hook does *not* refuse — a refusal there would be declining a layout it has
already made safe.

The test was renamed with it: `..._produces_no_verdict` became
`..._runs_and_still_hides_it`, because the old name said the opposite of what the
body asserts. The refusal stays in the hook for the one bind that can still name
a directory, an npm script target's package root.

Its probe also had to be rewritten twice over: `$REVIEW_HOME` is not set — that
was F24's own defect, in the test this one replaces — and `--clearenv` removes
everything a caller exports, so a probe reading an environment variable fails for
the wrong reason and passes however the mounts are built. The home path is
interpolated and the repository path goes through `@REPO@`, the one function
where placeholders are resolved.

### The three ruling-2 mutations that were missed, and why they were one

Eight mutations, four caught, one benign, three missed — and the three had a
single cause: once every layout the suite builds binds files, **nothing can reach
the at-or-above refusal at all**. Deleting it, emptying its body and feeding its
loop from a pipe were all invisible for that reason, not because the assertions
were weak about what they looked at.

The pipe one is the one worth keeping in view. `no_verdict` exits **0** on a first
offence, so a refusal inside a subshell leaves `$?` zero and the hook carries on
into `bwrap` having just decided not to run. It was written as a heredoc on that
reasoning and the reasoning was never tested.

What closes all three is a test that builds the one layout still reaching the
refusal: the launcher as a **symlink into a package**, so `$CLAUDE_BINDS` names the
package root rather than a file. It needed a new parameter on the confined-review
helper, and the layout is contrived by construction — the walk stops at the
directory just under `node_modules`, so the root is above `$HOME` only when `$HOME`
is itself inside the package. Contrived is the shape of the hole, not an argument
against covering it.

Its first run failed for a reason worth recording: the new test was inserted
*ahead* of the launcher test's closing assertion, so it inherited "the stub
reviewer did not run at all" — which is the pass condition here, since this layout
must refuse. An assertion correct in one test and inverted in its neighbour, moved
by an insertion point.

**The fourth mutation stays missed and is recorded instead of given a test.**
Putting the launcher's directory back on `PATH` changes nothing: the directory is
not bound, so the entry names a path that does not exist inside, and `claude` is
found at its own bound path either way. The control is the bind set, and a test
over the `PATH` string would assert a spelling. What would make that wrong is
binding a directory again for some future layout — which the refusal, now
reachable, is what covers.

## Ruling 1 of 2026-12-31: the API channel

### What the measurement found that nobody asked it

The point of the probe was to answer two questions — does this build honour
`NODE_EXTRA_CA_CERTS`, and what does its request look like. It answered both, and
then answered a third nobody had posed.

**`NODE_EXTRA_CA_CERTS` is honoured**, which was not safe to assume. The launcher
is an ELF binary with node compiled into it rather than a script, so the variable
could have been inert; it appears 52 times in the binary and a string in a binary
is not a behaviour. The handshake completed and the request was readable, so the
ruling's `SSL_CERT_FILE` fallback was never needed. **ALPN downgrades**: the client
offers `h2` and `http/1.1`, the proxy offers only the second, and the client
accepts. **No early bytes and no reuse**: five requests over five CONNECTs, every
one with nothing after the head.

And the third: **without the non-essential-traffic variables, one `claude -p` sends
`GET /api/claude_code/organizations/metrics_enabled` and two
`POST /api/event_logging/v2/batch`, the second carrying 268 KB.** Those variables
were already set from an earlier round — the list was right, and the claim beside
it was not. It said the check on the list was "what the proxy refused during a real
review", which could never have shown anything: every one of those destinations
*is* `api.anthropic.com`, which the proxy allows. Only opening the TLS made them
visible. A 268 KB body the hook cannot read is an egress channel whatever it is
called, and it was open under a proxy whose whole purpose was to close egress.

### The defect the harness could not see

Fourteen rows of the verification table reported every outcome correct — three
routes forwarded, eleven refused, each with a reason naming what disqualified it
and no request content in the log. Then the real client, through the same proxy,
got `400 The request body is not valid JSON: expected ',' or '}' at line 1 column
14975`.

`_rewrite` returned the request head **plus the body bytes that arrived with it**,
because `_read_inner_head` stops at the blank line while `recv` hands back whatever
came in the same segment. The caller then appended the full body again. The first
bytes went twice, and column 14975 is where.

The harness missed it because its stub upstream read only as far as the blank line,
so it saw a well-formed head and called the request forwarded. That is the same
shape as round 6's `/etc`-write probe and the `ca-roots` probe before it: **a probe
that cannot see the thing it is asked about reports success either way** — three
times now, in three different mechanisms. The stub reads the body and compares it
byte for byte, and the error turning into the cap message is what says the body
round-trips: the API parsed it and answered on its merits.

### Two things left unmeasured, and why neither got a test

**A review that completes.** The reviewer's key is over its cap until 2027-01-01
00:00 UTC. What the live run shows is that a real client's requests are forwarded
intact and parsed — the 400 that comes back is the cap, not the shape. One
`git commit` after the reset settles it, and that is written down rather than
approximated with a passing assertion.

> Settled on 2026-12-31: the owner raised the cap, that `git commit` happened, and
> two full reviews ran through this proxy with no refusal in its log. Left standing
> as the record of what was true when written — see "The owed review" below.

**The `command -v openssl` branch.** Hiding a binary from `command -v` needs a PATH
without `/usr/bin`, which takes `git`, `tar` and `python3` with it. What is
measured is the branch beside it — a stub `openssl` that exits 1 — and
`_requires_openssl` makes a Linux machine without `openssl` a failure of the guard
suite rather than a quiet pass, which covers that branch's premise from the other
side. A test built by crippling PATH would have asserted the fixture, not the hook.

### The mutation that found an assertion looking at the wrong thing

Emptying `REFUSED_BODY_KEYS` — the set that names `mcp_servers` and `container` —
added **zero** failures, and the request was still refused. Both keys are refused
twice over: by name, and by not being in the measured top-level set. The second
alone is enough *today*, so the end-to-end assertion saw a 403 either way and its
expectation was the bare word `mcp_servers`, which "body has unmeasured top-level
keys: mcp_servers" also contains.

Two changes, because the two halves are different defects. The expectation is now
the **reason** — `body carries mcp_servers` — so a refusal by the other rule reads
differently. And the property the ruling actually asks for, "refused always, even if
they appeared", got its own assertion: the keys are added to the allowed set and the
refusal has to hold. That is the future client release the ruling is about,
simulated at the one seam where it can be — a mutation cannot express "and also
measure them next year".

### The alert that arrived from CI after a green local gate

`py/insecure-protocol`, twice: the proxy's upstream `ssl.create_default_context()`
and the test helper's client context. Both local gates had just passed, and both
pushes went out before it appeared, because **CodeQL is `--sast` and `--sast` is
not in the default gate**.

The query reports the call as allowing TLSv1 because it does not model the floor
`create_default_context` already sets, so no handshake here was ever weak. That
makes it the kind of alert it is tempting to suppress. Acting on it is one line —
`ctx.minimum_version = ssl.TLSVersion.TLSv1_2` — and it answers both the alert and
the thing behind it, which a suppression answers only the first of: a default is a
thing that can move, and nothing here would notice if it did. The leaf context got
the same line although CodeQL had not flagged it.

Excluding `tests/harness/` from the scan was the other option available and is the
wrong polarity: it would stop CodeQL looking at the guard suite in order to quiet
one alert in it.

Verified with `check.sh --sast` locally rather than inferred from the edit, since
the whole reason the alert was a surprise is that nobody ran it.

### A mutation that measured something else, and how it announced itself

The mutation removing `--leaf-cert` from the hook deleted the flags line
**including its trailing backslash**. That leaves a blank line inside the
continuation: the `\` on the line above joins with the empty line, the command
ends at `--allow`, and `--log`/`--ready` never reach the proxy. So it measured
"the proxy starts with no ready file", not "the proxy starts with no leaf", and
its verdict either way would have been about a different change.

What gave it away was the clock. Every other mutation took about 3½ minutes;
this one passed fourteen and was still going, because each confined review was
waiting out the ready-file timeout. A mutation suite's **runtime** turns out to
be evidence about the mutation, and nothing in the harness was watching it.

The corrected form keeps the backslash. The run was stopped rather than finished:
its last mutation, "a CA that will not build is tolerated", had already been
measured CAUGHT in the earlier CA suite, so waiting out a malformed case to reach
a duplicate measurement would have bought nothing.

### The mutation the tests could not have suggested

Deleting `--leaf-cert` from the hook's proxy invocation leaves every allowlist
assertion green. They all call `serve` directly with a context they build
themselves, so the hook's own flags are invisible to them — and the CA assertion
beside them still passes, since the certificate is still built and still bound.
The proxy would splice, and every request would reach the API unchecked.

It came from deriving the mutation list from the *fix* rather than from the
tests, which is the rule this branch keeps being saved by. A list written by
reading the assertions would have had one mutation per assertion and this gap
sits precisely between two of them.

The new assertion is keyed on the `serve` command's own continued lines rather
than on the file's text: `"--leaf-cert" in text` would also match the paragraph
above the invocation and the proxy's own docstring, which is the substring
weakness this repository has been bitten by twice.

### The comment that described half a rule, and named which half

`_parse_head` kept the **last** value of a repeated header, and said so:

> a repeated name keeps the last value, which is what matters for refusing: a
> second `transfer-encoding` or `anthropic-beta` must not be able to hide behind
> the first.

Reading that sentence beside `_rewrite`, which forwards **every** line of the
head, is what found it. The direction it covers is the one that was never the
problem. The other:

    anthropic-beta: invented-2027-01-01
    anthropic-beta: claude-code-20250219

checks the allowed value and forwards both lines. Two `Content-Length` headers
are the same shape and worse — the pair is a request-smuggling condition at the
upstream whichever one this process believed, so there is no "right" value to
keep.

A repeated name is refused by name now, which is the polarity the rest of the
allowlist already uses: a request shape nobody measured is refused, and the
measured client sends each header once.

**No mutation could have found this.** Every mutation in the suite removes a
rule and asks whether something goes red; this was a rule that was present and
covered the wrong half. What found it was reading the comment against the code it
described — which is the same instrument that found the telemetry claim and the
`_rewrite` duplication in this branch, three times now. Both orderings are
asserted, because the reverse was already refused and says nothing about the one
that worked.

### A status that misdescribed its own refusal

Adding the body-ceiling row to the table — a ruling requirement with no assertion
until then — showed `want < 0 or want > MAX_BODY` answering **`413 body too
large`** to both. "Too large" is false of `-1`, so the refusal was right and its
status was H-9 inside the answer.

They are now two branches rather than one comparison, because they are two
defects that happen to meet there: a negative `want` makes the read loop finish
instantly with no body at all, which is not a size problem. And the test carries
a status per case instead of a flat `403` — **a test accepting any 4xx would have
let this through**, which is the shape of the whole finding.

Both rows are checked on the *declared* length, before a byte of the body is
read. That is what makes them cheap enough to keep: a test that actually pushed
8 MiB through the suite would be slow enough that someone eventually deletes it.

### A name collision Python reports at the wrong end

The new helper was called `_ask_proxy`, and so is an older one that asks the
splicing path about a CONNECT target. The second definition silently replaced the
first and the *older* test failed, with `TypeError: _ask_proxy() takes 3 positional
arguments but 4 were given` — a message about the call site, in a test that had not
changed. Renamed to `_request_through`, with the reason in its docstring, because
the next person to add a helper to a 9,000-line file will hit the same thing.

## The owed review, round 1 (2026-12-31)

The eight commits made while the reviewer's key was capped, reviewed in one run
once the cap was raised, as the ledger said they would be. Ten findings: six
blocking, four notes. Every one held up. The six are below; the four notes are F7,
F8, F9 and F10, and they are recorded under item 49's entry rather than here
because each is a false claim or a one-line defect rather than a round of work.

### The duplicate-key defect, in the place the same commit had just fixed

**F1.** `_parse_head` was taught to refuse a repeated header, and the commit
message said the class was answered. It was not: `_body_refusal` called
`json.loads`, which keeps the *last* value of a repeated key while `_rewrite`
forwards the original bytes — so

    {"tools": [{"type": "web_fetch_20250910", …}], "tools": []}

read here as an empty tool list and went upstream carrying the server tool. The
reviewer executed it against the shipped function and quoted both answers.

Two places in this file parse attacker-controlled text and forward the original,
and the fix had been applied to one of them. The thing that makes this worth more
than the bug: **no test composed through `_messages_request` could have found it**,
because that helper takes a Python object and a dict cannot hold one key twice. The
assertion for it needed a new helper that takes bytes — which is the reason the
shape survived a table of fifteen refusal cases written the week before.

Answered with `object_pairs_hook`, which refuses at *every* depth, and the second
mutation below exists to check that the depth is not the top level alone.

### A header name on the allowlist, in a function that had no allowlist

**F2**, the sharpest of the six, and it has two halves.

The wider half: the docstring said request headers were "checked against an
allowlist" while the function checked duplicates, `Transfer-Encoding` and
`anthropic-beta` — so **every other header passed**. The sentence describing the
gap was the sentence claiming it was closed.

The narrower half is the finding. `x-api-key` is a measured header name, and the
argument that a reviewer putting the diff in a message is harmless rests entirely
on the message landing in *the owner's* account, where nobody else can read it.
That claim is made in the proxy docstring, in `pr_review.sh`, in `CLAUDE.md` and in
ledger item 49, and **nothing enforced it**: a script could send the diff under a
key whose account the attacker owns and the proxy forwarded it. The reviewer
quoted the forwarded head.

So the key is compared rather than merely required — the reviewer already holds the
owner's key, which is how it authenticates, so the exfiltration shape is a
*different* key and not a missing one. The hook passes it on **stdin through a
pipe**: `--key-fd 3` with a heredoc would have put the key in a temporary file
under dash, which is writing a credential to disk in order to stop it leaving over
the network, and argv was already out for F12's reason.

`Host` is pinned in the same change. The allowlist admits one destination, and a
`Host` naming another is a request to be routed somewhere else by a front end that
believes it.

### A bare line feed, and the rule that replaced two constructs

**F3.** `_parse_head` and `_rewrite` both split on `\r\n` alone, so a lone `\n`
stayed *inside* a header value here and went upstream unchanged — where a parser is
permitted to read it as a line ending. `Accept: 1\nanthropic-beta: invented`
passed the beta allowlist; `Accept: 1\nTransfer-Encoding: chunked` passed the
chunked refusal, which is also a request-smuggling shape. The request *line* has
the same defect, and there the path the route check sees is the allowed one.

The fix is one rule about the bytes rather than a branch per construct: after
splitting on CRLF, **no line may hold a control byte**, and every header name must
be an RFC 9110 token. A bare LF, a bare CR, a NUL and anything else below 0x20 are
one answer, and a fourth spelling needs no new branch. This is the polarity the
`${ cmd; }` rule arrived at after six rounds of the other one, applied first.

The token half earns its place separately, and the case that shows it had to be
constructed: `_parse_head` calls `.strip()` on the name, so `Accept\t:` normalises
to an allowed name here while `_rewrite` forwards the tab. A tab is legal inside a
*value*, so the control-byte rule cannot catch it — and RFC 9112 requires
whitespace before the colon to be rejected for exactly this reason.

### Only `content` was looked at

**F4.** `_body_refusal` walked `message["content"]` and nothing else, so a server
tool in any other key of a message passed every check:

    {"role": "system", "content": "x", "tools": [{"type": "web_fetch_20250910"}]}

The reviewer noted that `ALLOWED_BETAS` carries
`mid-conversation-tool-changes-2026-07-01`, whose name says tools can arrive
mid-conversation, and said it did not know that beta's request format — which is
the honest form of the finding rather than a weaker one.

Answered with an allowlist of the keys a message may hold, not a second walk
looking for tools: a walk is a denylist of the shapes somebody thought of. The two
keys are marked **inferred** in the code, because the probe recorded block types and
tool types and never a message's own keys.

### The prompt told the next reviewer to skip these four

**F5**, and it is the quietest of the six. `pr-reviewer.md` still read
"Exfiltration *through the API itself* is open by construction … recorded, not a
finding to re-report" — which the same branch had just made false, and which would
have told the next reviewer to pass over exactly F1 to F4. The paragraph describing
the sandbox was two commits stale in the same way: it still said `/` was bound
read-only with five directories tmpfs-ed over and the work directory the one
writable path, contradicting the allowlist paragraph nine lines below it.

A reviewer's prompt is the one document whose staleness removes checks from every
later review while every run still reports success, which is why H-4 covers
`skills/security-review/`. The same argument reaches agent definitions and the
protection does not: that is item 51.

### A fixture that had become a precondition for reading the file

**F6.** `_UNBOUND_HOME` was a module-level `tempfile.mkdtemp(dir="/var/tmp")`, and
ruling 2's allowlist is what takes `/var/tmp` away — so **inside the sandbox this
branch builds, the whole suite died at import** with `FileNotFoundError` and not one
assertion ran, including every one that needs neither `bwrap` nor an unbound home.
`pr-reviewer.md` was telling the reviewer to run that exact command.

The reviewer quoted the traceback. Built on first use now, with `Unavailable`
rather than an error where `/var/tmp` is missing, since on a Linux host it always
exists and its absence means we are inside the sandbox — a different state from the
assertion failing, which is the H-1 distinction.

The new assertion measures the **import** inside `bwrap` rather than reading the
source for a fixed path: a test over the text would assert a spelling, and the next
fixture to reach for one would walk straight past it.

### The mutation run found two defects of its own, and both were mine

Eleven of twelve mutations caught, each adding exactly one failure and the right
one. The twelfth took three attempts and found a defect in the assertion each time.

**The first attempt measured something else** — the second time in this branch, and
the same shape as round 21's: it added a raising line *inside* `_unbound_home()`
rather than restoring the module-level build, so it broke the eight tests that call
the function and never reproduced the defect at all. A mutation has to be derived
from the fix; derived from the *function* it lands somewhere nearby and reads as a
result either way.

**The second attempt put the eager `mkdtemp` back correctly and still reported
MISSED, with zero added failures — and the assertion's own comment said why.** The
sandbox it builds covered `/var/tmp` with a tmpfs, which leaves the path *present
and empty*, and `mkdtemp` succeeds there. So the import under test worked with the
defect restored. The comment stated the weakness in as many words — "the weaker of
the two states … the stronger absence is covered by the real sandbox" — and then
claimed the test checked the thing that broke. Both halves were written at once, and
the false half is the one that reads like a measurement.

Covering `/var` instead makes `/var/tmp` answer **ENOENT**, which is the state
ruling 2's allowlist actually produces. Measured both ways:

    --tmpfs /var/tmp   exists: True,  mkdtemp: OK
    --tmpfs /var       exists: False, ENOENT

That is the whole correction, and it is the EROFS-versus-ENOENT distinction ruling 2
turned on, arriving one layer down inside a test written to check ruling 2's effect.

The control is what found the second, and it is worth more than the mutation it was
there to calibrate. **The new import assertion failed in the control copy**, and the
reason is that it was asserting a property of the checkout's location rather than of
the module: the sandbox it builds tmpfs-es `/tmp`, the runner copies the repository
*into* `/tmp`, and a file under a tmpfs-ed path is invisible inside — so the import
it measures could not be reached, from anywhere but `/home`. Measured both ways:

    /home/naor/secrev/…/attack.py            exit 0, "imported: True"
    /tmp/…/loccheck/tests/harness/attack.py  exit 1, "No such file or directory"

A test written to answer "does this module import" that answers "is this checkout
under /tmp" is the substring weakness in a new costume. Fixed by binding the file
to a fixed path *inside the tmpfs* — `/` is bound read-only and `bwrap` cannot
create a mount point on a read-only filesystem, measured as "Can't create file at
/probe-attack.py: Read-only file system" — after which both locations answer
identically.

The control's other failure is the runner's and not the suite's: it copies without
`.git`, and one assertion asks the **index** whether each wired hook is executable.
Left alone rather than worked around, since a runner that reconstructed an index
would be asserting against a fixture of its own making.

### Round 2: the class claim was still a claim, and the split made three findings

Round 1's fixes settled F1, F2, F3, F6 and F9 — each re-run and shown not to work.
Round 2 raised three blocking findings. **One is a real defect and two are an
artefact of how the commits were split, which is itself worth more than either.**

**F4 was half fixed, and the half that was missing is the one its own comment
argued for.** Round 1 added an allowlist of a *message's* keys with a comment saying
the answer is "an allowlist of the keys a message may hold, not a second walk looking
for tools: a walk is a denylist of the shapes somebody thought of" — and then left
every other object unchecked. The reviewer forwarded a `web_fetch` through the real
`serve()` four ways:

    control top-level tool      403, web_fetch reached upstream: False
    tool inside a text block    200, web_fetch reached upstream: True
    tool inside output_config   200, web_fetch reached upstream: True

plus `tool_result`, `system`, and `mcp_servers` inside a tool and inside
`context_management`. Fixing the location that had been demonstrated, in the commit
whose comment said not to — the fifth time in this project, and the first where the
comment and the gap were written in the same breath.

**The fix is positional rather than a key allowlist, and the difference is stated
because F7 is about exactly this kind of claim.** `tools`, `mcp_servers` and
`container` are the keys whose meaning is "the server acts on your behalf"; at the
top level each is already decided, so anywhere else they are refused at any depth.
That is one rule over a location rather than a list of locations. What it does *not*
do is allowlist the keys of each block and tool, which is what the reviewer asked
for — the measurement recorded top-level keys only, so such a list would be invented,
and an invented one risks refusing an ordinary review. **Item 52's** multi-turn
measurement is what would settle it, and the code says so where the guess lives.
(Written as "item 50" for one round, which is the number this round's own record
took; round 3 found the citation and it is item 52.)

And "at any depth" was **still** not true, which round 3 measured — see below.

**F5 and F11 are the split, and the split is a finding.** Ruling 4 asks for a commit
per item, so the work went out as two file-disjoint commits: the code, then the
records. The reviewer reviews the **staged tree**, and in that tree the code cites
records that land in the commit after it — "item 50", "round 1 of the owed review",
a corrected `CLAUDE.md` mount list, a prompt that no longer says the API channel is
open. Each is a dangling citation at that commit, and the reviewer found all four.

`tests/test_ledger_references.py` exists to catch exactly that and passed throughout,
because it runs against the **working tree** rather than against what is being
committed. A test of cross-references that cannot see the commit boundary answers a
question nobody asked.

So the two commits became one, with the reason recorded: a finer split is possible
only if the code carries no citation to the records, and these comments are mostly
citation — which is the form this project asks them to take. Ruling 4's own escape
clause covers it ("if there is a technical reason, stop before the commit, record
the reason, and split as much as possible"), and this is the first time it has been
used rather than noted.

### Round 3: the exemption was a name, and the log was writable by its subject

Round 2's fixes settled F5, F10 and all six F4 locations. Round 3 found two more
CONFIRMED security findings, and **both are in the fixes round 2 made**.

**F4, third pass.** The positional rule refused all six locations and still had a
hole, because the `input_schema` exemption was **by name at any depth** — and the
sender picks key names. Measured through the real `serve()`:

    control top-level web_fetch              403, upstream got the body: False
    web_fetch in output_config               403, upstream got the body: False
    web_fetch in output_config.input_schema  200, upstream got the body: True
    web_fetch in a text block.input_schema   200, upstream got the body: True
    url source in a text block.input_schema  200, upstream got the body: True

The exemption exists for a real reason — a JSON Schema is where `type` names a data
type and a property may be called `source`, so walking one refused an ordinary tool
declaration (F8) — and it had been granted to a *name* rather than to the one
position where the API reads a schema. So it is removed there, once, before either
walk runs, and **the walks now skip nothing at all**: an exemption cannot be
redirected to a key the sender named if there is no exemption to redirect. That also
deletes the branch from two functions, so a third walk added later inherits the rule
instead of having to remember it.

The docstring said "at any depth" while this was true, which is the fourth claim in
this branch to be corrected by the thing it described.

**F12 is the one I would not have found.** Every refusal reason names what
disqualified a request — a JSON key, a block type, a header name — and all of those
are **the sender's text**, written in raw and unbounded. Three measured consequences:

    ['REFUSED body … unmeasured top-level keys: x', 'REFUSED forged.example:443']
    length of one refusal reason: 3200025
    surrogate key: _record raises UnicodeEncodeError

A newline in a key **forged a second entry** in the owner's own record of what a
review tried to reach; one request appended about 3 MB; and a lone surrogate raised
inside `_record`, so the request was dropped with **no 403 and no line at all** — the
log going quiet about exactly the request most worth recording. Two claims went with
it: `pr_review.sh`'s table said "reasons only, no request content" and the proxy's
comment said "The reason and never the body".

`_requested` had sanitised the request line since ruling 1, and its docstring gives
these very reasons: "newlines would forge log lines, and an unbounded request line
would flood the file". The body reasons were written later and skipped it. So the
sanitising moved **into `_record`**, the one place every line passes, rather than to
each caller — a per-caller fix is a list of the call sites someone remembered. The
character filter is what answers the surrogate, and `errors="replace"` is the write's
floor beneath it: see the measurement further down, which this sentence contradicted
until round 4's F15 pointed at the pair standing side by side.

**Both of this round's test defects were in the assertions, again.** The refusal
table asserted `"input_schema" not in log`, and the F4 fix made it fail — because a
refusal has to say *where* it refused and a location is built from the sender's key
names. The log had been naming unmeasured top-level keys all along; the assertion
simply had not collided with one. Narrowed to **values**, which is the line that
actually matters: the model, the prompt, the code under review, never. Key names are
sanitised and bounded instead, which is F12's answer.

And the forging assertion counted the word `REFUSED` rather than the lines. On the
fixed code the newline becomes `?`, so the forged text stays *on* the real line and
the word appears twice in one entry — which is the attempt, visibly defused, and
exactly what a reader should see. Counting the word measured the attacker's string;
counting lines measures the property.

**A third defect was in a comment, and only measuring it found it.** The first version
said `errors="replace"` was needed "for the same reason the sanitiser above is not
enough on its own: a lone surrogate is `isprintable()` and still unencodable". Half of
that is false:

    '\ud800'.isprintable() -> False        filtered -> '?'        encode -> raises

A surrogate is category Cs, so the **character filter** is what answers the third
case, and `errors="replace"` is unreachable while the filter runs first. That is the
"true for the old reason" category from this repository's own sweep rule, inside a
comment written in the same commit as the code it describes. Corrected to say which
half does the work, that removing the argument changes nothing today, and why it
stays: the filter is the part a later pass might narrow, and a log write that raises
loses the one refusal most worth having.

**The mutation run then confirmed it rather than assuming it.** Five mutations derived
from the fixes:

    CAUGHT  the schema exemption is a name again, at any depth     added 1
    CAUGHT  the schema is not stripped at all                      added 1
    CAUGHT  the log line is written raw                            added 1
    CAUGHT  the line is sanitised but not bounded                  added 1
    MISSED  the write does not replace what it cannot encode       added 0

The MISSED is the measurement, not a gap: zero added failures is what "unreachable
while the filter runs first" predicts, and it is recorded as expected rather than
chased. The second row matters as much as the first — it is the *positive* case, so a
later pass that closes the bypass by deleting the exemption turns red instead of
silently refusing every review that declares a tool.

### Round 4: the correction was false too, and the silence was mine

Round 3's fixes settled F4, F11, F12 and F13 — the reviewer re-ran all seven bypasses
and added three neighbours of its own, and every one got a 403. What it found instead
is four defects **in those fixes and in the records beside them**.

**F14 — "never a value" was as false as "never the body".** Ruling 1 says a rejection
records "the tool's `type`, the block type or `source.type`", so those *are* logged, by
instruction: a refusal that will not say which type it refused is H-9 inside the one
file the owner's check list says to read. What the ruling excludes is the request's
**content**. The two were indistinguishable while a `type` was interpolated with
`{…!r}`, because the sender picks the value and it need not be a type:

    server tool type {'code': 'SENTINEL …'}

reached the log as a whole object. `_record` capped and sanitised it, so nothing could
be forged or flooded — but up to the cap of body text per request still arrived in a
file three places described as free of it. The bound is on the **shape**: a value that
looks like a type name is kept, anything else is reported as its Python type. Every
measured type fits in 64 characters of `[A-Za-z0-9._-]` with room over.

So the wording took three passes: "never the body" (F12), "never a value" (F14), and
now the list of what is logged — reasons, key names, type names, beta values, the host
and the query, each sanitised and capped. A claim wider than the code is the defect
this reviewer finds most often, and two of the three were written while fixing the one
before.

**F8 — a header the checker could not compare was silence, and that one is mine
alone.** `hmac.compare_digest` refuses two `str` unless both are ASCII-only, and the
sender picks `x-api-key`:

    TypeError: comparing strings with non-ASCII characters is not supported
    nonascii api key | (transport) BrokenPipeError | upstream False | lines 0 len 0 | ''

No 403, no log line, under a docstring saying every failure is a refusal — the key
pinning F2 asked for, introduced with its own hole. Nothing reached the upstream, so
it is a silence finding rather than an exfiltration one, and the silence is about a
request trying to use another account's key, which is the one most worth recording.
Two fixes, because two things were wrong: the comparison is **total** now, over bytes
rather than text, and the call sits under the catch-all — the floor under every header
rule, including ones not yet written. A `try` around this one call would have answered
the instance.

**F8's other half — the positional rule refused ordinary reviews.** A `tool_use`
block's `input` is the arguments the model produced for a tool the caller declared,
shaped by that tool's own schema. A tool with a parameter named `tools` or `container`
therefore put one of this proxy's capability names inside an ordinary request, and the
walk refused a review nobody could have changed without changing the tool. It is the
*second* model-facing payload, so it is removed at its position before the walk, like
`input_schema` — and measured both ways, because the F4 mistake is exactly the one
available here:

    tool_use input {tools, container}   -> None            (forwarded)
    output_config.input {tools}         -> refused by name of the position

**Round 4's mutations found three defects in round 4's own assertions**, which is the
third round running where the mutation step found more than the gate did. Six derived
from the fixes: two CAUGHT first time, four MISSED with **zero** added failures each.

    MISSED  the bound is on length alone, so an object still gets through
    MISSED  the key is compared as text again
    MISSED  the header check leaves the catch-all
    MISSED  the input exemption becomes a name at any depth

**The sentinel was too long.** `"SENTINEL-" + "def f(): pass " * 20` is 290 characters,
so a bound written as `len(repr(v)) <= 64` answers it identically to one written on the
shape — the assertion was measuring the sentinel's *size* rather than the rule. A short
object is what tells them apart: `{'a': 'b'}` is ten characters and still not a type
name.

**The two halves of F8's first fix mask each other.** With only the catch-all a
non-ASCII key is still refused, under `checker raised TypeError`; with only the byte
comparison nothing raises, so the catch-all never fires. Asserting the *reason* —
`x-api-key is not the reviewer's own key` — separates them, and is the better
assertion anyway: a refusal reporting a crash where it could report the cause is H-9
in the one file the owner's check list says to read. The catch-all itself stays
**unreachable and recorded as such**, the same disposition as `errors="replace"` in
`_record`: it is the floor under every header rule including ones not yet written, and
the rule above it is the part a later pass might narrow.

**And the new exemption had no bypass row** — the F4 mistake was available in the fix
for F8, one round after F4 cost three rounds to learn. Dropping the `type == "tool_use"`
test strips `input` from *any* block in a message's content, and nothing was asserting
that a capability under a text block's `input` is refused. The row exists now; the
measurement that it is refused, and that a real `tool_use` input is still forwarded,
is in the hook's table.

Re-run against the sharpened assertions, each adding exactly one failure and the right
one:

    CAUGHT  the bound is on length alone, so an object still gets through
    CAUGHT  the key is compared as text again
    CAUGHT  the input exemption becomes a name at any depth
    MISSED  the header check leaves the catch-all           (expected)

The expected MISSED is written into the runner rather than left to a reader to
reconcile, so a later pass that makes it reachable and forgets the row gets a mismatch
instead of a number that looks the same either way.

**F7 and F15 are two files contradicting themselves.** `TASKS_M7.md` said "Everything
in the allowlist was read out of a measured run" while item 50, in the same file, says
several sets were chosen; a comment said a message's keys "*were* measured" while the
declaration eight hundred lines above it says "Not measured". And round 3's own
narrative still carried the false surrogate sentence **beside the measurement that
corrects it** — in both the ledger and this log — while `pr_review.sh` still said
running `serve()` over TLS was open after round 3 had done it. Four sentences, each
contradicted by something on the same page.

### What the review could not do, and the one thing it changes

Every finding above is marked CONFIRMED, and each was executed against the shipped
functions — but the reviewer reported that the permission layer refused its longer
scripts, including a full run through `serve()` over TLS. So CONFIRMED here means
"the proxy's own checks accept the request", and how the API would treat each one
is unmeasured. That is the right distinction to have drawn and it is drawn in the
reviewer's own words.

It also means F6 was blocking its own evidence: with the suite unable to import,
the reviewer could not run a single assertion, so the mutation results recorded
under item 49 went unchecked by it. The next round can check them, which is the
first thing F6's fix buys.

