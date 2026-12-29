"""Backstop for STACK.md §2.1 — the tool may not contain what it flags.

AST-based rather than regex-based on purpose: the project's own argument
(D-11) is that presence-of-a-token questions and structure questions are
different, and `shell=True` is a structure question. A grep here would be
the exact mistake the catalog is designed not to make.

Runs over src/secrev only. Exits 1 listing every violation; 0 when clean.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "secrev"

BANNED_CALLS = {
    "eval": "STACK.md §2.1 — no eval",
    "exec": "STACK.md §2.1 — no exec",
    "compile": "STACK.md §2.1 — no dynamic compilation",
    # Absent until M3.5, and a one-word bypass of every import rule below:
    # `__import__("socket")` needs no import statement to flag.
    "__import__": "STACK.md §2.1 — no dynamic import",
}
BANNED_ATTRS = {
    ("pickle", "load"): "STACK.md §2.1 — no pickle",
    ("pickle", "loads"): "STACK.md §2.1 — no pickle",
    ("marshal", "load"): "STACK.md §2.1 — no marshal",
    ("marshal", "loads"): "STACK.md §2.1 — no marshal",
    # `yaml` is handled by `ALLOWED_YAML_ATTRS` rather than by rows here. The
    # three that used to sit at this spot — `load`, `unsafe_load`, `full_load` —
    # left `load_all` and `unsafe_load_all` passing, both measured.
    # `importlib.import_module` is `__import__` with a nicer spelling.
    ("importlib", "import_module"): "STACK.md §2.1 — no dynamic import",
}

# Process execution through `os`, which had no entry at all until M3.5 — so
# `os.system(cmd)` passed a gate whose entire subject is process execution.
#
# **An allowlist since a third review, and the previous comment here said why
# it had to become one.** It read: "`os` is a large surface and its dangerous
# members cannot be enumerated with confidence... nothing here should read as
# though the question were closed." That was accurate and it stayed a denylist
# anyway, through two passes, because each round of bypasses was answered by
# widening the list that had just failed.
#
# The package calls exactly three `os` members — `os.replace` in `cli.py`, and
# `os.scandir` and `os.lstat` in `inventory.py`. (It said two until 2026-12-28,
# when the paragraph admitting `lstat` was added below without the count above it
# being touched: a second place stating the same thing, which is the defect this
# file keeps finding elsewhere.) `os.sep` is here for completeness and is never
# a call, so it never reaches the test below. A handful of permitted names
# against a module with several hundred is the difference between guessing at
# what is dangerous and stating what is used.
#
# `scandir` replaced `walk` on 2026-12-28, and `walk` is kept because this list
# is not the place to decide that: it is read-only enumeration either way, and
# `os.walk` is *implemented* on `scandir`, so permitting the wrapper while
# refusing the primitive it wraps would be a rule about spelling. The package
# stopped calling `walk` because `walk` classifies each entry with
# `DirEntry.is_dir()`, which **follows symlinks** — `STACK.md` §5's "never
# followed", defeated by the traversal rather than by anything in the catalog.
#
# `lstat` joined on 2026-12-28 with the rest of that change: it answers about the
# name rather than the destination, which is the one property every symlink rule
# here depends on, and `Path.lstat` cost a parsed `Path` per prefix where
# `os.lstat` takes the string (`inventory._as_text`). Same syscall, same
# exceptions, no path object.
ALLOWED_OS_ATTRS = frozenset({"lstat", "replace", "scandir", "walk", "sep"})

# Mappings that hold callables by name, where a subscript is a member lookup
# rather than an element access. `__dict__` is matched by suffix so it catches
# any object's, not just a module's.
NAMESPACE_LOOKUPS = frozenset({"globals", "locals", "vars", "sys.modules"})

# `subprocess` with an argument list is correct (`STACK.md` §2.1 forbids a shell
# *string*), but an argv whose first element is a shell and whose second is `-c`
# is a shell string wearing a list. Matched by shape rather than by a list of
# interpreter names alone: the `-c` is what makes the rest of the argv a script.
_SHELL_BINARIES = ("sh", "bash", "zsh", "dash", "ksh", "csh", "tcsh", "fish")
# **An allowlist, since a second review.** The denylist this replaces named six
# modules, and eleven further bypasses were measured walking past it: two
# third-party HTTP clients for egress, a foreign-function-interface module and a
# pseudo-terminal helper for process execution, a persistent-mapping module that
# deserialises the same way `pickle` does, and the async API's shell variant.
# Each is answered by one more row, and the next one is answered by the row
# after that — the denylist treadmill P3 exists to refuse, and which the `os`
# table's own comment already admitted this file was on. That table is now
# `ALLOWED_OS_ATTRS` below, which is where the admission was finally acted on
# rather than repeated.
#
# Note while editing this paragraph that the self-application guard reads it and
# cannot tell a module *named as a finding* from one being imported. It refused
# an earlier draft that spelled those client libraries out. Describing them is
# the right answer rather than widening the guard: what it protects is worth
# more than the phrasing, which is the same call `CLAUDE.md` records for its own
# setup-advice assertion.
#
# The allowlist is cheap here in a way it is not in general: `src/secrev`
# imports sixteen standard-library modules and one third-party package, and that
# list is stable because `STACK.md` makes a new runtime dependency a documented
# decision. So the set is small, and anything outside it is a question rather
# than an assumption.
#
# **The process module is no longer on this list, and taking it off took a
# `STACK.md` amendment rather than an edit here.** It was added in M3.5 after
# `test_clean_source_still_passes` failed: no module under `src/secrev` imports
# it, so omitting it had cost nothing there and looked like free strictness,
# while `scan()` is pointed at trees other than `src/secrev` and all five
# `subprocess` imports in this repository are in `scripts/` —
# `codeql_check.py`, `deps_audit.py`, `determinism_check.py`,
# `license_check.py`, `protected_snapshot.py` — each of which must invoke `git`,
# `pip-audit` or the CodeQL CLI. §2.1 forbade "subprocess with a shell string",
# not the module, so refusing the import enforced something stricter than the
# binding document, decided in a gate script rather than in the document.
#
# The fix was not to re-tighten it here. One flat allowlist over two trees meant
# the package **inherited a permission it has never used**, and an `import
# subprocess` added to `src/secrev/` passed the gate in silence — measured, and
# carried from `TASKS_M5.md` through two milestones' ledgers. §2.1 now states the
# per-tree rule and `TREE_IMPORTS` below implements it.
#
# Written as full dotted paths, so `importlib.metadata` is permitted while bare
# `importlib` is not: `importlib.import_module` is `__import__` with a nicer
# spelling, and `BANNED_ATTRS` already says so.
#
# `ast` joined in M4 and is not an amendment: `STACK.md` §2 already names it in
# the stdlib list this project uses, and §7 *requires* the structural source to
# sit behind a `Parser` interface with `ast` as the first implementation. The
# allowlist simply had no `src/` module importing it until now — the same shape
# as `subprocess` in M3.5, where the entry was missing rather than the rule.
#
# It is permitted here for the whole package because this list has no per-module
# scoping and inventing some would be a new mechanism inside a gate script. The
# narrower rule that actually matters — **only `parser.py` may import it**, or
# the interface §7 requires can be reached around without anyone noticing — is
# asserted in `tests/test_parser.py` instead.
ALLOWED_IMPORTS = frozenset(
    {
        "__future__",
        "argparse",
        "ast",
        "collections.abc",
        "dataclasses",
        "datetime",
        "hashlib",
        "importlib.metadata",
        "json",
        "os",
        "pathlib",
        "re",
        "sys",
        "tempfile",
        "tomllib",
        "typing",
        "unicodedata",
        "yaml",
    }
)

# What each tree may import **beyond** the shared set, and the whole reason this
# is a table rather than one flat allowlist (`STACK.md` §2.1, amended 2026-12-16;
# `BRIEF_M7.md` box E3).
#
# `PACKAGE` is empty on purpose, and that is the point of the change rather than
# an omission: `src/secrev/` gets the shared set and nothing more, so the
# property `recon.py`'s docstring has claimed since M1 — "no subprocess,
# anywhere" — is now enforced by the gate instead of asserted in prose.
#
# **A tree with no entry gets the shared set, never the union.** That polarity is
# H-1's, and the harness learned it again on 2026-12-16 when `READ_VALUE_FLAGS`
# had to refuse a command carrying no entry rather than trust it: a new tree
# arriving unlisted is refused its extras, which shows up as a failing scan
# someone reads, not as a permission nobody granted.
PACKAGE = "package"
SCRIPTS = "scripts"

TREE_IMPORTS: dict[str, frozenset[str]] = {
    PACKAGE: frozenset(),
    SCRIPTS: frozenset({"subprocess"}),
}

# The only `yaml` members this codebase uses. An allowlist rather than the three
# banned spellings it replaces, because `yaml.load`, `yaml.unsafe_load` and
# `yaml.full_load` were named while the two `_all` variants were not — and those
# contradict "safe_load only" as directly as the ones that were listed. Naming
# what is permitted needs no such foresight.
ALLOWED_YAML_ATTRS = frozenset({"safe_load", "YAMLError"})


def _import_allowed(module: str, tree: str = PACKAGE) -> bool:
    """Whether a file in `tree` may import this module.

    `secrev.*` by prefix: the package's own modules are the thing being checked,
    not a dependency, and enumerating them here would mean editing this file
    every time one is added.

    `tree` defaults to the **strictest** set rather than to the caller's tree,
    so a call site that forgets to pass one gets a refusal to read rather than a
    permission to miss.
    """
    if module in ALLOWED_IMPORTS or module.split(".", maxsplit=1)[0] == "secrev":
        return True
    return module in TREE_IMPORTS.get(tree, frozenset())


def _dotted(node: ast.AST) -> str:
    parts: list[str] = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
    return ".".join(reversed(parts))


class Visitor(ast.NodeVisitor):
    """Resolves names before testing them.

    The M3.5 rewrite. Before it, every check tested the *spelling* at the call
    site: a table keyed on `(module, attribute)` matched a fully-spelled call
    and missed the identical call reached through an import alias, or bound
    directly into the module namespace by a `from ... import ...`. Five of the
    nine measured bypasses were that single defect wearing different clothes,
    so they are closed by one mechanism rather than by five more table rows —
    which is the difference between answering P3 and postponing it. The
    concrete spellings live in `tests/test_self_check.py`, where they are
    executed rather than described.

    `aliases` maps a local name to the dotted path it was bound to, and every
    call resolves through it first. It records imports and simple assignments:
    `run = os.system` followed by `run(cmd)` was the last of eleven bypasses a
    second review measured still passing, and it was recorded here as a stated
    limit rather than closed. Six lines closed it, which is a poor trade against
    leaving a documented hole where the document is the only thing holding it.

    **The limit that remains, stated rather than hidden.** Only a name bound
    directly to a dotted path is followed. A member reached through a container,
    an element of a list, or the return value of a function is not — those are
    not enumerable, and pursuing them is the treadmill `ALLOWED_IMPORTS` exists
    to step off. What bounds the residue is that an aliased member must still
    come from an imported module, and the import allowlist decides which those
    are. A checker claiming more reach than it has is worse than one whose limit
    is written down.
    """

    def __init__(self, rel: str, tree: str = PACKAGE) -> None:
        self.rel = rel
        self.tree = tree
        self.hits: list[tuple[int, str]] = []
        self.aliases: dict[str, str] = {}

    def _flag(self, node: ast.AST, why: str) -> None:
        self.hits.append((getattr(node, "lineno", 0), why))

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self.aliases[alias.asname or alias.name.split(".")[0]] = alias.name
            if not _import_allowed(alias.name, self.tree):
                self._flag(
                    node,
                    f"import {alias.name} — not permitted in the {self.tree} tree "
                    "(STACK.md §2.1). A new runtime dependency is a STACK.md decision; "
                    "add it there first",
                )
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        mod = node.module or ""
        if not _import_allowed(mod, self.tree):
            self._flag(
                node,
                f"from {mod} import ... — not permitted in the {self.tree} tree "
                "(STACK.md §2.1). A new runtime dependency is a STACK.md decision; "
                "add it there first",
            )
        for alias in node.names:
            # `from os import *` binds every public name with no statement
            # naming any of them, so the alias map — and therefore every check
            # that resolves through it — sees nothing at all. There is no
            # spelling of this that can be resolved, which makes it a question
            # rather than a miss.
            if alias.name == "*":
                self._flag(
                    node,
                    f"from {mod} import * — STACK.md §2.1, a wildcard import binds names "
                    "this checker cannot resolve; import what is used",
                )
                continue
            dotted = f"{mod}.{alias.name}" if mod else alias.name
            self.aliases[alias.asname or alias.name] = dotted
            # No second test on the dotted form. Under the old denylist this is
            # where a submodule bound under an unexpected name was caught; under
            # an allowlist the check on `mod` above already decided it, and
            # testing `collections.abc.Callable` against a list of *modules*
            # would refuse a legitimate import of a name from a permitted one.
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        """Bind a plain name to the dotted path assigned to it.

        `run = os.system` binds `system` under a name no table can match, and
        `run(cmd)` then reaches `visit_Call` as a bare `ast.Name` whose id is in
        no list. Resolving it here means `ALLOWED_OS_ATTRS` does the work,
        rather than a new entry for every spelling of the rebinding.

        Only `name = <dotted>`. A tuple target, a subscript, or a call on the
        right is left alone: `_dotted` returns "" for anything that is not a
        Name or an Attribute chain, so those simply do not bind.
        """
        dotted = _dotted(node.value)
        if dotted:
            head, _, rest = dotted.partition(".")
            resolved = self.aliases.get(head, head)
            full = f"{resolved}.{rest}" if rest else resolved
            for target in node.targets:
                if isinstance(target, ast.Name):
                    self.aliases[target.id] = full
        self.generic_visit(node)

    def _check(self, node: ast.Call, dotted: str, shown: str) -> None:
        """`dotted` is the resolved path; `shown` is what the source wrote."""
        base, _, attr = dotted.rpartition(".")
        base = base.split(".")[0]
        if not base:
            return

        if why := BANNED_ATTRS.get((base, attr)):
            self._flag(node, f"{shown}() — {why}")

        # A banned builtin reached through the `builtins` module. `BANNED_CALLS`
        # is keyed on a bare name, so `builtins.eval(data)` arrived here as an
        # attribute on a module nothing had an opinion about, and passed.
        if base == "builtins" and (why := BANNED_CALLS.get(attr)):
            self._flag(node, f"{shown}() — {why}")

        # Allowlisted rather than listed: every `yaml` member but the two this
        # codebase uses is a question. `yaml.load_all` and `yaml.unsafe_load_all`
        # were both measured passing the three-row denylist this replaces.
        if base == "yaml" and attr not in ALLOWED_YAML_ATTRS:
            self._flag(
                node,
                f"{shown}() — STACK.md §2.1, yaml.safe_load only "
                f"(permitted: {', '.join(sorted(ALLOWED_YAML_ATTRS))})",
            )

        if base == "os" and attr not in ALLOWED_OS_ATTRS:
            self._flag(
                node,
                f"{shown}() — STACK.md §2.1, not in ALLOWED_OS_ATTRS "
                f"(permitted: {', '.join(sorted(ALLOWED_OS_ATTRS))})",
            )

        if base != "subprocess":
            return

        for kw in node.keywords:
            if kw.arg == "shell" and not (
                isinstance(kw.value, ast.Constant) and kw.value.value is False
            ):
                self._flag(node, f"{shown}(shell=...) — STACK.md §2.1, argument lists only")

        # The first argument, when it is definitely a string.
        #
        # This asked only whether it was an `ast.Constant`, and an interpolated
        # string is an `ast.JoinedStr`, so a formatted command went straight
        # through — the measured M3.5 bypass.
        #
        # The first repair was worse: demand a literal list and flag everything
        # else. That is allowlist polarity, which H-2 usually wants, and here it
        # is wrong — `subprocess.run(argv)` and `subprocess.run(build_argv())`
        # are the *correct* forms, and flagging them would fail the gate on good
        # code, which is how a rule ends up deleted. The control test caught it
        # one round after I wrote the hazard into that test's own docstring.
        #
        # So: flag what is certainly a string, not what is not certainly a list.
        # **The limit, stated rather than implied:** a string built by
        # concatenation, `%`, `.format()` or `.join()` is not recognised here.
        # Those are not enumerable, and `shell=` above is the check that
        # actually carries this rule.
        first = node.args[0] if node.args else None

        # An argv that *is* a shell string: `["/bin/sh", "-c", cmd]`. The list
        # form is the correct one and passes every check above, which is exactly
        # why this shape is worth naming — it satisfies the letter of "pass an
        # argument list" while handing a shell a script to parse.
        if isinstance(first, ast.List):
            head = first.elts[0] if first.elts else None
            binary = (
                head.value.rpartition("/")[2]
                if isinstance(head, ast.Constant) and isinstance(head.value, str)
                else ""
            )
            dash_c = any(
                isinstance(element, ast.Constant) and element.value == "-c"
                for element in first.elts[1:]
            )
            if binary in _SHELL_BINARIES and dash_c:
                self._flag(
                    node,
                    f"{shown}([{binary!r}, '-c', ...]) — STACK.md §2.1, an argv whose "
                    "first element is a shell and whose second is -c is a shell string",
                )

        if isinstance(first, ast.JoinedStr) or (
            isinstance(first, ast.Constant) and isinstance(first.value, str)
        ):
            self._flag(
                node,
                f"{shown}(<str>) — STACK.md §2.1, pass an argument list, not a string",
            )

    def visit_Call(self, node: ast.Call) -> None:
        func = node.func

        # `getattr(os, "system")(cmd)`. The callee is itself a call, so neither
        # branch below ever looked at it and the name never appears in the
        # source for a table to match. Flagged by *shape*: resolving an
        # attribute at runtime and calling the result is unreviewable by an AST
        # checker in principle, so it is a question rather than a miss.
        if (
            isinstance(func, ast.Call)
            and isinstance(func.func, ast.Name)
            and func.func.id == "getattr"
        ):
            self._flag(
                node,
                "getattr(...)() — STACK.md §2.1, a dynamically resolved callee "
                "cannot be checked; name the call directly",
            )

        # The same defect through a subscript instead of a call:
        # `os.__dict__["system"](cmd)` puts the Subscript in the callee
        # position, and `sys.modules["os"].system(cmd)` hides it one level down
        # as the *value* of the attribute. Neither leaves a dotted name for any
        # table to match, and both are the same statement as `getattr` above —
        # a name chosen at runtime.
        #
        # **Narrowed after the first version flagged four sites in this
        # package.** "Any subscripted callee" is `x[i].method()`, which is
        # ordinary Python: three of the four were *slices* — `text[5:].strip()`
        # — and a slice cannot name a member at all. A rule that fails on good
        # code is one someone deletes, which this file says two paragraphs
        # below about a different rule and which it had just done again.
        #
        # So: never a slice, and only when the thing being subscripted is a
        # namespace that holds callables. That list is a denylist over
        # namespaces and is stated as one — but it is a closed set in the
        # language rather than a guess about a library's surface, which is what
        # makes it different from the `os` table this file used to carry.
        subscript = (
            func
            if isinstance(func, ast.Subscript)
            else func.value
            if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Subscript)
            else None
        )
        if subscript is not None and not isinstance(subscript.slice, ast.Slice):
            holder = _dotted(subscript.value)
            if not holder and isinstance(subscript.value, ast.Call):
                holder = _dotted(subscript.value.func)
            if holder in NAMESPACE_LOOKUPS or holder.endswith("__dict__"):
                self._flag(
                    node,
                    f"{holder}[...]() — STACK.md §2.1, a member looked up in a namespace "
                    "cannot be checked; name the call directly",
                )

        if isinstance(func, ast.Name):
            if why := BANNED_CALLS.get(func.id):
                self._flag(node, f"{func.id}() — {why}")
            else:
                # A bare name can be a banned member imported directly.
                self._check(node, self.aliases.get(func.id, ""), func.id)

        if isinstance(func, ast.Attribute):
            shown = _dotted(func)
            head = shown.split(".")[0]
            resolved = self.aliases.get(head, head)
            self._check(node, f"{resolved}.{func.attr}", shown)

        self.generic_visit(node)


def tree_for(root: Path) -> str:
    """Which import permissions `root` is scanned under.

    Derived from the directory rather than passed in by each caller, so
    `check.sh` and the tests cannot disagree about which tree a path belongs to
    — the derivation problem `TASKS_M6.md` item 9 keeps finding in other places.

    Anything unrecognised is the **package** set, the strictest one. A directory
    that is neither tree is most likely a fixture or a temporary copy, and
    granting it the union of every tree's extras would make the permissive
    answer the default for exactly the inputs nobody reviewed.
    """
    return SCRIPTS if root.name == SCRIPTS else PACKAGE


def scan(root: Path, tree: str | None = None) -> list[str]:
    """Every violation under `root`, sorted by path.

    `tree` overrides the derivation for a caller that knows better — the tests
    scan a temporary directory *as* one tree or the other, and naming that
    directory `scripts` to get the derivation is not available to them:
    `CLAUDE.md` forbids a fixture directory named for a protected path, because
    the guards would then treat it as one.

    Split out from `main` in M3.5 so this can be tested at all. Until then the
    scan root was hard-coded to `src/secrev`, which meant the stage enforcing
    §2.1 could only ever be pointed at code that already passed it — so the one
    thing it could not check was itself. `tests/test_self_check.py` now runs it
    against a file built to defeat it.

    The fixture cannot live in `tests/fixtures/`: everything there is swept by
    the golden tests, so a file full of `eval` and `os.system` would churn
    `hits.jsonl` and `recon.json`. It is written to a temporary directory
    instead, which is why a path argument exists rather than a fixture path.
    """
    # Messages stay relative to the repository root for the default scan, so
    # `check.sh` output is unchanged; a scan outside the repo reports relative
    # to what it was given.
    base = ROOT if root.is_relative_to(ROOT) else root
    which = tree_for(root) if tree is None else tree

    violations: list[str] = []
    for path in sorted(root.rglob("*.py"), key=lambda p: p.as_posix()):
        rel = path.relative_to(base).as_posix()
        try:
            parsed = ast.parse(path.read_text(encoding="utf-8", errors="replace"), filename=rel)
        except SyntaxError as exc:  # a file that will not parse is its own failure
            violations.append(f"{rel}:{exc.lineno}: does not parse — {exc.msg}")
            continue
        visitor = Visitor(rel, which)
        visitor.visit(parsed)
        violations.extend(f"{rel}:{line}: {why}" for line, why in visitor.hits)

    return violations


def _tree_argument(args: list[str]) -> tuple[list[str], str | None, str | None]:
    """Pull `--tree NAME` out of `args`: the rest, the name, and why not.

    Extracted from `main` so the two usage errors and the widening refusal below
    share one "print it and exit 2" path rather than three — which is also what
    keeps `main` within the return-statement limit instead of the limit being
    raised to fit a new check.
    """
    if "--tree" not in args:
        return args, None, None
    index = args.index("--tree")
    if index + 1 >= len(args):
        return args, None, "--tree needs a value"
    tree = args[index + 1]
    if tree not in TREE_IMPORTS:
        known = ", ".join(sorted(TREE_IMPORTS))
        return args, None, f"unknown tree: {tree} (known: {known})"
    return args[:index] + args[index + 2 :], tree, None


def _widening_refusal(root: Path, tree: str) -> str | None:
    """Why `--tree tree` may not be honoured for `root`, or `None` if it may.

    **The flag could widen, and that was measured rather than argued** (external
    review, 2026-12-17): `self_check.py src/secrev --tree scripts` exited 0, so
    the package could be scanned under the scripts tree's extras — `subprocess`
    among them. A copy of the package carrying `import subprocess` was refused
    without the flag and **permitted with it**, exit 1 against exit 0, with a
    clean tree as the control so the 0 means the scan ran. E3's promise that the
    package may not import `subprocess` rested on no caller ever passing the
    flag, and nothing checked that — the permissive answer coming from an input
    nobody validated, which is H-1 in the one file that enforces §2.1.

    The rule is narrowing-only where it matters. A requested tree whose extras
    are a **subset** of the derived tree's can only refuse more, so it is always
    honoured. A widening override is honoured **only outside this repository**,
    where there is no reliable directory name to derive from and nothing scanned
    ships: `tests/test_self_check.py` scans temporary directories as the scripts
    tree, and cannot name one `scripts` because the guards treat that spelling
    as a protected path. Inside the repository the tree comes from the directory
    and never from argv.

    The comparison reads `TREE_IMPORTS` instead of ordering the trees by hand,
    so a third tree is placed by its own entry rather than by someone
    remembering this function exists.
    """
    derived = tree_for(root)
    if TREE_IMPORTS[tree] <= TREE_IMPORTS[derived]:
        return None
    if not root.is_relative_to(ROOT):
        return None
    extra = ", ".join(sorted(TREE_IMPORTS[tree] - TREE_IMPORTS[derived]))
    return (
        f"--tree {tree} would widen the permissions for {root}, which derives "
        f"{derived} from its directory: it adds {extra}. Inside this repository "
        "the tree is derived and not argued for — code that ships may only be "
        "narrowed from the command line (STACK.md §2.1, H-1)."
    )


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv

    # `--tree NAME` overrides the directory-name derivation. It exists because
    # the derivation is a heuristic on a *name*, and a caller pointed at a copy,
    # a temporary directory or a renamed tree has to be able to correct it —
    # `tests/test_self_check.py` is exactly that caller, and it cannot get the
    # derivation by naming its directory `scripts`, which `CLAUDE.md` forbids
    # for fixtures because the guards treat such a name as a protected path.
    #
    # An unknown name is a usage error rather than a silent fallback to the
    # strict set: `--tree scripst` asking for leniency and receiving silence
    # would be a check that ran under rules nobody chose (H-1, H-9).
    #
    # A **known** name was not enough, and `_widening_refusal` below is why: the
    # flag could hand the package the scripts tree's extras, so what it may do
    # is now bounded by direction rather than by spelling.
    args, tree, usage_error = _tree_argument(args)
    if usage_error is not None:
        print(usage_error, file=sys.stderr)
        return 2

    root = Path(args[0]).resolve() if args else SRC

    if not root.is_dir():
        if args:
            # A path given explicitly and missing is a usage error, exit 2 per
            # `STACK.md` §3. Reporting "nothing to check" for a path someone
            # named would be a clean result from a check that never ran (H-1).
            print(f"no such directory: {root}", file=sys.stderr)
            return 2
        print("no src/secrev — nothing to check")
        return 0

    if tree is not None:
        refusal = _widening_refusal(root, tree)
        if refusal is not None:
            print(refusal, file=sys.stderr)
            return 2
        if tree != tree_for(root):
            # A scan that ran under overridden permissions says so, so a reader
            # of a green result later knows which rules produced it.
            print(f"scanning under the {tree} tree's permissions (--tree)", file=sys.stderr)

    violations = scan(root, tree)
    if violations:
        print("self-application violations (STACK.md §2.1 / NFR-4):", file=sys.stderr)
        for violation in violations:
            print(f"  {violation}", file=sys.stderr)
        print(
            "\nA scanner that flags these and then calls them is not credible.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
