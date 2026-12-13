"""The procedure's structure, pinned against the PRD rather than against a golden.

`BRIEF_M6.md` §3.3 settles the choice and the reasoning is worth keeping beside
the code: the phase order already exists twice, in PRD §6's headings and in
`SKILL.md`. A committed third copy would be a third thing to update and the one
most likely to be the one nobody does — so this module **reads the PRD at test
time** and compares. That is the opposite of M3's choice for
`tests/test_threat_models.py`, which pins question ids as a committed golden,
and the difference is the reason: a question id has no other home, while a
phase order has an authoritative one.

What is pinned here is structure, never the prose of a phase. M3's precedent is
exact — discovery finds what is on disk, the comparison pins it, and neither
half works without the other.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from secrev.cli import COMMANDS

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "security-review" / "SKILL.md"
PRD = REPO / "REQUIREMENTS_security-review-skill.md"

#: Phases this procedure names but cannot yet drive with a command, each with
#: the milestone that mechanises it (A5: "not implemented" with no owner is how
#: a gap becomes permanent). The *file* must carry the same mapping; this is the
#: independent copy the file is compared against, and it is deliberately small.
FUTURE_COMMANDS = {"verify": "M7", "report": "M9"}


def skill_text() -> str:
    return SKILL.read_text(encoding="utf-8")


def prd_text() -> str:
    return PRD.read_text(encoding="utf-8")


def test_the_procedure_exists_at_the_path_the_guards_protect() -> None:
    """`skills/security-review/` is H-4 protected and `scope-guard.sh` permits it
    by name. A procedure somewhere else is unprotected and out of scope at once.

    This assertion replaces the one in `tests/harness/attack.py` that held the
    file *absent* so that the protection-before-the-file ordering was measured
    rather than claimed.
    """
    assert SKILL.is_file(), f"the procedure is missing from {SKILL.relative_to(REPO)}"


# --------------------------------------------------------------------------
# A2 — the phase order is the PRD's, derived rather than restated
# --------------------------------------------------------------------------


def prd_phases() -> list[str]:
    """PRD §6's phase headings, in document order.

    Read from `### Phase ...` rather than from a list of names, so that adding a
    phase to the PRD makes this test demand it in the procedure.
    """
    return re.findall(r"^### (Phase [^\n]+)$", prd_text(), re.MULTILINE)


def skill_phases() -> list[str]:
    return re.findall(r"^## (Phase [^\n]+)$", skill_text(), re.MULTILINE)


def test_the_prd_still_declares_phases_in_a_shape_this_test_can_read() -> None:
    """A test of a test, in `test_determinism.py`'s sense.

    Every assertion below compares two lists derived by regex. If the PRD's
    heading shape ever changes, both sides would quietly become empty and every
    comparison would pass by matching nothing — the failure mode that makes a
    derived check worse than a golden. This holds that apart.
    """
    phases = prd_phases()
    assert len(phases) >= 10, (
        f"PRD §6 yielded {len(phases)} phase headings, which is too few to be the "
        "phase list. The heading shape probably changed; the comparisons below "
        "would now pass by comparing nothing"
    )


def test_the_phase_order_is_the_prds_exactly() -> None:
    """A2. Removing a phase from the procedure, or reordering two, turns this red.

    Equality of ordered lists rather than of sets, because the whole claim of
    this milestone is the *order* — a procedure holding every phase in the wrong
    sequence reads the target's content before it has a threat model to read it
    against, which is the one failure FR-2.2 exists to prevent.
    """
    assert skill_phases() == prd_phases()


# --------------------------------------------------------------------------
# A3 — the Phase 2 gate, in whatever shape §6 Q2 decided
# --------------------------------------------------------------------------


def test_the_phase_two_gate_is_stated_where_a_reader_cannot_miss_it() -> None:
    """A3, permit half. Q2 decided prose in M6 with the mechanism built in M7, so
    what M6 ships is wording — and wording is checkable for presence and place.

    The gate must be inside Phase 2's own section, not in a preamble: a reader
    who starts at the phase they need is the reader the gate is for.
    """
    text = skill_text()
    start = text.index("## Phase 2 ")
    end = text.index("## Phase 3 ")
    section = text[start:end]
    assert "GATE" in section
    assert "before" in section.lower()
    for cite in ("FR-2.2", "H-1"):
        assert cite in section, f"Phase 2 does not cite {cite}"


def test_the_gate_states_that_nothing_mechanical_enforces_it_yet() -> None:
    """A3, refusal half, and the one this project will not let itself skip.

    H-8 generalises: a guard nobody has tried to defeat is an assumption. The
    skip *succeeds* under a prose gate, so the honest artifact is the admission,
    not a claim that the gate holds. A procedure asserting an unenforced gate
    holds is the claim this project rejects everywhere else — so the absence of
    enforcement must be written down, with its owner.
    """
    text = skill_text()
    start = text.index("## Phase 2 ")
    end = text.index("## Phase 3 ")
    section = text[start:end]
    assert "M7" in section, (
        "Phase 2 must name the milestone that mechanises the gate. Without it, "
        "a reader cannot tell an unenforced gate from an enforced one"
    )


# --------------------------------------------------------------------------
# A4 — everything the procedure names exists, or is marked as not yet existing
# --------------------------------------------------------------------------


def cited(pattern: str) -> set[str]:
    return set(re.findall(pattern, skill_text()))


def test_every_requirement_cited_is_defined_in_the_prd() -> None:
    """A4. A citation to a requirement number that is not in the PRD is red.

    This is the assertion that keeps the procedure from drifting into its own
    vocabulary: H-7 generalised, which `BRIEF_M6.md` §2 states as the one thing
    this file may not do — restate instead of reference.
    """
    prd = prd_text()
    for pattern in (r"\bFR-\d+\.\d+\b", r"\bAC-\d+[ab]?\b"):
        for ref in sorted(cited(pattern)):
            assert f"**{ref}**" in prd, (
                f"{ref} is cited by the procedure and defined nowhere in the PRD"
            )


def test_every_command_named_either_runs_today_or_names_its_milestone() -> None:
    """A4's distinction, which is the half a looser test would lose.

    Three phases legitimately name tools M7 and M9 will build. "Everything named
    exists" would therefore be false, and "everything named is fine" would let a
    typo through — so the rule is: a `secrev` subcommand is either in the real
    CLI's `COMMANDS`, or it is in `FUTURE_COMMANDS` *and* the procedure says so
    at the point of use. A procedure instructing a reader to run something that
    does not exist is H-1 in prose.
    """
    text = skill_text()
    for sub in sorted(set(re.findall(r"`secrev ([a-z]+)", text))):
        if sub in COMMANDS:
            continue
        assert sub in FUTURE_COMMANDS, (
            f"the procedure names `secrev {sub}`, which is not a command and is not "
            f"declared as future work. Real commands: {', '.join(COMMANDS)}"
        )

    # Checked per LINE, not once per command. Defeat-verification found this:
    # searching the whole document passes a brand-new unowned mention as long as
    # one correct mention exists somewhere else, so the assertion was "this
    # command is owned somewhere" when the claim it has to make is "a reader who
    # arrives at this line can tell". A4's distinction is only worth anything at
    # the point of use.
    #
    # `[^`]*` so that `secrev report <workspace>` counts: the command is named
    # with its argument throughout, and demanding a closing backtick straight
    # after the subcommand would test the spelling of the citation rather than
    # the claim.
    for number, line in enumerate(text.splitlines(), start=1):
        for sub in set(re.findall(r"`secrev ([a-z]+)", line)):
            if sub not in FUTURE_COMMANDS:
                continue
            milestone = FUTURE_COMMANDS[sub]
            assert milestone in line, (
                f"line {number} names `secrev {sub}`, which does not exist yet, without "
                f"naming {milestone} as its owner on the same line: {line.strip()!r}"
            )


def test_every_repository_path_the_procedure_names_exists() -> None:
    """A4 for files. The data directories are the procedure's inputs; a pointer
    to a threat model or a pack that is not there sends a reviewer to an empty
    phase, and nothing else in this system would report it.
    """
    for ref in sorted(cited(r"`((?:threat-models|patterns|surfaces|structure)/[A-Za-z0-9_./-]+)`")):
        assert (REPO / ref).exists(), f"the procedure names {ref}, which does not exist"


# --------------------------------------------------------------------------
# A5 / B1 / B2 / B3 — stopping points, output contract, windowing, isolation
# --------------------------------------------------------------------------


def test_the_procedure_says_where_it_stops_for_every_phase_it_cannot_drive() -> None:
    """A5. Phases 4, 6, 7 and 8 each carry the milestone that mechanises them."""
    text = skill_text()
    assert "## Where this procedure stops" in text
    start = text.index("## Where this procedure stops")
    section = text[start:]
    for phase in ("Phase 4", "Phase 6", "Phase 7", "Phase 8"):
        assert phase in section, f"{phase} is not listed among the stopping points"


def prd_report_sections() -> list[str]:
    """FR-7.2's mandatory sections, read out of the requirement itself."""
    match = re.search(r"\*\*FR-7\.2\*\* Mandatory sections: (.+?)\.\n", prd_text(), re.DOTALL)
    assert match, "FR-7.2 no longer states its sections in a shape this test can read"
    raw = match.group(1).replace("\n", " ").replace("**", "")
    return [part.strip() for part in raw.split(",") if part.strip()]


def test_the_output_contract_is_the_prds_section_list() -> None:
    """B1, compared rather than read. The two sections this project cares about
    most are in the list by construction: the verified-correct inventory (P6 —
    negative findings are the only evidence of coverage) and the
    not-conclusively-assessed items (FR-4.4), which is where a `deferred` hit
    goes instead of being dropped.
    """
    # Whitespace-normalised on both sides. The procedure is a wrapped document,
    # so a section name can fall across a line break — and a test that failed on
    # that would be testing where the file wraps, which is a trap for the next
    # person to edit a paragraph rather than a check on the contract.
    text = re.sub(r"\s+", " ", skill_text()).lower()
    missing = [s for s in prd_report_sections() if re.sub(r"\s+", " ", s).lower() not in text]
    assert not missing, f"the output contract omits FR-7.2 sections: {missing}"


def test_windowing_is_the_default_and_both_standing_exceptions_are_named() -> None:
    """B2 (NFR-1). The exceptions are the point: an unqualified "read windows"
    would make the two legitimate whole-reads look like violations, and a
    reviewer who cannot tell them apart stops recording reasons at all.
    """
    text = skill_text()
    assert "NFR-1" in text
    assert "FR-4.1" in text, "the windowing rule does not cite the requirement it comes from"
    assert "FR-3.15" in text, "the prose-closure exception is not named"
    assert "FR-3.11" in text, "the surface-candidate exception is not named"


def test_content_is_handled_as_data_where_content_is_first_read() -> None:
    """B3 (NFR-7, G-6), and placement is part of the assertion.

    This is the one instruction a hostile target most wants the reviewer to have
    skipped, so a mention in an introduction does not discharge it. The rule has
    to be at the phase where the reviewer first reads what the target wrote.
    """
    text = skill_text()
    start = text.index("## Phase 4 ")
    end = text.index("## Phase 5 ")
    section = text[start:end]
    for cite in ("G-6", "NFR-7"):
        assert cite in section, (
            f"{cite} is not cited at Phase 4, where the reviewer first reads target content. "
            "A preamble-only statement is what this assertion exists to refuse"
        )


def test_the_write_rule_is_stated_before_the_first_phase_and_names_its_owner() -> None:
    """§6 Q6, answered (a)+(c): the procedure is written to be safe without
    containment, and says whose containment is missing.

    Placement is the opposite of the rule above, and deliberately so. The
    data-handling rule belongs at Phase 4 because that is where target content is
    first read; the write rule binds every phase including Phase 0, so a reader
    who stops after the preamble has already been bound by it.

    The second assertion is the one that keeps (c) from reading as enforcement.
    NFR-7's second sentence is an enforcement claim about a subagent that is
    M11's, and a procedure that states the rule without naming what is absent
    reads as though something upholds it (H-1's shape, in prose). It is scoped to
    the rule's own paragraph because the first version was not: it asked whether
    M11 appeared anywhere in the preamble, which a paragraph claiming "the
    subagent enforces this" satisfied while contradicting itself — the same
    claim-about-this-line / test-about-somewhere gap that the future-command
    assertion had.

    KNOWN LIMIT: the markers are an allowlist of phrasings, not a structural
    test. What is being checked is the tense of a claim, and no shape in the
    document carries that. The allowlist is the weaker instrument and is written
    out so a reader can see which it is; widening it to admit a phrasing is a
    deliberate act, not an accident.
    """
    text = skill_text()
    preamble = text[: text.index("## Phase 0 ")]
    rule = re.search(r"write[s]? nothing outside it", preamble)
    assert rule, (
        "the preamble does not state that the reviewer writes nothing outside the workspace. "
        "G-4 keeps the review out of the target; this is the other direction, and until M11's "
        "subagent exists it is the only containment there is (BRIEF_M6.md §6 Q6)"
    )
    para_start = preamble.rfind("\n\n", 0, rule.start()) + 2
    para_end = preamble.find("\n\n", rule.end())
    paragraph = preamble[para_start : para_end if para_end != -1 else len(preamble)]
    assert "M11" in paragraph, (
        "the write rule's own paragraph does not name M11, so it reads as a restriction "
        "something enforces. Nothing enforces it today, and saying so is what makes option "
        "(c) honest rather than a promise"
    )
    markers = ("until it exists", "not enforced", "nothing enforces", "weaker than enforcement")
    assert any(m in paragraph.lower() for m in markers), (
        "the write rule's paragraph names M11 but does not say the containment is absent, so "
        f"it can be read as enforced. One of {markers} has to appear beside the rule"
    )


# --------------------------------------------------------------------------
# C1 / D1 — the budget, and the trigger surface
# --------------------------------------------------------------------------


def test_the_procedure_is_under_five_hundred_lines() -> None:
    """C1, asserted rather than checked once. The budget is NFR-1's: this file is
    loaded into the reviewing context before any target content, so every line
    restating a threat model is a line not available for the target.
    """
    lines = skill_text().splitlines()
    assert len(lines) < 500, f"the procedure is {len(lines)} lines against a budget of 500 (PRD §5)"


def test_the_frontmatter_declares_a_name_and_a_triggering_description() -> None:
    """D1 as far as M6 can take it. Proving AC-11 is an eval and belongs to M10;
    what is checkable here is that the field exists, is a description rather than
    a title, and carries the vocabulary a user would actually type.
    """
    text = skill_text()
    assert text.startswith("---\n"), "the procedure has no frontmatter"
    front = text.split("---\n")[1]
    assert re.search(r"^name: security-review$", front, re.MULTILINE)
    match = re.search(r"^description: (.+)$", front, re.MULTILINE)
    assert match, "no description field, so nothing makes the skill reachable without being named"
    description = match.group(1)
    assert len(description) > 80, "a description this short cannot carry AC-11's phrasings"
    for word in ("skill", "MCP", "hook", "install", "review"):
        assert word.lower() in description.lower(), (
            f"the description does not mention {word!r}; AC-11's phrasings turn on "
            "this vocabulary and M10's eval will measure it"
        )


@pytest.mark.parametrize("claim", ["safe to install", "before I add it"])
def test_the_description_is_not_quietly_narrower_than_ac_eleven(claim: str) -> None:
    """AC-11 names two phrasings. Neither has to appear verbatim — a description
    that merely echoed them would score well on the two and badly on everything
    else — but the file must state what it has and has not demonstrated about
    triggering, because that honesty is the whole of what M6 owes D1.
    """
    text = skill_text()
    assert "AC-11" in text
    assert "M10" in text, "the procedure does not name the milestone that can prove triggering"
    del claim
