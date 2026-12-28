# `.claude/` — the development harness

This directory configures how Claude Code works **on** secrev. It is not part of
the shipped tool, and nothing in `src/secrev/` may depend on it.

## Design notes worth knowing

**No node, and no `jq`.** Six hooks shelled out to `jq` until TASK-007; they read stdin JSON
through `hooks/lib/hook_input.py` now. `hooks/lib/hook_ask.py` emits an `ask` payload and
has had **no caller at all** since 2026-12-26, when `commit-review.sh` — the last one, and
its only one since H-10 — was converted from asking to printing by owner decision. A
mechanism with no caller is one this project has removed before (the per-session answer
ledger, built and deleted in the same branch), so it is kept deliberately rather than by
oversight: it is the protocol emitter, and the decision that silenced its last caller is
one the owner may reverse. Recorded as an open item in `TASKS_M7.md` with both positions.
`hooks/lib/hook_note.py` is the third member of that
family and the one the `Write`/`Edit` guards use: it emits the `systemMessage` the protocol
shows a user on a *permitted* call, which exists because a PreToolUse hook that exits 0 has
its stderr discarded — so `echo … >&2; exit 0`, the obvious spelling of "warn but allow",
warns nobody. `STACK.md` §2 had recorded jq as removed, in the past tense, the whole
time. The router that suggests skills is `hooks/skill_activation.py`, not
a TypeScript hook run through `npx tsx`. The `skill-rules.json` format is
unchanged from the TypeScript implementation it replaces, so rules are portable;
the runtime is not. A package manager on the critical path of every prompt is a
supply-chain surface in a repo whose STACK.md requires a written reason for each
dependency.

**Permissions are restrictive on purpose.** `defaultMode` is `default`, not
`acceptEdits`. This project dogfoods itself against third-party targets, and G-6
says content in a reviewed target that addresses the reviewing agent is an
expected, High-severity finding — not a surprise. NFR-7 makes the containment
explicit: a successful injection must have nowhere to land. Auto-accepting edits
while reading untrusted trees is the one configuration this project should not
ship.

**What is committed and what is not.** The whole harness is tracked — agents,
skills, hooks, commands, `settings.json`, `MILESTONE`. It enforces the
invariants, so a contributor who clones without it loses every guard while the
gate still says green. The one exception is `settings.local.json`, which is
gitignored: it holds the absolute-home deny rules, which are this machine's and
would be wrong on anyone else's. If you add a personal permission grant, it goes
there, not in the shared file.

**The deny list is subject to P3.** `settings.json` denies writes to `.claude`,
`.cursor`, `.codex`, `.gemini`, shell rc files and `~/.ssh` — the same paths
`fs.agent_config_write` flags in other people's code. P3 says a security decision
implemented as a list of forbidden values is a suspected bypass until falsified,
and that applies here too: this list is case-sensitive, enumerated, and will not
cover a path it has not heard of. It reduces blast radius. It is not a boundary,
and it should not be argued about as though it were.

**The `Write`/`Edit` guards report. Only `Bash` is refused, and no guard asks.**
Owner decisions of 2026-11-29 and 2026-12-26; STACK.md §8 H-10 carries the first
and what replaces the checks it removes. Commit was the last *guard* that asked,
and this line said "only commit asks" until 2026-12-28, twenty lines above the
one saying no guard here asks anything any more.

**`settings.json` still asks, and that is a different mechanism.** Six rules —
`Write`, `Edit` and `MultiEdit` over `.claude/hooks/**` and over
`settings.json` itself — put a dialog in front of a write to a decider,
whatever the guards do, and `CLAUDE.md` relies on them by name. The first
correction of this line said "nothing asks", which would have told a reader that
editing a guard raises no dialog: a false permission claim introduced by the
change that exists to remove false permission claims.

- `scope-guard.sh`, `spec-guard.sh` and `self-application-guard.sh` **report**
  (`systemMessage`, exit 0). The first two asked and the third blocked, and the
  reason all three changed is the same: installed that way, the project could
  not be developed. A dialog on every write to `.claude/`, another on every edit
  to a binding document, several per file per session — so the only way to work
  was to remove the harness, and a control that gets uninstalled protects
  nothing.
- Each keeps **one** refusal, and it is not about the write: a missing library,
  an unreadable payload, a note that cannot be emitted. That is the guard saying
  it cannot speak, and `exit 2` is the only way it is heard (H-1).
- `bash-guard.sh` still **refuses** `Bash` against a protected path. Write and
  Edit are watched by guards that can read the content; a shell command is not.
- `commit-review.sh` **reports**, once per `git commit`, with the whole staged
  set. It asked until 2026-12-26, on the argument that one dialog per commit is
  not what made the tool unusable — true, and beside the point the owner then
  made: a dialog nobody is present to answer is friction, not a control. So the
  record stays and the decision is gone, and **no guard in this directory asks
  anything any more.** What refuses is `bash-guard.sh`, the gate, and
  `pr-reviewer` at the same commit.

## The gate is not part of this directory

`scripts/check.sh` and the git hooks in `.githooks/` are project infrastructure, not harness. The
distinction matters: the `.claude/` guards constrain what an *agent* may write, and are advisory or
blocking at the keystroke; the gate constrains what *anyone* may commit or push, agent or human,
and runs identically in CI. A guard that only an agent trips is not a control.

`.githooks/pre-commit` runs `check.sh --fast`, `.githooks/pre-push` runs it in full, CI runs it in
full again. Enabled by `git config core.hooksPath .githooks`, which is repo-local.

## Layout

```
.claude/
├── MILESTONE            # current milestone; drives scope-guard and /milestone
├── settings.json        # permissions + hook wiring (committed)
├── settings.local.json  # machine-specific deny rules (gitignored)
├── agents/              # 6 subagents
├── disabled/            # agents kept but not scanned; see its README
├── commands/            # /check, /milestone, /commit, /pr
├── hooks/               # 13 sh hooks + the Python skill router
│   └── lib/             # hook_input, hook_ask, hook_note, paths,
│                        #   git_safe, syspy — shared, policy-free
└── skills/              # 9 skills + skill-rules.json
```

### The session-boundary hooks

Three hooks exist for a failure that is not a bug — work that is never verified,
and state the session never learns.

- `session-start.sh` (SessionStart) states the milestone, the branch, and whether
  `src/secrev/` and `.venv` exist. `MILESTONE` previously reached the agent only
  at write time, through a scope-guard prompt: it discovered which milestone it
  was in by being interrupted while leaving it.
- `session-end.sh` (Stop) is silent unless a file under `src/`, `tests/`,
  `patterns/` or `scripts/` changed after the last green product gate. It reads
  `.gate-passed`, which `scripts/check.sh` writes in the product's own space.
  Reading across the boundary is fine; writing across it is not, and that marker
  used to live in `hooks/state/` — which made the product gate reach into the
  harness. Advisory only: guarded, never affects an exit status, nothing reads
  it in CI.
- `async-check-report.sh` (UserPromptSubmit) prints the background gate log once,
  when it is new. `async-check.sh` had been running ruff, pytest and the
  self-application check and writing the result to a log that nothing read.

All three keep their state in `hooks/state/`, gitignored by `.claude/.gitignore`
and created on demand. It was `$TMPDIR` first, which is wrong for a reason worth
keeping written down: `secrev-gate-passed` is a global name, so two clones of
this repo on one machine share it. The gate goes green in one checkout and the
Stop hook in the other reads that marker and stays quiet — a false all-clear,
which is the failure mode this project exists to notice.

## The harness has its own gate

`sh .claude/check.sh` — format, lint, types, the guard assertions, and secret
scanning, all over `.claude/` and `tests/harness/`. `.github/workflows/harness.yml`
runs it on both platforms, on any push that touches those paths.

It does **not** call `scripts/check.sh`, and `scripts/check.sh` does not call it.
The two answer different questions: the product gate answers "is the software
correct", and a stage asserting that a `PreToolUse` hook still refuses a heredoc
is not an answer to that. It ran there until the gates were separated, which
meant a contributor without Claude Code could have their build fail on a layer
they never run.

Its own `ruff.toml`, because a rule the product needs is not automatically a rule
the harness needs and a shared config makes every change to one a change to both.
Two stages are absent and say so rather than being omitted: there is no
dependency audit and no licence check, because the harness is stdlib throughout
— deliberately, since a third-party import here would put a package on the
critical path of every prompt in every session.

The workflow ends by defeating a guard and requiring the gate to go red. A green
suite proves the assertions pass; it does not prove they can fail (H-8).

## Committing and pushing

`/commit` runs the gate, then writes a message whose body is the *why* — usually
a spec reference. `/pr` checks four preconditions before it will do anything.

`settings.json` allows `git add`, branch creation, read-only `git`/`gh`
inspection and — since 2026-12-26, by owner decision — `git commit`. It
deliberately does **not** allow `git push`:

- **push** is outward-facing. It goes in front of the user every time, and
  approval in one session is not approval in the next.
- **commit** was refused on the argument that it is cheap to approve because it
  is rare, and that auto-approving it buys one click and gives up the last
  checkpoint before work becomes history. The owner's ruling accepts that trade
  because what covers the commit is now mechanical rather than a click:
  `commit-review.sh` prints the staged set at every commit, and `pr-reviewer`
  **refuses** the commit on a blocking finding. A commit now happens with nobody
  consulted at any point, which is the thing to know when reading this.

  `protected_snapshot.py` is **not** part of that, and this bullet said it was
  for one commit. It runs as pytest's wrapper, so it does not run at a commit at
  all — `.githooks/pre-commit` uses `check.sh --fast`, which skips pytest — and
  it sees only a protected path changed **during a watched run**: the full gate
  (pre-push, CI, `/check`) and `async-check.sh`'s debounced background pytest,
  which fires after a `.py` edit when `.venv` exists. Naming it here overstated
  a control in the one passage whose job is to justify removing the human one —
  and the first correction then understated it by saying "the full gate only",
  which is the same defect with the sign flipped.

## Changing the harness

Editing `skill-rules.json` changes what Claude is *reminded* of. Editing the
PreToolUse guards changes what it is *allowed* to do. Keep the distinction: a
reminder that silently became an enforcement point is how a harness stops being
trusted.

`skills/skill-developer/` documents the skill and hook mechanisms in detail.
