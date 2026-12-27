"""Each rule in scripts/pr_review_verdict.py has a case here that goes red
if the rule is removed. The rule names match the module docstring, which is the
one place they are counted — a count here went stale twice while every rule it
counted stayed right (F23, F30)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

_PATH = Path(__file__).resolve().parents[1] / "scripts" / "pr_review_verdict.py"
_spec = importlib.util.spec_from_file_location("pr_review_verdict", _PATH)
assert _spec and _spec.loader
verdict = importlib.util.module_from_spec(_spec)
sys.modules["pr_review_verdict"] = verdict
_spec.loader.exec_module(verdict)

PREV = """\
FINDING F1 | security | CONFIRMED | introduced | blocking
FINDING F2 | requirement | UNEXECUTED | introduced | blocking
FINDING F3 | requirement | CONFIRMED | pre-existing | note
REVIEW: findings
"""


def run(tmp_path: Path, current: str, previous: str | None, round_: int) -> int:
    cur = tmp_path / "cur.md"
    cur.write_text(current)
    prev = "-"
    if previous is not None:
        (tmp_path / "prev.md").write_text(previous)
        prev = str(tmp_path / "prev.md")
    return verdict.main([str(cur), prev, str(round_)])


# One tuple per case rather than five parameters: ruff's PLR0917 caps a test
# at five positional arguments, and the cap is right — a sixth would be read
# by position at the call site.
@pytest.mark.parametrize(
    "case",
    [
        ("clean", "REVIEW: clean\n", None, 1, verdict.CLEAN),
        (
            "introduced blocking blocks",
            "FINDING F1 | security | CONFIRMED | introduced | blocking\nREVIEW: findings\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            "R1 pre-existing never blocks",
            "FINDING F1 | security | CONFIRMED | pre-existing | blocking\nREVIEW: clean\n",
            None,
            1,
            verdict.CLEAN,
        ),
        ("R4 dropping a finding does not resolve it", "REVIEW: clean\n", PREV, 2, verdict.BLOCKED),
        (
            "both resolved",
            "RESOLVED F1 | fixed\nRESOLVED F2 | answered\nREVIEW: clean\n",
            PREV,
            2,
            verdict.CLEAN,
        ),
        (
            "R2 recorded-open before round 3",
            "RESOLVED F1 | fixed\nRESOLVED F2 | recorded-open\nREVIEW: clean\n",
            PREV,
            2,
            verdict.BLOCKED,
        ),
        (
            "R2 recorded-open from round 3",
            "RESOLVED F1 | fixed\nRESOLVED F2 | recorded-open\nREVIEW: clean\n",
            PREV,
            3,
            verdict.CLEAN,
        ),
        (
            "R3 recorded-open never closes security CONFIRMED",
            "RESOLVED F1 | recorded-open\nRESOLVED F2 | fixed\nREVIEW: clean\n",
            PREV,
            9,
            verdict.BLOCKED,
        ),
        (
            "R5 the computation beats a 'clean' last line",
            "FINDING F1 | security | CONFIRMED | introduced | blocking\nREVIEW: clean\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            "R5 'findings' with no finding in the grammar",
            "REVIEW: findings\n",
            None,
            1,
            verdict.NO_VERDICT,
        ),
        (
            # F17: the same last line, but notes *were* written to the contract.
            # Returning NO_VERDICT here threw a sound review away and let the
            # commit through unreviewed. R5 is symmetric: nothing blocking is
            # clean, whatever the closing line says.
            "R5 notes only, 'findings' last line, nothing blocking",
            "FINDING F1 | security | CONFIRMED | pre-existing | note\n"
            "FINDING F2 | requirement | UNEXECUTED | introduced | note\n"
            "REVIEW: findings\n",
            None,
            1,
            verdict.CLEAN,
        ),
        (
            # F19/R6: relisting a blocking security+CONFIRMED finding as a note,
            # with no resolution line, used to clear it — walking past R3, the
            # one rule the owner made unconditional.
            "R6 a silent downgrade resolves nothing",
            "FINDING F1 | security | CONFIRMED | introduced | note\n"
            "RESOLVED F2 | fixed\nREVIEW: clean\n",
            PREV,
            9,
            verdict.BLOCKED,
        ),
        (
            # F29/R9: `startswith("FINDING")` meant a bold or bulleted finding
            # was not a finding line at all, so a blocking one was skipped in
            # silence and the review came out clean — the permissive answer
            # reserved for the one input the parser did not recognise.
            "R9 a bold blocking finding still blocks",
            "**FINDING F1 | security | CONFIRMED | introduced | blocking**\nREVIEW: clean\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            "R9 a bulleted blocking finding still blocks",
            "- FINDING F1 | security | CONFIRMED | introduced | blocking\nREVIEW: clean\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            # Decoration is forgiven; the body is not. A decorated line the
            # grammar still cannot read is no verdict, as an undecorated one has
            # always been — otherwise R9 would be a licence to improvise.
            #
            # The valid note beside it is what makes this case decisive, and the
            # first version left it out: with nothing parsed, a *skipped* line
            # and a *refused* one both fall through to the same no-verdict, so
            # the assertion held whether the rule was there or not. Measured at
            # zero added failures. This is the reviewer's own `mixed.md`.
            "R9 decoration does not excuse a malformed body",
            "FINDING F2 | requirement | UNEXECUTED | introduced | note\n"
            "**FINDING F1 | security | maybe | introduced | blocking**\nREVIEW: findings\n",
            None,
            1,
            verdict.NO_VERDICT,
        ),
        (
            # **R9's default, and the half that was missing.** Stripping a fixed
            # set of characters answered the two forms that had been shown and
            # not the class: a numbered item, a table row and a backticked line
            # still failed `startswith` and were still passed over in silence.
            # Reported twice for that reason (F29, rounds 7 and 8) — the second
            # time because the first fix answered the example.
            "R9 a numbered blocking finding still blocks",
            "FINDING F1 | requirement | UNEXECUTED | introduced | note\n"
            "1. FINDING F2 | security | CONFIRMED | introduced | blocking\nREVIEW: findings\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            "R9 a blocking finding in a table row still blocks",
            "FINDING F1 | requirement | UNEXECUTED | introduced | note\n"
            "| FINDING F2 | security | CONFIRMED | introduced | blocking |\nREVIEW: findings\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            "R9 a backticked blocking finding still blocks",
            "FINDING F1 | requirement | UNEXECUTED | introduced | note\n"
            "`FINDING F2 | security | CONFIRMED | introduced | blocking`\nREVIEW: findings\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            # **The line that refused a real round.** Searching the whole line
            # for the shape made prose quoting a finding malformed, and the
            # reviewer discussing its own earlier report — this exact string —
            # came back with no verdict and nothing to do but turn the reviewer
            # off. A rule that cannot tolerate its own vocabulary cannot run,
            # which is H-1 from the permissive rule's opposite side. The shape
            # must be what the line *is*; mid-sentence it is reported instead.
            "R9 leaves a finding shape inside prose alone",
            "FINDING F1 | requirement | UNEXECUTED | introduced | note\n"
            "a numbered item, `1. FINDING F2 | …`\nREVIEW: findings\n",
            None,
            1,
            verdict.CLEAN,
        ),
        (
            # F35, and the review that raised it marked it unexecuted: running
            # it found five forms rather than three. The grammar runs to the end
            # of the line, so this is a finding behind a prefix `_undecorated`
            # does not know — never a sentence about one. It came out **clean**
            # and was cached as an approval, which is the F29 silence again in
            # the one place the earlier fixes did not reach.
            "R9 a complete finding behind an unknown prefix gets no verdict",
            "FINDING F1 | requirement | UNEXECUTED | introduced | note\n"
            "\u2022 FINDING F2 | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n",
            None,
            1,
            verdict.NO_VERDICT,
        ),
        (
            "R9 a task-list marker is a prefix like any other",
            "FINDING F1 | requirement | UNEXECUTED | introduced | note\n"
            "- [ ] FINDING F2 | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n",
            None,
            1,
            verdict.NO_VERDICT,
        ),
        (
            # The other side of the same line, and the reason it is drawn at the
            # *end* of the line rather than at the keyword: a review quoting a
            # whole finding line inside a sentence is ordinary prose, and every
            # round of this one has written such a sentence.
            "R9 a whole finding quoted inside a sentence is still prose",
            "FINDING F1 | requirement | UNEXECUTED | introduced | note\n"
            'the line "FINDING F2 | security | CONFIRMED | introduced | blocking"'
            " was wrong\nREVIEW: findings\n",
            None,
            1,
            verdict.CLEAN,
        ),
        (
            # And the *shape* is what triggers it — the keyword, an id and a
            # pipe — not the keyword alone, so ordinary prose about the review
            # still passes. The first version of this case proved nothing: it
            # contained no keyword at all, so widening the shape to the bare
            # keyword left it green. A line that *opens* with the keyword still
            # goes to the strict branch, which the second draft tripped over.
            "R9 leaves prose without the shape alone",
            "every RESOLVED line is listed above, and no FINDING remains open\n"
            "## Earlier findings\nREVIEW: clean\n",
            None,
            1,
            verdict.CLEAN,
        ),
        (
            # F25/R8: output cut off after its first note used to return CLEAN,
            # which the hook cached as an approval and `post-commit` then
            # advanced past, so the findings never printed were never reviewed.
            "R8 a review cut off after a note is not clean",
            "FINDING F1 | security | CONFIRMED | introduced | note\nbody text cut off mid-sent",
            None,
            1,
            verdict.NO_VERDICT,
        ),
        (
            # R8 is about the *absence* of a verdict line, not about disagreeing
            # with one, so F17's case has to keep passing: notes only, closing
            # line `findings`, nothing blocking.
            "R8 leaves F17's notes-only case alone",
            "FINDING F1 | security | CONFIRMED | introduced | note\nREVIEW: findings\n",
            None,
            1,
            verdict.CLEAN,
        ),
        (
            # F24/R7, within one output: the last line used to win, so a
            # blocking finding followed by the same id as a note came out clean
            # with no resolution line and no round to survive.
            "R7 a duplicate id keeps its strongest reading",
            "FINDING F9 | security | CONFIRMED | introduced | blocking\n"
            "FINDING F9 | requirement | UNEXECUTED | introduced | note\n"
            "REVIEW: findings\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            # F24/R7, across rounds: relisting as UNEXECUTED blocks now but
            # becomes the history, where recorded-open could close it from
            # round 3. The earlier line is carried so the history keeps
            # CONFIRMED; the next case is what that history then refuses.
            "R7 a weakened relisting is carried forward",
            "FINDING F1 | security | UNEXECUTED | introduced | blocking\n"
            "RESOLVED F2 | fixed\nREVIEW: findings\n",
            PREV,
            2,
            verdict.BLOCKED,
        ),
        (
            # And the legitimate form still passes, so R6 is precise rather than
            # merely strict: a downgrade that says so is accepted.
            "R6 a downgrade with a resolution line is accepted",
            "FINDING F1 | security | CONFIRMED | introduced | note\n"
            "RESOLVED F1 | fixed\nRESOLVED F2 | fixed\nREVIEW: clean\n",
            PREV,
            9,
            verdict.CLEAN,
        ),
        (
            "malformed finding line",
            "FINDING F1 | security | maybe | introduced | blocking\nREVIEW: findings\n",
            None,
            1,
            verdict.NO_VERDICT,
        ),
    ],
)
def test_rule(tmp_path: Path, case: tuple[str, str, str | None, int, int]) -> None:
    name, current, previous, round_, expected = case
    assert run(tmp_path, current, previous, round_) == expected, name


def test_carried_forward_lines_are_printed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run(tmp_path, "REVIEW: clean\n", PREV, 2) == verdict.BLOCKED
    out = capsys.readouterr().out.splitlines()
    assert out == [
        "FINDING F1 | security | CONFIRMED | introduced | blocking",
        "FINDING F2 | requirement | UNEXECUTED | introduced | blocking",
    ]


def test_a_resolved_finding_is_not_carried_forward(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """F27, and the first version of this test could not fail.

    A finding relisted as a weaker note *and* resolved was still carried, so the
    next round's history demanded it be resolved all over again.

    Two conditions had to be in the fixture and the first version had neither.
    Written as a verdict assertion, it could not fail: the verdict is `CLEAN`
    either way, since only the carried lines differ. Written without a second
    finding that blocks, it still could not fail: `carried` is printed only when
    something blocks, which is the condition the reviewer's own report named and
    the fixture left out. Both measured as zero added failures before this.
    """
    settled = (
        "FINDING F1 | requirement | UNEXECUTED | introduced | note\n"
        "FINDING F9 | requirement | UNEXECUTED | introduced | blocking\n"
        "RESOLVED F1 | fixed\nRESOLVED F2 | fixed\nREVIEW: findings\n"
    )
    assert run(tmp_path, settled, PREV, 2) == verdict.BLOCKED  # F9, newly reported
    assert capsys.readouterr().out.splitlines() == [], (
        "a finding that was relisted and resolved was carried into the next round's "
        "history, where it would have to be resolved a second time"
    )


def test_a_weakened_relisting_cannot_be_closed_a_round_later(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """R7's cross-round half, driven as the two rounds it takes.

    Asserting only the verdict would miss this: round 2 blocks either way,
    because the relisted finding is still `blocking`. The defect is what round 2
    *writes* — `pr_review.sh` appends the carried lines to the verdict file, and
    that file is round 3's history — so a relisting as `UNEXECUTED` would let
    `recorded-open` close a `security` + `CONFIRMED` finding from round 3, which
    is R3 reached in two moves without ever contradicting it (M7 item 24, F24).
    """
    relisted = (
        "FINDING F1 | security | UNEXECUTED | introduced | blocking\n"
        "RESOLVED F2 | fixed\nREVIEW: findings\n"
    )
    assert run(tmp_path, relisted, PREV, 2) == verdict.BLOCKED
    carried = capsys.readouterr().out.splitlines()
    assert "FINDING F1 | security | CONFIRMED | introduced | blocking" in carried, (
        "the stronger earlier reading was not carried into the history, so the next "
        "round would see F1 as UNEXECUTED and recorded-open could close it"
    )

    # Round 3, with round 2's output plus what it carried, which is what the
    # hook writes. `recorded-open` must still not close it.
    history = relisted + "\n".join(carried) + "\n"
    closing = "RESOLVED F1 | recorded-open\nREVIEW: clean\n"
    assert run(tmp_path, closing, history, 3) == verdict.BLOCKED
