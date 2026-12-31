"""Owner condition 3 of the ledger split (2026-12-29): a reference in either of
the two M7 record files must point at something that exists in its target.

The split moved three thousand lines out of `.claude/TASKS_M7.md` into
`.claude/REVIEW_LOG_M7.md`, and the decision and its evidence now sit one
reference apart. A reference is the only thing holding them together, so a
reference that leads nowhere is the split failing at the one job it has.

This is not hypothetical. The first attempt at the split broke five live
references at once — item 34's "under their findings in item 25", item 32's
"lives only in item 20", item 21's "recorded across items 22, 24 and 25",
item 23's "remains item 20's gap", and `pr_review.sh`'s pointer to item 20 —
and `pr-reviewer` found every one of them by reading, because nothing here
could. A structural change broke references once before too (`f2ff362`, where
three `BRIEF_M7.md` citations of "item 36" became ambiguous the moment a
`TASKS_M7.md` item 36 was created).

**What this does not check, stated so the file does not overclaim** — the
mistake F3 caught in the log's own header, where a sentence named this very
module while it did not exist:

- It does not check prose that refers to a round or a finding without the
  shapes below, for example "the round that found it".
- It does not resolve `F<n>` identifiers. They are numbered from one inside
  each review sequence and two sequences are recorded here, so `F2` names
  several different findings and existence is not the question a global search
  would answer. A reference carries its round, and checking that pairing needs
  the round's own section to enumerate its findings, which the transcript does
  not do in a fixed form.
- It does not check references from outside these two files. `pr_review.sh`
  and `BRIEF_M7.md` both cite ledger items; a test over the whole tree is the
  obvious next step and is deliberately not claimed here.
- It does not follow a reference into another milestone's ledger. `M2's Q7`
  passes because the line says whose it is, not because anything checked that
  `TASKS_M2.md` has a Q7.

Its first version failed on `Q7` and the ledger was right: every occurrence is
`M2's Q7`, including a bare one continuing that sentence. A test that cannot
tell whose question it is reports the document as broken, and a check whose
failures are its own is the thing people learn to ignore.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / ".claude/TASKS_M7.md"
LOG = ROOT / ".claude/REVIEW_LOG_M7.md"

# `20. - [x] **...` — a numbered ledger item.
ITEM = re.compile(r"^(\d+)\. - \[[ x]\] ")
# `### 14 — ...` — the sub-items of "Awaiting owner decision".
SUB_ITEM = re.compile(r"^### (\d+) ")
# `## Ledger item 20` — a log section.
LOG_SECTION = re.compile(r"^## Ledger item (\d+)\s*$")
# `"Ledger item 20"` — a reference from the ledger to a log section.
SECTION_REF = re.compile(r'"Ledger item (\d+)"')
# `item 20`, `items 22, 24 and 25`, `item 21 or 24`, and every one of those
# broken across a line at the 100-column margin. The group is the whole list so
# the caller can read each number in it.
#
# **Two widenings and a correction**, each from a citation measured as unread or
# as falsely read, because every version so far fixed the spelling in front of it:
#
#   v1  `\bitems? (\d+)\b` — one number per match, so the second number of any
#       pair went unchecked, and "items 22, 24 and 25" had been passing on its
#       first number alone.
#   v2  added `,` and ` and` with a single literal space, which still left six
#       live citations in these two files unread — `items 7 and\n        10`,
#       `item\n        24`, `items 20,\n        31 and 32`, `item 21 or 24` among
#       them. Changing a wrapped one to a dangling number kept the module green.
#   v3  made every separator optional to cover the wrap. **That over-matched and
#       backtracked**: `item 33 2026-12-30` read as items 33 and 2026, a
#       paragraph ending "item 42" followed by one starting with a number read
#       across the gap, and `item 111…1x` took 13 seconds at 26 digits — the
#       separator could match nothing, so the digits and the gaps competed for
#       every position.
#
# The separator below is therefore a **real connective or nothing**: a comma, or
# `and`/`or`, with `\s` around it so the 100-column wrap is covered. The
# alternation has no empty branch, so two numbers with only whitespace between
# them are two sentences, which is what they are in prose.
ITEM_REF = re.compile(r"\bitems?\s+(\d+(?:(?:\s*,\s*(?:(?:and|or)\s+)?|\s+(?:and|or)\s+)\d+)*)\b")
# A round's record inside a log section, in **either** spelling the log uses:
# `### Round 11 (F33 ...)` and, for content moved out of the ledger, an indented
# `        **Round 4 is the one that ...`. Matching only the first found 10 of 60
# records, which is why the distinctness claim this file used to make was false.
ROUND_RECORD = re.compile(r"^(?:###\s+Round (\d+)\b|\s*(?:[-*]\s+)?\*\*Round (\d+)\b)")
# `"Round 12"` — a reference from the ledger to one, and the scoped form it must
# take: the section that disambiguates it, immediately before it. A round number
# alone names up to three records, so the pair is the reference and the round
# number on its own is not one.
ROUND_REF = re.compile(r'"Round (\d+)"')
SCOPED_ROUND_REF = re.compile(r'"Ledger item (\d+)",\s*"Round (\d+)"')
# `### Q2 — ...` or `#### Q2`, and `Q2` as a reference.
QUESTION = re.compile(r"^#+ (Q\d+)\b")
QUESTION_REF = re.compile(r"\bQ(\d+)\b")
# `M2's Q7`, `M3.5's Q1` — another milestone's ledger, which this test does not
# read. `re` has no variable-length lookbehind (and the third-party `regex`
# package was rejected for this project), so the line is tested rather than the
# position: a bare `Q7` continuing a sentence that already said "M2's Q7" is
# still M2's, and only the line shows that.
FOREIGN_QUESTION = re.compile(r"\bM\d+(?:\.\d+)?'s Q(\d+)\b")


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _numbers(path: Path, pattern: re.Pattern[str]) -> set[str]:
    return {
        m.group(1) for line in _text(path).splitlines() if (m := pattern.match(line)) is not None
    }


def test_both_record_files_exist() -> None:
    """The split is what these other assertions are about. If either file is
    gone the rest would pass vacuously on an empty set, which is H-1."""
    assert LEDGER.is_file(), f"{LEDGER} is missing"
    assert LOG.is_file(), f"{LOG} is missing"


def test_every_log_section_names_an_item_the_ledger_still_has() -> None:
    """A log section for an item the ledger dropped is evidence with no decision
    attached — the half of the split that would make the move a deletion."""
    sections = _numbers(LOG, LOG_SECTION)
    assert sections, "the log has no `## Ledger item <n>` section at all"
    items = _numbers(LEDGER, ITEM)
    orphans = sorted(sections - items, key=int)
    assert not orphans, f"log sections with no ledger item: {orphans}"


def _item_spans(path: Path) -> dict[str, str]:
    """Each numbered item's own text, from its first line to the next item or the
    next `## ` heading — the same boundary the split itself uses, because an
    item that ended at end of file is what carried two decision sections out."""
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    starts = [(i, m.group(1)) for i, line in enumerate(lines) if (m := ITEM.match(line))]
    sections = [i for i, line in enumerate(lines) if line.startswith("## ")]
    spans: dict[str, str] = {}
    for n, (i, num) in enumerate(starts):
        next_item = starts[n + 1][0] if n + 1 < len(starts) else len(lines)
        next_section = next((s for s in sections if s > i), len(lines))
        spans[num] = "".join(lines[i : min(next_item, next_section)])
    return spans


def test_every_item_whose_body_moved_points_at_its_log_section() -> None:
    """The reverse: a decision whose evidence moved must say where it went.
    Round 2 of item 39 blocked on exactly this — the four items were intact and
    complete, and not one of them named the file holding their rounds.

    The reference must be **inside the item's own text**. The first version of
    this assertion searched the whole ledger, and a mutation deleting item 25's
    own pointer added no failures at all: items 21 and 34 also quote "Ledger
    item 25", so the string was still present while the item that needed it was
    silent. That is the `"x" in file_text` defect this project's reviewer is
    told to look for, found in the assertion written to answer that reviewer.
    """
    spans = _item_spans(LEDGER)
    missing = []
    for num in sorted(_numbers(LOG, LOG_SECTION), key=int):
        if f'"Ledger item {num}"' not in spans.get(num, ""):
            missing.append(num)
    assert not missing, (
        f"items whose body is in the log but which do not themselves reference it: {missing}. "
        f"Add a line naming `.claude/REVIEW_LOG_M7.md` and the section to each."
    )
    # Count the **numbers** of the headings. Two earlier forms were each wrong in
    # their own direction: `_text(LOG).count("## Ledger item ")` raised a
    # duplicate for one sentence naming a section in prose — the
    # `"x" in file_text` defect this file's docstring warns about, inside the
    # check meant to catch ambiguity — and comparing raw heading *lines* then
    # missed two headings for the same item differing only by trailing
    # whitespace, which `LOG_SECTION`'s own `\s*$` admits. The number is what a
    # reference resolves against, so the number is what must be unique.
    numbers = [m.group(1) for line in _text(LOG).splitlines() if (m := LOG_SECTION.match(line))]
    duplicates = sorted({n for n in numbers if numbers.count(n) > 1}, key=int)
    assert not duplicates, (
        f"a `## Ledger item` heading is duplicated ({duplicates}); a reference would be ambiguous"
    )


def test_every_quoted_section_reference_resolves() -> None:
    """`"Ledger item 20"` in the ledger must find `## Ledger item 20` in the log."""
    sections = _numbers(LOG, LOG_SECTION)
    refs = {m.group(1) for m in SECTION_REF.finditer(_text(LEDGER))}
    assert refs, 'the ledger quotes no "Ledger item <n>" at all'
    dangling = sorted(refs - sections, key=int)
    assert not dangling, f"ledger references with no log section: {dangling}"


@pytest.mark.parametrize("path", [LEDGER, LOG], ids=["ledger", "log"])
def test_every_item_reference_names_an_item_that_exists(path: Path) -> None:
    """`item 20` anywhere in either file must name an item the ledger holds, as a
    numbered entry or as a sub-item of "Awaiting owner decision". The ledger is
    the only place an item is *defined*; the log only ever refers to one.

    **Every number of a list, not the first one** (2026-12-30). `\\bitems? (\\d+)\\b`
    captured one number per match, so "items 42 and 43" was checked at 42 and
    silent about 43 — and a ledger entry written that same day cited two items by
    exactly that spelling, one of which did not exist. The plural form is what
    invites a list, so the form the assertion recognises is the form it was least
    able to check. "items 22, 24 and 25" is already in the ledger and was passing
    on its first number alone.
    """
    known = _numbers(LEDGER, ITEM) | _numbers(LEDGER, SUB_ITEM)
    assert known, "the ledger defines no items"
    refs: set[str] = set()
    for m in ITEM_REF.finditer(_text(path)):
        refs.update(re.findall(r"\d+", m.group(1)))
    dangling = sorted(refs - known, key=int)
    assert not dangling, f"{path.name} refers to items that do not exist: {dangling}"


def _rounds_by_section() -> dict[str, set[str]]:
    """Each log section's round numbers, in whichever spelling it records them."""
    found: dict[str, set[str]] = {}
    section = ""
    for line in _text(LOG).splitlines():
        if m := LOG_SECTION.match(line):
            section = m.group(1)
            found.setdefault(section, set())
        elif section and (m := ROUND_RECORD.match(line)):
            found[section].add(m.group(1) or m.group(2))
    return found


def test_every_quoted_round_reference_resolves_inside_its_own_item() -> None:
    """`"Round 12"` must find a round-12 record **in the section the same item
    names**, not anywhere in the log.

    The owner's condition named three reference kinds — finding, **round** and
    item — and only two were checked. The first version of this assertion checked
    a round number against the whole log, and justified leaving the scoped form
    out by claiming no two sections shared a number. **That was false**: round
    numbering is per ledger item and 18 numbers appear under two or three of
    them, rounds 4 to 12 under three each. The claim held only because the
    matcher saw `### Round n` and not the indented `**Round n` the moved content
    uses — 10 records out of 60. So an unscoped `"Round 6"` names three
    different records, which is the `BRIEF_M7.md` "item 36" ambiguity in a second
    place.

    The canonical form is therefore the **pair** `"Ledger item n", "Round m"`, and
    an unpaired round number is not a reference at all. Pairs rather than one
    scope per item, because item 33 legitimately cites a round recorded under
    section 41 *and* the section for its own ruling: requiring a single scope per
    item made the right citation unwritable, which is a rule shaping the record
    to suit the checker.
    """
    rounds = _rounds_by_section()
    assert rounds, "the log has no sections to resolve a round reference against"
    text = _text(LEDGER)
    # Both anchors are the **digit**, not the opening quote: `SCOPED_ROUND_REF`
    # ends in `"Round (\d+)"` and `ROUND_REF` begins at the quote, so comparing
    # `start()` to `start(2)` compared two different characters and reported every
    # scoped pair as unscoped.
    paired = {(m.start(2), m.group(1), m.group(2)) for m in SCOPED_ROUND_REF.finditer(text)}
    assert paired, 'the ledger quotes no `"Ledger item n", "Round m"` pair at all'

    problems: list[str] = []
    scoped_at = {pos for pos, _, _ in paired}
    for m in ROUND_REF.finditer(text):
        if m.start(1) not in scoped_at:
            problems.append(
                f'"Round {m.group(1)}" at offset {m.start()} is not preceded by the '
                '`"Ledger item n"` that scopes it'
            )
    for _, section, rnd in sorted(paired, key=lambda t: (int(t[1]), int(t[2]))):
        if rnd not in rounds.get(section, set()):
            problems.append(
                f'"Ledger item {section}", "Round {rnd}" does not resolve: that section '
                f"records rounds {sorted(rounds.get(section, set()), key=int)}"
            )
    assert not problems, "; ".join(problems)


def test_every_open_question_reference_resolves() -> None:
    """`Q2` must find its heading. F2 of round 1 was exactly this: the whole
    "Open questions" section was carried into the log, so item 3's "Q2 above"
    and `BRIEF_M7.md`'s citation both pointed at nothing."""
    lines = _text(LEDGER).splitlines()
    headings = {m.group(1) for line in lines if (m := QUESTION.match(line))}
    assert headings, "the ledger has no Q<n> heading; the Open questions section is missing"

    dangling: set[str] = set()
    for line in lines:
        foreign = {m.group(1) for m in FOREIGN_QUESTION.finditer(line)}
        for m in QUESTION_REF.finditer(line):
            num = m.group(1)
            if num not in foreign and f"Q{num}" not in headings:
                dangling.add(f"Q{num}")
    assert not dangling, (
        f"the ledger refers to open questions that do not exist here: {sorted(dangling)}. "
        f"A question in another milestone's ledger must be written as `M<n>'s Q<k>`, on "
        f"the line that uses it, so a reader is not sent to this file's Q<k>."
    )


def test_the_sections_that_are_decisions_stayed_in_the_ledger() -> None:
    """Round 1, F2, pinned. "Awaiting owner decision" and "Open questions" are
    rulings, not rounds, and the PRD names this ledger as where item 16 lives
    while `BRIEF_M7.md` says Q2 is answered here with the reasoning beside it.
    They were moved out once because item 25 was the last numbered item and an
    item ended at end of file."""
    ledger_headings = {ln.rstrip() for ln in _text(LEDGER).splitlines() if ln.startswith("## ")}
    log_headings = {ln.rstrip() for ln in _text(LOG).splitlines() if ln.startswith("## ")}
    for heading in ("## Awaiting owner decision", "## Open questions"):
        assert heading in ledger_headings, f"{heading} is not a heading in the ledger"
        # A *heading*, tested at line start. The first version searched the whole
        # text and fired on this log's own prose describing F2, where the section
        # names appear inside a sentence. Naming a section is not holding it, and
        # an assertion that cannot tell them apart makes the record unwritable.
        assert heading not in log_headings, f"{heading} is a heading in the log; it is a decision"
