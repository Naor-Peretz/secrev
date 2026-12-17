"""`scripts/self_check.py`, the stage that enforces STACK.md §2.1.

**This file did not exist until M3.5, and that is the finding.** The script has
been in the gate since M0, referenced by `check.sh`, `attack.py` and the CodeQL
config, and nothing ever tested it. A check nobody has tried to defeat is an
assumption rather than a control (H-8), and this one is the project's own gate.

P3 says a denylist is a finding until proven otherwise, and `self_check.py` was
a denylist three times over: banned call names, banned `(head, attr)` pairs, and
banned import module strings. Each list is exact, so each was bypassed by
spelling the same thing differently. The founding finding of this project was a
denylist bypass.

**Two of the three are allowlists since a second review**, which measured eleven
further bypasses walking past the M3.5 lists — among them two `yaml` loaders
that contradict "safe_load only" and were simply not on the list of three that
were. Imports are now checked against `ALLOWED_IMPORTS` and `yaml` members
against `ALLOWED_YAML_ATTRS`.

**Imports are per tree since M7**, so a failure here may be about *where* a file
is rather than what it imports: `TREE_IMPORTS` adds `subprocess` for `scripts/`
and nothing for the package, and a directory that is neither gets the shared set
alone. `check()` takes the tree explicitly because the checker derives it from
the directory's name and a fixture directory may not be named `scripts`.

What remains a denylist is the `os` table, and
`self_check.py` says so at the point where it is defined rather than leaving a
reader to notice.

Run as a subprocess rather than imported, following `test_codeql_check.py`: the
Definition of done asks for a fixture "asserted to exit 1", and an exit code is
what a subprocess gives.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "self_check.py"


def check(target: Path, tree: str | None = None) -> subprocess.CompletedProcess[str]:
    """Run the checker over `target`.

    `tree` picks the import permissions (`STACK.md` §2.1 is per tree since M7).
    It has to be passed explicitly here: the checker derives the tree from the
    directory's name, and a fixture directory may not be named `scripts`
    (`CLAUDE.md` — the guards would treat it as a protected path).
    """
    argv = [sys.executable, str(SCRIPT), str(target)]
    if tree is not None:
        argv += ["--tree", tree]
    return subprocess.run(  # noqa: S603 - fixed argv, no shell
        argv,
        capture_output=True,
        text=True,
        check=False,
    )


def write(tmp_path: Path, body: str) -> Path:
    (tmp_path / "sample.py").write_text(body, encoding="utf-8")
    return tmp_path


# Each entry is a spelling of something STACK.md §2.1 forbids, written the way
# it actually gets written rather than the way the denylist expects. Every one
# of these passed the M3.5 checker cleanly.
BYPASSES: list[tuple[str, str]] = [
    # The head is the alias, so ("yaml", "load") never matches.
    ("aliased-yaml", "import yaml as y\n\ndef f(t):\n    return y.load(t)\n"),
    # Module "yaml" is not a banned *import*, and the call is a bare Name.
    ("from-import-yaml", "from yaml import load\n\ndef f(t):\n    return load(t)\n"),
    # Same route, and os.system is not in any list to begin with.
    ("from-import-os-system", "from os import system\n\ndef f(c):\n    return system(c)\n"),
    ("os-system", "import os\n\ndef f(c):\n    return os.system(c)\n"),
    # A Name call the banned-call list does not name.
    ("dunder-import", 'def f():\n    return __import__("socket")\n'),
    (
        "importlib",
        'import importlib\n\ndef f():\n    return importlib.import_module("socket")\n',
    ),
    # The head is "sp", so the subprocess branch never runs.
    (
        "aliased-subprocess",
        "import subprocess as sp\n\ndef f(c):\n    return sp.run(c, shell=True)\n",
    ),
    # args[0] is a JoinedStr, and the check tests for ast.Constant.
    (
        "fstring-argv",
        'import subprocess\n\ndef f(x):\n    return subprocess.run(f"rm {x}")\n',
    ),
    # The module key is "urllib", not "urllib.request".
    ("from-import-urllib", "from urllib import request\n\ndef f():\n    return request\n"),
    # --- the eleven a second review measured passing the M3.5 checker ---
    #
    # The first two are the sharpest: `BANNED_ATTRS` named `load`,
    # `unsafe_load` and `full_load`, and these two say the same thing with four
    # more characters. A list of three that omits two is not a narrower rule,
    # it is the same rule with a hole.
    ("yaml-load-all", "import yaml\n\ndef f(t):\n    return yaml.load_all(t)\n"),
    ("yaml-unsafe-load-all", "import yaml\n\ndef f(t):\n    return yaml.unsafe_load_all(t)\n"),
    # `BANNED_CALLS` is keyed on a bare name, so reaching the same builtin
    # through its module was an attribute on a module nothing had an opinion on.
    ("builtins-eval", "import builtins\n\ndef f(x):\n    return builtins.eval(x)\n"),
    # The callee is itself a call, so neither branch of `visit_Call` looked at
    # it, and the name never appears in the source for a table to match.
    ("getattr-callee", 'import os\n\ndef f(c):\n    return getattr(os, "system")(c)\n'),
    # Bound to a local name. The alias map recorded imports and not assignments.
    ("assignment-alias", "import os\n\ndef f(c):\n    run = os.system\n    return run(c)\n"),
    # Process execution through modules no table named.
    (
        "asyncio-shell",
        "import asyncio\n\ndef f(c):\n    return asyncio.create_subprocess_shell(c)\n",
    ),
    ("pty-spawn", "import pty\n\ndef f(c):\n    return pty.spawn(c)\n"),
    ("ctypes-cdll", "import ctypes\n\ndef f(c):\n    return ctypes.CDLL(None).system(c)\n"),
    # Egress through clients the six-module import denylist did not name. It
    # named four; there are more than four.
    ("third-party-client", "import httpx\n\ndef f(u):\n    return httpx.get(u)\n"),
    ("client-submodule", "from urllib3 import PoolManager\n\ndef f():\n    return PoolManager()\n"),
    # Deserialisation with the same machinery under a different name.
    ("shelve-open", 'import shelve\n\ndef f():\n    return shelve.open("x")\n'),
    # --- the four a third review measured passing the allowlist rewrite ---
    #
    # A wildcard binds every public name while naming none, so the alias map —
    # and every check that resolves through it — sees nothing.
    ("wildcard-import", "from os import *\n\ndef f(c):\n    return system(c)\n"),
    # The callee is a subscript, so no dotted name exists for a table to match.
    # Two spellings of one defect, and the same defect `getattr(...)()` is.
    (
        "modules-subscript",
        'import sys\n\ndef f(c):\n    return sys.modules["os"].system(c)\n',
    ),
    ("dict-subscript", 'import os\n\ndef f(c):\n    return os.__dict__["system"](c)\n'),
    # An argument list is the *correct* form and passes every other check, which
    # is what makes this one worth naming: it is a shell string wearing a list.
    (
        "argv-shell",
        'import subprocess\n\ndef f(c):\n    return subprocess.Popen(["/bin/sh", "-c", c])\n',
    ),
]


@pytest.mark.parametrize(("name", "body"), BYPASSES, ids=[name for name, _ in BYPASSES])
def test_a_known_bypass_is_caught(name: str, body: str, tmp_path: Path) -> None:
    """E1. Every one of these exited 0 against the pre-M3.5 checker.

    That is the assertion the Definition of done asks to be recorded: the
    fixture is not hypothetical, it is nine spellings that were measured
    passing a gate whose entire purpose is to refuse them.
    """
    result = check(write(tmp_path, body))
    assert result.returncode == 1, f"{name} was not caught:\n{result.stdout}{result.stderr}"


def test_the_whole_fixture_exits_one(tmp_path: Path) -> None:
    """All nine in one file, which is the Definition of done's literal wording."""
    result = check(write(tmp_path, "".join(body for _, body in BYPASSES)))
    assert result.returncode == 1


def test_clean_source_still_passes(tmp_path: Path) -> None:
    """The control. A checker that refuses everything is not a checker, and
    with a denylist widening into a prefix test it is genuinely possible to
    start flagging `yaml.safe_load` or `subprocess.run([...])`.

    **Scanned as the `scripts` tree since M7**, because that is where this body
    belongs: §2.1 now refuses `subprocess` outright under `src/secrev/` and
    keeps the argument-list rule for `scripts/`, so the thing under test here —
    that a correct `subprocess.run([...])` is not mistaken for a shell string —
    only has a tree to be correct in. This test is also why `subprocess` was
    allowlisted at all in M3.5; the per-tree split is what finally let that
    permission sit where it is used instead of over the whole codebase.
    """
    body = (
        "import subprocess\n"
        "import yaml\n"
        "\n"
        "def build_argv(name):\n"
        "    return ['ls', name]\n"
        "\n"
        "def f(path, argv):\n"
        "    data = yaml.safe_load(path.read_text(encoding='utf-8'))\n"
        "    subprocess.run(['ls', '-l'], check=False)\n"
        "    subprocess.run(build_argv('x'), check=False)\n"
        "    return subprocess.run(argv, check=False), data\n"
    )
    result = check(write(tmp_path, body), tree="scripts")
    assert result.returncode == 0, f"{result.stdout}{result.stderr}"


def test_the_package_may_not_import_subprocess(tmp_path: Path) -> None:
    """`BRIEF_M7.md` box E3 / `TASKS_M7.md` item 2, carried from `TASKS_M5.md`.

    Nothing under `src/secrev/` imports a process module, and `recon.py`'s
    docstring has advertised that since M1 — but one flat allowlist over two
    trees meant the package *inherited* `scripts/`'s permission, so an `import
    subprocess` added there passed the gate in silence. Measured before the fix,
    which is the only reason it is known rather than assumed.

    Both spellings, because `from subprocess import run` resolves through a
    different visitor method, and the import allowlist is what bounds every
    alias check that follows it.
    """
    for body in ("import subprocess\n", "from subprocess import run\n"):
        result = check(write(tmp_path, body), tree="package")
        assert result.returncode == 1, (
            f"the package tree accepted {body.strip()!r} — §2.1's per-tree rule "
            f"is not in force: {result.stdout}{result.stderr}"
        )
        assert "not permitted in the package tree" in result.stderr, (
            f"refused without naming the tree, so a reader cannot tell this from "
            f"a repository-wide ban: {result.stderr!r}"
        )


def test_scripts_may_still_import_subprocess(tmp_path: Path) -> None:
    """The other half, and the half that makes the first one a *split*.

    Without this, refusing `subprocess` everywhere passes the test above while
    breaking five scripts that must invoke `git`, `pip-audit` and the CodeQL
    CLI — and `STACK.md` §2.1 has always permitted an argument list. A one-sided
    pair would not tell a split from a ban.
    """
    result = check(write(tmp_path, "import subprocess\n"), tree="scripts")
    assert result.returncode == 0, (
        "the scripts tree refuses subprocess, which is a repository-wide ban "
        f"wearing a table: {result.stdout}{result.stderr}"
    )


def test_an_unknown_tree_is_a_usage_error(tmp_path: Path) -> None:
    """A misspelled `--tree` must not quietly fall back to a default.

    Asking for leniency and receiving silence is a check that ran under rules
    nobody chose: the scan would pass or fail for reasons the caller did not
    pick, and the caller would read the result as an answer to the question they
    asked (H-1, H-9). Exit 2 per `STACK.md` §3 — the tool did not run.
    """
    result = check(write(tmp_path, "import json\n"), tree="scripst")
    assert result.returncode == 2, f"a misspelled tree was accepted: {result.stdout}{result.stderr}"
    assert "unknown tree" in result.stderr


REPO = SCRIPT.parent.parent
PACKAGE_DIR = REPO / "src" / "secrev"
SCRIPTS_DIR = REPO / "scripts"


def _refusals(result: subprocess.CompletedProcess[str]) -> list[str]:
    return [line for line in result.stderr.splitlines() if "not permitted" in line]


def test_tree_may_not_widen_the_permissions_of_code_that_ships() -> None:
    """`--tree` could hand the package the scripts tree's extras.

    Measured by an external review on 2026-12-17: this invocation exited **0**,
    so a copy of the package carrying `import subprocess` was refused without the
    flag and permitted with it. E3's promise — no `subprocess` under
    `src/secrev` — held only while no caller passed the flag, and nothing
    checked that, which is the permissive answer arriving from an input nobody
    validated (H-1) in the one file that enforces §2.1.

    The control is the test below: the same flag naming the tree the directory
    already derives is still honoured, so exit 2 here is the **widening** and not
    the presence of a flag.
    """
    result = check(PACKAGE_DIR, tree="scripts")
    assert result.returncode == 2, (
        f"the package accepted the scripts tree's permissions: {result.stdout}{result.stderr}"
    )
    assert "would widen" in result.stderr
    assert "subprocess" in result.stderr, (
        f"the refusal must name what it would have added: {result.stderr!r}"
    )


def test_tree_naming_the_derived_set_is_still_honoured() -> None:
    """The control for the assertion above."""
    result = check(PACKAGE_DIR, tree="package")
    assert result.returncode == 0, f"{result.stdout}{result.stderr}"


def test_tree_may_still_narrow_inside_the_repository() -> None:
    """Narrowing can only refuse more, so it stays available — and it bites.

    Both runs exit 1, because the scripts tree already fails on imports of its
    own (`TASKS_M7.md` item 14), so the exit code cannot tell these two apart.
    The count of refusals can: under the package's permissions the five
    `subprocess` imports in that tree join the ones it fails on anyway.
    """
    derived = _refusals(check(SCRIPTS_DIR))
    narrowed = _refusals(check(SCRIPTS_DIR, tree="package"))
    assert len(narrowed) > len(derived), (
        f"narrowing changed nothing: {len(derived)} refusals either way"
    )
    assert any("subprocess" in line for line in narrowed)


def test_a_widened_scan_outside_the_repository_announces_itself(tmp_path: Path) -> None:
    """Outside the repository the widening is honoured, and it says so.

    Nothing outside ships and there is no directory name to derive from — this
    file's own helper is the caller, since a fixture directory may not be named
    `scripts`. A green result is still only meaningful if a reader can tell which
    rules produced it, so the run prints the tree it ran under.
    """
    assert not tmp_path.is_relative_to(REPO), (
        f"pytest's tmp_path is inside the repository ({tmp_path}), so this test "
        "would measure the inside-the-repository rule instead"
    )
    result = check(write(tmp_path, "import subprocess\n"), tree="scripts")
    assert result.returncode == 0, f"{result.stdout}{result.stderr}"
    assert "--tree" in result.stderr


def test_ordinary_subscripting_is_not_a_namespace_lookup(tmp_path: Path) -> None:
    """The control this needed and did not have, written from the damage.

    The rule that catches `os.__dict__["system"](cmd)` was first written as "any
    subscripted callee", which is `x[i].method()` — ordinary Python. It flagged
    four sites in `src/secrev`, and three of them were *slices*, where no member
    is being named at all.

    These four lines are those sites, copied rather than invented: a dict of
    lists being appended to, and three string slices with a method called on the
    result. A checker that refuses them is one someone switches off, which this
    file's own `_check` warns about in the paragraph about argument lists.
    """
    body = (
        "def f(blocks, key, path, line, text, left, right):\n"
        "    blocks[key].append(line)\n"
        "    suffix = path[path.rfind('.'):].lower()\n"
        "    span = line[left:right].strip()\n"
        "    rest = text[5:].strip()\n"
        "    return suffix, span, rest\n"
    )
    result = check(write(tmp_path, body))
    assert result.returncode == 0, f"{result.stdout}{result.stderr}"


def test_the_originally_covered_spellings_are_still_caught(tmp_path: Path) -> None:
    """Widening the checker must not lose what it already had. These are the
    forms the pre-M3.5 denylist did catch."""
    for body in (
        "def f(x):\n    return eval(x)\n",
        "import pickle\n\ndef f(b):\n    return pickle.loads(b)\n",
        "import yaml\n\ndef f(t):\n    return yaml.load(t)\n",
        'import subprocess\n\ndef f():\n    return subprocess.run("ls", shell=True)\n',
    ):
        result = check(write(tmp_path, body))
        assert result.returncode == 1, f"regressed on:\n{body}"
