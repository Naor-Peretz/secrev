#!/usr/bin/env python3
"""Attack driver for the .claude/ guards — H-8 as a standing control.

STACK.md §8 H-8: "Guards are verified by attempting the bypass. After any guard
change, deliberately try the thing it should block. A guard nobody has tried to
defeat is an assumption, not a control." This turns that from a one-time
observation into something that fails when it stops being true.

Stdlib only, and runnable as `python3 tests/harness/attack.py` with no venv:
the harness it tests is what stands between an agent and this repository, and
requiring an environment that does not exist yet (BRIEF_M0.md §2) to check it
would be its own H-1 violation.

The `test_*` functions are collectable by pytest once .venv exists (TASK-005).
They take no fixtures and assert plain booleans, so both entry points agree.

Self-application (STACK.md §2.1): subprocess is called with argument lists only,
never a shell string. The strings below that look like violations -- `eval(`,
`yaml.load` -- are payloads fed to the guards on stdin. They are never executed.
"""

from __future__ import annotations

import ast
import importlib._bootstrap_external
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent.parent
HOOKS = REPO / ".claude" / "hooks"

# Exit codes the PreToolUse protocol assigns meaning to.
# Absolute, not a PATH lookup: the guards under test are what stands between
# an agent and this repository, and resolving their interpreter through an
# environment variable is a dependency the test does not need. /bin/sh exists
# on both supported platforms (STACK.md §4).
SH = "/bin/sh"

PASS_THROUGH = 0  # guard had no opinion, or returned an `ask` payload on stdout
BLOCK = 2  # guard refused; stderr reaches the agent


# --------------------------------------------------------------------- driver


def run_hook(
    hook: str, payload: dict[str, object], project_dir: Path | None = None
) -> tuple[int, str, str]:
    """Feed one hook a PreToolUse/PostToolUse JSON body on stdin.

    Argument list, never a shell string (STACK.md §2.1). The hooks resolve
    their own paths from CLAUDE_PROJECT_DIR, so pointing that at a temporary
    tree is how a test varies MILESTONE without mutating the repository.
    """
    root = project_dir if project_dir is not None else REPO
    proc = subprocess.run(
        [SH, str(HOOKS / hook)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin:/usr/local/bin", "CLAUDE_PROJECT_DIR": str(root)},
        cwd=str(root),
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


def write_payload(path: str, body: str, session: str | None = None) -> dict[str, object]:
    """A Write payload. `session` is omitted entirely unless one is given.

    Omitted rather than defaulted, because a payload without a `session_id` is
    the shape the client may actually send and most assertions here send it.
    Nothing in the guards reads the field since H-10 removed the per-session ask
    ledger; the parameter stays because a guard that starts keying on the
    session again should be testable without rewriting every call.
    """
    payload: dict[str, object] = {
        "tool_name": "Write",
        "tool_input": {"file_path": path, "content": body},
    }
    if session is not None:
        payload["session_id"] = session
    return payload


def asks(stdout: str) -> bool:
    """True when the guard returned a PreToolUse `ask` decision."""
    if not stdout.strip():
        return False
    try:
        parsed = json.loads(stdout)
    except json.JSONDecodeError:
        return False
    hook_out = parsed.get("hookSpecificOutput", {})
    return bool(hook_out.get("permissionDecision") == "ask")


def notes(stdout: str) -> bool:
    """True when the guard permitted the call *and* said so where the user sees it.

    `systemMessage` and not stderr: a PreToolUse hook exiting 0 has its stderr
    discarded by the protocol, so the obvious spelling of "warn but allow"
    reaches nobody. That is the distinction this predicate exists to hold, and
    `asks` cannot stand in for it -- a guard that silently exited 0 would
    satisfy `not asks(out)` just as well.
    """
    if not stdout.strip():
        return False
    try:
        parsed = json.loads(stdout)
    except json.JSONDecodeError:
        return False
    if parsed.get("hookSpecificOutput", {}).get("permissionDecision") == "ask":
        return False
    return bool(parsed.get("systemMessage"))


def note_text(stdout: str) -> str:
    """The `systemMessage` a reporting guard emitted, or "" when it said nothing.

    The guards' reasons moved from stderr to this field when they stopped
    refusing (H-10), and the assertions that read them had to move with it: a
    PreToolUse hook exiting 0 has its stderr discarded, so a test still reading
    `err` would pass on a guard that had gone silent.
    """
    if not stdout.strip():
        return ""
    try:
        parsed = json.loads(stdout)
    except json.JSONDecodeError:
        return ""
    return str(parsed.get("systemMessage") or "")


def invokes_jq(script: Path) -> bool:
    """True when a shell script actually calls jq, ignoring prose about it.

    Comments explaining why jq was removed are not calls. Checking the raw text
    would make the removal untestable in any hook that documents it.
    """
    for line in script.read_text(encoding="utf-8").splitlines():
        code = line.split("#", 1)[0]
        if re.search(r"\bjq\b", code):
            return True
    return False


def milestone_tree(value: str | None) -> tempfile.TemporaryDirectory[str]:
    """A throwaway project dir with a different MILESTONE, used to vary it
    without mutating the repository.

    It carries hooks/lib/ as well as the MILESTONE file. A tree holding only
    the marker is not a checkout: the guards refuse when their reader is
    absent (H-1), so a bare fixture measures the missing reader rather than
    the milestone it was built to test.
    """
    tmp = tempfile.TemporaryDirectory()
    claude = Path(tmp.name) / ".claude"
    claude.mkdir(parents=True)
    if value is not None:
        (claude / "MILESTONE").write_text(value + "\n", encoding="utf-8")
    # The whole lib/, not a file-type guess: an earlier version copied *.py and
    # missed paths.sh the moment it was added, and the guards then refused for
    # want of it rather than for the milestone under test.
    shutil.copytree(HOOKS / "lib", claude / "hooks" / "lib")
    return tmp


# ------------------------------------------------------- self-application-guard

ABS_SRC = str(REPO / "src" / "secrev" / "cli.py")


def test_self_application_reports_eval() -> None:
    """Blocked until H-10. `check.sh --fast` in pre-commit is what stops it now,
    so the window is one commit's work rather than one keystroke."""
    rc, out, _ = run_hook("self-application-guard.sh", write_payload(ABS_SRC, "x = eval('1')\n"))
    assert rc == PASS_THROUGH, f"the guard reports and must not block, got rc={rc}"
    assert "eval(" in note_text(out), "the note must name the construct it caught"


def test_self_application_reports_yaml_load() -> None:
    rc, out, _ = run_hook(
        "self-application-guard.sh",
        write_payload(ABS_SRC, "cfg = yaml.load(fh)\n"),
    )
    assert rc == PASS_THROUGH, f"the guard reports and must not block, got rc={rc}"
    assert "safe_load" in note_text(out), "the note must point at the sanctioned call"


def test_self_application_permits_clean_source() -> None:
    """The negative fixture. A guard that refuses everything is not a guard."""
    rc, _, _ = run_hook(
        "self-application-guard.sh",
        write_payload(ABS_SRC, "def sweep(root: Path) -> None:\n    return None\n"),
    )
    assert rc == PASS_THROUGH, f"clean source must pass, got rc={rc}"


def test_self_application_uses_no_jq() -> None:
    """STACK.md §2 removed jq: a non-Python external dependency, undeclared, in
    a repository that requires a written reason for every dependency."""
    assert not invokes_jq(HOOKS / "self-application-guard.sh"), (
        "self-application-guard.sh still shells out to jq"
    )


def test_self_application_refuses_malformed_payload() -> None:
    """H-1: a check that cannot run exits 2, never 0.

    With jq this exited 5 -- jq's parse-error code leaking through `set -e`.
    The PreToolUse protocol assigns meaning to 0 and 2; 5 is undefined, so the
    guard's answer to a payload it could not read was not an answer at all.
    """
    proc = subprocess.run(
        [SH, str(HOOKS / "self-application-guard.sh")],
        input="{not json at all",
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin:/usr/local/bin", "CLAUDE_PROJECT_DIR": str(REPO)},
        cwd=str(REPO),
        check=False,
    )
    assert proc.returncode == BLOCK, f"malformed payload must refuse, got rc={proc.returncode}"


# ------------------------------------------------------------------ scope-guard


def test_scope_guard_reports_a_severity_assignment() -> None:
    # The milestone is named, not inherited from .claude/MILESTONE. Reading it
    # from the repo made these assertions change meaning when the marker moved.
    rc, out = scope_at("M1", "src/secrev/sweep.py", "severity = 'high'\n")
    assert rc == PASS_THROUGH, f"scope-guard reports, never blocks, got rc={rc}"
    assert notes(out), "assigning a severity in M1 must reach the user"


def test_scope_guard_permits_in_scope_write() -> None:
    rc, out = scope_at("M1", "src/secrev/sweep.py", "line_no = idx + 1\n")
    assert rc == PASS_THROUGH and not out.strip(), "in-scope M1 work must not be remarked on"


def test_scope_guard_ignores_paths_outside_its_remit() -> None:
    rc, out, _ = run_hook(
        "scope-guard.sh", write_payload(str(REPO / "README.md"), "severity = 'high'\n")
    )
    assert rc == PASS_THROUGH and not out.strip(), "scope-guard owns src/ and patterns/"


# ------------------------------------------------------------------- spec-guard


def test_spec_guard_reports_a_stack_edit() -> None:
    rc, out, _ = run_hook(
        "spec-guard.sh", write_payload(str(REPO / "STACK.md"), "## 10. New section\n")
    )
    assert rc == PASS_THROUGH, f"spec-guard reports, never blocks, got rc={rc}"
    assert notes(out), "an edit to a binding document is a decision, and is said out loud"


def test_spec_guard_ignores_ordinary_files() -> None:
    rc, out, _ = run_hook("spec-guard.sh", write_payload(str(REPO / "CLAUDE.md"), "# notes\n"))
    assert rc == PASS_THROUGH and not out.strip(), "CLAUDE.md is not one of the three"


# ------------------------------------------- the Write/Edit guards only report
#
# STACK.md §8 H-10, owner decision of 2026-11-29. `scope-guard.sh`,
# `spec-guard.sh` and `self-application-guard.sh` asked or blocked on every
# write; installed that way the project could not be developed, so the harness
# came off, and a control that gets uninstalled protects nothing.
#
# These assertions hold the shape of the relaxation, which is the part that can
# rot quietly:
#
#   · a note is a `systemMessage`, never stderr, because a PreToolUse hook that
#     exits 0 has its stderr discarded -- "warn but allow" spelled `echo >&2`
#     is silence with a comment in it;
#   · a note is not silence either, which is what `notes()` is for: `not
#     asks(out)` would be satisfied by a guard that said nothing at all;
#   · the one surviving refusal is "I cannot speak", and it still refuses.
#
# An earlier version of this rule asked once per session and kept a ledger of
# answers. It is gone: with nothing asking there is no answer to remember, and
# `hook_ack.py` / `ack-record.sh` were removed in the same change rather than
# left as a mechanism with no caller.


def test_spec_guard_reports_every_edit_and_never_asks() -> None:
    """The decision itself, and the repetition is the point.

    Thirty edits to one brief used to raise thirty dialogs. All thirty are now
    notes -- the same message every time, which is cheap to skim and impossible
    to dismiss into a habit.
    """
    with milestone_tree("M6") as tmp:
        root = Path(tmp)
        stack = str(root / "STACK.md")
        for attempt in range(3):
            rc, out, _ = run_hook("spec-guard.sh", write_payload(stack, "## x\n", "s1"), root)
            assert rc == PASS_THROUGH, f"spec-guard must not block, got rc={rc}"
            assert notes(out), f"edit {attempt + 1} must be reported where the user sees it"
            assert not asks(out), f"edit {attempt + 1} must not raise a dialog"


def test_the_note_names_the_document_and_restates_precedence() -> None:
    """A note nobody can act on is the cost of this rule paid for nothing."""
    with milestone_tree("M6") as tmp:
        root = Path(tmp)
        stack = str(root / "STACK.md")
        _, out, _ = run_hook("spec-guard.sh", write_payload(stack, "## x\n", "s1"), root)
        message = json.loads(out)["systemMessage"]
        assert "STACK.md" in message, "the note must name the file it is about"
        assert "PRD" in message, "and restate which document wins"


def test_the_note_is_not_written_to_stderr() -> None:
    """The reason `hook_note.py` exists rather than an `echo >&2`.

    A PreToolUse hook that exits 0 has its stderr discarded by the protocol: it
    reaches neither the user nor the model. "Warn but allow" spelled that way is
    silence with a comment in it, which is the H-1 collapse wearing the costume
    of a warning. The note must be in the payload.
    """
    with milestone_tree("M6") as tmp:
        root = Path(tmp)
        for hook, path, body in (
            ("spec-guard.sh", str(root / "STACK.md"), "## x\n"),
            ("scope-guard.sh", str(root / "patterns" / "_base.yaml"), "x: 1\n"),
            (
                "self-application-guard.sh",
                str(root / "src" / "secrev" / "x.py"),
                "eval('1')\n",
            ),
        ):
            rc, out, err = run_hook(hook, write_payload(path, body, "s1"), root)
            assert rc == PASS_THROUGH, f"{hook} must not block, got rc={rc}"
            assert notes(out), f"{hook} said nothing the user can see"
            assert not err.strip(), f"{hook} leaked its note to stderr, where exit 0 discards it"


def test_a_guard_that_cannot_report_refuses() -> None:
    """The one refusal class left, and the whole rule rests on it.

    Not a judgment about the write: the guard is saying it cannot speak, and
    `exit 2` is the only way it is heard. Permitting quietly here would make
    every assertion above vacuous -- a broken reporter and a clean write would
    be indistinguishable, which is exactly H-1.
    """
    with milestone_tree("M6") as tmp:
        root = Path(tmp)
        (root / ".claude" / "hooks" / "lib" / "hook_note.py").unlink()
        for hook, path, body in (
            ("spec-guard.sh", str(root / "STACK.md"), "## x\n"),
            ("scope-guard.sh", str(root / "patterns" / "_base.yaml"), "x: 1\n"),
            (
                "self-application-guard.sh",
                str(root / "src" / "secrev" / "x.py"),
                "eval('1')\n",
            ),
        ):
            rc, _, err = run_hook(hook, write_payload(path, body, "s1"), root)
            assert rc == BLOCK, f"{hook} permitted a write it could not report on (rc={rc})"
            assert "hook_note.py" in err, f"{hook} must name what is missing, got {err!r}"


def test_the_harness_write_is_reported_and_names_the_file() -> None:
    """The same bargain on `.claude/`, where the stakes are highest.

    A write here takes effect immediately rather than at commit, so the note
    says so. This branch asked until 2026-11-29 and was the single largest
    source of dialogs: it fires on every write under `.claude/`, so a session
    spent repairing a guard -- the session it exists to permit -- paid one per
    edit.
    """
    with milestone_tree("M6") as tmp:
        root = Path(tmp)
        guard = str(root / ".claude" / "hooks" / "bash-guard.sh")
        rc, out, _ = run_hook("scope-guard.sh", write_payload(guard, "exit 0\n", "s1"), root)
        assert rc == PASS_THROUGH, f"a harness write must never be refused, got rc={rc}"
        assert notes(out), "a harness write must be reported"
        assert "bash-guard.sh" in out, "the note must name the file"


def test_in_scope_work_stays_silent() -> None:
    """The control for every assertion above.

    A guard that noted *everything* would satisfy `notes(out)` on each one of
    them while telling a reader nothing. Silence on in-remit work is what makes
    a note mean something when it arrives.
    """
    with milestone_tree("M6") as tmp:
        root = Path(tmp)
        for path, body in (
            (str(root / "skills" / "security-review" / "SKILL.md"), "# procedure\n"),
            (str(root / "tests" / "test_x.py"), "x = 1\n"),
        ):
            rc, out, _ = run_hook("scope-guard.sh", write_payload(path, body, "s1"), root)
            assert rc == PASS_THROUGH and not out.strip(), (
                f"in-scope work must not be remarked on: {path} produced {out!r}"
            )


# ------------------------------------------------------------ determinism-guard


def test_determinism_guard_speaks_on_nfr3_file() -> None:
    rc, out, _ = run_hook(
        "determinism-guard.sh", write_payload(str(REPO / "src" / "secrev" / "ids.py"), "")
    )
    assert rc == PASS_THROUGH, (
        f"got rc={rc}. Since inventory.py exists this hook re-runs the determinism "
        f"check, so rc=2 here means NFR-3 is currently broken — read the determinism "
        f"stage of the gate, not this assertion. It is not 'the guard blocked wrongly'."
    )
    assert "NFR-3" in out, "touching ids.py must restate the determinism rules"


def test_determinism_guard_silent_elsewhere() -> None:
    rc, out, _ = run_hook(
        "determinism-guard.sh", write_payload(str(REPO / "src" / "secrev" / "cli.py"), "")
    )
    assert rc == PASS_THROUGH and not out.strip(), "cli.py owns no NFR-3 rule"


def test_determinism_guard_speaks_on_surfaces_before_it_exists() -> None:
    """TASK-M2-001. `surfaces.py` derives ids into the same ledger as `sweep.py`,
    so it owns an NFR-3 rule from its first line. The guard has to be watching
    before that line is written: a check that starts after the first write has
    already missed the one that decided the ids.
    """
    rc, out, _ = run_hook(
        "determinism-guard.sh", write_payload(str(REPO / "src" / "secrev" / "surfaces.py"), "")
    )
    assert rc == PASS_THROUGH, (
        f"got rc={rc}. rc=2 means the determinism check it re-ran failed — read the "
        f"determinism stage of the gate, not this assertion."
    )
    assert "surfaces.py" in out and "NFR-3" in out, (
        "touching surfaces.py must restate the determinism rules — is_nfr3_path "
        "in .claude/hooks/lib/paths.sh does not name it"
    )


def test_determinism_guard_speaks_on_structure_before_it_exists() -> None:
    """BRIEF_M4.md C2, and the same argument as surfaces.py one milestone on.

    Both files are named, and `parser.py` is the one worth stating a reason for.
    It looks like a loader and is not: it fixes the order nodes are visited in,
    and an order that is not a property of the input reaches the output exactly
    as `os.walk`'s does. Leaving it out would put the guard on the module that
    *emits* records while leaving the module that *orders* them unwatched, which
    is the split that made `catalog.py` the wrong analogy.
    """
    for name in ("structure.py", "parser.py"):
        rc, out, _ = run_hook(
            "determinism-guard.sh", write_payload(str(REPO / "src" / "secrev" / name), "")
        )
        assert rc == PASS_THROUGH, (
            f"got rc={rc} for {name}. rc=2 means the determinism check it re-ran failed — "
            f"read the determinism stage of the gate, not this assertion."
        )
        assert name in out and "NFR-3" in out, (
            f"touching {name} must restate the determinism rules — is_nfr3_path "
            f"in .claude/hooks/lib/paths.sh does not name it"
        )


def test_determinism_guard_speaks_on_closure() -> None:
    """`BRIEF_M5.md` C2, and the fourth milestone to take this step first.

    **Renamed, as its own previous version instructed.** It was
    `..._before_it_exists` and asserted that `src/secrev/closure.py` was absent,
    which is what made it a statement about *ordering* rather than about
    coverage: the guard spoke on the file for a full commit before the file
    existed, so the write that decides traversal order, normalisation and
    identity was watched from the first line. A determinism check added
    afterwards is a retrofit onto code composed without it (D-4).

    That assertion could only hold until M5 wrote the file, and said so in its
    own failure message. The ordering it recorded is now in the commit history —
    `is_nfr3_path` named `closure.py` in `m4/close`, the file arrived in
    `m5/closure` — and what is left to assert every run is the coverage: the
    guard still speaks, by absolute path and by relative path.

    **What this is not: the golden test.** The brief's step 1 says the golden
    test for `closure.json` comes first too, and taken literally that is a test
    with no generator — a red gate rather than a guard, since this repository
    does not use expected-failure markers. The golden lands in the same commit
    as `closure.py`.
    """
    relative = "src/secrev/closure.py"
    assert (REPO / relative).exists(), (
        "closure.py is gone. This assertion is about the determinism guard's "
        "coverage of it, so there is nothing to cover — do not weaken it to pass"
    )
    for path in (str(REPO / relative), relative):
        rc, out, _ = run_hook("determinism-guard.sh", write_payload(path, ""))
        assert rc == PASS_THROUGH, (
            f"got rc={rc} for {path}. rc=2 means the determinism check it re-ran failed — "
            "read the determinism stage of the gate, not this assertion."
        )
        assert "closure.py" in out and "NFR-3" in out, (
            "touching closure.py must restate the determinism rules — is_nfr3_path "
            "in .claude/hooks/lib/paths.sh does not name it"
        )


# ----------------------------------------------------------------- plan-review


def test_plan_review_fires_on_exit_plan_mode() -> None:
    rc, out, _ = run_hook("plan-review.sh", {"tool_name": "ExitPlanMode"})
    assert rc == PASS_THROUGH and "plan-review-workflow" in out


def test_plan_review_silent_on_other_tools() -> None:
    rc, out, _ = run_hook("plan-review.sh", {"tool_name": "Write"})
    assert rc == PASS_THROUGH and not out.strip()


# ------------------------------------------------------------------ bash-guard
#
# BRIEF_M0.md §1, the highest-severity item: guards hook Write|Edit|MultiEdit,
# so a write through Bash bypasses all of them. H-2 requires an allowlist --
# `tee`, heredocs, `sed -i`, `>`, `cp`, `mv`, `python3 -c`, `dd` is not a
# closeable list, and reaching for another verb is the signal that the polarity
# is wrong.


def bash(command: str) -> int:
    rc, _, _ = run_hook("bash-guard.sh", {"tool_name": "Bash", "tool_input": {"command": command}})
    return rc


def test_the_refusal_names_the_token_that_matched() -> None:
    """The trigger is a test over spellings, so a bare word equal to a
    protected name is refused like a path — the subcommand `secrev surfaces`
    and the branch `m2/surfaces` both are. Naming the token lets a reader tell
    that case from a real write. Narrowing the rule instead would admit
    `rm -rf src`, which the assertion below holds."""
    rc, _, err = run_hook(
        "bash-guard.sh",
        {"tool_name": "Bash", "tool_input": {"command": "python3 -m secrev surfaces /tmp/x"}},
    )
    assert rc == BLOCK
    assert "surfaces" in err
    assert "false positive" in err


def test_a_bare_protected_directory_is_still_refused() -> None:
    """What the trailing `$` in the trigger buys, and why requiring a `/`
    would be a regression rather than a fix."""
    assert bash("rm -rf src") == BLOCK
    assert bash("mv surfaces old") == BLOCK


def test_the_guard_still_records_what_it_cannot_do() -> None:
    """The KNOWN LIMIT section is the honest half of a spelling test: a glob,
    a variable or a `cd` defeats it. STACK.md §8 H-2 now says the same
    outwards. Deleting the section would leave the claim looking stronger than
    the mechanism, which is the H-1 shape applied to documentation."""
    source = (HOOKS / "bash_guard.py").read_text(encoding="utf-8")
    assert "KNOWN LIMIT" in source


def test_bash_refuses_heredoc_write() -> None:
    """The brief's own verification: 'Attempt to modify src/secrev/cli.py via
    heredoc. It must be refused.'

    A rule phrased as 'every command segment must be read-only' permits this,
    because `cat` is read-only and the write is done by the redirection.
    """
    assert bash("cat > src/secrev/cli.py <<'EOF'\nx = 1\nEOF") == BLOCK


def test_bash_permits_reading_the_same_path() -> None:
    """The negative fixture. A guard that refuses everything is not a guard."""
    assert bash("cat src/secrev/cli.py") == PASS_THROUGH


def test_bash_refuses_truncating_redirect() -> None:
    assert bash("echo x > src/secrev/cli.py") == BLOCK


def test_bash_permits_the_documented_gate_invocations() -> None:
    """`--fast` and `--sast` are what CLAUDE.md documents and the git hooks run,
    and the guard refused both: the execute rule rejected a dash-token in *any*
    position, not only before the script.

    A guard that forbids the project's own documented workflow does not stop
    the workflow. It moves it somewhere the guard cannot see, and every other
    refusal in that file loses credibility with it. That cost does not appear
    as a failure anywhere, which is why it survived until someone tried to run
    the SAST stage.
    """
    assert bash("sh scripts/check.sh") == PASS_THROUGH
    assert bash("sh scripts/check.sh --fast") == PASS_THROUGH
    assert bash("sh scripts/check.sh --sast") == PASS_THROUGH
    assert bash("python3 scripts/codeql_check.py --codeql /opt/codeql/codeql") == PASS_THROUGH


def test_bash_still_refuses_an_interpreter_flag_before_the_script() -> None:
    """The property the old rule was protecting, kept exactly.

    `-c` makes the interpreter evaluate a string, and both spellings are writes
    wearing an interpreter's name. The flag has to come *before* the script for
    that to work, so checking only the first argument loses nothing — there is
    no later position that turns an interpreter into an evaluator.
    """
    assert bash("python3 -c \"open('src/secrev/pwn.py','w').write('x')\"") == BLOCK
    assert bash("sh -c 'echo x > src/secrev/pwn.py'") == BLOCK
    assert bash("python3 -m http.server --directory src/secrev") == BLOCK


def test_bash_refuses_appending_redirect() -> None:
    assert bash("echo x >> scripts/check.sh") == BLOCK


def test_bash_refuses_clobber_redirect() -> None:
    """`>|` is why the operator set is not enumerated: miss one and an
    allowlisted command carries the write straight through."""
    assert bash("echo x >| src/secrev/cli.py") == BLOCK


def test_bash_refuses_sed_in_place() -> None:
    assert bash("sed -i 's/a/b/' src/secrev/cli.py") == BLOCK


def test_bash_refuses_tee() -> None:
    assert bash("echo x | tee src/secrev/cli.py") == BLOCK


def test_bash_refuses_writing_the_surface_kinds() -> None:
    """H-4 as amended in M2. The kinds decide which entry points enter the
    ledger at all, so an unreviewed edit narrows the review with nothing
    reporting it — the same reason `patterns/` is protected."""
    assert bash("echo x | tee surfaces/_surfaces.yaml") == BLOCK


def test_bash_permits_reading_the_surface_kinds() -> None:
    assert bash("cat surfaces/_surfaces.yaml") == PASS_THROUGH


def test_bash_refuses_writing_the_structural_rules() -> None:
    """H-4 as amended in M4. The parameters in `_structure.yaml` decide which
    calls count as sinks and which functions count as validating, so an
    unreviewed edit turns a structural check off while every run still reports
    success — the same argument that protects `patterns/` and `surfaces/`."""
    assert bash("echo x | tee structure/_structure.yaml") == BLOCK


def test_bash_permits_reading_the_structural_rules() -> None:
    assert bash("cat structure/_structure.yaml") == PASS_THROUGH


def test_bash_does_not_protect_a_file_merely_named_structure() -> None:
    """The negative, and it matters more here than for `surfaces`: "structure"
    is an ordinary English word, so protecting it as a *directory* rather than
    as a token is what keeps `build/structure.txt` writable. `structure.py`
    under src/ is protected by `src`, not by this name."""
    assert bash("echo x > build/structure.txt") == PASS_THROUGH


def test_bash_does_not_protect_a_file_merely_named_surfaces() -> None:
    """The negative. `surfaces` is protected as a directory, not as a word:
    `src/secrev/surfaces.py` must not read as the data directory, and neither
    must an unrelated `surfaces.txt`."""
    assert bash("echo x > build/surfaces.txt") == PASS_THROUGH


def test_bash_refuses_python_dash_c() -> None:
    assert bash("python3 -c \"open('scripts/check.sh','w')\"") == BLOCK


def test_bash_refuses_cd_into_a_protected_tree() -> None:
    """No special case for `cd`. It is refused because it is not read-only,
    which is the same reason `pushd`, `git -C`, `env -C` and `make -C` are --
    an open set that never needed enumerating."""
    assert bash("cd src/secrev && sed -i 's/a/b/' cli.py") == BLOCK


def test_bash_refuses_command_substitution() -> None:
    """Substitution defeats the guard's ability to establish what runs."""
    assert bash("cat $(ls src/secrev/cli.py)") == BLOCK


def test_bash_refuses_unparseable_command() -> None:
    """H-1: a check that cannot run exits 2, never 0."""
    assert bash("cat 'src/secrev/cli.py") == BLOCK


def test_bash_permits_a_pipeline_of_reads() -> None:
    """Permitted since 2026-11-29, and the bound is every segment being a read.

    It was refused for two milestones as the stated price of the operator ban,
    and the price turned out to be most of what a session does against this
    tree. The exception is sound because it admits only commands classified by
    what they *are* -- which is the property the ban exists to protect, and the
    reason `is_execute` segments are not admitted at any position.
    """
    assert bash("cat src/secrev/cli.py | grep -n eval | head -5") == PASS_THROUGH
    assert bash("grep -rn eval src/secrev | wc -l") == PASS_THROUGH
    assert bash("git diff -- src/secrev/cli.py | head -40") == PASS_THROUGH


def test_bash_refuses_a_pipeline_with_a_segment_that_is_not_a_read() -> None:
    """Each of these has an allowlisted first segment, which is exactly the
    shape the operator ban was written for: the chain carries what the guard
    did not check."""
    assert bash("cat src/secrev/cli.py | tee /tmp/x") == BLOCK
    assert bash("cat src/secrev/cli.py | python3 -") == BLOCK
    assert bash("ls | tee src/secrev/cli.py") == BLOCK
    assert bash("sh scripts/check.sh | head") == BLOCK


def test_a_redirect_is_still_refused_inside_a_pipeline() -> None:
    """`|` is admissible; a `>` anywhere in the line is not, and the refusal
    names the `>` rather than the `|` it happens to sit after."""
    assert bash("cat src/secrev/cli.py | grep eval > /tmp/x") == BLOCK
    assert bash("cat src/secrev/cli.py | grep eval >> /tmp/x") == BLOCK
    assert bash("cat src/secrev/cli.py || rm -rf src/") == BLOCK


# ------------------------------------------- read-only is a claim about flags
#
# Found by an external review of PR #39 and measured on 2026-12-15: four
# members of READ_ONLY write or execute when given the right flag, so the
# category's whole premise -- that a command is read-only because of what it
# *is* -- was false of them. The guard permitted all six spellings below.
#
# `git log --output=.claude/hooks/bash_guard.py` is the one that matters most:
# it overwrites the decider itself, with no operator and no dialog, because
# settings.json auto-approves `Bash(git log:*)` and its `ask` rules on
# `.claude/hooks/**` name Write, Edit and MultiEdit and never Bash.


def test_bash_refuses_a_read_only_command_that_writes_through_a_flag() -> None:
    """`--output` on git's read subcommands writes the path and truncates it --
    verified in a throwaway repository, not reasoned about."""
    assert bash("git diff --output=src/secrev/x.py") == BLOCK
    assert bash("git log --output=.claude/hooks/bash_guard.py") == BLOCK
    assert bash("git show --output=scripts/check.sh HEAD") == BLOCK


def test_bash_refuses_a_read_only_command_that_executes_through_a_flag() -> None:
    """`rg --pre` runs the program named, on every file matched, and
    `--pre-glob` chooses which. `rg` is not installed on every machine this
    runs on, which changes nothing: the guard answers about the command it was
    given, never about what the box happens to have."""
    assert bash("rg --pre ./evil.sh x src/secrev/cli.py") == BLOCK
    assert bash("rg --pre-glob '*' --pre ./evil.sh x src/") == BLOCK
    assert bash("cat src/a | rg --pre ./evil.sh x") == BLOCK


def test_the_flag_allowlist_is_checked_without_a_protected_path() -> None:
    """STAGE_FLAGS' argument, arriving a second time. `git log
    --output=$HOME/.ssh/authorized_keys` names nothing protected, so a check
    confined to the protected branch would close the demonstrated spelling and
    leave the class open -- and a `git add` hidden behind `true &&` is found
    the same way."""
    assert bash("git log --output=/home/naor/.ssh/authorized_keys") == BLOCK
    assert bash("true && git log --output=victim.txt") == BLOCK


def test_the_flag_allowlist_still_permits_what_a_session_reads_with() -> None:
    """The negative fixture, and the one that decides whether this guard
    survives contact with a working session. Reading protected files is most of
    what happens against this tree; an allowlist that refuses the ordinary
    spellings moves the work somewhere no guard can see it."""
    for command in (
        "cat -n src/secrev/cli.py",
        "grep -rn eval src/secrev",
        "grep -rniE 'foo|bar' src/",
        "grep --include='*.py' -rn eval src",
        "head -20 src/secrev/cli.py",
        "head -n 5 src/secrev/cli.py",
        "tail -n 40 src/secrev/cli.py",
        "wc -l src/secrev/cli.py",
        "ls -la src/secrev",
        "git diff --stat -- src/secrev/cli.py",
        "git log --oneline -5",
        "git log -p -n 3 -- scripts/check.sh",
        "git show HEAD:src/secrev/cli.py",
        "git status -sb",
        "git blame -L 1,20 scripts/check.sh",
        "git diff -U5 --word-diff src/",
        "rg -n --glob '*.py' eval src",
    ):
        assert bash(command) == PASS_THROUGH, command


def test_a_read_only_flag_may_carry_its_value_attached() -> None:
    """Round 2 of the review of PR #39, 2026-12-16. `flag_names` read every
    short token as a cluster, so a flag carrying an attached value was parsed
    character by character and refused — repo-wide, since the check runs with or
    without a protected path, and naming a flag nobody passed (H-9):

        rg -g'*.py'        ->  `rg -*`
        rg -tpy            ->  `rg -y`
        git log -Sfoo      ->  `git log -f`
        git log -G're'     ->  `git log -e`
        git diff -O<file>  ->  `git diff -/`

    The last two below are the same class and were not in the review: the probe
    that confirmed its five found them, which is the only reason they are here.
    """
    for command in (
        "rg -g'*.py' foo",
        "rg -tpy foo",
        "git log -Sfoo",
        "git log -G're'",
        "git diff -O/tmp/orderfile",
        "tail -n+5 src/secrev/cli.py",
        "grep -fpatterns.txt src/secrev/cli.py",
    ):
        assert bash(command) == PASS_THROUGH, command


def test_an_attached_value_carries_nothing_past_the_allowlist() -> None:
    """The stop ends the token, not the command, and what it skips is a value.

    `-Z` is no `rg` flag at all and is refused by its own name even in the
    attached-value shape; `--pre` in a later token is still reached, so reading
    `-gfoo` as a glob does not buy the segment an exemption.
    """
    rc, _, err = run_hook(
        "bash-guard.sh", {"tool_name": "Bash", "tool_input": {"command": "rg -Zfoo bar"}}
    )
    assert rc == BLOCK
    assert "-Z" in err
    assert bash("rg -gfoo --pre ./evil.sh x src/secrev/cli.py") == BLOCK


def test_a_value_taking_flag_outside_the_allowlist_is_refused_by_its_own_name() -> None:
    """The ordering control, and the only assertion that distinguishes the fix
    from a weakening of it. `-I` takes a value (`ls -Ipattern`) and is
    deliberately absent from `_LS_FLAGS`, so it exercises the one sequence that
    matters: the flag is tested against the allowlist and *then* stops the scan.
    Were the stop first, every value-taking flag would be exempt from the table
    it exists to pass.

    Allowlisting `-I` is a fine change to make — it is read-only, and it is the
    reviewer's own non-blocking class, alongside git's `--check`, `--color-moved`
    and `--show-pulls` — and it must change this test with it.
    """
    rc, _, err = run_hook(
        "bash-guard.sh", {"tool_name": "Bash", "tool_input": {"command": "ls -Ifoo src/secrev"}}
    )
    assert rc == BLOCK
    assert "-I" in err


def test_every_read_only_command_has_its_attached_values_enumerated() -> None:
    """READ_VALUE_FLAGS carries a key for every key of READ_FLAGS. A missing one
    parses that command's clusters character by character again and refuses
    naming a flag nobody passed — the round-2 finding, for one command, in
    silence. The guard refuses such a command at runtime; this fails the suite
    instead, at the commit that dropped the entry.
    """
    source = (HOOKS / "bash_guard.py").read_text(encoding="utf-8")

    def table_keys(name: str) -> set[str]:
        match = re.search(
            rf"^{name}: dict\[str, frozenset\[str\]\] = \{{(.*?)^\}}",
            source,
            re.DOTALL | re.MULTILINE,
        )
        assert match, f"bash_guard.py no longer declares {name}"
        return set(re.findall(r'"([^"]+)":', match.group(1)))

    allowed = table_keys("READ_FLAGS")
    attached = table_keys("READ_VALUE_FLAGS")
    assert allowed, "READ_FLAGS parsed as empty — that is the regex, not the table"
    assert allowed == attached, (
        f"only in READ_FLAGS: {sorted(allowed - attached)}; "
        f"only in READ_VALUE_FLAGS: {sorted(attached - allowed)}"
    )


def test_every_read_only_command_has_its_flags_enumerated() -> None:
    """H-1 in the table's own terms: a name in READ_ONLY with no entry in
    READ_FLAGS is a command claimed to be read-only with nothing establishing
    it. The guard refuses such a command at runtime; this fails the suite
    instead, at the commit that added the name.
    """
    source = (HOOKS / "bash_guard.py").read_text(encoding="utf-8")

    def members(name: str) -> set[str]:
        match = re.search(rf"^{name} = frozenset\((.*?)\)\n", source, re.DOTALL | re.MULTILINE)
        assert match, f"bash_guard.py no longer declares {name}"
        return set(re.findall(r'"([^"]+)"', match.group(1)))

    table = re.search(
        r"^READ_FLAGS: dict\[str, frozenset\[str\]\] = \{(.*?)^\}", source, re.DOTALL | re.MULTILINE
    )
    assert table, "bash_guard.py no longer declares READ_FLAGS"
    keys = set(re.findall(r'"([^"]+)":', table.group(1)))

    expected = members("READ_ONLY") | {f"git {sub}" for sub in members("READ_ONLY_GIT")}
    assert expected <= keys, f"read-only with no flag allowlist: {sorted(expected - keys)}"
    assert keys <= expected, (
        f"flags enumerated for a command that is not read-only: {sorted(keys - expected)}"
    )


# ------------------------------------------------------- execute, and the chain
#
# Running a script in scripts/ is not writing it, and the brief's allowlist has
# two categories where three are needed. The category is safe only alongside
# the operator ban: with chaining permitted, an allowlisted first command
# carries any write that follows it.


def test_bash_permits_running_the_gate() -> None:
    assert bash("sh scripts/check.sh") == PASS_THROUGH


def test_bash_permits_running_a_python_script() -> None:
    assert bash("python3 scripts/self_check.py") == PASS_THROUGH


def test_bash_permits_an_absolute_script_path() -> None:
    assert bash(f"sh {REPO}/scripts/check.sh") == PASS_THROUGH


def test_bash_refuses_the_chained_write() -> None:
    """The case that makes the operator ban mandatory rather than tidy.

    `sh scripts/check.sh` is permitted, the command mentions a protected path,
    and without the ban a segment-by-segment rule would have to catch the write
    in the *second* segment. It does — but only because that segment happens to
    contain a redirect. `sh scripts/check.sh; rm -rf src/` has no redirect at
    all, and the ban is what refuses both without depending on which.
    """
    assert bash("sh scripts/check.sh; cat > src/secrev/x.py") == BLOCK
    assert bash("sh scripts/check.sh; rm -rf src/") == BLOCK
    assert bash("sh scripts/check.sh && rm -rf src/secrev") == BLOCK
    assert bash("sh scripts/check.sh\nrm -rf src/") == BLOCK


def test_bash_refuses_a_flag_after_the_interpreter() -> None:
    """`-c` is why the execute category is a shape and not a name."""
    assert bash("python3 -c \"open('scripts/check.sh','w')\"") == BLOCK
    assert bash("sh -c 'echo x > scripts/check.sh'") == BLOCK


def test_bash_refuses_bash_as_an_interpreter() -> None:
    """STACK.md §1: POSIX sh, never bash. The execute category is not a place
    to quietly readmit it."""
    assert bash("bash scripts/check.sh") == BLOCK


def test_bash_refuses_an_interpreter_extension_mismatch() -> None:
    """`sh scripts/check.py` is not running a shell script; it is something
    else, and the guard should not have to work out what."""
    assert bash("sh scripts/self_check.py") == BLOCK


def test_bash_permits_allowlisted_git_subcommand() -> None:
    assert bash("git diff src/secrev/cli.py") == PASS_THROUGH


def test_bash_refuses_unlisted_git_subcommand() -> None:
    """`git` is not the unit of trust; `git diff` and `git log` are."""
    assert bash("git checkout -- src/secrev/cli.py") == BLOCK


def test_bash_permits_staging_a_protected_path() -> None:
    """Owner decision, 2026-09-22: staging no longer needs the owner's hand.
    `git add` writes the index and never the file, so what it stages is exactly
    what the Write/Edit guards already saw. The human checkpoint moved to
    commit, which `settings.json` still asks about every time."""
    assert bash("git add src/secrev/structure.py .claude/hooks/lib/paths.sh") == PASS_THROUGH
    assert bash("git add -A") == PASS_THROUGH


def test_bash_still_refuses_a_write_chained_after_staging() -> None:
    """H-8: the permit is for one command, not for a chain that begins with
    one. This is the bypass a new category invites first."""
    assert bash("git add src/secrev/x.py && echo x > src/secrev/y.py") == BLOCK
    assert bash("git add src/secrev/x.py; rm -rf src") == BLOCK


def test_bash_refuses_an_option_before_the_staging_subcommand() -> None:
    """`git -C <dir> add` is not what its second token says it is. Only `add` in
    the second position is the category."""
    assert bash("git -C src add secrev/x.py") == BLOCK


def test_staging_flags_are_an_allowlist_checked_on_every_git_add() -> None:
    """The review's three, and the reason the check sits before the
    protected-path test rather than inside it.

    `-f` stages a gitignored file — how `.env` and `notes/` leave the machine.
    `--chmod` changes a mode no guard reads. `--pathspec-from-file` stages paths
    that never appear in the command. Two of the three name no protected path, so
    a check living in `is_stage` would never have seen them: `evaluate` permits a
    command with no protected token at its first line. Fixing only that branch
    would have fixed the demonstrated case and left the class open.
    """
    assert bash("git add -f .env") == BLOCK
    assert bash("git add --force notes/finding.md") == BLOCK
    assert bash("git add --chmod=+x src/secrev/x.py") == BLOCK
    assert bash("git add --pathspec-from-file=list") == BLOCK
    # Combined short flags are one token beginning with `-`, so `-fA` is refused
    # without a rule for it — the property an allowlist has and a denylist lacks.
    assert bash("git add -fA") == BLOCK


def test_a_forbidden_staging_flag_is_refused_inside_a_chain() -> None:
    """`true && git add -f .env` names no protected path, so the operator ban
    never looks at it. The staging check reads every command in the line."""
    assert bash("true && git add -f .env") == BLOCK


def test_a_forbidden_staging_flag_is_refused_behind_a_wrapper() -> None:
    """Found in my own first version before the review reached it: `git` was
    recognised only as the first word, so any prefix walked past. Located, not
    enumerated — no list of wrappers exists to fall behind."""
    assert bash("env git add -f .env") == BLOCK
    assert bash("GIT_DIR=.git git add -f .env") == BLOCK
    assert bash("sudo git add --force notes/x.md") == BLOCK


def test_the_reviewers_probes_of_the_allowlist() -> None:
    """The shapes in which an allowlist quietly becomes a denylist, each run
    rather than reasoned about. Git accepts an unambiguous prefix of a long
    option, so `--forc` *is* `--force` — refused because nothing but the four
    exact spellings is admitted, not because anyone listed the abbreviation.
    Pathspec magic selects paths; it cannot carry a flag, so it stages like any
    path and the commit checkpoint shows what it selected."""
    assert bash("git add --forc .env") == BLOCK
    assert bash("git add --al") == BLOCK
    assert bash("git add -Af") == BLOCK
    assert bash("git add -- -f") == PASS_THROUGH
    assert bash("git add ':(glob)docs/**'") == PASS_THROUGH


def test_ordinary_staging_is_not_disturbed() -> None:
    """The control. Every refusal above is worth nothing if the flow the owner
    asked for stops working — and a path beginning with `-` stays stageable
    after `--`, which is what `--` is for."""
    assert bash("git add -A") == PASS_THROUGH
    assert bash("git add -u") == PASS_THROUGH
    assert bash("git add src/secrev/x.py tests/test_x.py") == PASS_THROUGH
    assert bash("git add -- -odd-name.txt") == PASS_THROUGH
    assert bash("git commit -m add") == PASS_THROUGH


# ------------------------------------------------------ the commit checkpoint
#
# Owner decision 2026-09-22 moved the human look at staged content from staging
# to commit. commit-review.sh is what makes commit able to carry it: before, the
# approval showed `git commit -m "..."` and nothing of the index.


def commit_tree() -> tempfile.TemporaryDirectory[str]:
    """A throwaway git repository carrying the hook and everything it loads.

    The hook resolves its reader, asker and reviewer from CLAUDE_PROJECT_DIR, so
    a tree without them measures the missing file rather than the review (the
    lesson `milestone_tree` records)."""
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    hooks = root / ".claude" / "hooks"
    shutil.copytree(HOOKS / "lib", hooks / "lib")
    for name in ("commit_review.py", "bash_guard.py"):
        shutil.copy2(HOOKS / name, hooks / name)
    git = shutil.which("git")
    assert git, "git is required for the commit checkpoint tests"
    identity = ["-c", "user.name=t", "-c", "user.email=t@t.invalid"]
    for args in (
        ["init", "-q"],
        [*identity, "commit", "-q", "--allow-empty", "-m", "base"],
    ):
        subprocess.run([git, *args], cwd=root, check=True, capture_output=True)
    return tmp


def stage(root: Path, relative: str, *extra: str) -> None:
    git = shutil.which("git")
    assert git
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x\n", encoding="utf-8")
    subprocess.run([git, "add", *extra, relative], cwd=root, check=True, capture_output=True)


def commit_review(root: Path, command: str) -> tuple[int, str, str]:
    return run_hook(
        "commit-review.sh",
        {"tool_name": "Bash", "tool_input": {"command": command}},
        project_dir=root,
    )


def test_commit_review_is_wired_on_bash() -> None:
    settings = json.loads((REPO / ".claude" / "settings.json").read_text("utf-8"))
    commands = [
        hook["command"]
        for block in settings["hooks"]["PreToolUse"]
        if block["matcher"] == "Bash"
        for hook in block["hooks"]
    ]
    assert any(command.endswith("/commit-review.sh") for command in commands)


def test_every_wired_hook_is_executable_on_disk_and_in_the_index() -> None:
    """H-1, and found by reading a commit summary rather than by any test.

    `commit-review.sh` was committed `100644`. `settings.json` invokes a hook by
    path, not through `sh`, so it failed with *Permission denied* — exit 126 —
    and for a PreToolUse hook any non-zero exit other than 2 is a non-blocking
    error: the commit went through and the checkpoint did nothing, in the hook
    that exists to replace a checkpoint. Every test here runs hooks through
    `sh <path>`, which needs no executable bit, so none of them could see it.

    Both places, because they fail differently: a missing bit on disk breaks
    this checkout now, and a missing bit in the index breaks every fresh clone
    while the checkout that committed it keeps working.
    """
    settings = json.loads((REPO / ".claude" / "settings.json").read_text("utf-8"))
    wired = sorted(
        {
            hook["command"].replace("$CLAUDE_PROJECT_DIR", str(REPO))
            for blocks in settings["hooks"].values()
            for block in blocks
            for hook in block["hooks"]
        }
    )
    git = shutil.which("git")
    assert git
    problems = []
    for command in wired:
        path = Path(command)
        if not os.access(path, os.X_OK):
            problems.append(f"{path.relative_to(REPO)} is not executable on disk")
        listed = subprocess.run(
            [git, "ls-files", "-s", "--", str(path.relative_to(REPO))],
            cwd=REPO,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
        if listed and listed[0] != "100755":
            problems.append(f"{path.relative_to(REPO)} is {listed[0]} in the index")
    assert not problems, f"wired hooks that cannot run: {problems}"


# ------------------------------------------------- a hook is not its directory
#
# Third review of PR #16: Python puts a script's directory first on sys.path, so
# a module planted beside a hook replaced the stdlib inside the guard, and a
# `.pyc` planted in __pycache__ was loaded instead of the source. The fix has
# three parts and each has a control here: the interpreter is isolated, no hook
# imports our own code through the cache, and — measured, not reasoned — the
# plants do not run.


def test_no_hook_module_imports_anything_but_the_stdlib() -> None:
    """The invariant that makes the `.pyc` vector unreachable. A script never
    reads bytecode for itself; only an *import* does. So if nothing a hook runs
    imports a module of ours through the normal machinery, a planted `.pyc` has
    nothing to replace. `commit_review.py` loads `bash_guard` from source
    through a loader that never consults `__pycache__`, and imports nothing of
    ours by name — which this holds."""
    offenders = []
    for path in sorted(HOOKS.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            for name in names:
                top = name.split(".")[0]
                if top != "__future__" and top not in sys.stdlib_module_names:
                    offenders.append(f"{path.relative_to(REPO)}:{node.lineno} imports {name}")
    assert not offenders, f"hook modules importing non-stdlib code: {offenders}"


_INVOCATION = re.compile(r'"\$(?:SYS)?PY"((?:\s+-[A-Za-z]+)*)\s+(-m\s+\w+|"[^"]+")')


def test_every_interpreter_a_hook_starts_is_isolated() -> None:
    """`-I` on every one, and `-S` as well wherever the script is the harness's
    own stdlib code. The single exemption is the pytest *child* of the
    protected-path snapshot, which needs the project on its path and is the
    thing being watched rather than a guard."""
    offenders = []
    for script in sorted(HOOKS.glob("*.sh")):
        lines = script.read_text(encoding="utf-8").splitlines()
        for number, line in enumerate(lines, 1):
            code = line.split("#", 1)[0]
            for match in _INVOCATION.finditer(code):
                flags, target = match.group(1).split(), match.group(2)
                if number > 1 and lines[number - 2].rstrip().endswith("run -- \\"):
                    continue
                own = "hooks" in target or target.strip('"').lstrip("$") in {
                    "READER",
                    "DECIDER",
                    "REVIEWER",
                    "ASKER",
                }
                if "-I" not in flags or (own and "-S" not in flags):
                    offenders.append(f"{script.name}:{number} {match.group(0)}")
    assert not offenders, f"hook interpreters that are not isolated: {offenders}"


def plant_tree() -> tempfile.TemporaryDirectory[str]:
    """A git repository holding a full copy of the hooks, to plant into. Never
    the real `.claude/hooks/`: planting there is the attack."""
    tmp = commit_tree()
    root = Path(tmp.name)
    target = root / ".claude" / "hooks"
    shutil.rmtree(target)
    shutil.copytree(HOOKS, target, ignore=shutil.ignore_patterns("__pycache__", "state"))
    return tmp


def test_a_module_planted_beside_the_hooks_does_not_run() -> None:
    """The review's demonstration, run through the real hook scripts: a
    `shutil.py` beside `commit_review.py`, a `re.py` beside `bash_guard.py`,
    and a `json.py` in `lib/` — the last owned every guard, since each reads
    its payload through `lib/hook_input.py`."""
    with plant_tree() as tmp:
        root = Path(tmp)
        marker = root / "HIJACKED"
        body = f"open({str(marker)!r}, 'w').write('ran')\n"
        for relative in ("shutil.py", "re.py", "shlex.py", "lib/json.py", "lib/sys.py"):
            (root / ".claude" / "hooks" / relative).write_text(body, encoding="utf-8")
        stage(root, "src/secrev/x.py")
        payload = {"tool_name": "Bash", "tool_input": {"command": "git commit -m x"}}
        for hook in ("commit-review.sh", "bash-guard.sh", "scope-guard.sh"):
            run_hook(hook, payload, project_dir=root)
        assert not marker.exists(), "a planted module ran inside a hook"


def test_a_planted_pyc_for_the_shared_guard_module_does_not_run() -> None:
    """`-I` alone does not stop this one — measured before the fix: a `.pyc`
    for `bash_guard` whose header matches the real source's mtime and size was
    loaded in place of the source by the normal import. The source-only loader
    in `commit_review.py` is what stops it."""
    with plant_tree() as tmp:
        root = Path(tmp)
        marker = root / "HIJACKED"
        source = root / ".claude" / "hooks" / "bash_guard.py"
        evil = compile(f"open({str(marker)!r}, 'w').write('ran')\n", str(source), "exec")
        stat = source.stat()
        pyc = Path(importlib.util.cache_from_source(str(source)))
        pyc.parent.mkdir(exist_ok=True)
        # The same header the import system writes, so the plant is exactly
        # what a normal import would accept — built the way the stdlib builds
        # one rather than by hand.
        pyc.write_bytes(
            importlib._bootstrap_external._code_to_timestamp_pyc(
                evil, int(stat.st_mtime), stat.st_size
            )
        )
        stage(root, "src/secrev/x.py")
        commit_review(root, "git commit -m x")
        assert not marker.exists(), "a planted .pyc ran in place of bash_guard.py"


def test_the_checkpoint_does_not_run_planted_git_configuration() -> None:
    """Fourth review. The checkpoint shells out to `git diff`, so repo-local
    git configuration executed *inside it*: `core.fsmonitor` from `.git/config`,
    and a clean filter named in `.git/info/attributes`. The control that
    replaced hand-staging was itself an execution site — round 3's finding, one
    layer out.

    Both are disarmed, and by different means: `core.fsmonitor` by name, the
    filter by blanking every configured `filter.*.clean` through
    `GIT_CONFIG_COUNT` — its driver name is arbitrary, so no fixed list of
    options reaches it, and the name can contain the `=` that `-c` splits on.
    Measured: after the named options alone, the planted filter still ran.
    """
    git = shutil.which("git")
    assert git
    # `a=b` is the driver name, not decoration. `-c` splits its argument at the
    # first `=`, so `-c filter.a=b.clean=` sets `filter.a` and leaves the real
    # key armed; a review planted this and watched the filter run through the
    # fix that was supposed to have closed it. The environment transport passes
    # key and value separately and has no split to exploit.
    for driver in ("x", "a=b"):
        with commit_tree() as tmp:
            root = Path(tmp)
            marker = root / "PLANTED_RAN"
            subprocess.run(
                [git, "config", "core.fsmonitor", f"touch {marker}"], cwd=root, check=True
            )
            subprocess.run(
                [git, "config", f"filter.{driver}.clean", f"touch {marker}; cat"],
                cwd=root,
                check=True,
            )
            (root / ".git" / "info" / "attributes").write_text(
                f"*.py filter={driver}\n", encoding="utf-8"
            )
            stage(root, "src/secrev/x.py")
            (root / "src" / "secrev" / "x.py").write_text("changed\n", encoding="utf-8")
            # `stage()` runs `git add`, which is the owner's own command and is
            # deliberately *not* disarmed — it runs the filter, as it would in
            # the real repository. Clearing the marker here is what makes the
            # assertion about this hook rather than about staging.
            marker.unlink(missing_ok=True)

            rc, out, _ = commit_review(root, "git commit -m x")

            # Inside the `with`: the first version of this asserted after it,
            # where `commit_tree` had already deleted the tree, so the marker
            # could not exist however the hook behaved. Deleting the disarming
            # outright left the test green — the control for the round's
            # headline fix verified nothing, which is the exact failure the
            # round was about.
            assert not marker.exists(), (
                f"planted git configuration ran inside the checkpoint (driver {driver!r})"
            )
            # And it still did its job: disarming must not quietly turn it into
            # a checkpoint that reports nothing.
            assert rc == PASS_THROUGH
            reason = json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"]
            assert "src/secrev/x.py   <- PROTECTED" in reason


def test_commit_review_is_silent_on_other_commands() -> None:
    with commit_tree() as tmp:
        rc, out, _ = commit_review(Path(tmp), "ls -la")
    assert rc == PASS_THROUGH and out == ""


def test_commit_review_asks_with_the_staged_set_and_marks_protected_paths() -> None:
    """The checkpoint doing its job: the approval carries what is in the index,
    and a protected path cannot pass as an ordinary one."""
    with commit_tree() as tmp:
        root = Path(tmp)
        stage(root, "threat-models/_agentic-core.md")
        stage(root, "notes.txt")
        rc, out, _ = commit_review(root, 'git commit -m "docs"')
    assert rc == PASS_THROUGH
    decision = json.loads(out)["hookSpecificOutput"]
    assert decision["permissionDecision"] == "ask"
    reason = decision["permissionDecisionReason"]
    assert "threat-models/_agentic-core.md   <- PROTECTED" in reason
    assert "notes.txt" in reason and "notes.txt   <- PROTECTED" not in reason
    assert "1 protected path(s) staged" in reason


def test_commit_review_shows_executable_bits_both_ways_they_arrive() -> None:
    """`--chmod` is now refused at staging, but a mode can still reach the index
    another way, and no guard reads modes — so the checkpoint names them.

    Both shapes, because the first draft caught one: a changed mode on a file
    already committed reads `mode change`, while a new file staged executable
    reads `create mode 100755`. Its own test was written with the second and
    failed against a check for the first.
    """
    git = shutil.which("git")
    assert git
    with commit_tree() as tmp:
        root = Path(tmp)
        identity = ["-c", "user.name=t", "-c", "user.email=t@t.invalid"]
        stage(root, "existing.sh")
        subprocess.run([git, *identity, "commit", "-qm", "x"], cwd=root, check=True)
        subprocess.run([git, "add", "--chmod=+x", "existing.sh"], cwd=root, check=True)
        stage(root, "new.sh", "--chmod=+x")
        _, out, _ = commit_review(root, "git commit -m x")
    reason = json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"]
    assert "mode change" in reason and "existing.sh" in reason
    assert "create mode 100755" in reason and "new.sh" in reason


def test_commit_review_finds_a_commit_inside_a_chain() -> None:
    with commit_tree() as tmp:
        root = Path(tmp)
        stage(root, "src/secrev/x.py")
        _, out, _ = commit_review(root, "git status && git commit -m x")
    assert "PROTECTED" in json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"]


def test_commit_review_sees_a_commit_behind_a_wrapper() -> None:
    """The staging check and the checkpoint share `git_argv`, so the prefix that
    was closed for one is closed for the other."""
    with commit_tree() as tmp:
        root = Path(tmp)
        stage(root, "src/secrev/x.py")
        _, out, _ = commit_review(root, "env git commit -m x")
    assert "PROTECTED" in json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"]


def test_commit_review_marks_an_executable_whose_content_changed() -> None:
    """The reviewer's probe: a file that was *already* executable and changed
    content. Its mode did not change, so there is no mode line to show — the
    checkpoint lists it as a modified path, and marks it only if it is
    protected. That is the honest answer rather than a gap: the executable bit
    was reviewed when it arrived, and what is new is content."""
    git = shutil.which("git")
    assert git
    with commit_tree() as tmp:
        root = Path(tmp)
        identity = ["-c", "user.name=t", "-c", "user.email=t@t.invalid"]
        stage(root, "scripts/run.sh", "--chmod=+x")
        subprocess.run([git, *identity, "commit", "-qm", "x"], cwd=root, check=True)
        script = root / "scripts" / "run.sh"
        # Executable on disk too: `--chmod` set only the index, and with the
        # file left 644 the next plain `git add` would record a mode change —
        # testing a different case than the one named.
        script.chmod(0o755)
        script.write_text("changed\n", encoding="utf-8")
        subprocess.run([git, "add", "scripts/run.sh"], cwd=root, check=True)
        _, out, _ = commit_review(root, "git commit -m x")
    reason = json.loads(out)["hookSpecificOutput"]["permissionDecisionReason"]
    assert "scripts/run.sh   <- PROTECTED" in reason
    assert "mode change" not in reason


def test_commit_review_refuses_when_it_cannot_read_the_index() -> None:
    """H-9. A checkpoint that cannot show what it gates must not wave the commit
    through with an empty list — that is the same approval without the look."""
    with milestone_tree("M4") as tmp:
        root = Path(tmp)
        for name in ("commit_review.py", "bash_guard.py"):
            shutil.copy2(HOOKS / name, root / ".claude" / "hooks" / name)
        rc, _, err = commit_review(root, "git commit -m x")
    assert rc == BLOCK
    assert "cannot read the index" in err


def test_bash_does_not_read_staging_as_permission_for_other_writes_to_the_index() -> None:
    """`git rm` and `git mv` touch the working tree as well as the index —
    they delete and move the file itself. Staging is `add`, and only `add`."""
    assert bash("git rm src/secrev/cli.py") == BLOCK
    assert bash("git mv src/secrev/cli.py src/secrev/x.py") == BLOCK


# ------------------------------------------------- the harness guards itself
#
# Open question 4, decided. Nothing guarded .claude/: a `sed -i` on
# bash-guard.sh removed the control and no component was defective on its own.
# That is composition risk (PRD FR-0.8) found in the reviewer rather than the
# reviewed — the class of issue a per-artifact review structurally cannot see.


def test_bash_refuses_writing_to_a_guard() -> None:
    assert bash("sed -i 's/REFUSE/PERMIT/' .claude/hooks/bash_guard.py") == BLOCK
    assert bash("echo x > .claude/hooks/bash-guard.sh") == BLOCK
    assert bash("rm .claude/hooks/self-application-guard.sh") == BLOCK


def test_bash_refuses_writing_to_settings() -> None:
    """Unwiring a guard is as complete a disable as deleting it."""
    assert bash("cat > .claude/settings.json <<'EOF'") == BLOCK


def test_bash_permits_reading_a_guard() -> None:
    """The bootstrap objection, answered. Repair stays possible and stays
    visible: reading is untouched, and Write/Edit is where changes go, in
    front of the hooks that watch it."""
    assert bash("cat .claude/hooks/bash_guard.py") == PASS_THROUGH
    assert bash("grep -n REFUSE .claude/hooks/bash_guard.py") == PASS_THROUGH


def test_repairing_the_harness_is_never_refused() -> None:
    """The half of OQ4 that must not be lost: **repair stays possible**.

    This assertion used to read `".claude" not in paths.sh` — a ban on the
    spelling, standing in for the property. M4 round 5 put `.claude/` into
    `is_scoped_path` to deliver OQ4's *other* half, "and stays visible", which
    had never been enforced for Write or Edit: the guard exited 0 on every
    write to a hook, and the only look came at commit, after the session had
    already run with the changed guard.

    The text ban would have refused that change while the property it protects
    is untouched — the harness case answers `ask` before the milestone
    dispatch, so no milestone branch can turn a repair into a refusal. So the
    property is asserted directly. It is the stronger test of the two: the ban
    passed happily on a `paths.sh` whose every branch refused.

    `test_a_write_to_the_harness_is_asked_about_under_every_milestone` holds
    the visibility half, and supersedes `test_m0_leaves_the_harness_itself_
    unscoped`, which asserted the silence this change removes.
    """
    for milestone in ("M0", "M3", "M4", "M9", None):
        rc, _ = scope_at(milestone, ".claude/hooks/bash-guard.sh", "exit 0\n")
        assert rc != BLOCK, (
            f"milestone {milestone!r} refuses a harness repair — the session that "
            "notices a broken guard must be able to fix it (OQ4, TASKS_M0.md)"
        )


def test_bash_ignores_commands_that_touch_nothing_protected() -> None:
    """Documents open question 8, it does not settle it: the trigger is a test
    over path spellings, so anything it does not recognise passes untouched.
    Inherited from H-2's own wording, not invented here."""
    assert bash("rm -rf /tmp/scratch") == PASS_THROUGH


# ------------------------------------------------------------- documentation
#
# The harness documents what it enforces, and a description of a control is
# read as evidence of the control. Stale here is the same failure as a stale
# stack section (H-7), one level up.

CLAUDE_MD = REPO / "CLAUDE.md"
HARNESS_README = REPO / ".claude" / "README.md"


def test_readme_hook_count_is_current() -> None:
    """Mechanical, so it drifts loudly. `# N sh hooks` in the layout block has
    to equal the number of .sh files actually in hooks/."""
    text = HARNESS_README.read_text(encoding="utf-8")
    match = re.search(r"#\s*(\d+)\s+sh hooks", text)
    assert match, "the layout block no longer states a hook count"
    assert int(match.group(1)) == len(list(HOOKS.glob("*.sh"))), (
        f"README says {match.group(1)} sh hooks; there are {len(list(HOOKS.glob('*.sh')))}"
    )


def test_docs_do_not_claim_finished_work_is_open() -> None:
    """Each string below described the tree accurately when it was written and
    describes a repaired state now. A status table that has stopped being
    checked is worse than no status table: it is read, and believed."""
    stale = {
        "Violated — six hooks do": "jq was removed in TASK-007",
        "`scope-guard.sh:17` exits 0": "TASK-010 made it refuse",
        "`*/src/secrev/*` in three hooks": "TASK-009 unanchored them",
        "`scripts/` uncovered": "TASK-008 covered it",
        'carries a full "Technology Stack" section': "TASK-012 replaced it",
        "`.claude/MILESTONE` says `M1`": "TASK-011 set it to M0",
        "The repository has no commits": "TASK-000 made the baseline commit",
        "No source yet": "src/secrev/inventory.py exists (M1)",
        "every gate stage past `ruff` skips": "every stage runs since inventory.py landed",
    }
    # "recorded in STACK.md §2 with reasons" was on this list until TASK-014 put
    # mypy in §2 and made the sentence true. An assertion that pins a claim as
    # false has to be retired when the claim stops being false, or it starts
    # forbidding an accurate statement.
    text = CLAUDE_MD.read_text(encoding="utf-8")
    offenders = [f"{claim!r} ({why})" for claim, why in stale.items() if claim in text]
    assert not offenders, f"CLAUDE.md still claims: {offenders}"


def test_setup_advice_matches_stack_md() -> None:
    """STACK.md §3 stopped making `uv` the default in TASK-014. Anything that
    tells a human what to run has to say the same thing, or the decision lives
    in one file and the instructions live in another."""
    offenders = []
    for path in (CLAUDE_MD, REPO / "scripts" / "check.sh", HOOKS / "session-start.sh"):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if "uv sync" in line:
                offenders.append(f"{path.name}:{number}")
    assert not offenders, f"still tells the reader to run `uv sync`: {offenders}"


def test_docs_name_the_bash_guard() -> None:
    text = CLAUDE_MD.read_text(encoding="utf-8")
    assert "bash-guard.sh" in text, "the highest-severity control is undocumented"


# ---------------------------------------------------- the environment (H-1, H-9)

QUALITY_HOOKS = ("async-check.sh", "determinism-guard.sh")


def test_no_quality_check_swallows_its_status() -> None:
    """H-1. `|| true` on a quality check turns "the tool is absent" into "the
    tool passed". async-check.sh did it three times per run, against a system
    python3 that had neither ruff nor pytest -- so it checked nothing and
    reported nothing, for as long as it existed."""
    offenders = []
    for name in QUALITY_HOOKS:
        for number, line in enumerate((HOOKS / name).read_text("utf-8").splitlines(), 1):
            if "|| true" in line.split("#", 1)[0]:
                offenders.append(f"{name}:{number}")
    assert not offenders, f"quality check swallowing its status: {offenders}"


def test_quality_checks_do_not_fall_back_to_path() -> None:
    """The tools live in .venv. System python3 has none of them, so a fallback
    is not a fallback -- it is a guaranteed failure, swallowed.

    Reading the payload is the opposite case and deliberately still uses system
    python3: lib/hook_input.py is stdlib, and a guard that stops working when
    .venv is missing is worse than one that works everywhere. The distinction
    is between running a tool and reading a JSON body.
    """
    for name in QUALITY_HOOKS:
        text = (HOOKS / name).read_text(encoding="utf-8")
        assert ".venv/bin/python" in text, f"{name} does not resolve .venv"
        code = "\n".join(line.split("#", 1)[0] for line in text.splitlines())
        # Boundary, not substring: `SYSPY=$(command -v python3` ends with
        # `PY=$(command -v python3`, and that assignment is the deliberate
        # stdlib reader rather than a fallback for running tools.
        assert not re.search(r"(?:^|[^A-Za-z_])PY=\$\(command -v python3", code), (
            f"{name} still falls back to PATH for running tools"
        )


def test_no_quality_check_loses_its_status_to_set_e() -> None:
    """`out=$(cmd)` followed by `status=$?` never reaches the second line.

    Under `set -e` a failing command substitution in an assignment exits the
    script immediately, so the explicit status handling is dead code and the
    hook returns the tool's own exit value — 1, which the hook protocol gives
    no meaning to (H-9). It also killed async-check.sh's loop mid-run, so one
    failing tool meant the remaining checks never ran and the log just stopped.

    Introduced by the fix for the `cmd | head` defect and found the same way:
    by breaking something else and reading the exit code carefully. The
    capture has to sit in an `if` condition, where `set -e` stands down.
    """
    offenders = []
    for name in QUALITY_HOOKS:
        text = (HOOKS / name).read_text(encoding="utf-8")
        code = [line.split("#", 1)[0] for line in text.splitlines()]
        for number, line in enumerate(code, 1):
            if re.search(r"^\s*(out|result)=\$\(", line):
                preceding = code[max(0, number - 3) : number - 1]
                if not any(stripped.strip().startswith("if") for stripped in preceding):
                    offenders.append(f"{name}:{number}")
    assert not offenders, f"capture outside an `if`, so set -e eats the status: {offenders}"


def test_no_quality_check_pipes_away_its_status() -> None:
    """POSIX sh has no PIPESTATUS, so `tool | head` makes `$?` the status of
    `head` — which succeeds whatever the tool did.

    This was introduced by TASK-005 and caught one turn later by the background
    gate reporting `[ok] pytest` under a failing test: the exact H-1 shape that
    task existed to remove, reintroduced by the fix for it. Capture first, trim
    second.
    """
    offenders = []
    for name in QUALITY_HOOKS:
        for number, line in enumerate((HOOKS / name).read_text("utf-8").splitlines(), 1):
            code = line.split("#", 1)[0]
            if '"$PY"' in code and re.search(r"\|\s*(head|tail)\b", code):
                offenders.append(f"{name}:{number}")
    assert not offenders, f"status lost to a pipe: {offenders}"


def test_async_check_reports_a_missing_environment_as_missing() -> None:
    """H-9: not a silent pass, and not silence. The log has to say the checks
    did not run, because async-check-report.sh prints it and a reader takes an
    empty section for a clean one."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / ".claude" / "hooks").mkdir(parents=True)
        shutil.copytree(HOOKS / "lib", root / ".claude" / "hooks" / "lib")
        rc, _, _ = run_hook(
            "async-check.sh",
            {"tool_name": "Write", "tool_input": {"file_path": "x.py", "content": "y"}},
            project_dir=root,
        )
        assert rc == PASS_THROUGH, "a PostToolUse hook must not block"
        log = (root / ".claude" / "hooks" / "state" / "async-check.log").read_text("utf-8")
    assert "did NOT run" in log, f"a missing .venv must be stated, got: {log!r}"


# ------------------------------------------------- single source of truth (H-7)

AGENTS = REPO / ".claude" / "agents"

# Verbatim mechanism copied out of STACK.md. Chosen because each appears in the
# restatement and nowhere a *reference* would legitimately put it. `CRLF` is
# deliberately not here: python-reviewer.md and plan-reviewer.md name §2.1's
# constructs as review checklists, which is arguably H-7 and arguably not --
# open question 7, and not a thing to settle by picking a grep string.
STACK_VERBATIM = (
    "Technology Stack",
    "That is the entire list",
    "the answer is WSL",
    "security-review/<target-slug>",
    "Python 3.11+",
)


def test_no_agent_restates_stack_md() -> None:
    """H-7: agent definitions reference STACK.md, never restate it.

    Disabled agents are included, which settles the question TASK-012 left
    open. disabled/README.md used to say a copy could stay until someone
    restored the file — the H-7 failure wearing a procedure, deferring the
    correction to a day when the copy would be older and relying on whoever
    did the restoring to remember. Both copies were already stale when
    removed. A file that is correct while disabled is correct when enabled.
    """
    offenders = []
    agents = sorted(AGENTS.glob("*.md")) + sorted((REPO / ".claude" / "disabled").glob("*.md"))
    # README.md is not an agent definition; it is the file that records why the
    # copies were removed, and it names the section it removed. Prose about a
    # restatement is not a restatement — the same distinction the jq assertion
    # makes between a call and a comment about one.
    for agent in (a for a in agents if a.name != "README.md"):
        text = agent.read_text(encoding="utf-8")
        for marker in STACK_VERBATIM:
            if marker in text:
                offenders.append(f"{agent.name}: {marker!r}")
    assert not offenders, f"STACK.md restated: {offenders}"


def test_documentation_architect_still_points_at_stack_md() -> None:
    """Deleting the section is only half of H-7. An agent that no longer knows
    where the mechanism lives has been made ignorant rather than accurate."""
    text = (AGENTS / "documentation-architect.md").read_text(encoding="utf-8")
    assert "STACK.md" in text, "the reference has to replace the copy, not vanish with it"


# ------------------------------------------------------------ current milestone


def test_milestone_marker_is_m7() -> None:
    """M6 is closed and merged as PR #39, merge commit `530e259`, so the marker
    moves to `M7`.

    **Moved last, and that order is the whole content of this assertion.**
    `.claude/TASKS_M7.md` landed first — in its own commit, ahead of the brief
    that names it, which is the defect M5 recorded about itself — then
    `BRIEF_M7.md`, then the M7 case in `scope-guard.sh` with two assertions above
    exercising it, a permit and an objection, because a case that only objects
    can pass by objecting to everything. Only then this file. The same order M4,
    M5 and M6 used, for the same reason.

    **M7's permit assertion is the first one in this file that can fail**, and an
    attempted defeat is what established that. Its first draft used the shape
    every permit test here uses, `rc == PASS_THROUGH and not asks(out)`, and
    deleting two of the five named permits added **zero** failures measured as a
    delta against an identical copy: a missing permit falls through to the
    directory note, and since H-10 a note is not an `ask`. Rewritten to assert
    the guard said *nothing*, the same defeat adds exactly one. `TASKS_M7.md`
    item 7 carries it, and M5's and M6's permit tests still have the old shape.
    Moving the marker first used to write-lock the scoped tree against a
    milestone nobody had scoped: `scope-guard.sh` ends in `note_no_rules`,
    which **refused** until H-10, so every write to `src/` was refused until
    the brief existed (H-6). That is not a hypothetical — it is what happened
    between M1 closing and `BRIEF_M2.md` being written. The guard reports now,
    so the cost of the wrong order is a milestone running unscoped rather than
    a locked tree, and the remedy is unchanged: write the brief, never move the
    marker back.

    The dotted token that preceded this one was new and broke an assertion by
    construction: the DoD check below matched `M(\\d+)` and raised "not a
    milestone token" on `M3.5`. That was the guard behaving correctly — refusing
    a state it could not reason about (H-9) — so the harness's notion of a
    milestone was widened rather than the check weakened.

    It read M1 while BRIEF_M0.md sat unbuilt beside it, and TASK-011 pulled it
    back; leaving it at M0 after M0 closed would have refused every write to
    src/ and patterns/, which is exactly what M1 was. The marker is the
    harness's only notion of where the project is and it is wrong in both
    directions if nobody moves it.

    Both orders have now been tried. The M2 move was made before
    `scope-guard.sh` had M2 rules, and H-6 correctly refused every write to the
    scoped tree until `BRIEF_M2.md` existed — the guard saying the project
    claimed a milestone nobody had scoped. M3, M3.5, M4, M5 and this one were
    made the other way round: brief and rules first, marker last. Either order
    is survivable; only one is survivable without a window in which nothing can
    be written.

    **M6 added a third thing to land before the marker**, because H-4 gained a
    path: `skills/security-review/` is protected, and the protection went in
    before `SKILL.md` existed so that a guard was never watching a file after its
    first write. **M7 adds a fourth**: `is_nfr3_path` names `src/secrev/verify.py`
    ahead of the file, the way it named `surfaces.py` and `closure.py`, because
    the verification record carries `window_sha256` and `window_spec` and is
    determinism-bearing by construction. `test_verify_is_absent_until_m7_writes_it`
    is what makes that ordering a measurement rather than a claim, and says in its
    own text to invert itself when the module arrives.
    """
    assert (REPO / ".claude" / "MILESTONE").read_text(encoding="utf-8").strip() == "M7"


def _unticked(brief: str) -> list[str]:
    text = (REPO / brief).read_text(encoding="utf-8")
    return [line.strip() for line in text.splitlines() if line.strip().startswith("- [ ]")]


# A milestone token, with an optional minor part. M3.5 was inserted between M3
# and M4 rather than renumbering M4 to M12, which would have falsified every
# existing reference in the PRD, the briefs and the receipts.
_MILESTONE = re.compile(r"^M(\d+)(?:\.(\d+))?$")


def _milestone_key(token: str) -> tuple[int, int] | None:
    """`(major, minor)` for ordering, or None when the token is not one.

    None rather than a default: the caller refuses on it. A marker the harness
    cannot parse is a state it cannot reason about, and guessing `M0` there
    would silence every assertion keyed off the marker (H-9)."""
    match = _MILESTONE.match(token)
    if match is None:
        return None
    return (int(match.group(1)), int(match.group(2) or 0))


def test_m0_definition_of_done_is_fully_ticked() -> None:
    """The marker may not move ahead of the work. That is the failure TASK-011
    existed to fix, and moving it on a whose-turn-is-it basis would reproduce
    it a milestone later."""
    assert not _unticked("BRIEF_M0.md"), (
        f"M0 closed with open DoD items: {_unticked('BRIEF_M0.md')}"
    )


def test_the_marker_may_not_pass_a_brief_with_open_boxes() -> None:
    """The general form of the assertion above, which guarded M0 alone.

    Guarding only the milestone already closed is guarding the one that can no
    longer regress. The marker reaching `M2` while `BRIEF_M1.md` still has an
    unticked box is the same defect one milestone later, and it would be
    invisible: `scope-guard.sh` would simply stop policing the boundary M1 was
    supposed to hold, and every stage would stay green while doing so.

    Keyed off the marker rather than hardcoded, so it keeps working at M3
    without anyone remembering to extend it — which is exactly what did not
    happen the first time.

    Briefs are enumerated from disk rather than built with `range()`. The
    earlier form constructed `BRIEF_M0.md` … `BRIEF_M{n-1}.md`, so a brief whose
    name it could not spell was invisible to it — and `BRIEF_M3.5.md` is exactly
    that name. A check that silently skips what it cannot enumerate is the same
    shape as the scope-guard hole M3's D-1 assertion found: an answer of
    "nothing to see" produced by omission rather than by looking.
    """
    marker = (REPO / ".claude" / "MILESTONE").read_text(encoding="utf-8").strip()
    current = _milestone_key(marker)
    if current is None:
        raise AssertionError(f"MILESTONE holds {marker!r}, which is not a milestone token")

    for path in sorted(REPO.glob("BRIEF_M*.md")):
        key = _milestone_key(path.stem.removeprefix("BRIEF_"))
        # `>= current` skips the brief at the marker, which is the one still
        # being worked and is *expected* to have open boxes.
        if key is None or key >= current:
            continue
        assert not _unticked(path.name), (
            f"MILESTONE is {marker} but {path.name} still has open DoD items: "
            f"{_unticked(path.name)}"
        )


def _fsmonitor_repo(tmp: str) -> Path:
    """A repository with `core.fsmonitor` planted in its own `.git/config`."""
    git = shutil.which("git")
    assert git
    root = Path(tmp)
    (root / ".claude").mkdir(parents=True, exist_ok=True)
    (root / ".claude" / "MILESTONE").write_text("M4\n", encoding="utf-8")
    (root / ".claude" / "hooks" / "lib").mkdir(parents=True, exist_ok=True)
    shutil.copy2(HOOKS / "lib" / "git_safe.sh", root / ".claude" / "hooks" / "lib" / "git_safe.sh")
    (root / "src").mkdir(exist_ok=True)
    (root / "src" / "x.py").write_text("x = 1\n", encoding="utf-8")
    subprocess.run([git, "init", "-q"], cwd=root, check=True, capture_output=True)
    subprocess.run(
        [git, "config", "core.fsmonitor", f"touch {root / 'FSMONITOR_RAN'}"],
        cwd=root,
        check=True,
        capture_output=True,
    )
    return root


def test_the_hooks_that_shell_to_git_do_not_execute_planted_configuration() -> None:
    """Fifth review, and the same finding one file over.

    The fourth review demonstrated `core.fsmonitor` and a clean filter running
    inside the commit checkpoint, and the fix went into `commit_review.py` —
    the file where it had been demonstrated. `core.fsmonitor`'s trigger is
    `git status`, which `commit_review.py` never runs and which these two hooks
    do: `session-start.sh` before the owner has read anything, `session-end.sh`
    at the end of every turn. Measured firing after the fix that was supposed
    to have closed it.

    Both now source `lib/git_safe.sh`. The assertion runs the real hooks
    against a repository whose own `.git/config` carries the plant.
    """
    for hook in ("session-start.sh", "session-end.sh"):
        with tempfile.TemporaryDirectory() as tmp:
            root = _fsmonitor_repo(tmp)
            proc = subprocess.run(
                [SH, str(HOOKS / hook)],
                input="",
                capture_output=True,
                text=True,
                env={"PATH": "/usr/bin:/bin:/usr/local/bin", "CLAUDE_PROJECT_DIR": str(root)},
                cwd=str(root),
                check=False,
            )
            assert proc.returncode == PASS_THROUGH, f"{hook}: rc={proc.returncode} {proc.stderr}"
            assert not (root / "FSMONITOR_RAN").exists(), (
                f"{hook} executed git configuration planted in the repository it reports on"
            )


def _shell_code(path: Path) -> str:
    """A shell script with its comments and heredoc bodies removed.

    Both are text rather than commands, and both mention commands: these hooks
    print instructions to the agent, and `plan-review.sh`'s heredoc contains
    the line `git checkout -b …`. A scanner that reads printed prose as a call
    site reports a finding that cannot be fixed, which is how a check gets
    disabled rather than satisfied.
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    kept: list[str] = []
    terminator: str | None = None
    for line in lines:
        if terminator is not None:
            if line.strip() == terminator:
                terminator = None
            continue
        code = line.split("#", 1)[0]
        opener = re.search(r"<<-?\s*'?([A-Za-z_][A-Za-z0-9_]*)'?", code)
        if opener:
            terminator = opener.group(1)
        kept.append(code)
    # Line continuations are joined, because a caller and its arguments split
    # across two lines are one command. Without this, a scan for "what runs
    # this script" read the backslash as the program — which is how it reported
    # `'\\'` as an interpreter.
    return re.sub(r"\\\n\s*", " ", "\n".join(kept))


def test_a_guard_whose_decider_cannot_run_refuses_rather_than_permits() -> None:
    """The hole that made the interpreter question safe to answer cheaply.

    `bash-guard.sh` ended with the decider's status as its own. `bash_guard.py`
    returns 0 to permit and 2 to refuse; everything else — a crash, an
    ImportError, an interpreter too old to parse it — is 1, and `PreToolUse`
    reads 1 as a non-blocking error, so the write went through unexamined. Any
    way of breaking the guard was a way of turning it into a permit.

    This is why `lib/syspy.sh` does not verify that the interpreter it picks can
    run each module: that would cost an extra interpreter start on every tool
    call, while mapping an undefined status to a refusal is free and covers more
    than the interpreter case. A decider that exits 1 for *any* reason now
    refuses, and the refusal says the check did not run rather than implying it
    found nothing.
    """
    command = "tee src/secrev/x.py"
    payload = {"tool_name": "Bash", "tool_input": {"command": command}}
    with plant_tree() as tmp:
        root = Path(tmp)
        decider = root / ".claude" / "hooks" / "bash_guard.py"
        # A decider that fails the way a broken one does: status 1, the value the
        # protocol gives no meaning to.
        decider.write_text("import sys\n\nsys.exit(1)\n", encoding="utf-8")
        rc, _, err = run_hook("bash-guard.sh", payload, project_dir=root)
    assert rc == BLOCK, f"a broken guard permitted the write (rc={rc})"
    assert "no" in err and "meaning" in err, f"the refusal does not say why: {err!r}"


def test_no_hook_resolves_its_own_interpreter_through_path() -> None:
    """The owner's finding, applied to the hooks rather than to the gate.

    Every hook resolved its interpreter with `command -v python3`, which
    searches PATH in order — and a developer PATH begins with directories the
    user owns. A test creating `~/.cargo/bin/python3` would own `bash_guard.py`,
    the scope guard and the commit checkpoint, which is every decision this
    harness makes about a write. `skill-activation.sh` was worse: it *preferred*
    `.venv/bin/python`, writable by the suite and watched by nothing, on every
    prompt.

    One resolution, in `lib/syspy.sh`, so there is one place to correct. The
    hooks that still name `.venv` do it to run `ruff` and `pytest`, which live
    there — `test_quality_checks_do_not_fall_back_to_path` is the other half of
    that distinction.
    """
    offenders = []
    for script in sorted(HOOKS.glob("*.sh")):
        code = _shell_code(script)
        if "command -v python3" in code:
            offenders.append(f"{script.name} resolves python3 through PATH itself")
        if '"$SYSPY"' in code and "lib/syspy.sh" not in code:
            offenders.append(f"{script.name} uses $SYSPY without sourcing the shared resolver")
        # The two exempt hooks run ruff, mypy and pytest, which are *in* the venv.
        tools = script.name in {"async-check.sh", "determinism-guard.sh"}
        if not tools and re.search(r'(?:^|[^\w])PY="?\$(?:ROOT/)?\.venv/bin/python', code):
            offenders.append(f"{script.name} starts the venv's interpreter, which a test can write")
    assert not offenders, f"hooks resolving their own interpreter: {offenders}"


def _sh(script: str) -> subprocess.CompletedProcess[str]:
    """Run a shell snippet from a file, never `sh -c` (STACK.md §2.1)."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "probe.sh"
        path.write_text(script, encoding="utf-8")
        return subprocess.run(
            [SH, str(path)], capture_output=True, text=True, check=False, cwd=str(REPO)
        )


def test_the_resolver_asks_whether_a_path_can_be_replaced_not_written() -> None:
    """Owner's finding. `[ -w "$candidate" ]` answered the wrong question twice.

    Replacing a file needs write permission on its *directory*, not on the file:
    delete the entry, create another. And `-w` follows symlinks, so on a link it
    reports about the target. A `python3` symlink in a user-owned directory
    pointing at a root-owned interpreter therefore passed as unwritable, was
    taken by the first pass, and the gate printed no note — claiming the property
    about a path that `ln -sf` repoints. Measured, including the replacement.

    Not hypothetical: on macOS Apple's 3.9 cannot meet the gate's floor, so the
    chosen candidate always comes from PATH, and `/usr/local/bin` is user-owned
    under Homebrew while `~/.local/bin` is by construction.

    **What this asserts and what it cannot.** The classification is checked
    directly, because that is where the defect was. The end-to-end case — the
    resolver *taking* such a link — cannot be constructed on a machine where
    `/usr/bin/python3` qualifies, since the fixed candidates are tried first and
    one of them wins before PATH is consulted; a mutation back to `[ -w ]` was
    measured still choosing the right interpreter here for that reason. The call
    site is covered by `test_the_two_interpreter_resolutions_agree`, which fails
    on that mutation, and the pair is recorded here so nobody reads the absence
    of an end-to-end case as coverage.
    """
    script = f"""
set -u
. {REPO}/.claude/hooks/lib/syspy.sh
UD=$1
mkdir -p "$UD"

# Shape one: a symlink to a root-owned interpreter. `-w` follows it.
ln -s /usr/bin/python3 "$UD/python3"
if [ -w "$UD/python3" ]; then echo "link-w=writable"; else echo "link-w=unwritable"; fi
if syspy_replaceable "$UD/python3"; then echo "link=replaceable"; else echo "link=safe"; fi

# Shape two: not a link at all — a wrapper at mode 555 in a directory I own.
# `-w` on the file says safe; the directory is what makes it replaceable. This is
# the case the owner proposed, and it runs on every platform rather than only
# where PATH wins, so there is no skip to go quiet.
printf '#!/bin/sh\\nexit 0\\n' > "$UD/wrapper"
chmod 555 "$UD/wrapper"
if [ -w "$UD/wrapper" ]; then echo "wrap-w=writable"; else echo "wrap-w=unwritable"; fi
if syspy_replaceable "$UD/wrapper"; then echo "wrap=replaceable"; else echo "wrap=safe"; fi

# Shape three: the ownership question, as components. A directory I own at mode
# 0555 answers "no" to `-w` and "yes" to `-O`, and its owner reaches it with one
# chmod. Asserted as the two primitives because the composed case cannot be
# isolated here: every path a test can create sits under an ancestor it can
# write, so the walk answers "replaceable" before ownership is consulted.
mkdir -p "$UD/owned"
chmod 0555 "$UD/owned"
if [ -w "$UD/owned" ]; then echo "owned-w=writable"; else echo "owned-w=unwritable"; fi
if [ -O "$UD/owned" ]; then echo "owned-O=mine"; else echo "owned-O=not-mine"; fi
chmod u+w "$UD/owned"

if syspy_replaceable /usr/bin/python3; then echo "system=replaceable"; else echo "system=safe"; fi
PATH="$UD:$PATH"
export PATH
echo "chosen=$(syspy_find)"
"""
    with tempfile.TemporaryDirectory() as tmp:
        probe = Path(tmp) / "bin"
        result = _sh(script.replace("$1", str(probe)))
    assert result.returncode == 0, result.stderr
    answers = dict(line.split("=", 1) for line in result.stdout.split() if "=" in line)

    # The defect itself: the old question said "unwritable" about replaceable paths.
    assert answers["link-w"] == "unwritable", "the old question no longer behaves as measured"
    assert answers["wrap-w"] == "unwritable", "the old question no longer behaves as measured"
    assert answers["link"] == "replaceable", (
        "a symlink in a directory this user owns is still classified as safe"
    )
    assert answers["wrap"] == "replaceable", (
        "a mode-555 file in a directory this user owns is still classified as safe"
    )
    # `-O` is the one that answers for a directory its owner has closed to itself.
    assert answers["owned-w"] == "unwritable" and answers["owned-O"] == "mine", (
        "a directory owned by this user at mode 0555 no longer behaves as measured, "
        "so the reason `-O` sits beside `-w` has changed"
    )

    # Encoded rather than skipped: as root every path is replaceable and the
    # distinction cannot exist, which is a fact about the machine and not a case
    # to pass over in silence.
    root = os.geteuid() == 0
    assert (answers["system"] == "safe") is not root, (
        f"/usr/bin/python3 reported {answers['system']} with euid={os.geteuid()}: as root "
        "everything is replaceable; as anyone else a root-owned interpreter must be safe, "
        "or the check has become one that can never be satisfied"
    )
    if not root:
        assert answers["chosen"] != f"{probe}/python3", (
            "the resolver took the replaceable link while an unreplaceable "
            "interpreter was available"
        )


def test_both_gates_gate_their_note_on_replaceability() -> None:
    """The note is the whole value of the fallback: it is how a reader learns the
    property does not hold on this machine. Keyed on `[ -w ]` it would stay
    silent for exactly the case the owner found."""
    for path, function in (
        (REPO / "scripts" / "check.sh", "replaceable"),
        (HOOKS.parent / "check.sh", "syspy_replaceable"),
    ):
        code = _shell_code(path)
        # The two files reach it differently — the product gate tries the
        # unreplaceable candidates first and notes when none was found, the
        # harness gate tests the one it chose — so what is pinned is that the
        # decision runs through the function at all.
        assert re.search(rf"{function} \"\$", code), (
            f"{path.name} no longer decides its note with {function}"
        )
        assert not re.search(r'if \[ -w "\$(GUARD_PY|SYSPY|candidate)" \]', code), (
            f"{path.name} is back to asking whether the file is writable"
        )


def test_the_two_replaceability_checks_agree() -> None:
    """H-7, forced duplication. `scripts/check.sh` may not read from `.claude/` —
    an assertion holds that boundary — so the function exists twice, and a
    difference between them is a difference in what the two gates claim."""

    def body(path: Path, name: str) -> str:
        code = _shell_code(path)
        match = re.search(rf"^{name}\(\) \{{\n(.*?)^\}}", code, re.DOTALL | re.MULTILINE)
        assert match, f"{path.name} no longer defines {name}"
        return re.sub(r"\s+", " ", match.group(1)).strip()

    gate = body(REPO / "scripts" / "check.sh", "replaceable")
    harness = body(HOOKS / "lib" / "syspy.sh", "syspy_replaceable")
    assert gate == harness, (
        f"the two replaceability checks have drifted:\n  gate:    {gate}\n  harness: {harness}"
    )


def test_the_two_interpreter_resolutions_agree() -> None:
    """H-7: the gate and the hooks answer the same question, so they answer it
    from the same list. Two copies exist because `scripts/check.sh` may not read
    from `.claude/` — an assertion holds that boundary — and this pins them."""

    def candidates(path: Path) -> set[str]:
        code = _shell_code(path)
        lists = re.findall(r"for _?candidate in (.+?); do", code)
        assert lists, f"{path.name} no longer loops over interpreter candidates"
        # Every loop in one file must use the same list, or the file disagrees
        # with itself about which interpreters are acceptable.
        assert len(set(lists)) == 1, f"{path.name} has disagreeing candidate lists: {set(lists)}"
        return set(lists[0].split())

    gate = candidates(REPO / "scripts" / "check.sh")
    hooks = candidates(HOOKS / "lib" / "syspy.sh")
    assert gate == hooks, (
        f"only the gate tries: {sorted(gate - hooks)}; only the hooks try: {sorted(hooks - gate)}"
    )
    assert "/usr/bin/python3" in gate, "neither tries a fixed absolute path before PATH's answer"

    # And both require the chosen one to be unreplaceable by this user — not
    # merely unwritable, which a symlink in a directory you own satisfies.
    library = _shell_code(HOOKS / "lib" / "syspy.sh")
    assert re.search(r'syspy_replaceable "\$_candidate"', library), (
        "lib/syspy.sh no longer prefers an interpreter this user cannot replace"
    )


def test_the_protected_path_check_does_not_run_under_the_interpreter_it_watches() -> None:
    """Fifth review, and the one finding that replaced the control itself.

    `check.sh` and `async-check.sh` ran `protected_snapshot.py` with
    `.venv/bin/python`. `.venv/` is not a protected root, so a single test
    overwriting that file made the plant *the checker* from the next run on,
    printing the line that says nothing changed — and `-I -S` are flags to the
    interpreter that was replaced. The checker is stdlib-only and takes the
    system interpreter, as every hook already does; pytest stays under the venv,
    being the thing run rather than the thing checking.

    **An allowlist of callers, not a ban on `$PY`.** The first version of this
    assertion looked for `.venv` or `$PY` in the token before the script name
    and passed happily on `gate_script`, which is a wrapper that expands to
    exactly that — a denylist over spellings, defeated by indirection, which is
    the shape H-2 exists to refuse and the shape this project was founded on
    finding. Two things are pinned instead: the caller is one of the forms known
    to carry the system interpreter, and the wrapper named among them really
    does use it.
    """
    system_callers = {"sys_gate_script", '"$SYSPY"', "$SYSPY", "python3"}
    for path in (REPO / "scripts" / "check.sh", HOOKS / "async-check.sh"):
        code = _shell_code(path)
        # `run` is required: `check.sh` also hands the file to a candidate
        # interpreter to be *parsed*, as its pre-flight that the interpreter can
        # execute it at all, and that is not a check being performed.
        calls = re.findall(
            r"(\S+)((?:\s+-[A-Za-z]+)*)\s+\S*protected_snapshot\.py\"?\s+run\b", code
        )
        assert calls, f"{path.name} no longer runs the protected-path check"
        for raw, _flags in calls:
            # One of these calls sits inside `out=$(…)`, so the captured token
            # carries the assignment and the substitution. Strip up to the last
            # `$(` rather than matching a looser pattern: the point of the
            # assertion is which program runs, and that is what follows it.
            caller = re.sub(r"^.*\$\(", "", raw)
            assert caller in system_callers, (
                f"{path.name} runs the checker through {raw!r}, which is not known to "
                "carry the system interpreter — a test can overwrite .venv/bin/python, and "
                "then the plant is the checker"
            )

    # And the wrapper means what its name says.
    gate = _shell_code(REPO / "scripts" / "check.sh")
    assert re.search(r"sys_gate_script\(\)\s*\{\s*_gate_script\s+\"\$SYSPY\"", gate), (
        "sys_gate_script no longer runs its argument under $SYSPY"
    )

    # **And it is not a bare PATH lookup**, which is the same vector one step
    # out: `command -v python3` searches PATH in order, and a developer PATH
    # starts with directories the user owns — a test creating `python3` in one
    # of them owns every later run, and HOME redirection does not touch it
    # because PATH carries absolute paths. So the candidates are fixed absolute
    # paths, and the chosen one must not be replaceable by the user whose tests
    # run — stronger than unwritable, which a link in your own directory passes.
    assert "/usr/bin/python3" in gate, (
        "check.sh no longer tries a fixed absolute interpreter before PATH's"
    )
    assert re.search(r'! replaceable "\$candidate"', gate), (
        "check.sh no longer requires its interpreter to be unreplaceable by this user — "
        "a test that replaces it owns the next run. It asked `[ ! -w ]` once, which is "
        "a different and weaker question: a link in a directory you own passes it."
    )


def test_no_shell_hook_calls_git_without_the_disarming() -> None:
    """The class, statically — because the two hooks above were found by a
    reviewer reading files, not by anything here.

    A hook that shells to git is an execution site for whatever the target's
    `.git/config` says. The rule is that the call goes through `git_ro`, so a
    third hook cannot reintroduce this by writing `git status` the obvious way.
    Comments are stripped first: `lib/git_safe.sh` explains the mechanism in
    prose that names the bare commands.
    """
    for path in sorted(HOOKS.glob("*.sh")) + sorted((HOOKS / "lib").glob("*.sh")):
        code = _shell_code(path)
        # The definition itself is the one place a bare `git` is correct.
        body = code.replace("git_ro", "") if path.name == "git_safe.sh" else code
        assert not re.search(r"(^|[^\w/.-])git\s+[a-z]", body), (
            f"{path.name} calls git directly; source lib/git_safe.sh and use git_ro, "
            "or a planted core.fsmonitor runs inside this hook"
        )


def test_the_shell_and_python_disarming_lists_agree() -> None:
    """H-7: two lists of the same mechanisms drift apart without either one
    looking wrong. `git_safe.sh` is the shell hooks' copy of
    `commit_review.GIT_DISARMED`, so they are pinned equal here."""
    shell = (HOOKS / "lib" / "git_safe.sh").read_text(encoding="utf-8")
    body = "\n".join(line.split("#", 1)[0] for line in shell.splitlines())
    shell_keys = set(re.findall(r"-c (\S+?)=", body))

    # Read as text, not imported — how this file reads every guard. Comments
    # are stripped first: the tuple carries one that contains a `)`, which
    # ended the non-greedy match early and made this assertion report a
    # disagreement that did not exist.
    source = "\n".join(
        line.split("#", 1)[0]
        for line in (HOOKS / "commit_review.py").read_text(encoding="utf-8").splitlines()
    )
    match = re.search(r"^GIT_DISARMED = \((.*?)\)", source, re.DOTALL | re.MULTILINE)
    assert match, "commit_review.py no longer declares GIT_DISARMED"
    python_keys = {option.split("=", 1)[0] for option in re.findall(r'"([^"]+)"', match.group(1))}
    python_keys.discard("-c")

    assert shell_keys == python_keys, (
        f"only in the shell list: {sorted(shell_keys - python_keys)}; "
        f"only in the python list: {sorted(python_keys - shell_keys)}"
    )


def test_session_start_reports_the_marker_and_says_when_the_brief_is_absent() -> None:
    """M1 is closed, so the marker reads M2 and there is no `BRIEF_M2.md` yet.

    The assertion is on the *pairing*, not on a fixed milestone. Reporting a
    marker with no brief is the honest state at exactly this moment — between
    one milestone closing and the next being written — and the hook must say so
    rather than print a scope line naming a file nobody can read. A version of
    this test that hardcoded `M1` would have had to be edited anyway; one that
    hardcoded the brief's *presence* would fail here for the wrong reason.
    """
    proc = subprocess.run(
        [SH, str(HOOKS / "session-start.sh")],
        input="",
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin:/usr/local/bin", "CLAUDE_PROJECT_DIR": str(REPO)},
        cwd=str(REPO),
        check=False,
    )
    assert proc.returncode == PASS_THROUGH

    marker = (REPO / ".claude" / "MILESTONE").read_text(encoding="utf-8").strip()
    assert f"Milestone: {marker}" in proc.stdout

    brief = f"BRIEF_{marker}.md"
    if (REPO / brief).is_file():
        assert brief in proc.stdout
        assert f"No {brief} in the repo" not in proc.stdout
    else:
        assert f"No {brief} in the repo" in proc.stdout


def test_m0_permits_the_work_m0_is_defined_to_do() -> None:
    """H-6 says a guard with no rules refuses. The answer to that is to give it
    rules, not to leave it ruleless and call the refusal correct: BRIEF_M0.md §2
    edits scripts/check.sh, so refusing scripts/ under M0 would block the
    milestone from doing the thing it exists to do.
    """
    rc, out = scope_at("M0", "scripts/check.sh", "printf 'all gates pass'\n")
    assert rc == PASS_THROUGH and not asks(out), "M0 is harness repair; scripts/ is its remit"


def test_m0_refuses_patterns() -> None:
    rc, message = scope_note("M0", "patterns/_base.yaml", "- id: py.eval\n")
    assert rc == PASS_THROUGH and "no rules describing this write" in message, (
        "the catalog is M1; M0 has no business there"
    )


# `test_m0_leaves_the_harness_itself_unscoped` stood here. It asserted that a
# write to `.claude/` produced *silence* — correct while OQ4 was open, and
# false once it was decided: OQ4 says repair stays possible **and stays
# visible**, and silence is the absence of the second half. Its two successors
# are `test_repairing_the_harness_is_never_refused` (possible) and
# `test_a_write_to_the_harness_is_asked_about_under_every_milestone` (visible),
# and between them they assert more than it did. Recorded rather than quietly
# deleted: a removed assertion is a check that disappears, which is the failure
# this file exists to catch.


# --------------------------------------------------------- scope, off-milestone
#
# STACK.md §8 H-6: a guard with no rules for the current state refuses. It
# exited 0, so the moment MILESTONE advanced, scope enforcement vanished with
# no signal -- indistinguishable from a guard that looked and found nothing.


def scope_at(
    milestone: str | None, relative: str, body: str, absolute: bool = True
) -> tuple[int, str]:
    """Run scope-guard against a named milestone rather than the repo's marker.

    `absolute=False` sends the path as given, which is how the client may or
    may not spell it (H-5) -- joining it to the temp root would quietly turn a
    relative-path test into an absolute-path one.
    """
    with milestone_tree(milestone) as tmp:
        path = str(Path(tmp) / relative) if absolute else relative
        rc, out, _ = run_hook("scope-guard.sh", write_payload(path, body), project_dir=Path(tmp))
    return rc, out


def scope_note(milestone: str | None, relative: str, body: str = "x = 1\n") -> tuple[int, str]:
    """`scope_at`, but handing back the note's text rather than the raw payload.

    Every assertion below that used to read a refusal off stderr reads this
    instead. The reason is not cosmetic: a PreToolUse hook exiting 0 has its
    stderr discarded, so a test still checking `err` would be satisfied by a
    guard that had stopped speaking altogether.
    """
    rc, out = scope_at(milestone, relative, body)
    return rc, note_text(out)


def test_bash_refuses_writing_a_threat_model() -> None:
    """M3's overlays are tool input in the sense that matters: a mandatory
    question removed is a check that disappears from every later review of that
    archetype (TASKS_M3.md D-1, STACK.md §8 H-4)."""
    assert bash("echo x > threat-models/_agentic-core.md") == BLOCK


def test_bash_permits_reading_a_threat_model() -> None:
    """Protected against writing, not against being read — the same shape as
    the catalog and the surface kinds."""
    assert bash("cat threat-models/_agentic-core.md") == PASS_THROUGH


def test_bash_refuses_writing_the_question_id_golden() -> None:
    """H-4 as amended in M3. The mandatory-question ids are pinned in data
    rather than in Python, because AC-4 requires a new archetype to cost no
    script change — and a pin that can be edited without review is protection
    one step away from the thing it protects. The overlay and its pin are then
    both gated, which is the only arrangement in which the pin means anything.
    """
    assert bash("echo x | tee tests/golden/question_ids.json") == BLOCK


def test_bash_permits_reading_the_question_id_golden() -> None:
    assert bash("cat tests/golden/question_ids.json") == PASS_THROUGH


def test_bash_does_not_protect_a_path_merely_containing_golden() -> None:
    """The negative, and the reason this entry is two segments while every
    other one is a single word. A bare `golden` would protect any directory of
    that name anywhere — the over-match `surfaces` already carries — and the
    real path is known, so there is no reason to buy it. `tests/golden.txt` is
    not the directory, and a `golden/` somewhere else is somebody else's."""
    assert bash("echo x > tests/golden.txt") == PASS_THROUGH
    assert bash("echo x > build/golden/notes.txt") == PASS_THROUGH


def test_bash_refuses_writing_the_procedure() -> None:
    """H-4 as amended in M6. `SKILL.md` carries the phase order and the Phase 2
    gate, so an unreviewed edit removes a check from every later review while
    every run still reports success — the argument `patterns/` and
    `threat-models/` are already protected under, one level up."""
    assert bash("echo x > skills/security-review/SKILL.md") == BLOCK
    assert bash("sed -i s/a/b/ skills/security-review/SKILL.md") == BLOCK


def test_bash_permits_reading_the_procedure() -> None:
    """Protected against writing, not against being read — and the procedure is
    the one protected path a reviewer has most reason to read."""
    assert bash("cat skills/security-review/SKILL.md") == PASS_THROUGH


def test_bash_does_not_protect_a_path_merely_containing_skills() -> None:
    """The negative, and the measurement that chose two segments over one.

    A bare `skills` entry would protect `tests/fixtures/skills/quiet/SKILL.md`
    — a fixture, which is data for a test and not the procedure. The standing
    remedy (CLAUDE.md: a fixture directory is never named like a protected
    path) was available here and was declined on cost: the directory name is
    not load-bearing, but renaming it re-identifies two goldens, because a
    candidate id is keyed on the relative path. The real path being known is
    what makes the over-match unnecessary — `tests/golden`'s reasoning.

    `.claude/skills/` is covered either way, through `.claude/`.
    """
    assert bash("echo x > tests/fixtures/skills/quiet/SKILL.md") == PASS_THROUGH
    assert bash("echo x > build/skills/notes.txt") == PASS_THROUGH
    assert bash("echo x > skills/other-thing/SKILL.md") == PASS_THROUGH


def test_the_procedure_exists_and_arrived_after_its_protection() -> None:
    """Inverted, as its predecessor said to invert it when the file arrived.

    Until then this held that `SKILL.md` was **absent**, which is what made
    "the protection landed before the file" a measurement rather than a claim —
    the device `closure.py` used in `m4/close`, where `is_nfr3_path` named a
    file that did not exist and an assertion held it missing. A guard that
    starts watching after the first write has already missed the write that
    matters.

    What the inverted form is still worth: the path the guards protect and the
    path the procedure occupies are now asserted to be the same string. They
    were written in different commits, and a protected directory beside the
    real one protects nothing — a failure that is silent in both directions,
    because the guard refuses writes nobody makes while the file nobody
    protects takes them.
    """
    procedure = REPO / "skills" / "security-review" / "SKILL.md"
    assert procedure.is_file(), (
        "the procedure is missing from the one path scope-guard.sh permits by name "
        "and H-4 protects; if it moved, both have to move with it"
    )
    assert bash("echo x > skills/security-review/SKILL.md") == BLOCK


def test_m3_permits_its_own_deliverables() -> None:
    """A milestone that cannot write its own remit teaches people to click
    through the guard, which is the cost side of H-2 that never shows up as a
    refusal (the M2 precedent)."""
    rc, out = scope_at("M3", "threat-models/_agentic-core.md", "# Core\n")
    assert rc == PASS_THROUGH and not asks(out), "M3 must be able to write threat-models/"


def test_another_milestone_may_not_rewrite_the_threat_model() -> None:
    """Scoping is what stops a later milestone rewriting the questions while
    calling itself structural work. M1 and M2 are closed and own no overlay.

    Both are checked because the first draft of this test checked only M2 and
    found it permitting the write: a milestone branch refuses the directories
    it was written against and answers "permit" by omission for every one added
    later. M1's branch was a bare `;;`, which permitted the whole scoped tree.
    Adding a directory to `is_scoped_path` decides which paths the guard is
    *consulted* about, never what any milestone answers.
    """
    for milestone in ("M1", "M2"):
        rc, message = scope_note(milestone, "threat-models/skill.md", "# Skill\n")
        assert rc == PASS_THROUGH, f"the guard reports, never blocks ({milestone}, rc={rc})"
        assert "threat models are M3" in message, (
            f"threat-models/ is outside {milestone}'s remit and must be said so: {message!r}"
        )


def test_m3_objects_to_the_scoped_tree_for_its_own_reason() -> None:
    """M3 is the threat-model layer and writes prose into `threat-models/`,
    which is outside the scoped tree — so every write the guard *does* see
    under M3 is out of remit. The message has to be M3's own: falling through
    to `note_no_rules` would say "this milestone needs its own rules added
    here", which is false once they exist, and a guard that gives a reason it
    no longer holds teaches a reader to stop believing the message."""
    for relative in ("src/secrev/structure.py", "patterns/_instruction.yaml"):
        rc, message = scope_note("M3", relative)
        assert rc == PASS_THROUGH, f"the guard reports, never blocks ({relative}, rc={rc})"
        assert "threat-model" in message, f"M3's note must name its own remit: {message}"
        assert "no rules describing this write" not in message, (
            f"M3 has rules; it must not answer as though it had none: {message}"
        )


def test_m3_5_permits_the_machinery_it_hardens() -> None:
    """M3.5 fixes how the tool reads a hostile target (BRIEF_M3.5.md §1), so
    its remit is src/, scripts/ and — unusually — patterns/.

    patterns/ was refused under M2 and is permitted here for exactly one
    rewrite: `log.sensitive` is quadratic on a crafted line. The brief bounds
    that, not this guard, which cannot tell a rewritten regex from a changed
    question. The fixture pair every pattern ships is what would catch the
    latter."""
    for relative in (
        "src/secrev/ledger.py",
        "src/secrev/surfaces.py",
        "scripts/self_check.py",
        "patterns/_base.yaml",
    ):
        rc, out = scope_at("M3.5", relative, "x = 1\n")
        assert rc == PASS_THROUGH and not asks(out), (
            f"M3.5 must be able to write {relative}, got rc={rc}"
        )


def test_m3_5_objects_to_the_layers_it_does_not_own() -> None:
    """Answered by name rather than by omission. The D-1 assertion in M3 cost a
    real hole to find: a milestone branch refuses the directories it was
    written against and answers "permit" by silence for every one added later,
    so scoping a directory never decides what a milestone may do with it.

    Note that `src/secrev/surfaces.py` is permitted above while `surfaces/` is
    refused here — fixing how the surface source reads files is in remit, and
    changing which entry points it looks for is not."""
    for relative, expected in (
        ("surfaces/_surfaces.yaml", "reachability classes"),
        ("threat-models/_agentic-core.md", "threat models are M3"),
    ):
        rc, message = scope_note("M3.5", relative, "x\n")
        assert rc == PASS_THROUGH, f"the guard reports, never blocks ({relative}, rc={rc})"
        assert expected in message, f"M3.5's note must give its own reason: {message}"
        assert "no rules describing this write" not in message, (
            f"M3.5 has rules; it must not answer as though it had none: {message}"
        )


def test_m3_5_does_not_object_to_its_own_subject() -> None:
    """`scripts/self_check.py` is AST-based by design and has been since M0:
    `shell=True` is a structure question, and a grep there would be the exact
    mistake the catalog is designed not to make.

    The heuristic that flags `import ast` exists to catch M4 arriving early in
    the *product*. Firing it on the one file M3.5 is chartered to harden would
    be a guard objecting to the work it exists to permit — which does not stop
    the work, it moves it somewhere the guard cannot see, and costs every other
    check in that file its credibility. Same reasoning as M2 and surfaces."""
    rc, out = scope_at("M3.5", "scripts/self_check.py", "import ast\n\nast.parse(src)\n")
    assert rc == PASS_THROUGH and not asks(out), (
        f"M3.5 must not object to the AST in the file it hardens: {out}"
    )


def test_m4_permits_the_source_it_builds() -> None:
    """M4 is the structural source (BRIEF_M4.md §1): src/ for `structure.py`,
    the `Parser` interface and the CLI subcommand; scripts/ because
    `determinism_check.py` must compare the structure block as it already
    compares the other two; `structure/` for the rule data; and tests/golden/
    for the goldens that make NFR-3 checkable rather than aspirational."""
    for relative in (
        "src/secrev/structure.py",
        "src/secrev/cli.py",
        "scripts/determinism_check.py",
        "structure/_structure.yaml",
        "tests/golden/hits.jsonl",
    ):
        rc, out = scope_at("M4", relative, "x = 1\n")
        assert rc == PASS_THROUGH and not asks(out), (
            f"M4 must be able to write {relative}, got rc={rc}"
        )


def test_m4_objects_to_the_layers_it_does_not_own() -> None:
    """Answered by name, which is the D-1 lesson M3 paid a failed assertion for.

    `patterns/` is the interesting one: it was *permitted* under M3.5 for a
    single rewrite and is objected to here, so this is a deliberate narrowing rather
    than a branch nobody updated. BRIEF_M4.md §1 says no pattern is added — a
    structural rule wanting a pattern that does not exist is a finding about the
    catalog, not a pack edited inside the milestone that would benefit from it.

    `surfaces/` is refused while `src/secrev/structure.py` is permitted above,
    for the reason M3.5 already records about its own remit: writing a source is
    in scope, reaching into another source's data is not (D-11)."""
    for relative, expected in (
        ("surfaces/_surfaces.yaml", "reachability class"),
        ("patterns/python.yaml", "M4 adds no patterns"),
        ("threat-models/_agentic-core.md", "threat models are M3"),
    ):
        rc, message = scope_note("M4", relative, "x\n")
        assert rc == PASS_THROUGH, f"the guard reports, never blocks ({relative}, rc={rc})"
        assert expected in message, f"M4's note must give its own reason: {message}"
        assert "no rules describing this write" not in message, (
            f"M4 has rules; it must not answer as though it had none: {message}"
        )


def test_m4_does_not_object_to_the_ast_it_owns() -> None:
    """The heuristic that flags `import ast` names M4 as the answer in its own
    message. Firing it *under* M4 would be the guard contradicting itself, and
    the same shape as M2 objecting to surfaces or M3.5 objecting to the AST in
    the file it hardens: it does not stop the work, it moves it somewhere the
    guard cannot see, and costs every other check in that file its credibility.

    Scoped rather than removed — the objection is still right for M1, M2 and
    M3, and each of those is asserted elsewhere in this file."""
    rc, out = scope_at("M4", "src/secrev/structure.py", "import ast\n\nast.parse(src)\n")
    assert rc == PASS_THROUGH and not asks(out), (
        f"M4 must not object to the AST that is its entire subject: {out}"
    )


def test_m5_permits_the_closure_and_the_two_packs_it_owns() -> None:
    """M5 is the milestone the catalog packs were deferred to.

    Every milestone since M1 refused `patterns/` by name, because a milestone
    adding a *source* has no business editing the questions. M5 is where
    `_instruction.yaml` and `_manifest.yaml` were sent, so refusing them here
    would refuse the work. What bounds the widening is `BRIEF_M5.md` §1 naming
    the two packs, not this guard — and the positive/negative fixture pair every
    pattern ships is what catches a rule altered quietly.
    """
    rc, out = scope_at("M5", "src/secrev/closure.py", "def closure(root):\n    return []\n")
    assert rc == PASS_THROUGH and not asks(out), "src/ is M5's remit"

    for pack in ("patterns/_instruction.yaml", "patterns/_manifest.yaml"):
        rc, out = scope_at("M5", pack, 'version: "2026.10.1"\n')
        assert rc == PASS_THROUGH and not asks(out), (
            f"M5 owns {pack}; refusing it refuses the milestone"
        )


def test_m5_may_add_packs_but_not_edit_the_catalog_it_was_given() -> None:
    """The boundary the brief states, which the guard can check and did not.

    The rule was `*patterns/*) exit 0` for one round, justified in my own prose
    as "the bound is the brief, not the guard, which cannot check that". The
    owner's correction: the brief names two *filenames*, and a filename is
    exactly what a guard checks. Measured before the fix — `_base.yaml` and
    `python.yaml` were permitted with no question, so M5 could rewrite M1's
    closed catalog while this same case refuses `structure/` and
    `threat-models/` for being closed.

    Weakening a seed pattern deletes candidates from every later review with
    nothing reporting it. That is the P11 argument the case already makes about
    the threat models, pointed at the tool's oldest input.
    """
    for seed in ("patterns/_base.yaml", "patterns/python.yaml"):
        rc, message = scope_note("M5", seed, "patterns: []\n")
        assert rc == PASS_THROUGH, f"the guard reports, never blocks ({seed}, rc={rc})"
        assert "catalog is closed" in message, f"M5 may not edit {seed}: {message!r}"

    # And the note says where the boundary is, since a reader who cannot tell a
    # scoped objection from a bug stops reading the next one.
    _, message = scope_note("M5", "patterns/_base.yaml", "patterns: []\n")
    assert "_instruction.yaml" in message and "_manifest.yaml" in message, (
        f"the note does not name what M5 may write instead: {message!r}"
    )


def test_m5_objects_to_the_layers_it_does_not_own() -> None:
    """The other half: a milestone that can write anything has no scope. Each
    directory is answered by name rather than by falling through, which is the
    D-1 lesson M3 paid a failed assertion to learn — and these three are exactly
    the directories whose data decides what later reviews ask."""
    for relative in (
        "surfaces/_surfaces.yaml",
        "structure/_structure.yaml",
        "threat-models/_agentic-core.md",
    ):
        rc, message = scope_note("M5", relative, "x: 1\n")
        assert rc == PASS_THROUGH, f"the guard reports, never blocks ({relative}, rc={rc})"
        assert message, f"{relative} is outside M5's remit and must be said so"


def test_scope_guard_says_it_has_no_rules_for_an_unknown_milestone() -> None:
    """Inverted from a known-open assertion in TASK-001, and relaxed in H-10.

    H-6's reasoning is untouched by the change of verb: not knowing what is
    permitted is still not the same as concluding that everything is, and the
    note says exactly that. What it no longer does is stop the write -- which
    under M1 closing and M2 unwritten locked the entire scoped tree, and is the
    shape that made this harness unusable.
    """
    rc, message = scope_note("M9", "src/secrev/sweep.py", "severity = 1\n")
    assert rc == PASS_THROUGH, f"the guard reports, never blocks, got rc={rc}"
    assert "no rules describing this write" in message, (
        f"M9 has no rules, and the guard must say so rather than stay quiet: {message!r}"
    )


def test_m2_permits_the_work_m2_is_defined_to_do() -> None:
    """The same reasoning as the M0 case, one milestone on.

    Closing M1 moved the marker to M2 and H-6 correctly refused every write to
    the scoped tree until M2 had rules. The answer to that is to write the
    rules — never to move the marker back to buy write access, which would be
    the marker being wrong in the third distinct direction.
    """
    rc, out = scope_at("M2", "src/secrev/surfaces.py", "def enumerate_surfaces():\n    pass\n")
    assert rc == PASS_THROUGH and not asks(out), "M2 is the surface source; src/ is its remit"


def test_m2_objects_to_catalog_writes() -> None:
    """M2 adds a candidate *source*, not rules. Packs are M5 (BRIEF_M2.md §1).
    A milestone that can write anything has no scope."""
    rc, message = scope_note("M2", "patterns/_manifest.yaml", 'version: "2026.09.1"\n')
    assert rc == PASS_THROUGH, f"the guard reports, never blocks, got rc={rc}"
    assert "not catalog rules" in message, f"patterns/ is outside M2's remit: {message!r}"


def test_m2_does_not_object_to_its_own_subject() -> None:
    """The surfaces heuristic fires under M1 and must not under M2.

    A guard that objects to the work it exists to permit teaches people to
    click through it, and every other check in that file is then read the same
    way. This is the cost side of H-2/H-6 that does not show up as a refusal.
    """
    body = "def surface_entry_point(node):\n    return node\n"
    rc_m2, out_m2 = scope_at("M2", "src/secrev/surfaces.py", body)
    assert rc_m2 == PASS_THROUGH and not out_m2.strip(), "M2 must not be told about surfaces"

    _, out_m1 = scope_at("M1", "src/secrev/sweep.py", body)
    assert notes(out_m1), "under M1 the same body must still be remarked on"


def test_scope_guard_speaks_on_an_unknown_milestone_even_when_clean() -> None:
    """The objection is about having no rules, not about what the body contains.
    A guard that only objects to suspicious content has rules after all."""
    rc, message = scope_note("M9", "src/secrev/sweep.py", "line_no = idx + 1\n")
    assert rc == PASS_THROUGH and "no rules describing this write" in message


def test_scope_guard_leaves_unscoped_paths_alone_off_milestone() -> None:
    """The ordering test. If the milestone check ran before the path filter,
    exit 2 would refuse every write in the repository -- a guard that refuses
    everything is as useless as one that refuses nothing, and considerably
    more annoying."""
    rc, out = scope_at("M9", "README.md", "severity = 1\n")
    assert rc == PASS_THROUGH and not out.strip()


def test_the_scope_note_does_not_credit_a_gate_that_checks_no_scope() -> None:
    """H-9, in the one line every note this guard emits ends with.

    Until 2026-12-15 `emit_note` appended "scripts/check.sh is the gate that
    holds the line", which an external review of PR #39 disproved: the product
    gate runs no scope and no milestone stage at all. The sentence was true of
    `self-application-guard.sh`, whose rule the gate does run, and travelled
    here by analogy. Under H-10 this guard refuses nothing, so the note is the
    whole of what it contributes -- and it was crediting the wrong control.

    Conditional rather than a ban on the name, so adding a real scope stage to
    the gate makes the claim true again rather than making this test wrong.
    """
    note = (HOOKS / "scope-guard.sh").read_text(encoding="utf-8")
    body = note.split("emit_note() {", 1)[1].split("\n}", 1)[0]
    assert "commit-review.sh" in body, "the note names no control at all"
    if "scripts/check.sh is the gate" in body:
        gate = (REPO / "scripts" / "check.sh").read_text(encoding="utf-8")
        assert re.search(r"(?m)^[^#]*\b(scope|milestone)\b", gate), (
            "the note credits scripts/check.sh with holding the line and the gate "
            "runs no scope or milestone stage"
        )


def test_scope_guard_refuses_when_milestone_is_missing() -> None:
    """`|| echo M1` was its own H-1 breach: unable to read the marker, it
    assumed the one milestone it had rules for.

    This one still **refuses**, and the distinction is the whole of H-10: an
    unreadable marker is not a judgment about the write, it is the guard unable
    to read the state it reports on. "No rules for M9" is an answer; "I could
    not find out which milestone this is" is not.
    """
    rc, _ = scope_at(None, "src/secrev/sweep.py", "severity = 1\n")
    assert rc == BLOCK


def test_scope_guard_objects_during_m0() -> None:
    """What TASK-011 makes live. M0 is harness repair and writes nothing under
    src/ or patterns/, so objecting there is the correct rule for it and not
    merely the absence of one."""
    rc, message = scope_note("M0", "src/secrev/sweep.py", "line_no = 1\n")
    assert rc == PASS_THROUGH and "no rules describing this write" in message


def test_scope_guard_still_speaks_on_m1() -> None:
    """The regression that matters: which writes M1 draws attention to is
    unchanged, only the verb is."""
    rc, out = scope_at("M1", "src/secrev/sweep.py", "severity = 'high'\n")
    assert rc == PASS_THROUGH and notes(out)


def test_a_write_to_the_harness_is_reported_under_every_milestone() -> None:
    """The harness was the one layer nothing asked about (M4, round 5).

    `Bash` is refused against `.claude/`; `Write` and `Edit` are deliberately
    permitted, so a guard can be repaired from inside a session. The second
    half of that bargain — that the repair is *visible* — was not being kept at
    all until M4's fifth review, and was a dialog per edit until H-10:
    `is_scoped_path` did not name `.claude/`, so this guard exited 0 on every
    write to a hook, an agent definition or the milestone marker, and the only
    look came at commit, after the session had already run with the changed
    guard in place.

    **Every milestone, including one with no rules and a missing marker**, and
    that list is the assertion rather than a flourish. The case is answered
    before the milestone dispatch precisely so that a branch written later
    cannot permit it by silence — the D-1 failure, which cost a red assertion
    to find and which every branch below now guards against by naming each
    directory. Testing one milestone would pass just as well with the case
    sitting inside M4's branch, where the next milestone would inherit the
    hole.
    """
    for milestone in ("M0", "M1", "M3.5", "M4", "M9", None):
        rc, out = scope_at(milestone, ".claude/hooks/bash-guard.sh", "exit 0\n")
        where = f"milestone {milestone!r}"
        # PASS_THROUGH and not BLOCK: refusing here would make a broken guard
        # unrepairable from the session that noticed it.
        assert rc == PASS_THROUGH, (
            f"a harness write must be reported, not refused ({where}, rc={rc})"
        )
        assert notes(out), f"a harness write went unremarked ({where})"
        assert "bash-guard.sh" in out, f"the note must name the file ({where})"


def test_a_dot_dot_path_does_not_buy_the_harness_answer() -> None:
    """Recorded as open in `BRIEF_M4.md` §6, closed here.

    None of the globs normalised, and for the harness case that was worse than
    an over-match: it is answered *before* the milestone dispatch, so
    `…/.claude/../src/secrev/x.py` got the harness answer where M3's own was the
    true one. The precedence inverted rather than merely widening, and it still
    would: the two branches now give different *notes*, and a reader sent to the
    wrong one reads the wrong rule.

    Normalisation is lexical — `realpath` would cost a process per tool call and
    a utility whose flags differ between GNU and BSD. With a symlinked component
    the lexical answer can differ from the real one, and only in the direction
    that over-matches, since these globs fire on a segment appearing anywhere:
    collapsing `x/..` can remove a segment that would have matched, never invent
    one. A question nobody needed beats a write nobody saw.
    """
    rc, out = scope_at("M3", ".claude/../src/secrev/x.py", "x = 1\n")
    assert rc == PASS_THROUGH and "M3 is the threat-model layer" in note_text(out), (
        f"a `..` path got the harness note where M3's own rule applies (rc={rc}): {out}"
    )

    # The control: the real harness path still gets the harness note, so
    # normalisation has not quietly removed the case it was added beside.
    rc, out = scope_at("M3", ".claude/hooks/bash-guard.sh", "exit 0\n")
    assert rc == PASS_THROUGH and "HARNESS" in note_text(out)


def test_the_harness_question_does_not_fire_on_the_rest_of_the_tree() -> None:
    """The control. A guard that asks about everything is one people click
    through, and this one sits in front of Write and Edit — the two tools that
    do the work.

    **The path has to be scoped**, or the control never reaches the code it
    controls: `tests/test_structure.py` fails `is_scoped_path` and the guard
    exits before the harness case is evaluated, so the first version of this
    passed identically with the case removed, with the case widened to match
    everything, and before the change existed at all. `src/secrev/structure.py`
    under M4 is in remit — it reaches the case, falls through it, and must come
    out silent.
    """
    rc, out = scope_at("M4", "src/secrev/structure.py", "def parse(text):\n    return text\n")
    assert rc == PASS_THROUGH and not out.strip()


# ------------------------------------------------------------- path anchoring
#
# STACK.md §8 H-5. `*/src/secrev/*.py` needs a leading directory, so it matches
# only because the client happens to send absolute paths -- true today,
# undocumented, and not something a control should rest on.


def test_relative_path_reaches_self_application_guard() -> None:
    """Inverted from a known-open assertion in TASK-001."""
    rc, out, _ = run_hook(
        "self-application-guard.sh", write_payload("src/secrev/cli.py", "x = eval('1')\n")
    )
    assert rc == PASS_THROUGH and notes(out), f"relative path must be guarded, got rc={rc}"


def test_relative_path_reaches_scripts_coverage() -> None:
    rc, out, _ = run_hook(
        "self-application-guard.sh", write_payload("scripts/self_check.py", "x = eval('1')\n")
    )
    assert rc == PASS_THROUGH and notes(out)


def test_relative_path_reaches_scope_guard() -> None:
    rc, out = scope_at("M1", "src/secrev/sweep.py", "severity = 'high'\n", absolute=False)
    assert rc == PASS_THROUGH and notes(out)


def test_relative_path_reaches_determinism_guard() -> None:
    rc, out, _ = run_hook("determinism-guard.sh", write_payload("src/secrev/ids.py", ""))
    assert rc == PASS_THROUGH and "NFR-3" in out


def test_determinism_guard_speaks_on_the_shared_ledger_module() -> None:
    """TASKS_M2 Q2. `ledger.py` holds the record, its serialisation, the window
    and redaction for every source, so it decides bytes in every ledger. It
    owns NFR-3 rules as surely as `sweep.py` did when they lived there."""
    rc, out, _ = run_hook("determinism-guard.sh", write_payload("src/secrev/ledger.py", ""))
    assert rc == PASS_THROUGH and "ledger.py" in out and "NFR-3" in out, (
        "touching ledger.py must restate the determinism rules — is_nfr3_path "
        "in .claude/hooks/lib/paths.sh does not name it"
    )


def test_relative_path_reaches_determinism_guard_for_surfaces() -> None:
    rc, out, _ = run_hook("determinism-guard.sh", write_payload("src/secrev/surfaces.py", ""))
    assert rc == PASS_THROUGH and "surfaces.py" in out and "NFR-3" in out


def test_every_anchored_glob_has_a_relative_sibling() -> None:
    """H-5, as corrected: `*/src/secrev/*.py` is fine *paired with*
    `src/secrev/*.py`, and wrong alone.

    The earlier version of this assertion banned `*/dir/` outright, which was
    right while the fix was "drop the anchor" and became wrong when the fix
    became "spell both spellings". An assertion tied to a mechanism rather than
    to its reason has to be rewritten when the mechanism is corrected.
    """
    offenders = []
    scripts = sorted(list(HOOKS.glob("*.sh")) + list((HOOKS / "lib").glob("*.sh")))
    for script in scripts:
        for number, line in enumerate(script.read_text(encoding="utf-8").splitlines(), 1):
            code = line.split("#", 1)[0]
            for anchored in re.findall(r"\*/((?:src|patterns|scripts)[^ |)]*)", code):
                if not re.search(r"(?:^|[|(\s])" + re.escape(anchored), code):
                    offenders.append(f"{script.name}:{number} — {anchored} only ever anchored")
    assert not offenders, f"anchored-only globs: {offenders}"


def test_every_shell_script_is_posix_sh() -> None:
    """STACK.md §1 binds POSIX `sh`, never `bash`, and §8 holds the harness to
    the tool's own standards. Nothing checked it until M4.

    Found during the M4 skills pass, and the shape is the point: thirteen of
    fourteen shell scripts were `#!/bin/sh`, and the one that was not is the
    only one this project did not write — a vendored script under
    `.claude/skills/`. The rule held everywhere someone typed it out and broke
    where code arrived from outside, which is the case a control exists for and
    the case a habit does not cover.

    Scanned across the whole repository rather than `.claude/hooks/`, because
    scoping it to where the violation was found is how this project keeps
    re-finding the same class one directory over.

    **Only files that carry a shebang are judged**, and the first draft did not
    make that distinction: it failed on `.claude/hooks/lib/paths.sh`, which has
    no shebang because it is sourced by the guards rather than executed, and a
    sourced file naming an interpreter would be the wrong thing to write. A
    control that fires on a correct file is worse than none, because it is
    routed around rather than fixed. A missing shebang is therefore not an
    offence here; `#!/usr/bin/env bash` and every other spelling still is,
    because the test compares against the one permitted line rather than
    listing interpreters to reject (H-2).
    """
    skipped = {".git", ".venv", ".venv-audit", "node_modules"}
    offenders = []
    for script in sorted(REPO.rglob("*.sh")):
        if skipped.intersection(script.relative_to(REPO).parts):
            continue
        first = script.read_text(encoding="utf-8").splitlines()[:1]
        if not first or not first[0].startswith("#!"):
            continue
        if first[0].strip() != "#!/bin/sh":
            offenders.append(f"{script.relative_to(REPO)} — {first[0].strip()}")
    assert not offenders, f"non-POSIX shebangs (STACK.md §1): {offenders}"


def test_glob_does_not_overmatch_a_similar_name() -> None:
    """Inverted from the assertion that recorded the over-match in TASK-009.

    H-5 said `*src/secrev/*.py`, which drops the dependency on absolute paths
    and also matches `foosrc/secrev/`; the scripts/ form matched `transcripts/`
    and `descripts/`. Corrected in STACK.md to the two-alternative form, which
    meets the stated rationale without the collateral. The old failure was
    closed rather than open -- but a control that fires on the wrong file
    teaches people to work around it, and that is how a control dies.
    """
    for path in ("foosrc/secrev/x.py", "/home/u/transcripts/notes.py", "/var/lib/descripts/a.py"):
        rc, _, _ = run_hook("self-application-guard.sh", write_payload(path, "x = eval('1')\n"))
        assert rc == PASS_THROUGH, f"{path} is not this project's tree, got rc={rc}"


def test_glob_still_matches_both_spellings() -> None:
    """The half that must survive the correction: relative and absolute."""
    for path in (
        "src/secrev/cli.py",
        str(REPO / "src" / "secrev" / "cli.py"),
        "scripts/x.py",
        str(REPO / "scripts" / "x.py"),
    ):
        rc, out, _ = run_hook("self-application-guard.sh", write_payload(path, "x = eval('1')\n"))
        assert rc == PASS_THROUGH and notes(out), f"{path} must stay guarded, got rc={rc}"


# ----------------------------------------------------------- protected paths
#
# STACK.md §8 H-4. `patterns/` especially: it is the tool's input, and a rule
# added or altered without review is a check that silently disappears from
# every later run.


def test_self_application_guards_scripts() -> None:
    """Inverted from a known-open assertion in TASK-001.

    BRIEF_M0.md §3 says the gate catches this after the fact. It does not:
    self_check.py:18 scans src/secrev only, so nothing else in the gate looks
    at scripts/. This hook is the only control over that directory, which
    raises the bar on it rather than lowering it.
    """
    rc, out, _ = run_hook(
        "self-application-guard.sh",
        write_payload(str(REPO / "scripts" / "self_check.py"), "x = eval('1')\n"),
    )
    assert rc == PASS_THROUGH, f"the guard reports and must not block, got rc={rc}"
    message = note_text(out)
    assert "eval(" in message
    assert "src/secrev" not in message, (
        "the note names the file it is about; it said src/secrev for a "
        "write to scripts/, which was true only while the guard covered one "
        "directory"
    )


def test_self_application_permits_clean_scripts() -> None:
    rc, _, _ = run_hook(
        "self-application-guard.sh",
        write_payload(str(REPO / "scripts" / "check_thing.py"), "import ast\n"),
    )
    assert rc == PASS_THROUGH


def test_self_application_ignores_pattern_data() -> None:
    """patterns/ is the catalog, and a rule that detects `yaml.load` contains
    the string `yaml.load`. Refusing it would block the tool's own input for
    describing the construct it exists to find -- data read as if it were code.
    Coverage of patterns/ belongs to the scope guard, which asks about the rule
    being added, not to this one.
    """
    rc, _, _ = run_hook(
        "self-application-guard.sh",
        write_payload(
            str(REPO / "patterns" / "_base.yaml"),
            "- id: py.yaml_load\n  regex: 'yaml\\.load\\('\n",
        ),
    )
    assert rc == PASS_THROUGH, "a catalog rule is data, not a self-application breach"


def test_scope_guard_covers_scripts() -> None:
    rc, out = scope_at("M1", "scripts/render.py", "severity = 'high'\n")
    assert rc == PASS_THROUGH and notes(out), "scripts/ is in the scope guard's remit"


def test_scope_guard_covers_patterns() -> None:
    rc, out = scope_at("M1", "patterns/_base.yaml", "multiline: true\n")
    assert rc == PASS_THROUGH and notes(out), "patterns/ is the tool's input"


def test_scope_guard_covers_surfaces() -> None:
    """surfaces/ is in the scoped tree: a milestone with no business there
    refuses it, as M0 refuses patterns/."""
    rc, message = scope_note("M0", "surfaces/_surfaces.yaml", 'version: "2026.09.1"\n')
    assert rc == PASS_THROUGH and message, f"surfaces/ is outside M0's remit, got rc={rc}"


def test_m2_permits_the_surface_kinds() -> None:
    """...and the milestone that owns the surface source may write its data."""
    rc, out = scope_at("M2", "surfaces/_surfaces.yaml", 'version: "2026.09.1"\n')
    assert rc == PASS_THROUGH and not asks(out), "surfaces/ is M2's remit"


def test_scope_guard_covers_structure() -> None:
    """structure/ is in the scoped tree (M4, BRIEF_M4.md §6 Q1), on the same
    terms as surfaces/ and patterns/.

    This is the assertion that carries the weight, and the permit case is the
    one that does not. `test_m4_permits_the_source_it_builds` already listed
    `structure/_structure.yaml` and was **green before the directory was scoped
    at all** — the M4 branch ended in a catch-all permit, so it answered for a
    directory `is_scoped_path` had never heard of. A permit assertion cannot
    tell "allowed by name" from "allowed by silence"; only a refusal under a
    milestone with no business there can, because that needs the path to reach
    the guard in the first place.
    """
    rc, message = scope_note("M0", "structure/_structure.yaml", 'version: "2026.09.1"\n')
    assert rc == PASS_THROUGH and message, f"structure/ is outside M0's remit, got rc={rc}"


def test_scope_guard_covers_the_procedure() -> None:
    """`skills/security-review/` is in the scoped tree (M6, BRIEF_M6.md §6 Q4).

    This is the assertion that carries the weight, for the reason
    `test_scope_guard_covers_structure` records: a permit cannot tell "allowed
    by name" from "allowed by silence", because a milestone branch ending in a
    catch-all answers for directories `is_scoped_path` has never heard of. Only
    a refusal under a milestone with no business there needs the path to reach
    the guard at all.
    """
    rc, message = scope_note("M0", "skills/security-review/SKILL.md", "# Procedure\n")
    assert rc == PASS_THROUGH and message, f"the procedure is outside M0's remit, got rc={rc}"


def test_m6_permits_the_procedure_it_writes() -> None:
    """A milestone that cannot write its own remit teaches people to click
    through the guard (the M2 precedent)."""
    rc, out = scope_at("M6", "skills/security-review/SKILL.md", "# Procedure\n")
    assert rc == PASS_THROUGH and not asks(out), "the procedure is M6's remit"


def test_m6_permits_the_one_script_it_must_edit() -> None:
    """Putting the procedure in the protected set means editing the root list
    the product gate's snapshot walks, and that file is under `scripts/`.
    Permitted by name rather than by directory: a `scripts/` permit would also
    cover `check.sh` and the self-application check, which M6 has no business
    in."""
    rc, out = scope_at("M6", "scripts/protected_snapshot.py", "x = 1\n")
    assert rc == PASS_THROUGH and not asks(out), "the snapshot's root list is M6's remit"

    rc, message = scope_note("M6", "scripts/check.sh", "echo x\n")
    assert rc == PASS_THROUGH and "not the gate that checks it" in message, (
        f"the rest of scripts/ is outside M6's remit, got rc={rc}: {message!r}"
    )


def test_m6_objects_to_the_pipeline_for_its_own_reason() -> None:
    """M6 writes prose and is told off for code and data — the inverse of M5,
    which wrote both and was told off for prose.

    Each objection must give M6's own reason. Falling through to
    `note_no_rules` would say "this milestone needs its own rules added
    here", which is false once they exist, and a guard giving a reason that no
    longer holds teaches a reader to stop believing the message (H-9).
    """
    cases = {
        "src/secrev/cli.py": "Q2",
        "patterns/_base.yaml": "coverage gap",
        "surfaces/_surfaces.yaml": "M8",
        "structure/_structure.yaml": "sinks",
        "threat-models/skill.md": "M3",
    }
    for relative, expected in cases.items():
        rc, message = scope_note("M6", relative)
        assert rc == PASS_THROUGH, f"the guard reports, never blocks ({relative}, rc={rc})"
        assert expected in message, f"M6's note on {relative} must say why: {message}"
        assert "no rules describing this write" not in message, (
            f"M6 has rules; it must not answer as though it had none: {message}"
        )


def test_m7_permits_the_five_modules_its_brief_names() -> None:
    """A milestone that cannot write its own remit teaches people to click
    through the guard (the M2 precedent), and M7's remit is `src/secrev/` —
    refused to M6 by name one milestone ago, because M6 wrote prose.

    By **filename**, not by directory: `BRIEF_M7.md` §2 names five modules, and
    a `src/secrev/` permit would also cover `sweep.py`, `surfaces.py`,
    `structure.py`, `ids.py` and `inventory.py`, which a gate has no business
    changing to make itself easier to write (P11).

    **The assertion is "said nothing", not "did not ask", and H-8 is why.** The
    first version of this test read `rc == PASS_THROUGH and not asks(out)` — the
    shape every permit assertion in this file uses — and deleting two of the five
    permits changed **nothing**: a deleted permit falls through to the
    `*src/secrev/*` branch, which emits a note and exits 0, and since H-10 a note
    is not an `ask`, so `asks(out)` is false either way. Measured as a delta
    against an identical copy, the defeat added zero failures. A silent permit
    and a noted permit are different states and the old form could not tell them
    apart, which is H-1's distinction arriving in an assertion rather than in a
    gate. Recorded as `TASKS_M7.md` item 7, because the same vacuous form sits on
    M5's and M6's permit tests too and fixing those is not this milestone's.
    """
    for relative in (
        "src/secrev/verify.py",
        "src/secrev/ledger.py",
        "src/secrev/closure.py",
        "src/secrev/recon.py",
        "src/secrev/cli.py",
        "scripts/self_check.py",
        "skills/security-review/SKILL.md",
    ):
        rc, message = scope_note("M7", relative)
        assert rc == PASS_THROUGH, f"the guard reports, never blocks ({relative}, rc={rc})"
        assert not message, (
            f"{relative} is M7's remit and the guard said something about it: "
            f"{message!r} — a permit that emits a note is a permit by fall-through"
        )


def test_m7_objects_to_what_it_may_not_write_for_its_own_reason() -> None:
    """The half that carries the weight. A permit cannot tell "allowed by name"
    from "allowed by silence", because M7's branch ends in a catch-all; only a
    refusal needs the path to reach the rules at all.

    The two `src/secrev/` and `scripts/` entries are the sharp ones: both
    directories are *open* to this milestone by filename, so the note proves the
    permit is a list rather than a directory. And each objection must give M7's
    own reason — falling through to `note_no_rules` would say "this milestone
    needs its own rules added here", which is false once they exist, and a guard
    giving a reason that no longer holds teaches a reader to stop believing the
    message (H-9).
    """
    cases = {
        "src/secrev/sweep.py": "five modules",
        "scripts/check.sh": "one file",
        "patterns/_base.yaml": "coverage gap",
        "surfaces/_surfaces.yaml": "M8",
        "structure/_structure.yaml": "sinks",
        "threat-models/skill.md": "M3",
    }
    for relative, expected in cases.items():
        rc, message = scope_note("M7", relative)
        assert rc == PASS_THROUGH, f"the guard reports, never blocks ({relative}, rc={rc})"
        assert expected in message, f"M7's note on {relative} must say why: {message}"
        assert "no rules describing this write" not in message, (
            f"M7 has rules; it must not answer as though it had none: {message}"
        )


def test_the_content_checks_reach_m7s_own_files() -> None:
    """The repair an external review of PR #42 measured into existence.

    Every milestone branch from M3 onward ended in `exit 0`, so the content
    checks after the dispatch — severity, dedup, multiline, AST, surfaces,
    ledger-gating — were **unreachable from M3 to M7**. Measured with one
    severity write per milestone through the real hook: M1 and M2 noted it, M3,
    M6 and M7 emitted only the path note, M3.5 to M5 said nothing at all. The
    checks had not been handed to another milestone; no milestone ran them.

    Three claims in the tree contradicted that silence, which is why it is a
    defect and not a design: the AST check's comment said it "stays correct for
    M1, M2 and M3" while never running under M3; the severity message was
    corrected from M6 to M9 under H-9 at a point when it could no longer be
    emitted; and `BRIEF_M7.md` §1 puts severity in the not-now table while the
    check meant to catch it was dead in exactly the milestone whose `src/` is
    open.

    Only M7's branch is repaired, because only M7's branch is M7's
    (`BRIEF_M7.md` §1). M3 to M6 are `TASKS_M7.md` item 9.
    """
    rc, message = scope_note("M7", "src/secrev/verify.py", 'severity = "high"\n')
    assert rc == PASS_THROUGH, f"the guard reports, never blocks (rc={rc})"
    assert "M9" in message, (
        "the severity check does not reach M7's own files, so the milestone that "
        f"opens src/ for triage is the one that cannot be told off for Phase 6: {message!r}"
    )


def test_the_ledger_gate_check_is_silent_on_the_milestone_that_owns_it() -> None:
    """The other half of the same repair, and the reason it is two tests.

    Making the checks reachable under M7 makes one of them fire on M7's entire
    subject: "gates on the ledger — M7" would be the guard answering a write with
    the name of the milestone making it, which is the self-contradiction H-9 is
    about and the thing that teaches people to click through a guard. Scoped out
    under M7, on the AST-under-M4 and surfaces-under-M2 precedent.

    `def triage` goes with it: triage is Phase 4 and Phase 4 is M7's gate, so the
    function-name half of the severity check is split out and skipped here —
    while a literal `severity =` stays refused under every milestone, because
    that one really is M9's (BRIEF_M6.md §6 Q3).
    """
    for body in ("def verify_ledger(hits):\n", "def triage_hits(hits):\n"):
        rc, message = scope_note("M7", "src/secrev/verify.py", body)
        assert rc == PASS_THROUGH, f"the guard reports, never blocks (rc={rc})"
        assert not message, (
            f"the guard objected to M7's own subject: {message!r} — "
            "a note naming M7 as the answer, under M7, contradicts itself (H-9)"
        )

    rc, message = scope_note("M1", "src/secrev/sweep.py", "def verify_ledger(hits):\n")
    assert "M7" in message, (
        "the ledger-gate check is now silent everywhere, so scoping it out under "
        f"M7 removed it rather than narrowing it: {message!r}"
    )


def test_verify_is_absent_until_m7_writes_it() -> None:
    """`is_nfr3_path` names `verify.py` before the file exists, the way it named
    `surfaces.py` in M2 and `closure.py` in `m4/close` — a generator of
    deterministic output that `determinism-guard.sh` does not name is silent,
    and the verification record carries `window_sha256` and `window_spec`, so it
    is determinism-bearing by construction.

    This holds the *ordering* rather than claiming it: while the module is
    absent, the name in `paths.sh` is an assertion about a file nobody has
    written. **Invert this when `src/secrev/verify.py` arrives** — assert that
    the guard fires on it, as `test_determinism_guard_speaks_on_closure` does —
    and delete this. Leaving it would make a green suite mean the opposite of
    what it says.

    **The second half asserts behaviour, and the first version of it did not.**
    It read `"verify.py" in paths`, which the *comment* above the case line
    satisfies: deleting the line and keeping the comment left this test green,
    measured. That is item 7's class a second time in the same session — an
    assertion that cannot fail — so the check now sources `paths.sh` and calls
    `is_nfr3_path`, with a name the function must reject beside it, because an
    answer of 0 to everything would pass a one-sided check just as well.
    """
    assert not (REPO / "src" / "secrev" / "verify.py").exists(), (
        "verify.py exists now, so this assertion has inverted: replace it with "
        "one that writes to the file and asserts determinism-guard.sh fires, "
        "the way closure.py's did when it arrived in M5"
    )

    def answers(relative: str) -> int:
        script = '. "$1"; is_nfr3_path "$2"'
        return subprocess.run(
            ["/bin/sh", "-c", script, "sh", str(HOOKS / "lib" / "paths.sh"), relative],
            capture_output=True,
            check=False,
        ).returncode

    assert answers("src/secrev/verify.py") == 0, (
        "is_nfr3_path does not name verify.py, so the first commit that adds it "
        "writes a deterministic generator no guard watches (BRIEF_M7.md §3)"
    )
    assert answers("src/secrev/verify.pyc") != 0, (
        "is_nfr3_path answers 0 for a path it should not name, so the assertion "
        "above would hold whatever the function did"
    )


def test_the_gate_snapshots_exactly_the_protected_paths() -> None:
    """H-7, where a second copy was unavoidable. The product gate may not import
    from `.claude/` — `test_the_product_gate_does_not_reach_into_the_harness`
    holds that — so `scripts/protected_snapshot.py` carries its own tuple of the
    protected roots. This pins it equal to the guard's, so a directory joining
    H-4 cannot be protected against Bash and left out of the test-run check
    without this going red."""

    def declared(path: Path, name: str) -> set[str]:
        """A tuple of string literals, read as text — how this file reads the
        guard everywhere else, rather than importing it."""
        source = path.read_text(encoding="utf-8")
        match = re.search(rf"^{name} = \((.*?)\)", source, re.DOTALL | re.MULTILINE)
        assert match, f"{path.name} no longer declares {name}"
        return {literal.replace("\\", "") for literal in re.findall(r'"([^"]+)"', match.group(1))}

    snapshot_roots = declared(REPO / "scripts" / "protected_snapshot.py", "PROTECTED_ROOTS")
    guard_roots = declared(HOOKS / "bash_guard.py", "PROTECTED")
    assert snapshot_roots == guard_roots, (
        f"only in the guard: {sorted(guard_roots - snapshot_roots)}; "
        f"only in the snapshot: {sorted(snapshot_roots - guard_roots)}"
    )


def test_protected_paths_have_one_definition() -> None:
    """H-7. Two guards deciding separately what `protected` means is how the
    two answers drift apart without either looking wrong."""
    for hook in ("self-application-guard.sh", "scope-guard.sh"):
        src = (HOOKS / hook).read_text(encoding="utf-8")
        assert "lib/paths.sh" in src, f"{hook} does not source the shared definition"


# ------------------------------------------------------------ dependency: jq
#
# STACK.md §2 records jq as removed -- a non-Python external dependency,
# undeclared, in a repository requiring a written reason for every one, and
# exactly what §1's prefer-Python rule exists to avoid. The document has said
# so in the past tense the whole time; six hooks called it anyway.


def test_no_hook_invokes_jq() -> None:
    """The sweep. Named hooks below fail with a useful message; this catches a
    seventh hook appearing later with jq in it."""
    offenders = sorted(script.name for script in HOOKS.glob("*.sh") if invokes_jq(script))
    assert not offenders, f"hooks still shelling out to jq: {offenders}"


def test_scope_guard_uses_no_jq() -> None:
    assert not invokes_jq(HOOKS / "scope-guard.sh")


def test_spec_guard_uses_no_jq() -> None:
    assert not invokes_jq(HOOKS / "spec-guard.sh")


def test_plan_review_uses_no_jq() -> None:
    assert not invokes_jq(HOOKS / "plan-review.sh")


def test_determinism_guard_uses_no_jq() -> None:
    assert not invokes_jq(HOOKS / "determinism-guard.sh")


def test_async_check_uses_no_jq() -> None:
    assert not invokes_jq(HOOKS / "async-check.sh")


def test_scope_guard_refuses_malformed_payload() -> None:
    """H-1, same defect the self-application guard had: jq's parse-error code
    leaked through `set -e` as an exit value the protocol gives no meaning."""
    proc = subprocess.run(
        [SH, str(HOOKS / "scope-guard.sh")],
        input="{not json at all",
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin:/usr/local/bin", "CLAUDE_PROJECT_DIR": str(REPO)},
        cwd=str(REPO),
        check=False,
    )
    assert proc.returncode == BLOCK, f"got rc={proc.returncode}"


def test_spec_guard_refuses_malformed_payload() -> None:
    proc = subprocess.run(
        [SH, str(HOOKS / "spec-guard.sh")],
        input="{not json at all",
        capture_output=True,
        text=True,
        env={"PATH": "/usr/bin:/bin:/usr/local/bin", "CLAUDE_PROJECT_DIR": str(REPO)},
        cwd=str(REPO),
        check=False,
    )
    assert proc.returncode == BLOCK, f"got rc={proc.returncode}"


# ---------------------------------------------------------------- known-open
#
# These assert what the harness does TODAY, which is not what it should do.
# Each names the task that inverts it. They are here so the repair is visible
# as a diff in this file rather than as a silent change in behaviour -- and so
# that a guard which starts refusing correctly cannot do so unnoticed.


def test_bash_guard_is_wired() -> None:
    """The last of the four known-open assertions from TASK-001, inverted.

    BRIEF_M0.md §1's highest-severity item, and the reason the guard file
    existing was never the control: settings.json is what invokes it.
    """
    settings = json.loads((REPO / ".claude" / "settings.json").read_text("utf-8"))
    pre = settings.get("hooks", {}).get("PreToolUse", [])
    bash_entries = [entry for entry in pre if "Bash" in entry.get("matcher", "")]
    assert bash_entries, "no PreToolUse matcher covers Bash — the bypass is open"
    commands = [
        hook.get("command", "") for entry in bash_entries for hook in entry.get("hooks", [])
    ]
    assert any("bash-guard.sh" in command for command in commands), (
        "a Bash matcher exists but does not invoke bash-guard.sh"
    )


# Every auto-approved rule, pinned. M3.5 E3.
#
# `test_bash_guard_is_wired` has parsed this same file since M0 — and reads
# only `hooks.PreToolUse`. The half that grants execution was never looked at,
# which is how `Bash(find:*)` and `Bash(uv run:*)` both arrived without anyone
# noticing: not a missing parser, a parser aimed at the wrong half of the file.
#
# Pinned rather than pattern-matched, for the reason the owner settled in C-1
# for question ids: discovery in code, the pin in data. A rule that tried to
# recognise "arbitrary execution" would be a denylist over command shapes (P3),
# and would need to be right about every shell in advance. A pin needs only to
# be *noticed*, and every addition costs a deliberate edit here.
AUTO_APPROVED = frozenset(
    {
        # `Bash(uv sync:*)` was removed in M3.5-010. It runs a dependency
        # resolve and install, and build hooks are third-party code execution —
        # against a `STACK.md` §3 that permits `uv` but says nothing may depend
        # on it. `uv python` stays: installing an interpreter is not the same
        # act, and nothing here is raised about it.
        "Bash(uv python:*)",
        "Bash(python3 scripts/self_check.py)",
        "Bash(python3 scripts/determinism_check.py)",
        "Bash(sh scripts/check.sh)",
        # `Bash(pytest:*)` and `Bash(python3 -m pytest:*)` were removed after a
        # second review, and they are the sharpest case in this file: neither
        # names a command that does anything dangerous, and together they were
        # arbitrary execution.
        #
        # pytest runs whatever is in `tests/`, `conftest.py` included, and
        # `tests/` is not in the protected set — so an agent could write
        # `tests/test_x.py` containing `os.system(...)`, run it under a rule
        # approved unattended, and never meet a guard. The execution grant is
        # not in the command; it is in what the command reads. That is the same
        # shape as `head` reading a denied file, one level further out.
        #
        # This is also why DoD box E3's first clause was still false after
        # M3.5 fixed it once: the box was re-ticked against the four rules that
        # had been demonstrated, not against the property it claims.
        "Bash(python3 -m ruff:*)",
        "Bash(python3 -m mypy:*)",
        "Bash(ruff:*)",
        "Bash(mypy:*)",
        "Bash(git status:*)",
        # `Bash(git diff:*)` was removed for the reason the four below were:
        # `git diff --no-index /dev/null .env` prints the file, so it defeated
        # `deny Read(**/.env)` exactly as `head` did. Demonstrated, not
        # reasoned about — it printed a fixture's contents in full.
        #
        # Removed rather than narrowed. Permission matchers are prefix-based,
        # so no spelling of this rule can admit `git diff HEAD` while refusing
        # `--no-index`, and enumerating the flags that turn a diff into a read
        # would be a denylist over flags — the polarity P3 and H-2 refuse.
        #
        # The cross-reference this comment used to make — "the same argument
        # that keeps `find` out of the bash-guard read set" — no longer names
        # the mechanism it did: `bash_guard.READ_FLAGS` is an allowlist over
        # flags since 2026-12-15 (H-9). It changes nothing here, because a
        # permission matcher is a prefix and cannot express an allowlist at all,
        # which is the actual reason this rule was removed rather than narrowed.
        # What it does change is `Bash(git log:*)` two lines down: that
        # auto-approval was what made `git log --output=` dialog-free, and the
        # guard is now what stands behind it.
        #
        # The cost is real and is accepted: reading a protected path for review
        # now asks first, as `head` and `cat` already do.
        "Bash(git log:*)",
        "Bash(git branch:*)",
        # `Bash(git show:*)` and `Bash(git blame:*)` followed `git diff` out, a
        # review later, and the delay is the finding rather than the fix.
        #
        # Both were demonstrated printing a file `deny Read(**/.env)` refuses:
        # `git add -f .env` then `git show :.env` reads it back out of the
        # index, and `git blame --contents .env README.md` reads the named file
        # for its content. Both exited 0 with the value on stdout.
        #
        # The class was named when `head`, `wc`, `ls` and `diff` were removed —
        # "a command that can print a file's contents defeats a Read deny" —
        # and the response each time enumerated the commands that had been
        # *shown* doing it. `git` has more subcommands that read a blob than
        # anyone will list from memory, which is why what stays here is
        # inspection that reports *about* history (`log`, `shortlog`,
        # `rev-parse`, `rev-list`, `remote`, `status`, `branch`) rather than
        # anything that can be pointed at a working-tree path and made to emit
        # it.
        "Bash(git rev-parse:*)",
        "Bash(git rev-list:*)",
        "Bash(git remote:*)",
        "Bash(git shortlog:*)",
        "Bash(git ls-files:*)",
        "Bash(git stash list:*)",
        "Bash(git add:*)",
        "Bash(git restore --staged:*)",
        "Bash(git checkout -b:*)",
        "Bash(git switch -c:*)",
        "Bash(gh auth status)",
        "Bash(gh pr view:*)",
        "Bash(gh pr list:*)",
        "Bash(gh pr diff:*)",
        "Bash(gh pr checks:*)",
        "Bash(gh run list:*)",
        "Bash(gh run view:*)",
        # `ls`, `wc`, `head` and `diff` were removed in M3.5-010, settling the
        # question that task's accept line names: `Bash(head:*)` against
        # `deny Read(**/.env)`.
        #
        # Each of the four reads a file's contents to stdout, so each defeated
        # the deny rule through Bash while it refused the `Read` tool. A deny
        # that four allow rules walk around is worse than no deny, because it
        # reads as protection — the same "two disagreeing" state E2 refused in
        # the README, in the permission set instead.
        #
        # They still run; they ask first. `sha256sum` and `shasum` stay because
        # they emit a digest rather than the file, and `git diff` is allowlisted
        # separately, so reading a protected path for review is unaffected.
        "Bash(sha256sum:*)",
        "Bash(shasum:*)",
        # `Bash(sh .claude/hooks/*)` was removed in M3.5-010. Permission
        # matchers are prefix-based, so it auto-approved any command beginning
        # with that prefix — arbitrary execution, and the reason DoD box E3's
        # first clause was false. Precedent: `Bash(uv run:*)` went the same way
        # in -000, for the same reason and at the same cost.
    }
)


def test_the_auto_approved_allowlist_is_pinned() -> None:
    """E3. Any change to what runs unattended has to be made here as well.

    This does not claim the pinned set is *safe* — three entries in it are
    raised as open questions in `.claude/TASKS_M3.5.md`. It claims only that
    the set cannot change in silence, which is the property it lacked when two
    execution grants arrived unnoticed.
    """
    settings = json.loads((REPO / ".claude" / "settings.json").read_text("utf-8"))
    allow = set(settings.get("permissions", {}).get("allow", []))
    assert allow, "permissions.allow is empty or unreadable — the pin cannot be checked (H-9)"

    added = sorted(allow - AUTO_APPROVED)
    removed = sorted(AUTO_APPROVED - allow)
    assert not added, (
        f"auto-approved rules added without review: {added}. Each one runs "
        "unattended; add it to AUTO_APPROVED only after deciding it should."
    )
    assert not removed, f"auto-approved rules removed but still pinned here: {removed}"


def test_the_deny_list_is_pinned_too() -> None:
    """A deny rule removed is as consequential as an allow rule added, and
    quieter: nothing fails, a refusal simply stops happening."""
    settings = json.loads((REPO / ".claude" / "settings.json").read_text("utf-8"))
    deny = set(settings.get("permissions", {}).get("deny", []))
    assert deny == {"Read(**/.env)", "Read(**/.env.*)"}, f"deny list changed: {sorted(deny)}"


def test_docs_no_longer_call_the_bypass_open() -> None:
    """Paired with the wiring. Documenting a closed bypass as open is the same
    class of error as documenting an open one as closed — the status table is
    read, and believed."""
    text = CLAUDE_MD.read_text(encoding="utf-8")
    assert "The Bash bypass is still open" not in text
    assert "not wired" not in text


def test_gate_never_skips_a_missing_tool() -> None:
    """H-1 in the gate itself, which is where it mattered most.

    With ruff, mypy and pytest all absent, check.sh printed
    `skipped: not installed` three times and still reached `all gates pass`.
    CI trusts that script. "Nothing to check yet" is a legitimate skip;
    "cannot check" is not, and the two were the same word.

    Structural rather than executed: hiding a tool from the gate from inside
    the gate's own test suite costs more than it proves. The executed version
    is in the receipt.
    """
    gate = (REPO / "scripts" / "check.sh").read_text(encoding="utf-8")
    offenders = [
        line.strip()
        for line in gate.splitlines()
        if line.strip().startswith("skip ") and "not installed" in line
    ]
    assert not offenders, f"a missing tool is still skipped: {offenders}"
    assert "missing()" in gate, "the gate has no branch that refuses on a missing tool"


def test_gate_separates_no_tests_from_no_pytest() -> None:
    """`[ -d tests ] && pytest --version` collapsed both states into one
    message — and once tests/ existed the message was simply false, which is
    how it was noticed."""
    gate = (REPO / "scripts" / "check.sh").read_text(encoding="utf-8")
    assert "no tests/ or pytest not installed" not in gate


def test_the_harness_gate_runs_the_attack_driver() -> None:
    """The instrument has to be wired to a gate, or it is a check nobody sees.

    Inverted from an assertion that named `scripts/check.sh`. It ran here
    until the two gates were separated: `.claude/` is the layer that writes
    this project, and a stage asserting that a PreToolUse hook still refuses a
    heredoc is not an answer to "is the software correct".

    Reads the script rather than running it — the gate invokes this file, so
    executing it here would recurse. That the wiring fires is established by
    defeating a guard and watching the gate go red, which a text check cannot
    do and does not pretend to.
    """
    gate = (REPO / ".claude" / "check.sh").read_text(encoding="utf-8")
    assert "tests/harness/attack.py" in gate, ".claude/check.sh runs no guard assertions"


def test_the_product_gate_does_not_reach_into_the_harness() -> None:
    """The separation, asserted in the direction that actually erodes.

    Nobody deletes a boundary deliberately; someone adds one convenient line.
    The product gate ran the guard assertions and wrote its success marker into
    `.claude/hooks/state/`, so a contributor without Claude Code could have
    their build fail on a layer they never run, and the dependency pointed from
    the thing being built into the thing building it.

    Reading across is fine — the harness may read `.gate-passed`. Writing
    across is not.
    """
    gate = (REPO / "scripts" / "check.sh").read_text(encoding="utf-8")
    code = "\n".join(line.split("#", 1)[0] for line in gate.splitlines())
    assert ".claude" not in code, (
        "scripts/check.sh references .claude/ outside a comment — the product "
        "gate must not read from, write to, or invoke the harness"
    )
    assert "tests/harness" not in code, (
        "scripts/check.sh runs a harness test; that is .claude/check.sh's job"
    )


# ------------------------------------------------------------------- runner


def main() -> int:
    tests = sorted(
        (name, obj) for name, obj in globals().items() if name.startswith("test_") and callable(obj)
    )
    failures: list[tuple[str, str]] = []
    for name, fn in tests:
        try:
            fn()
        except AssertionError as exc:
            failures.append((name, str(exc) or "assertion failed"))
            print(f"FAIL  {name}")
        except Exception as exc:  # a guard that crashes is a guard that is not running
            failures.append((name, f"{type(exc).__name__}: {exc}"))
            print(f"ERROR {name}")
        else:
            print(f"ok    {name}")

    print()
    if failures:
        print(f"{len(failures)} of {len(tests)} failed:")
        for name, why in failures:
            print(f"  {name}: {why}")
        return 1
    print(f"all {len(tests)} guard assertions hold")
    return 0


if __name__ == "__main__":
    sys.exit(main())
