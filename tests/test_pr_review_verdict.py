"""Each rule in scripts/pr_review_verdict.py has a case here that goes red
if the rule is removed. The rule names match the module docstring, which is the
one place they are counted — a count here went stale twice while every rule it
counted stayed right (F23, F30)."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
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

#: One blocking finding and nothing else, for the cases that ask whether a
#: particular line **resolved** it. `PREV` cannot answer that: F2 is blocking
#: too and carries the verdict whatever happens to F1, so two cases written
#: against it passed with their fix reverted and the mutation that should have
#: reddened them added nothing. Measured — 36 passed against a mutated module —
#: and the third test in this round to hold for a reason other than the one it
#: was written for.
PREV_ONE = """\
FINDING F1 | security | CONFIRMED | introduced | blocking
A real confirmed security finding, with its reproduction.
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
            # **Round 7's case, and R10 deliberately answers it the other way.**
            # That round pasted a probe transcript into its report as evidence
            # for a *different* finding — a block holding a blocking `FINDING F1`
            # line, indented six spaces — and was refused over a finding nobody
            # had raised. Reading the quoted line as a declaration was the fix's
            # own target; **not** reading it turned out to approve commits
            # (`test_r10_a_blocking_finding_is_read_wherever_it_appears`), so the
            # false refusal is kept on purpose and the reviewer's prompt says how
            # to avoid it: describe a finding line, never paste one.
            "a quoted finding still blocks, and that is the accepted cost",
            "No new findings.\n\n- the probe printed:\n\n"
            "      FINDING F1 | security | CONFIRMED | introduced | blocking\n\n"
            "REVIEW: clean\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            # A quoted `RESOLVED` cleared a real `security` + `CONFIRMED`
            # blocking finding: measured at exit 0, clean. R3 is the rule the
            # owner made unconditional, and this walked past it with no attacker
            # — a reviewer quoting its own earlier output is the ordinary case,
            # which is how it was found.
            "a quoted resolution resolves nothing",
            "Nothing to report.\n\n- the transcript read:\n\n"
            "      RESOLVED F1 | fixed\n\nREVIEW: clean\n",
            PREV_ONE,
            9,
            verdict.BLOCKED,
        ),
        (
            # Both of Markdown's spellings, because answering only the one that
            # was demonstrated is the shape five of M3.5's six rounds found.
            "a fenced resolution resolves nothing either",
            "Nothing to report.\n\n~~~\nRESOLVED F1 | fixed\n~~~\n\nREVIEW: clean\n",
            PREV_ONE,
            9,
            verdict.BLOCKED,
        ),
        (
            # The other fence character, and the control for all three: an
            # *unquoted* resolution of the same finding must still resolve it,
            # or these cases would pass under a module that resolved nothing.
            "a fenced resolution resolves nothing, backticks too",
            "Nothing to report.\n\n```\nRESOLVED F1 | fixed\n```\n\nREVIEW: clean\n",
            PREV_ONE,
            9,
            verdict.BLOCKED,
        ),
        (
            "an unquoted resolution of the same finding still resolves it",
            "RESOLVED F1 | fixed\nREVIEW: clean\n",
            PREV_ONE,
            9,
            verdict.CLEAN,
        ),
        (
            # Four spaces, not "any indentation": decoration stays forgiven, and
            # a real finding written under a bullet is indented two. Refusing
            # that is the over-refusal R9's own comment records paying for once.
            "a finding indented under a bullet still counts",
            "- here it is:\n"
            "  FINDING F9 | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            # F35, and the review that raised it marked it unexecuted: running
            # it found five forms rather than three. The grammar runs to the end
            # of the line, so this is a finding behind a prefix — never a
            # sentence about one. It came out **clean** and was cached as an
            # approval, which is the F29 silence again in the one place the
            # earlier fixes did not reach.
            #
            # Both rows expected no verdict until round 17, when the marker
            # became any leading run of non-word characters rather than a set of
            # them: a bullet is now *read*, which is stricter than refusing to
            # read it and is what `- ` had always done, since `-` was in
            # `DECORATION` and `•` was not. The category "prefix the grammar does
            # not know" has not been widened — it has nearly emptied, and what is
            # left is a prefix holding word characters.
            "R9 a complete finding behind a bullet is read and blocks",
            "FINDING F1 | requirement | UNEXECUTED | introduced | note\n"
            "\u2022 FINDING F2 | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            "R9 a task-list marker is a prefix like any other",
            "FINDING F1 | requirement | UNEXECUTED | introduced | note\n"
            "- [ ] FINDING F2 | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            # And the category that is left: a prefix carrying word characters,
            # which no amount of non-word stripping reaches.
            "R9 a prefix holding words still gets no verdict",
            "FINDING F1 | requirement | UNEXECUTED | introduced | note\n"
            "note: FINDING F2 | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n",
            None,
            1,
            verdict.NO_VERDICT,
        ),
        (
            # Round 18: the same prefix with a *decorated* keyword was dropped
            # with nothing on stderr, because the shape test demanded whitespace
            # after the keyword. The plain row above reached it and gave no
            # verdict, so the discriminator was the decoration and not the prefix.
            "R9 a decorated keyword behind a word prefix is not silent",
            "FINDING F1 | requirement | UNEXECUTED | introduced | note\n"
            "New: **FINDING** F2 | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n",
            None,
            1,
            verdict.NO_VERDICT,
        ),
        (
            # Noise on *both* sides of a list marker: a number then a bullet, one
            # pass of which stopped at the number.
            "R9 a bullet after a list number is noise too",
            "1. \u2022 **FINDING** F2 | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            # Round 19: the emphasis closing after the *id* rather than after the
            # keyword, which the round-17 pass did not reach because it rewrote
            # one gap and this needs both.
            "R9 emphasis closing after the id is read",
            "**FINDING F2** | security | CONFIRMED | introduced | blocking\nREVIEW: findings\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            # And `_` is a word character, so `\W` alone never matched Markdown's
            # other emphasis mark.
            "R9 underscores are emphasis too",
            "__FINDING F2__ | security | CONFIRMED | introduced | blocking\nREVIEW: findings\n",
            None,
            1,
            verdict.BLOCKED,
        ),
        (
            # Round 20: `EMBEDDED` took one id where `ID_RUN` took a run, so a
            # slip naming two behind a prefix matched neither and was dropped.
            "R9 a run of ids behind a word prefix is not silent",
            "New: FINDING F2, F3 | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n",
            None,
            1,
            verdict.NO_VERDICT,
        ),
        (
            # `_` is a word character, so `\b` after the keyword never matched
            # Markdown's other emphasis mark: this resolved nothing before.
            "R12 an underscored resolution keyword resolves",
            "RESOLVED F1 | fixed\nREVIEW: clean\n".replace("RESOLVED", "__RESOLVED__", 1),
            "FINDING F1 | security | CONFIRMED | introduced | blocking\nREVIEW: findings\n",
            2,
            verdict.CLEAN,
        ),
        (
            # Measured in round 20: the round-18 tail normalisation was covered
            # only on the FINDING side, where round 20's own normalisation of the
            # id run now reaches the same lines — so removing it added nothing.
            # A decorated *resolution* is what it is load-bearing for: without it
            # the line reads as prose and the report comes back silent, where it
            # should say it could not be read.
            "R11 a decorated resolution behind a word prefix is unreadable, not prose",
            "New: **RESOLVED** F1 | fixed\nREVIEW: clean\n",
            None,
            1,
            verdict.NO_VERDICT,
        ),
        (
            "R9 emphasis after the id behind a word prefix is not silent",
            "New: **FINDING F2** | security | CONFIRMED | introduced | blocking\n"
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


#: R10's two directions, measured as round 8 reported them. A blocking finding
#: must survive every way of wrapping it; a resolution must survive none.
#: Assembled from parts so no literal grammar line sits in this file at column 0
#: where this very module would read it as a declaration about itself.
_F = "FINDING F9 | security | CONFIRMED | introduced | blocking"
_R = "RESOLVED F1 | fixed"
#: Round A of the two-round histories R11 needs: one valid blocking finding and
#: one whose header the grammar cannot read. Shared by both halves of that
#: coverage, which were one function until twenty rounds of cases outgrew the
#: statement limit — the same history, read for two different questions.
_ROUND_A = (
    f"{_F}\n"
    "FINDING F2 | security | CONFIRMED | introduced | blocking (see below)\n"
    "REVIEW: findings\n"
)
#: A round that settles the readable finding and says nothing about the other.
_SILENT = "RESOLVED F9 | fixed\nREVIEW: clean\n"
#: And one that settles the readable finding plus the first recovered id.
_ONE = "RESOLVED F9 | fixed\nRESOLVED F2 | fixed\nREVIEW: clean\n"
#: And one that settles both recovered ids.
_BOTH = "RESOLVED F9 | fixed\nRESOLVED F2 | fixed\nRESOLVED F3 | fixed\nREVIEW: clean\n"


@pytest.mark.parametrize(
    "case",
    [
        ("control: a fence, closed, then the finding", f"n\n\n```\nq\n```\n\n{_F}\n"),
        ("an unclosed fence before the finding", f"n\n\n```\nq\n\n{_F}\n"),
        ("a fence opened on a list marker", f"- ```\nq\n```\n\n{_F}\n"),
        ("a tilde line inside a backtick fence", f"```\n~~~\n```\n\n{_F}\n"),
        ("a four-backtick fence holding a three", f"````\n```\n````\n\n{_F}\n"),
        ("the finding written inside a fence", f"n\n\n```\n{_F}\n```\n"),
        ("the finding indented four under a nested bullet", f"- a\n  - b\n    {_F}\n"),
        ("the finding after a tab", f"n\n\n\t{_F}\n"),
    ],
    ids=lambda case: case[0],
)
def test_r10_a_blocking_finding_is_read_wherever_it_appears(
    tmp_path: Path, case: tuple[str, str]
) -> None:
    """Quoting cannot discard a finding, which is the half the first fix broke.

    Skipping quoted lines in *both* directions made each of these pass the commit
    unreviewed: the module returned no verdict, and `no_verdict` exits 0 on a
    first offence, so eight shapes of ordinary Markdown — a fence opened on a
    bullet, four spaces under a nested list — let a confirmed security finding
    through (the reviewer's F31, round 8). Not *approved*: `approved-tree` is not
    written on that path, so the next commit is refused, and this docstring said
    otherwise for a round (F38).
    """
    name, body = case
    assert run(tmp_path, f"{body}REVIEW: findings\n", None, 1) == verdict.BLOCKED, name


@pytest.mark.parametrize(
    "case",
    [
        # The controls, which keep the rest honest: these would also pass under a
        # module that resolved nothing at all, and the last two are the forms a
        # reviewer writes beside a code block.
        ("control: a plain resolution still resolves", f"{_R}\n", verdict.CLEAN),
        ("control: bold, which _undecorated strips", f"**{_R}**\n", verdict.CLEAN),
        (
            "control: under a heading after a code block, which is the asked shape",
            f"```\nq\n```\n\n## Resolutions\n\n{_R}\n",
            verdict.CLEAN,
        ),
        (
            "control: two resolutions in one run",
            f"prose\n\n{_R}\nRESOLVED F2 | fixed\n",
            verdict.CLEAN,
        ),
        ("indented four spaces", f"n\n\n    {_R}\n\n", verdict.BLOCKED),
        ("inside a backtick fence", f"n\n\n```\n{_R}\n```\n\n", verdict.BLOCKED),
        ("inside a tilde fence", f"n\n\n~~~\n{_R}\n~~~\n\n", verdict.BLOCKED),
        ("after a tab", f"n\n\n\t{_R}\n\n", verdict.BLOCKED),
        ("in a blockquote", f"n\n\n> {_R}\n\n", verdict.BLOCKED),
        (
            "a tilde fence nested inside a backtick one",
            f"```\n~~~\n{_R}\n~~~\n```\n\n",
            verdict.BLOCKED,
        ),
        # Round 9's three, each of which cleared a confirmed security finding at
        # exit 0 with nothing on stderr, because "not inside a code block" is a
        # denylist over Markdown and these are ordinary Markdown.
        ("a fence opened on a bullet", f"- ```\n  {_R}\n```\n\n", verdict.BLOCKED),
        ("a tilde fence opened on '1. '", f"1. ~~~\n   {_R}\n~~~\n\n", verdict.BLOCKED),
        (
            "a ```text line taken for a closing fence",
            f"```\n```text\n{_R}\n```\n\n",
            verdict.BLOCKED,
        ),
        # And the position itself, with no block involved at all: the grammar
        # puts a resolution at column 0, so a bullet is not a declaration either.
        ("a resolution in a bullet", f"- {_R}\n\n", verdict.BLOCKED),
        ("a resolution indented two under a bullet", f"- a\n  {_R}\n\n", verdict.BLOCKED),
        # Round 10's two, which *inverted* the block flag so that a column-0
        # resolution inside a block counted. Neither is reachable now, because the
        # run is found by walking back from the end and a delimiter can only stop
        # it. The first opens with an inline span, which Markdown does not treat
        # as a fence at all; the second closes a list's fence at five spaces.
        (
            "a triple-backtick inline span inverting the flag",
            f"```make stage``` was run\n\n```\n{_R}\n```\n\n",
            verdict.BLOCKED,
        ),
        (
            "a fence opened at three spaces and closed at five",
            f"   ```\n   q\n     ```\n\n```\n{_R}\n```\n\n",
            verdict.BLOCKED,
        ),
        # The run itself is void when a code block ends right above it, which is
        # the cost R12 pays for needing no state. Stated here so that a reader who
        # hits the refusal finds the reason in a test rather than guessing.
        ("a code block directly above the run", f"```\nq\n```\n{_R}\n", verdict.BLOCKED),
    ],
    ids=lambda case: case[0],
)
def test_r10_a_quoted_resolution_resolves_nothing(
    tmp_path: Path, case: tuple[str, str, int]
) -> None:
    """And quoting cannot close one, which is what the fix was for.

    The control is the row that keeps the rest honest: an unquoted resolution of
    the same id must still resolve it, or every row here would also pass under a
    module that resolved nothing at all.
    """
    name, body, expected = case
    assert run(tmp_path, f"{body}REVIEW: clean\n", PREV_ONE, 9) == expected, name


@pytest.mark.parametrize(
    "case",
    [
        ("a truncated finding line below it", "FINDING F10 | security | CONF"),
        ("a resolution line with a tail", "RESOLVED F10 | fixed and also answered"),
        # The whole grammar behind a prefix `_undecorated` does not know, which
        # is the shape R9 refuses. This row read `… | CONFIRMED | ` for a round
        # and stopped before the last field, so `FINDING.match(tail)` failed and
        # the parser took it for prose — the row passed whether or not malformed
        # lines were collected, which is exactly what it was written to test
        # (the reviewer's F42, round 12). **And its prefix had to change twice**:
        # a `•` stopped being unknown in round 17, when any leading run of
        # non-word characters became noise, so the line parsed as a valid note and
        # the row again passed either way (F97, round 19). A prefix holding word
        # characters is the category that is actually left.
        (
            "a finding behind an unknown prefix",
            "note: FINDING F10 | security | CONFIRMED | introduced | note",
        ),
    ],
    ids=lambda case: case[0],
)
def test_r11_a_malformed_line_does_not_discard_a_finding_beside_it(
    tmp_path: Path, case: tuple[str, str]
) -> None:
    """F37: one bad line used to unwind the parse and take a real finding with it.

    The result was no verdict, which `pr_review.sh` turns into exit 0 on a first
    offence — so a truncated line in a long report passed a confirmed security
    finding that the same output had just declared.
    """
    name, bad = case
    body = f"{_F}\nIts reproduction.\n{bad}\n"
    assert run(tmp_path, f"{body}REVIEW: findings\n", None, 1) == verdict.BLOCKED, name


def test_r11_a_malformed_line_alone_is_still_no_verdict(tmp_path: Path) -> None:
    """And the other half, or R11 would be a way to ignore unreadable output.

    Nothing blocking beside it means the parser has not read the report, which is
    H-1's "I did not check" and must not read as "I checked and it is fine".
    """
    body = "No findings this round.\nFINDING F10 | security | CONF\n"
    assert run(tmp_path, f"{body}REVIEW: clean\n", None, 1) == verdict.NO_VERDICT


def test_r11_a_malformed_finding_in_the_history_is_not_lost() -> None:
    """F39: the hole the R11 fix opened, which no single-round case can show.

    Round A reports a valid blocking finding and a second one whose header ends
    `blocking (see below)`. A refuses on the first. Round B resolves the first
    and says nothing about the second — and before this, the history's malformed
    line was dropped with no message, so B came back clean and `finish 0` wrote
    `approved-tree`. R4 says dropping a finding resolves nothing.
    """
    with tempfile.TemporaryDirectory() as raw:
        tmp = Path(raw)
        round_a, silent = _ROUND_A, _SILENT
        assert run(tmp, round_a, None, 1) == verdict.BLOCKED, "round A"
        assert run(tmp, silent, round_a, 2) == verdict.BLOCKED, "round B stays blocked on F2"
        assert run(tmp, _ONE, round_a, 2) == verdict.CLEAN, "naming it resolves it"

        # Round 11's three, each of which walked past the first fix's separate
        # branch for a recovered id. They pass now because the recovered finding
        # is merged into the history instead, so the ordinary loop applies R6, R7
        # and the rest to it — the fix removed a branch rather than adding one.
        downgraded = (
            "FINDING F2 | security | UNEXECUTED | introduced | note\n"
            "\nRESOLVED F9 | fixed\nREVIEW: clean\n"
        )
        assert run(tmp, downgraded, round_a, 2) == verdict.BLOCKED, "R6: downgrade needs a line"
        both_readings = f"FINDING F2 | security | CONFIRMED | introduced | note\n{round_a}"
        assert run(tmp, silent, both_readings, 2) == verdict.BLOCKED, "R7: strongest reading"
        wrong_id = (
            f"{_F}\n"
            "• follow-up to F9: FINDING F2 | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n"
        )
        assert run(tmp, silent, wrong_id, 2) == verdict.BLOCKED, "the id after the keyword"

        # Round 13's: a blocking finding sharing its line with a malformed
        # resolution. The first F41 fix asked the keyword before looking for an
        # id, so the resolution's `continue` dropped F2 while stderr printed the
        # line and called it irrelevant.
        on_a_resolution_line = (
            f"{_F}\n"
            "RESOLVED F3 | fixed, but it exposed "
            "FINDING F2 | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n"
        )
        assert run(tmp, silent, on_a_resolution_line, 2) == verdict.BLOCKED, "recovery comes first"

        # And the other direction, which is what keeps the recovery anchored on
        # the keyword. A bare `F\d+` search passed every case above once the
        # recovery became `findall` — an id recovered in error only refuses, so
        # nothing went red — but it would also lift an id out of *prose* in the
        # complaint and block a finding nobody reported. Measured, after a
        # mutation to the loose form added zero failures (round 13).
        prose = (
            "FINDING F1 | security | CONFIRMED | introduced | note\n"
            "RESOLVED F3 | fixed, and see F7 for the follow-up\n"
            "REVIEW: findings\n"
        )
        assert run(tmp, "REVIEW: clean\n", prose, 2) == verdict.CLEAN, "F7 is prose, not a finding"


def test_r11_every_id_shape_in_a_malformed_header_is_recovered() -> None:
    """The other half of R11: which *shapes* of id the history recovers.

    Rounds 14 to 20, each of which lost an id to a shape the round before had not
    met — two ids in one field, two headers on one line, a decorated id, dash
    separators, a run behind a prefix. Split from the function above when twenty
    rounds of cases crossed the statement limit; both read the same history
    (`_ROUND_A`), one for whether a dropped finding stays blocking and this one
    for whether the id was found at all.
    """
    with tempfile.TemporaryDirectory() as raw:
        tmp = Path(raw)
        silent, one, both = _SILENT, _ONE, _BOTH

        # Round 14's two, which the id field answers together. A header naming
        # more than one id lost every id but the first, because the recovery
        # wanted the keyword in front of each; and a decorated id was recovered
        # as nothing at all.
        two_ids = (
            f"{_F}\nFINDING F2, F3 | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n"
        )
        assert run(tmp, one, two_ids, 2) == verdict.BLOCKED, "F3 is not lost"
        assert run(tmp, both, two_ids, 2) == verdict.CLEAN, "and settling both clears it"
        # Round 15's: two whole headers on one line. The id field fixed `F2, F3`
        # and narrowed this, because `search` stops at the first field — the fix
        # for one id-shape losing the other.
        tail = "| security | CONFIRMED | introduced | blocking"
        two_headers = f"{_F}\nFINDING F2 {tail} ; FINDING F3 {tail}\nREVIEW: findings\n"
        assert run(tmp, one, two_headers, 2) == verdict.BLOCKED, "the second header is not lost"
        assert run(tmp, both, two_headers, 2) == verdict.CLEAN, "and settling both clears it"
        decorated = (
            f"{_F}\nFINDING **F2** | security | CONFIRMED | introduced | blocking\n"
            "REVIEW: findings\n"
        )
        assert run(tmp, silent, decorated, 2) == verdict.BLOCKED, "a decorated id is still an id"

        # F44's third part: a sentence that merely opens with the keyword is not
        # an attempt at this grammar, and escalating it locked the branch the way
        # F41 did. It carries no `|`, which is the test — not a list of the
        # punctuation a sentence might use.
        sentence = f"{_F}\nFINDING: the three below share a cause\nREVIEW: findings\n"
        assert run(tmp, silent, sentence, 2) == verdict.CLEAN

        # A sentence naming ids further along contributes none of them: `[^|]*`
        # with no pipe to stop it swallowed the rest of the line and refused an F7
        # nobody reported (round 15). Its own opening id still counts, because a
        # header whose pipes are dashes is exactly the malformed header this
        # recovery is for — so F2 blocks here and F7 does not, and naming F2
        # clears it (round 16).
        names_ids = f"{_F}\nFINDING F2 shares a cause with F7\nREVIEW: findings\n"
        assert run(tmp, one, names_ids, 2) == verdict.CLEAN, "F7 was never a finding"
        assert run(tmp, silent, names_ids, 2) == verdict.BLOCKED

        # The separator slip itself, which gating the *look* on the `|` lost.
        slip = "FINDING F2 - security - CONFIRMED - introduced - blocking"
        dashes = f"{_F}\n{slip}\nREVIEW: findings\n"
        assert run(tmp, one, dashes, 2) == verdict.CLEAN
        assert run(tmp, silent, dashes, 2) == verdict.BLOCKED, (
            "a header with the wrong separator keeps its finding"
        )
        # And the same with an underscored keyword, which `\b` could not see at
        # all: with no pipe on the line the shape test does not reach it either,
        # so the finding was reported as prose and the history lost it.
        under = f"{_F}\n{slip.replace('FINDING', '__FINDING__', 1)}\nREVIEW: findings\n"
        assert run(tmp, one, under, 2) == verdict.CLEAN
        assert run(tmp, silent, under, 2) == verdict.BLOCKED, "an underscored keyword is a keyword"

        # Round 17: and an unpiped line can carry two of them, or a run of ids,
        # which anchoring the search at the start of the line lost — the same
        # one-per-line assumption that cost round 15 its second id field.
        pair = f"{_F}\n{slip} ; {slip.replace('F2', 'F3')}\nREVIEW: findings\n"
        assert run(tmp, one, pair, 2) == verdict.BLOCKED, "the second unpiped header is not lost"
        assert run(tmp, both, pair, 2) == verdict.CLEAN, "and settling both clears it"
        run_of_ids = f"{_F}\n{slip.replace('F2', 'F2, F3')}\nREVIEW: findings\n"
        assert run(tmp, one, run_of_ids, 2) == verdict.BLOCKED, "nor the second id of a run"

        # And a decorated keyword *mid-line*, which the pass that normalises
        # `**FINDING**` cannot reach because it is anchored at the start. This is
        # what keeps `ID_FIELD` tolerant of non-word characters after the keyword:
        # a mutation making it demand whitespace added zero failures until this
        # row existed, and the branch would then have been one nobody could test.
        mid_line = (
            "RESOLVED F3 | fixed, see **FINDING** F2 | "
            "security | CONFIRMED | introduced | blocking\nREVIEW: findings\n"
        )
        assert run(tmp, "REVIEW: clean\n", mid_line, 2) == verdict.BLOCKED, "recovered mid-line"

        # Round 18: and the history recovers the id of a decorated keyword behind
        # a word prefix, which was dropped in silence before.
        prefixed = f"New: **FINDING** F2 | {_F.split('|', 1)[1].strip()}\nREVIEW: findings\n"
        assert run(tmp, "REVIEW: clean\n", prefixed, 2) == verdict.BLOCKED, "not lost"
        assert run(tmp, "RESOLVED F2 | fixed\nREVIEW: clean\n", prefixed, 2) == verdict.CLEAN

        # Round 20: a slip naming two ids behind a prefix matched neither whole
        # grammar, so the keyword was re-derived as RESOLVED — the one reading
        # under which recovery skips the line — and the history lost both ids.
        # Each is recoverable on its own, so resolving one leaves the other.
        slip = (
            "New: FINDING F2, F3 | security | CONFIRMED | introduced | blocking\nREVIEW: findings\n"
        )
        assert run(tmp, "REVIEW: clean\n", slip, 2) == verdict.BLOCKED, "both recovered"
        assert run(tmp, "RESOLVED F2 | fixed\nREVIEW: clean\n", slip, 2) == verdict.BLOCKED, "F3"
        both = "RESOLVED F2 | fixed\nRESOLVED F3 | fixed\nREVIEW: clean\n"
        assert run(tmp, both, slip, 2) == verdict.CLEAN, "both resolved"


def test_r11_a_findings_heading_is_prose_and_not_a_header_with_no_id(tmp_path: Path) -> None:
    """F44's first half, and the word boundary is the whole of it.

    `startswith("FINDING")` makes `## FINDINGS` a finding header whose id is
    missing — no verdict in the current round, and in the history F41's lock. The
    heading is the ordinary shape of a review's own report, so this is not a
    corner: every round of this review wrote one. Measured after a mutation
    removing the boundary added **zero** failures, with the chain probe covering
    it and no row in this file doing so.
    """
    heading = "## FINDINGS\nNone this round.\nREVIEW: clean\n"
    assert run(tmp_path, heading, None, 1) == verdict.CLEAN, "a heading decides nothing"
    beside = f"## FINDINGS\n\n{_F}\nREVIEW: findings\n"
    assert run(tmp_path, beside, None, 1) == verdict.BLOCKED, "and does not mask the finding"


def test_r11_a_history_finding_with_no_id_is_no_verdict(tmp_path: Path) -> None:
    """And the id has to be recoverable, or nothing can name it to resolve it."""
    round_a = "FINDING | security | CONFIRMED | introduced | blocking\nREVIEW: findings\n"
    assert run(tmp_path, "REVIEW: clean\n", round_a, 2) == verdict.NO_VERDICT


def test_r11_an_unreadable_resolution_in_the_history_does_not_lock_the_branch(
    tmp_path: Path,
) -> None:
    """F41: the worst-timed failure of the eleven, because it arrives at the end.

    A refused round whose report carried `RESOLVED F9 | fixed (see above)` became
    the history; that line yields no id, so every later round — including one
    that fixed everything — returned no verdict for ever, since only a refusal
    rewrites the findings file. The history's resolutions are never read here, so
    passing over it loses nothing, and escalating it cost the branch.
    """
    round_a = f"{_F}\nIts reproduction.\n\nRESOLVED F9 | fixed (see above)\nREVIEW: findings\n"
    assert run(tmp_path, round_a, None, 1) == verdict.BLOCKED, "round A still refuses"
    done = "RESOLVED F9 | fixed\nREVIEW: clean\n"
    assert run(tmp_path, done, round_a, 2) == verdict.CLEAN, "round B is not locked out"


def test_r10_an_unclosed_fence_does_not_erase_a_carried_finding() -> None:
    """F32: the chain, which no single-round case can show.

    `pr_review.sh` appends the carried lines after the reviewer's output, and
    that file becomes the next round's history. With quoting applied to findings,
    a round that left a fence open made the appended lines count as code, so the
    next round found nothing to carry and **silence cleared** a confirmed
    security finding — which is the one thing R4 exists to refuse.
    """
    with tempfile.TemporaryDirectory() as raw:
        tmp = Path(raw)
        carried = _F.replace("F9", "F1")
        round_a = f"n\n\n```\nq\n\nREVIEW: findings\n\n## Carried forward\n{carried}\n"
        assert run(tmp, round_a, PREV_ONE, 9) == verdict.BLOCKED, "round A"
        assert run(tmp, "Nothing.\nREVIEW: clean\n", round_a, 9) == verdict.BLOCKED, "round B"


def test_an_unreadable_line_is_named_by_its_own_keyword(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The message says which keyword the line carried, not which grammar it fits.

    A malformed finding fits neither whole grammar, so deriving the keyword by
    asking which one matches called it a resolution — about a line reading
    `FINDING F2, F3 | …`. No verdict changes with it, which is why a mutation
    removing the fix added nothing and this reads the message instead: the
    keyword is consulted for a decision only when nothing could be recovered,
    and the shape test that collected the line cannot match without an id.
    """
    slip = "New: FINDING F2, F3 | security | CONFIRMED | introduced | blocking\nREVIEW: findings\n"
    assert run(tmp_path, slip, None, 1) == verdict.NO_VERDICT
    err = capsys.readouterr().err
    assert "a finding line behind a prefix" in err, err
    assert "a resolved line" not in err, err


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
