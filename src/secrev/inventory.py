"""The deterministic file walk. STACK.md §5, implementing NFR-3.

This is the first module in the package on purpose. `recon.py` and `sweep.py`
are both consumers of the walk, so every rule fixed here they inherit, and
every rule got wrong here they would each have to work around. These are also
the decisions that cannot be corrected afterwards: a hash that changes because
a filename was stored in a different normalisation invalidates verifications
recorded months earlier, and nothing about the failure points at Unicode (D-4).

The rules, and what each one is actually defending against:

  Traversal order — collect, then sort on the POSIX path string. `os.walk`
  order is stable on one machine and one filesystem, which is precisely why
  emitting it survives review and then diverges in CI.

  Path normalisation — NFC before use, comparison or hashing. Not because
  "macOS gives NFD": APFS preserves whatever normalisation it was given and is
  merely insensitive on lookup, and it was HFS+ that stored a decomposed form.
  The rule is needed because decomposed names exist and travel — authored on
  HFS+, or by a tool that emits NFD — and survive onto any filesystem. See
  STACK.md §5, which carries the correction and the one divergence normalising
  cannot fix.

  Line endings — CRLF to LF before hashing, line numbers against the original.
  A checkout with autocrlf on must not invalidate the whole ledger.

  Symlinks — recorded, never followed. One pointing outside the root is a
  finding in its own right rather than a file to read (P9).

  Exclusions — applied, and recorded as applied. A reader cannot tell an empty
  `.git/` from a skipped one unless told.

  Binary — more than 5% non-text bytes in the first 8 KiB, never the extension.
  Inventoried, not swept, and named in `coverage_gaps` so a skipped file is
  stated rather than absent.

  This said "a NUL byte in the first 8 KiB" until a fifth reading, which is the
  rule a `STACK.md` §5 amendment replaced in this same milestone — after one
  byte in a comment was shown to remove a whole file from review. A docstring
  is where a reader goes to learn what a module decides, so a superseded rule
  stated here is worse than one stated anywhere else in the file: it is read
  first and by someone who has come to change the thing it describes.
"""

from __future__ import annotations

import hashlib
import os
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

# STACK.md §5. Directory names, matched exactly, at any depth.
#
# Exact names rather than a `.venv*` / `*_cache` pattern: a pattern is a
# denylist over a shape (P3), while a named directory is auditable and is
# reported verbatim in `recon.json`. The tool caches and `.venv-audit` were
# added after the first recon against a real repository reported 1952 files
# and 703,763 lines for this one — see §5, which carries the reasoning.
EXCLUDED_DIRS = frozenset(
    {
        ".git",
        "node_modules",
        ".venv",
        ".venv-audit",
        "venv",
        "__pycache__",
        "dist",
        "build",
        ".mypy_cache",
        ".ruff_cache",
        ".pytest_cache",
        ".tox",
        ".nox",
        ".eggs",
    }
)

BINARY_SNIFF_BYTES = 8192

# STACK.md §5. A file larger than this is inventoried, recorded as skipped, and
# never read.
#
# Not a defence against superlinear time. That sentence stood here while three
# patterns besides `log.sensitive` were still quadratic, on the strength of a
# timing check that measured one pattern with `re.search` — which returns at the
# first match, where `sweep.py` uses `finditer` and pays the retry at every
# start position. The claim was true of the rule that had been demonstrated and
# false of the catalog. `tests/test_catalog_timing.py` now measures every
# pattern and every surface kind under the model the sweep actually uses.
#
# What this bounds is what a *hostile file* can cost once the rules are linear.
# Measured after the four remaining bounds landed: the whole catalog costs about
# 2.5 ms/KiB against a crafted single line, so 5 MiB is roughly 13 seconds — not
# the 8 the earlier note gave, which was derived from the same defective
# measurement.
#
# 5 MiB because the bound's own cost is a coverage gap. Real source is rarely
# this large and minified bundles can be, so a tighter cap would hide exactly
# the shipped artifact a reviewer most needs to open. A file past it is recorded
# in `too_large`, named in `coverage_gaps`, and — when its extension says code —
# makes the run exit 2 rather than reporting a clean review.
MAX_FILE_BYTES = 5 * 1024 * 1024

# The two `st_mode` bits that say "this is a symlink", spelled out rather than
# imported from `stat`: a new import into the package tree is a `STACK.md` §2.1
# decision, and one needed for two constants is not worth that. They are the same
# values `Path.is_symlink()` compares, which `_dangling_escapes` cannot call —
# 3.12 raises `EACCES` from it and 3.14 suppresses the same error and returns
# `False`, so the two interpreters disagree and this function exists to make them
# agree. `lstat` raises on both.
_S_IFMT = 0o170000
_S_IFLNK = 0o120000

# Extension to language. One map, owned here, because two consumers need the
# identical answer and a second copy would drift: `recon.py` reports
# `by_language`, and `sweep.py` decides whether a pattern carrying
# `languages: [python]` applies to a file. If those two disagreed about what
# "python" means, a rule would be reported as covering a file it never ran
# against — a coverage claim with nothing behind it, which is the failure this
# project exists to notice.
#
# Extension only, deliberately. Shebang sniffing would make the answer depend
# on file content and give an extensionless script a language on one machine
# and not another; `recon.json` is a deterministic artifact (NFR-3), so the
# classification has to be a pure function of the path.
LANGUAGE_BY_SUFFIX = {
    ".py": "python",
    ".pyi": "python",
    ".js": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    # ESM and CommonJS TypeScript. Added in M5 with the closure's ESM rewrite:
    # `import … from "./x.mjs"` resolves to `x.mts`, and a member whose language
    # the map does not know is reported as "an extension naming no language",
    # which would be false of a file that is plainly TypeScript.
    ".mts": "typescript",
    ".cts": "typescript",
    ".rb": "ruby",
    ".go": "go",
    ".rs": "rust",
    ".sh": "shell",
    ".bash": "shell",
    ".zsh": "shell",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".json": "json",
    ".toml": "toml",
    ".md": "markdown",
    ".txt": "text",
    ".cfg": "ini",
    ".ini": "ini",
}


# What reaches an agent's context as text, by language (M5, BRIEF_M5.md §6 Q3).
#
# The instruction layer applies to markdown, text, JSON, YAML and TOML. Not
# because of what the formats *are* — a YAML file is not prose — but because of
# what an agent reads out of them: a `description:` line in skill frontmatter, a
# `"description"` in a plugin manifest, a tool description in an MCP
# configuration. `sweep` is line-oriented, so a description line in YAML is
# examined like any other line and no extractor is needed.
PROSE_LANGUAGES = frozenset({"markdown", "text", "json", "yaml", "toml"})

# Suffixes that are prose an agent reads and that `LANGUAGE_BY_SUFFIX` does not
# name. **`.mdc` is the reason this exists and the reason the decision was not a
# `languages` list in the YAML** (§6 Q3): Cursor's rules files are prose an agent
# reads as instruction, `language_of` returns `None` for them, and a pattern
# shipped with `languages: [markdown]` would have skipped every one of them in
# silence. One function to correct when the next format appears, rather than a
# list in each pack.
#
# Not added to `LANGUAGE_BY_SUFFIX` instead, deliberately: that map decides
# `recon.json`'s `by_language` counts and which code patterns run, and calling
# `.mdc` "markdown" there would change both for a reason that has nothing to do
# with either.
PROSE_SUFFIXES = frozenset({".mdc"})


def is_prose(path: str) -> bool:
    """Whether this file's content reaches an agent's context as text (P8).

    **One definition, two consumers** (§6 Q3, Q4, and A7 asks for exactly this):
    `sweep` uses it to decide where the instruction pack applies, and
    `closure.json` uses it for its prose inventory. If those two disagreed, the
    inventory would list files the instruction pack never ran on, or the reverse
    — a discrepancy nothing would report, which is the same reason
    `language_of` and `split_lines` live here rather than in each consumer.

    Suffix only, like `language_of`, so the answer stays a pure function of the
    path and `closure.json` stays deterministic (NFR-3).
    """
    suffix = path[path.rfind(".") :].lower() if "." in path.rsplit("/", 1)[-1] else ""
    return suffix in PROSE_SUFFIXES or language_of(path) in PROSE_LANGUAGES


# Languages in the map above that hold no entry points of their own — prose,
# data and configuration. Every other language in the map is code.
#
# Here beside the map rather than in a consumer, for the reason the map itself is
# here (H-7): `recon.py` asks it to say which code languages no rule set reads,
# and `closure.py` asks it to say what a closure member *is*. Two copies would
# be two meanings of "code", and the two artifacts are read side by side — a
# language counted as code in one and as data in the other is a coverage claim
# with nothing behind it. It was a private constant in `recon.py` until M5,
# which was correct while there was one consumer.
NOT_CODE_LANGUAGES = frozenset({"ini", "json", "markdown", "text", "toml", "yaml"})


def language_of(path: str) -> str | None:
    """The language for a relative POSIX path, or None when unrecognised.

    None rather than a guess: an unknown extension is a real state, and
    `recon.json` reports it as one. Inventing "text" for everything would make
    the coverage-gap line (FR-3.8) claim reach the tool does not have.
    """
    suffix = path[path.rfind(".") :].lower() if "." in path.rsplit("/", 1)[-1] else ""
    return LANGUAGE_BY_SUFFIX.get(suffix)


def glob_to_regex(glob: str) -> re.Pattern[str]:
    """Glob semantics for relative POSIX paths, fixed here because nothing else
    fixes them.

    Here rather than in a candidate source because two sources need the
    identical answer: `paths_exclude` in the catalog and `files` in the surface
    kinds. A second copy would be a second meaning of `**`, and a kind and a
    pattern reading the same glob differently is a coverage claim with nothing
    behind it — the same reason `language_of` lives here.

    Neither stdlib option is right. `fnmatch` lets `*` cross `/`, so
    `**/test_*.py` would not match a top-level `test_x.py` while `tests/*`
    would match `tests/a/b.py`. `PurePath.match` does not treat `**` as
    recursive at all, and `PurePath.full_match` arrived in 3.13 while
    `STACK.md` §1 pins 3.11. So the translation is explicit:

        `**/`  any number of leading directory segments, including none
        `**`   anything, crossing `/`
        `*`    anything within one segment
        `?`    one character within one segment

    which is the semantics a reader of `tests/**` and `**/test_*.py` expects.
    The choice is visible in every golden file, so it is written down rather
    than inherited from whichever helper was reached for.
    """
    out: list[str] = []
    index = 0
    while index < len(glob):
        char = glob[index]
        if glob.startswith("**/", index):
            out.append("(?:[^/]+/)*")
            index += 3
        elif glob.startswith("**", index):
            out.append(".*")
            index += 2
        elif char == "*":
            out.append("[^/]*")
            index += 1
        elif char == "?":
            out.append("[^/]")
            index += 1
        else:
            out.append(re.escape(char))
            index += 1
    return re.compile(f"^{''.join(out)}$")


def split_lines(text: str) -> list[str]:
    """`text` split into lines the way an editor counts them: at CRLF, CR and
    LF, and nowhere else. The terminators are discarded.

    One definition for every consumer of the walk, here beside `language_of`
    and `glob_to_regex` for their reason: a pattern's line, a surface's line
    and `recon.json`'s line count must agree, and a second copy would drift.

    Not `str.splitlines`, which also breaks on vertical tab and form feed
    (U+000B, U+000C), U+001C to U+001E, U+0085, U+2028 and U+2029. A form
    feed — `^L`, which Python source does contain — would shift every later
    line number and window against what an editor shows, and `STACK.md` §5
    says line numbers are reported against the original. Found in the
    TASK-M2-007 review; fixed by owner decision.

    Discarding the terminators keeps the other half of §5: a window joined
    with LF is the same bytes whatever the file used, so a checkout with
    `autocrlf` on does not re-identify every candidate.
    """
    parts = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if parts[-1] == "":
        parts.pop()
    return parts


@dataclass(frozen=True, order=True)
class FileEntry:
    """One inventoried path. Frozen so equality is the whole record.

    `path` is relative to the target root, POSIX-separated and NFC-normalised.
    Never absolute: an absolute path in a deterministic output makes the result
    depend on where the target happened to be checked out.
    """

    path: str
    size: int
    is_binary: bool
    is_symlink: bool
    symlink_target: str | None
    escapes_root: bool
    sha256: str | None

    # False when the file is there and the tool was not permitted to read it.
    #
    # Recorded rather than skipped, and rather than raised. Raising was the
    # M3.5 finding: one `chmod 000` file ended the walk, so a target could hide
    # an entire tree behind a single unreadable file. Skipping silently would
    # be worse — "I did not read this file" and "I read it and found nothing"
    # are different states, and collapsing them is the H-1 failure this project
    # exists to notice, turned on the tool instead of on the harness.
    #
    # `sha256` is None and `is_binary` is False on such an entry, because both
    # would otherwise be claims about bytes nobody saw.
    is_readable: bool = True

    # False for a FIFO, socket, device or anything else that is not a regular
    # file. Its own field rather than a second meaning for `is_readable`:
    # "permission denied" and "not a regular file" are different facts, and a
    # reviewer reading `recon.json` needs to tell them apart. M3.5-002's
    # receipt said this case would reuse `is_readable`; that was wrong, and the
    # Definition of done asks specifically for "not-a-regular-file".
    #
    # This is the field that stops a target hanging the review. Opening a FIFO
    # with no writer blocks forever — nothing raised, nothing timed out — so
    # `_file_entry`'s `except OSError` could never reach it. The check has to
    # happen *before* the read, not around it.
    is_regular: bool = True

    # False when the file exceeds the size bound and was therefore not read.
    #
    # Its own field rather than folded into the two above, for the reason
    # M3.5-006 set out when `is_regular` was split from `is_readable`:
    # "permission denied", "not a regular file" and "too large to read" are
    # three different facts, and a reviewer needs to know which one applies
    # before deciding what to do about it. One is a mode they might change,
    # one is a thing with no content, and this one is a threshold they can
    # raise with `--max-file-bytes`.
    #
    # `size` is real on such an entry — it comes from `lstat`, which needs no
    # read — but `sha256` is None, because the bytes were never seen.
    is_within_size_bound: bool = True

    # The name the OS actually reported, native separators, NOT normalised —
    # the only string that will reopen the file.
    #
    # `compare=False` because it is not part of the record. `path` is NFC so
    # that two machines describe one tree identically; `os_path` is whatever
    # bytes that machine's filesystem holds, and two trees differing only in
    # stored normalisation are the same inventory. Including it in equality
    # would make the record machine-dependent, which is the exact property NFC
    # exists to remove.
    #
    # Reopening by `path` instead is a real bug and was one: on ext4 an NFD
    # filename simply does not exist under its NFC spelling, so the read raises
    # — while on APFS, which matches either form, the same code silently works.
    # A defect that fails only on the platform without the forgiving filesystem
    # is the kind cross-platform CI is for.
    # The name the OS actually reported, native separators, NOT normalised —
    # the only string that will reopen the file.
    os_path: str = field(default="", compare=False)


def normalise_path(value: str) -> str:
    """NFC, and POSIX separators. Applied before comparison, sorting or
    hashing — sorting a decomposed string against a composed one orders them
    differently, so normalising after the sort would not be enough."""
    return unicodedata.normalize("NFC", value.replace(os.sep, "/"))


# Below this, a byte is a C0 control and is non-text unless named below.
_PRINTABLE_FLOOR = 0x20

# C0 controls that occur in ordinary text, and so are not evidence of a binary
# file: tab, newline, vertical tab, form feed, carriage return, escape, and the
# file/group/record separators U+001C-U+001E. A rule counting every control
# byte would call a CRLF file full of tabs binary.
#
# The separators are here because `split_lines` already says so. It
# deliberately does *not* break on U+001C-U+001E, which is a statement that
# they occur inside real text — so if this set disagreed, the line splitter and
# the binary detector would hold two different definitions of "text" and drift
# apart, the failure `glob_to_regex` and `language_of` are centralised to
# prevent. Omitting them was caught by `tests/test_lines.py`, and only by its
# smallest fixture: six bytes carrying one separator is 16.7% non-text, while
# the sibling tests' ~33-byte files were 3% and passed. A proportion rule is
# size-sensitive, and small files are where it bites.
_TEXT_CONTROLS = frozenset({0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x1B, 0x1C, 0x1D, 0x1E})

# STACK.md §5. Strictly exceeding, so exactly 5% is text — a threshold written
# as "5%" and implemented as `>=` moves the line silently, and every text file
# in the fixture tree measures 0.00%, so nothing else would notice.
NON_TEXT_LIMIT = 0.05


def is_binary(data: bytes) -> bool:
    """Binary when non-text bytes exceed 5% of the first 8 KiB (STACK.md §5).

    This was `b"\\x00" in data[:8192]` until M3.5, and that was a one-byte
    scope evasion: binary means "not swept and not read by the surface source",
    so a target that put a single NUL in a comment in `install.sh` removed the
    whole file from review. P11 says detection must not decide scope, and one
    byte chosen by the target decided it — after which the review reported
    nothing found there rather than reporting that it had not looked.

    The threshold was measured, not chosen. Every text file in the fixture tree
    is 0.00% non-text; the smallest committed binary is 8.51%; a real PNG
    header run is 90.28%; the crafted `install.sh` is 3.33%. 5% sits in the
    empty gap, which is why no fixture changes classification.

    Still a pure function of the first 8 KiB, so NFR-3 holds: the answer cannot
    vary by machine, and no file's `sha256` changes hands between the text and
    bytes branches of `content_sha256` as a result of this change.
    """
    window = data[:BINARY_SNIFF_BYTES]
    if not window:
        # An empty file is text. It has no content to be binary.
        return False
    non_text = sum(1 for byte in window if byte < _PRINTABLE_FLOOR and byte not in _TEXT_CONTROLS)
    return non_text / len(window) > NON_TEXT_LIMIT


def content_sha256(raw: bytes) -> str:
    """SHA-256 over the NFC-normalised, LF-normalised text.

    Binary content is hashed as bytes: decoding it would be a guess, and the
    question a binary hash answers is only "did these bytes change".
    """
    if is_binary(raw):
        return hashlib.sha256(raw).hexdigest()
    text = raw.decode("utf-8", errors="replace")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return hashlib.sha256(unicodedata.normalize("NFC", text).encode("utf-8")).hexdigest()


def _unresolvable(link: Path) -> bool:
    """True when the operating system cannot follow this link to anything.

    Asked of the kernel, because the kernel is the thing that decides. A first
    version walked the chain in Python and a review found three ways past it,
    all of the same kind — it inferred "reached a non-link" from
    `Path.is_symlink()` returning `False`, which is also what that method
    returns when `lstat` failed. So `selfsub -> selfsub/x`, whose second hop
    loops *through a path component*, read as a resolved chain; and a bound of
    64 hops left 41..63 — refused by Linux at 40 and by macOS at 32 — on the
    resolved side of it. One `stat` has none of those seams and no number to
    pick.

    That sentence cited `STACK.md` §1 for one round, and §1 says nothing of the
    kind: it covers the Python version, POSIX `sh`, and preferring Python over
    shell. A claim that borrows a binding document's authority for a judgment the
    document never made is worse than the judgment unsupported — the next reader
    checks §1, finds nothing, and stops believing the citations around it (H-9).

    **The hop limits are a cross-platform cost, not an argument for the fix.**
    Linux refuses at 40 and macOS at 32, so an in-tree chain of 33..40 links
    answers `escapes_root` differently on the two, which NFR-3 forbids of
    generation output. That is true of the exception-based version as well and is
    not introduced here; it is recorded in `.claude/TASKS_M7.md` item 24 rather
    than fixed, because a fixed bound below both is the number this function was
    rewritten to stop picking.

    **Why a mechanism was needed at all.** On CPython 3.12 a loop raised from
    `resolve()` and `_escapes` caught it; from 3.13 it resolves to a path
    *inside* the tree and raises nothing, so on 3.14 a link nothing can follow
    reported `escapes_root: false` — the silence `STACK.md` §5 says an escaping
    link must never produce. `requires-python` has no upper bound, so that is
    supported territory.

    Not-found is **not** unresolvable: a dangling link is answered from its text,
    which is `_escapes`'s job. Everything else — a loop anywhere in the chain, a
    directory this user may not search, a name too long — means the destination
    is unknown, and `_escapes` records an unknown destination as outside. No
    errno is compared, so nothing here depends on ELOOP being 40 on Linux and 62
    on macOS.
    """
    try:
        link.stat()  # follows the whole chain; lstat would answer about the link
    except (FileNotFoundError, NotADirectoryError):
        return False
    except OSError:
        return True
    return False


def _dangling(link: Path) -> bool:
    """True when the chain ends at a name that is simply not there.

    Separate from `_unresolvable` because the two answers differ in what may be
    done next: a chain that resolved can be compared against the root, and one
    that is merely broken cannot be followed at all and is read as text.
    """
    try:
        link.stat()
    except (FileNotFoundError, NotADirectoryError):
        return True
    except OSError:
        return False
    return False


def _dangling_escapes(root: Path, target: Path) -> bool:
    """Where a **dangling** target points, decided from its text alone.

    Asked this way because for a path that does not exist, no resolution
    function gives the same answer on every supported interpreter. Measured on
    `ghost -> nowhere/../loop/../out/f.txt` with `out -> ../outside`:
    `resolve()` returns `<root>/out/f.txt` on 3.12 and `<outside>/f.txt` on 3.14
    — **no exception on either**, so the earlier reading, that 3.12 raised and
    3.13 stopped raising, was true of a plain loop and false of this.
    `os.path.realpath(strict=False)` agrees with its own version and fixes
    nothing: 3.12 stops following symlinks after the missing component and 3.14
    carries on. That is a disagreement about the path, not about an error, and it
    is why the text is the only stable input.

    The walk resolves `..` lexically and `lstat`s each component as it builds it.
    **Lexical is deterministic and blind**: a text that stays inside the root
    while passing through a symlink says nothing about where it lands, so such a
    target has an *unknown* destination, which is recorded as outside — the
    polarity this function has always had, since assuming "inside" is the guess
    that produces no candidate (P9). A plain `foo -> missing.txt` passes through
    nothing and stays inside, so it is not a candidate: a broken link is broken,
    not escaping, and reporting it as escaping would be a false claim.

    The walk is over path components, never over hops. It is bounded by the depth
    of the text and it follows nothing, which is what the first version's 64-hop
    bound and its three ways past it were (M7 item 24, F1).
    """
    stack: list[str] = []
    for part in target.parts:
        if part == ".":
            continue
        if part == "..":
            if len(stack) > 1:  # never pop the anchor
                stack.pop()
            continue
        stack.append(part)
        # **`lstat`, not `is_symlink()`, and the first fix used `is_symlink()`.**
        # On 3.12 it re-raises `EACCES` — it suppresses only not-found,
        # not-a-directory, bad-descriptor and loop — so an unsearchable parent
        # raised `PermissionError` straight out of this loop, past `_escapes`,
        # `_symlink_entry` and `walk`: one link such as
        # `ghost -> nowhere/../locked/x` ended the review of the whole tree with
        # exit 3, a fact about the target reported as a bug in this tool. That is
        # M3.5 C2's class and the second time on this branch a fix for it left the
        # call outside the `try` (M7 item 24, F2 and F89).
        #
        # Wrapping `is_symlink()` in `try` was not enough, which only measuring
        # showed: **3.14 suppresses that error and returns `False`**, so the two
        # interpreters went on to disagree — `True` on 3.12 and `False` on 3.14 —
        # which is the divergence this whole function exists to remove, arriving
        # for the third time through a different suppression. `lstat` raises on
        # both, so one `except` answers for both, and the mode test is the one
        # `is_symlink()` performs itself.
        try:
            mode = Path(*stack).lstat().st_mode
        except (FileNotFoundError, NotADirectoryError):
            # The component is simply not there, which is what a dangling link
            # means and is not a symlink. Catching this with the rest made every
            # broken link "escaping" — `plain -> nowhere/missing.txt` went from
            # `False` to `True`, measured — and that is the false claim about each
            # of them this function is written to avoid. Same split as
            # `_unresolvable`, for the same reason.
            continue
        except OSError:
            return True  # unreadable component: an unknown destination
        if mode & _S_IFMT == _S_IFLNK:
            return True  # destination unknown: the text cannot say where it leads
    return not Path(*stack).is_relative_to(root.resolve())


def _escapes(root: Path, link: Path) -> bool:
    """True when a symlink resolves outside the target root.

    The link is never followed to read content; this only asks where it points,
    which is a property of the closure rather than of the file (P9).
    """
    if _unresolvable(link):
        return True
    target = link.readlink()
    if not target.is_absolute():
        target = link.parent / target
    if _dangling(link):
        # **A dangling target is answered from its text**, because `resolve()`
        # disagrees with itself across supported interpreters here and no
        # resolution function does better. `_dangling_escapes` carries the
        # measurement that says so.
        return _dangling_escapes(root, target)
    try:
        resolved = target.resolve()
    except (OSError, RuntimeError):
        # `RuntimeError` is not a kind of `OSError`, and it stays named here
        # because 3.11 and 3.12 are supported and still raise it. **The loop is
        # no longer this branch's to catch** — `_unresolvable` answers that
        # above, because from 3.13 `resolve()` returns a path instead of raising
        # and this branch went quiet. What the two interpreters have in common
        # is the answer, not the signal.
        #
        # Historically (M3.5 C2): on 3.12 a loop raises
        # `RuntimeError("Symlink loop from ...")`, `isinstance(that, OSError)`
        # is False — checked against the interpreter, not taken from a report —
        # so `except OSError` alone let it travel to `cli._run`'s generic
        # handler and become exit 3: a fact about the target reported as a bug
        # in this tool.
        #
        # The polarity is deliberately unchanged. A link that cannot be
        # resolved is recorded as leaving the tree, which makes it a question
        # rather than a silence (P9); assuming it stays inside would be a guess
        # in the direction that produces no candidate.
        return True
    # **The resolved path can itself be unfollowable**, and asking once about the
    # link is not enough. `ghost -> nowhere/../loop` stops the kernel at
    # `nowhere` with not-found, so the call above reads it as an ordinary
    # dangling link — then `resolve()` collapses `..` lexically, arrives at the
    # loop, and raises on 3.11 and 3.12 while returning a path inside the tree
    # from 3.13. Measured: `True` on 3.12 and `False` on 3.14, which is the
    # divergence this whole change exists to remove, surviving one indirection
    # further in. Found by review (M7 item 24, F7); asking again about the
    # destination is what makes the two interpreters agree.
    if _unresolvable(resolved):
        return True
    return not resolved.is_relative_to(root.resolve())


def _symlink_entry(root: Path, link: Path) -> FileEntry:
    return FileEntry(
        path=normalise_path(str(link.relative_to(root))),
        size=link.lstat().st_size,
        is_binary=False,
        is_symlink=True,
        symlink_target=normalise_path(str(link.readlink())),
        escapes_root=_escapes(root, link),
        sha256=None,
        os_path=str(link.relative_to(root)),
    )


def _file_entry(root: Path, path: Path, max_bytes: int | None = None) -> FileEntry:
    relative = str(path.relative_to(root))

    # Tested before the read, never around it. Opening a FIFO with no writer
    # blocks forever: nothing is raised and nothing times out, so no `except`
    # clause can reach it, and one named pipe in a target hangs the review
    # indefinitely. `is_file()` stats, and stat never opens.
    #
    # Symlinks are routed to `_symlink_entry` before this, so on a path that
    # reaches here `is_file()` is exactly `S_ISREG`. It also returns False for
    # a path that cannot be stat'd at all, which folds "cannot stat" into "not
    # a regular file" — said plainly because it is a real conflation, and
    # tolerable only because `os.walk` just listed this entry, so the directory
    # was readable a moment ago.
    #
    # `size` is 0 rather than `lstat().st_size`: a FIFO's size is not a length
    # of content, and reporting one would be a number with nothing behind it.
    if not path.is_file():
        return FileEntry(
            path=normalise_path(relative),
            size=0,
            is_binary=False,
            is_symlink=False,
            symlink_target=None,
            escapes_root=False,
            sha256=None,
            is_regular=False,
            os_path=relative,
        )

    # Before the read, like the regular-file test above it. `lstat` gives the
    # size without opening anything, so an oversized file costs a stat rather
    # than however long reading it would have taken — which is the entire point
    # of the bound.
    size = path.lstat().st_size
    if size > (MAX_FILE_BYTES if max_bytes is None else max_bytes):
        return FileEntry(
            path=normalise_path(relative),
            size=size,
            is_binary=False,
            is_symlink=False,
            symlink_target=None,
            escapes_root=False,
            sha256=None,
            is_within_size_bound=False,
            os_path=relative,
        )

    try:
        raw = path.read_bytes()
    except OSError:
        # The file is there and this process may not read it. Recorded —
        # neither raised nor skipped.
        #
        # Raising was the M3.5 finding: `PermissionError` left `walk()` and
        # ended the review of every other file, so a target could hide an
        # entire tree behind one `chmod 000`. Skipping would report the file as
        # absent, which is the same lie told more quietly.
        #
        # `size` comes from `lstat`, which needs no read. Nothing else is
        # claimed: no hash, and not binary, because either would be an
        # assertion about bytes nobody saw.
        return FileEntry(
            path=normalise_path(relative),
            size=path.lstat().st_size,
            is_binary=False,
            is_symlink=False,
            symlink_target=None,
            escapes_root=False,
            sha256=None,
            is_readable=False,
            os_path=relative,
        )
    return FileEntry(
        path=normalise_path(relative),
        size=len(raw),
        is_binary=is_binary(raw),
        is_symlink=False,
        symlink_target=None,
        escapes_root=False,
        sha256=content_sha256(raw),
        os_path=relative,
    )


def exclusions_applied(root: Path, excluded: frozenset[str] | None = None) -> list[str]:
    """Which excluded directories were actually present, sorted.

    Recorded rather than silent (STACK.md §5): "no findings under node_modules"
    and "node_modules was never read" are different statements, and a report
    that cannot distinguish them is claiming coverage it does not have.

    `excluded` is a parameter rather than a constant read directly, so a caller
    can narrow the set (M3.5 A2). Reporting what was skipped tells a reviewer a
    gap exists; being able to override it is what lets them close it.
    """
    names = EXCLUDED_DIRS if excluded is None else excluded

    found: set[str] = set()
    for current, dirnames, _ in os.walk(root):
        for name in list(dirnames):
            if name in names:
                found.add(f"{name}/")
                dirnames.remove(name)
        del current
    return sorted(found)


class NormalisationCollision(ValueError):
    """Two files whose names differ only by Unicode normalisation.

    A `ValueError` so `cli.py` reports it as exit 2: the tool worked and the
    target cannot be reviewed as it stands, which is a fact about the input.

    Refusing is not conservatism. Both names normalise to one `path`, so the
    two files become one record, and two candidates with identical content then
    derive the *same id* — verified against `tests/test_determinism.py`. Under
    P4 that means resolving one candidate silently resolves the other, and a
    verification recorded against one file is applied to content nobody read.
    A wrong merge losing a question is the failure D-6 exists to prevent; this
    is that, plus a verification transferring to unreviewed bytes.

    It cannot be engineered away either, and that is why this refuses rather
    than disambiguating. APFS will not hold both variants in one directory at
    all, so any scheme that told them apart would produce an inventory that
    exists on Linux and cannot exist on macOS — trading a silent collision for
    a guaranteed cross-platform divergence (`STACK.md` §5).
    """


def walk(
    root: Path,
    excluded: frozenset[str] | None = None,
    max_bytes: int | None = None,
) -> list[FileEntry]:
    """Every file under `root`, sorted on the POSIX path string.

    Raises rather than returning an empty list when the root is unusable. An
    empty inventory and an unreadable target must not look the same (H-1).

    `excluded` is a parameter so a caller can narrow the set (M3.5 A2).
    Reporting what was skipped tells a reviewer that a gap exists; being able
    to override it is what lets them close it. `None` means `EXCLUDED_DIRS`,
    which is what `STACK.md` §5 fixes — spelled as `None` rather than as the
    constant so that `sweep`, `surfaces` and `recon` can thread the argument
    through without importing it, since a default naming an unimported constant
    is a `NameError` at definition time.

    Overriding is a decision the caller makes and `recon.json` records, because
    the applied set is reported rather than assumed.
    """
    names = EXCLUDED_DIRS if excluded is None else excluded

    if not root.exists():
        raise FileNotFoundError(f"target root does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"target root is not a directory: {root}")

    entries: list[FileEntry] = []
    for current, dirnames, filenames in os.walk(root, followlinks=False):
        here = Path(current)

        # Mutating dirnames in place is how os.walk is told not to descend.
        # A symlinked directory is recorded and not entered: following it
        # would read outside the closure and could loop.
        for name in list(dirnames):
            if name in names:
                dirnames.remove(name)
            elif (here / name).is_symlink():
                dirnames.remove(name)
                entries.append(_symlink_entry(root, here / name))

        for name in filenames:
            path = here / name
            if path.is_symlink():
                entries.append(_symlink_entry(root, path))
            else:
                entries.append(_file_entry(root, path, max_bytes))

    # Collect, then sort. Never emit in traversal order (STACK.md §5).
    ordered = sorted(entries, key=lambda entry: entry.path)

    # Two names that differ only by normalisation collapse to one `path`, and
    # from there to one candidate id. Checked after sorting so the colliding
    # pair is adjacent and the message can name both spellings.
    seen: dict[str, str] = {}
    for entry in ordered:
        if entry.path in seen and seen[entry.path] != entry.os_path:
            raise NormalisationCollision(
                f"{root}: two files differ only by Unicode normalisation and both "
                f"normalise to {entry.path!r} — on disk they are {seen[entry.path]!r} "
                f"and {entry.os_path!r}.\n"
                "They would share one record and, with equal content, one candidate id, "
                "so resolving one would resolve the other and a verification would apply "
                "to a file nobody read (P4, D-6). macOS cannot hold both in one directory, "
                "so there is no spelling of this inventory that is stable across platforms "
                "(STACK.md §5).\n"
                "Rename one, or review the two directories separately."
            )
        seen[entry.path] = entry.os_path

    return ordered
