"""scripts/pr_review_verdict.py — computes the pre-commit verdict from the
reviewer's output, so the decision is not taken on the reviewer's word.

    python3 pr_review_verdict.py CURRENT [PREVIOUS] ROUND

CURRENT and PREVIOUS are reviewer outputs; PREVIOUS may be "-" (none).
Exit 0 = clean, 1 = blocking findings remain, 2 = no verdict — which covers a
malformed line, "findings" with no finding in the grammar, and output that does
not end in a verdict line at all (R8).

On exit 1, stdout carries the FINDING lines of previous blocking findings
that are still blocking but that CURRENT did not list again (R2-R4).
pr_review.sh appends them to the next round's previous.md, so a finding
carried forward once is not lost in the round after.

Grammar — one line per finding, anywhere in the output, five fields:

    FINDING <Fn> | <kind> | <evidence> | <origin> | <effect>

where kind is security|requirement, evidence is CONFIRMED|UNEXECUTED,
origin is introduced|pre-existing and effect is blocking|note. A resolution
takes three fields:

    RESOLVED <Fn> | fixed|answered|recorded-open

and the last non-empty line is "REVIEW: clean" or "REVIEW: findings".

Rules, each one enforced here, not in the prompt:
  R1 pre-existing is never blocking (milestone harness rule: record, don't
     fix). A pre-existing finding marked blocking is downgraded to a note.
  R2 recorded-open resolves nothing before round 3.
  R3 recorded-open never resolves a finding that was security + CONFIRMED.
  R4 a previous blocking finding that the current output neither resolves
     nor lists again stays blocking. Dropping a finding is not resolving it.
  R5 the computed result wins over the reviewer's last line, in both
     directions. If the computation finds blocking items, the commit is
     blocked whatever the last line says, so a reviewer that drops a finding
     and writes "clean" does not get a pass. If nothing blocks, the commit is
     clean whichever *verdict line* the output ends on — a notes-only review may
     reasonably end "findings", and returning no verdict there threw away a
     sound review and let the commit through unreviewed (F17). R5 is about
     disagreeing with a verdict line, never about doing without one: R8 governs
     an output that ends on neither, and R9 an output whose finding lines the
     grammar cannot read.
  R6 a downgrade is a resolution and needs a resolution line. Listing a
     previously blocking finding again as a note, with no RESOLVED line, used
     to clear it — which walked past R3, the one rule the owner made
     unconditional.
  R9 Markdown comes off both ends of every line before the grammar is applied,
     list markers included, so `**FINDING …`, `1. FINDING …`, a table row and a
     backticked line are read as the findings they are. One used to be skipped
     in silence, so a blocking finding written in bold came out clean. The same
     shape *inside a sentence* is prose quoting a finding: it is reported on
     stderr and not refused, because refusing it made a review that discussed
     its own earlier report unreadable, and a rule that cannot tolerate its own
     vocabulary cannot run. The line between the two is whether the whole
     grammar runs to the end of the line: `• FINDING … | blocking` is a finding
     behind a prefix nobody anticipated and gets no verdict, while
     ``the `FINDING F2 | …` line`` is a sentence.
  R8 nothing blocking is a clean verdict only when the output ends in one of
     the two sentinel lines. Output cut off after its first note used to return
     0, which the hook then cached as an approval — so the findings that were
     never printed were never reviewed again either. A contradictory closing
     line is still overridden; an absent one means the review did not finish.
  R7 a repeated id keeps its strongest reading, not its last one, and the
     history keeps it too. Within one output, a blocking line followed by the
     same id as a note came out clean; across rounds, relisting a security +
     CONFIRMED finding as UNEXECUTED let recorded-open close it a round later.
     Both are R3 walked past without ever contradicting it directly.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

FINDING = re.compile(
    r"^FINDING\s+(F\d+)\s*\|\s*(security|requirement)\s*\|\s*(CONFIRMED|UNEXECUTED)"
    r"\s*\|\s*(introduced|pre-existing)\s*\|\s*(blocking|note)\s*$"
)
RESOLVED = re.compile(r"^RESOLVED\s+(F\d+)\s*\|\s*(fixed|answered|recorded-open)\s*$")
#: The two ways a review may end. R8: without one of them the review did not
#: finish, whatever parsed before the output stopped.
SENTINELS = ("REVIEW: clean", "REVIEW: findings")
#: Markdown a reviewer may wrap a line in. **R9: stripped, and then the grammar
#: is required.** The parser tested `startswith("FINDING")`, so `**FINDING …`
#: or `- FINDING …` was not a finding line at all — it was skipped in silence,
#: and a blocking finding written in bold came out clean, cached as an approval
#: with `last-reviewed` advanced past it. A malformed line already gave no
#: verdict; a decorated one gave a wrong one, so the permissive answer was
#: reserved for exactly the input the parser did not recognise, which is P3's
#: polarity inverted. Found by review (M7 item 24, F29). The reviewer is a model
#: writing Markdown, so bold is an ordinary slip and not an attack: decoration
#: is forgiven, and the body is not.
DECORATION = " \t*_-+#>`|"
#: An ordered-list marker, which `strip` cannot remove because it is not a fixed
#: set of characters. Stripped once, between two passes of DECORATION.
LIST_MARKER = re.compile(r"^\d+[.)]\s+")
#: **The strict half of R9, and the half that was missing.** Stripping a fixed
#: set of characters answers the forms that were demonstrated and not the class
#: behind them: `1. FINDING F2 | …`, `| FINDING F2 | … |` and a backticked line
#: still failed `startswith` and were still skipped in silence. So any line
#: carrying the *shape* of a finding or resolution — the keyword, an `F<number>`
#: and a `|` — is required to parse, and refused as malformed when it does not,
#: wherever the characters around it came from. Found by review twice over (M7
#: item 24, F29): once for the forms, and once because the first fix answered
#: the example rather than the class, which is the shape five of M3.5's six
#: review rounds found and this item has now repeated.
#:
#: **It refused a real review, and what replaced it is this plus thorough
#: undecoration.** Requiring every line carrying the shape to parse made prose
#: that *quotes* a finding line malformed — the reviewer wrote ``a numbered item,
#: `1. FINDING F2 | …` `` about its own earlier report and the whole round came
#: back with no verdict, with nothing to do but turn the reviewer off. A check
#: that refuses every output mentioning its own vocabulary cannot run, which is
#: H-1 arriving from the permissive rule's opposite side.
#:
#: So the shape must be what the line *is*: `_undecorated` takes the Markdown
#: off both ends, list marker included, which leaves every real finding starting
#: with its keyword and reaching the strict branch above. A separate anchored
#: test for the shape was written first and then deleted, because after that
#: undecoration nothing could reach it — a branch that cannot run is a comment
#: with an `elif` in front of it. What remains is the mid-line case, which is
#: reported rather than refused: the complaint behind F29 was silence, and a
#: line nobody read is still named on stderr.
EMBEDDED = re.compile(r"(FINDING|RESOLVED)\s+F\d+\s*\|")


def _undecorated(line: str) -> str:
    """The line with Markdown taken off both ends, including a list marker.

    Two passes of `strip` around the marker, because `1. **FINDING …**` carries
    both and neither order alone removes them.
    """
    return LIST_MARKER.sub("", line.strip(DECORATION), count=1).strip(DECORATION)


CLEAN, BLOCKED, NO_VERDICT = 0, 1, 2

# R2: a disagreement is only recordable once it has survived two rounds of
# review. Named rather than inline so the rule is greppable from the docstring.
RECORD_OPEN_FROM_ROUND = 3
EXPECTED_ARGV = 3  # CURRENT, PREVIOUS, ROUND


class Malformed(Exception):
    pass


def parse(text: str) -> tuple[dict[str, tuple[str, str, str, str, str]], dict[str, str], str]:
    findings: dict[str, tuple[str, str, str, str, str]] = {}
    resolved: dict[str, str] = {}
    lines = [_undecorated(line) for line in text.splitlines() if line.strip()]
    for line in lines:
        if line.startswith("FINDING"):
            m = FINDING.match(line)
            if not m:
                raise Malformed(f"unparseable finding line: {line!r}")
            fid, kind, evidence, origin, effect = m.groups()
            if origin == "pre-existing":
                effect = "note"  # R1
            # **R7: a repeated id keeps its strongest reading, not its last.**
            # The first version let the last line win, so a blocking finding
            # followed by the same id as a `note` came out clean inside a single
            # output — no resolution line, no round to survive, R3 bypassed
            # (M7 item 24, F24). `CONFIRMED` is likewise kept over `UNEXECUTED`,
            # because relisting a confirmed exploit as unexecuted is what lets
            # `recorded-open` close it a round later. A reviewer with something
            # genuinely weaker to say says it with `RESOLVED`.
            previous = findings.get(fid)
            if previous is not None:
                if previous[3] == "blocking":
                    effect = "blocking"
                if previous[1] == "CONFIRMED":
                    evidence = "CONFIRMED"
                if previous[0] == "security":
                    kind = "security"
            findings[fid] = (kind, evidence, origin, effect, line)
        elif line.startswith("RESOLVED"):
            m = RESOLVED.match(line)
            if not m:
                raise Malformed(f"unparseable resolution line: {line!r}")
            resolved[m.group(1)] = m.group(2)
        elif (shape := EMBEDDED.search(line)) is not None:
            tail = line[shape.start() :]
            if FINDING.match(tail) or RESOLVED.match(tail):
                # The *whole* grammar, to the end of the line, behind a prefix
                # `_undecorated` does not know: a finding somebody decorated in
                # an unanticipated way, never prose (F35).
                raise Malformed(
                    f"a finding line behind a prefix the grammar does not know: {line!r}"
                )
            # Short of that, the shape inside a sentence: prose quoting a
            # finding, which every round of this review has done. Reported and
            # not refused, so the answer to F29 is "never silent" rather than
            # "never tolerated".
            print(
                f"pr-reviewer verdict: a finding shape inside prose, not read as a "
                f"finding line: {line!r}",
                file=sys.stderr,
            )
    return findings, resolved, (lines[-1] if lines else "")


def _closes(how: str | None, kind: str, evidence: str, round_: int) -> bool:
    """Whether this resolution closes a finding that was blocking."""
    if how is None:
        return False  # R4: silence resolves nothing
    if how != "recorded-open":
        return True  # fixed or answered
    if kind == "security" and evidence == "CONFIRMED":
        return False  # R3
    return round_ >= RECORD_OPEN_FROM_ROUND  # R2


def blocking_ids(
    current: str, previous: str | None, round_: int
) -> tuple[set[str], list[str], str, int]:
    findings, resolved, last = parse(current)
    blocked = {fid for fid, f in findings.items() if f[3] == "blocking"}
    carried: list[str] = []

    if previous is not None:
        prev_findings, _, _ = parse(previous)
        for fid, (kind, evidence, _origin, effect, line) in sorted(prev_findings.items()):
            if effect != "blocking":
                continue
            # **R7 across rounds, not only within one output.** This round's
            # output becomes next round's history, so relisting a `security` +
            # `CONFIRMED` finding as `UNEXECUTED` — still blocking, so nothing
            # fires now — lets `recorded-open` close it from round 3, which is
            # R3 walked past in two moves instead of one (M7 item 24, F24).
            # Carrying the earlier line forward keeps the stronger reading in
            # the history, and the parse-time merge makes the duplicate safe.
            listed = findings.get(fid)
            # `_closes` first, so a *resolved* finding is not carried: without
            # that, relisting a fixed finding as a weaker note put its old line
            # into the next history, where it had to be resolved all over again.
            # That errs towards refusing, which is why it was a note and not a
            # defect (M7 item 24, F27).
            weakened = (
                listed is not None
                and not _closes(resolved.get(fid), kind, evidence, round_)
                and (
                    (listed[0] == "requirement" and kind == "security")
                    or (listed[1] == "UNEXECUTED" and evidence == "CONFIRMED")
                )
            )
            if weakened:
                carried.append(line)
            if listed is not None and listed[3] == "blocking":
                continue  # still listed as blocking; already in `blocked`
            # R6: a downgrade is a resolution and needs a resolution line. The
            # first version skipped every earlier-round rule as soon as an id
            # was listed again, so a blocking security + CONFIRMED finding came
            # back as a `note` and stopped blocking with no line at all —
            # walking past R3, the one rule the owner made unconditional. Found
            # by review (M7 item 24, F19). Legitimate downgrades still happen;
            # they say so.
            if _closes(resolved.get(fid), kind, evidence, round_):
                continue
            blocked.add(fid)
            if not weakened:  # already carried just above
                carried.append(line)
    return blocked, carried, last, len(findings) + len(resolved)


def main(argv: list[str]) -> int:
    if len(argv) != EXPECTED_ARGV:
        print(__doc__, file=sys.stderr)
        return NO_VERDICT
    current = Path(argv[0]).read_text(encoding="utf-8", errors="replace")
    previous = (
        None if argv[1] == "-" else Path(argv[1]).read_text(encoding="utf-8", errors="replace")
    )
    try:
        round_ = int(argv[2])
        blocked, carried, last, parsed = blocking_ids(current, previous, round_)
    except (Malformed, ValueError) as exc:
        print(f"pr-reviewer verdict: {exc}", file=sys.stderr)
        return NO_VERDICT

    if blocked:  # R5: the computation wins
        if last != "REVIEW: findings":
            print(f"pr-reviewer verdict: last line {last!r} ignored", file=sys.stderr)
        print(f"pr-reviewer verdict: blocking {', '.join(sorted(blocked))}", file=sys.stderr)
        for line in carried:
            print(line)
        return BLOCKED
    if _undecorated(last) != "REVIEW: clean" and not parsed:
        # Nothing in the grammar at all, and a last line that does not claim a
        # clean review: the output was not written to the contract, so there is
        # no verdict to read out of it.
        print(
            f"pr-reviewer verdict: last line {last!r} and no finding in the grammar",
            file=sys.stderr,
        )
        return NO_VERDICT
    if _undecorated(last) not in SENTINELS:
        # **R8: nothing blocking is only a clean verdict if the review finished.**
        # F17's fix accepted *any* last line once one line had parsed, so output
        # cut off after its first note — at a token limit, say — returned 0, the
        # hook cached the approval and `post-commit` advanced `last-reviewed`, so
        # no later review covered the change either. The findings that were never
        # printed are the exposure. Found by review (M7 item 24, F25). Requiring
        # a sentinel keeps F17's own case, which ends `REVIEW: findings`: the
        # computation still beats a *contradictory* closing line, but an absent
        # one is not a contradiction, it is an unfinished review.
        print(
            f"pr-reviewer verdict: nothing blocking, but the output does not end in a "
            f"verdict line — last line {last!r}, {parsed} finding lines parsed. An "
            f"unfinished review is not a clean one.",
            file=sys.stderr,
        )
        return NO_VERDICT
    if _undecorated(last) != "REVIEW: clean":
        # **Notes, correctly written, and a last line that reads `findings`.**
        # The first version returned NO_VERDICT here, justifying it as "the
        # findings were not written in the grammar" — false whenever notes
        # parsed, and the prompt both permits a reviewer to call a notes-only
        # review `findings` and promises a contradictory last line is ignored.
        # So a thorough review of a sound change was thrown away and the commit
        # went through unreviewed. Found by review (M7 item 24, F17). The
        # computation wins in this direction too, which is what R5 says.
        print(
            f"pr-reviewer verdict: last line {last!r}, nothing blocking "
            f"({parsed} finding lines parsed) — clean",
            file=sys.stderr,
        )
    return CLEAN


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
