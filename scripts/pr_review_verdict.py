"""scripts/pr_review_verdict.py — computes the pre-commit verdict from the
reviewer's output, so the decision is not taken on the reviewer's word.

    python3 pr_review_verdict.py CURRENT [PREVIOUS] ROUND

CURRENT and PREVIOUS are reviewer outputs; PREVIOUS may be "-" (none).
Exit 0 = clean, 1 = blocking findings remain, 2 = no verdict — which covers
"findings" with no finding in the grammar, output that does not end in a verdict
line at all (R8), and a line the grammar cannot read **with nothing blocking
beside it**: with something blocking the answer is 1, since one bad line used to
discard every good finding in the same output (R11).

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
     grammar runs to the end of the line: `note: FINDING … | blocking` is a
     finding behind a prefix nobody anticipated and gets no verdict, while
     ``the `FINDING F2 | …` line`` is a sentence. (The example was `•` until
     round 20. Round 17 made every bullet noise, so that line is now *read* and
     blocks — the rule's own example had come to show the opposite of the rule.)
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
  R10 a finding is read wherever it appears, so wrapping one can never discard
     it; a resolution is read only where R12 says. Quoting a resolution used to
     close a confirmed security finding — a reviewer quoting its own earlier
     report is the ordinary case, not an attack — and skipping every quoted line
     instead *discarded* findings and let the commit through unreviewed.
  R11 a line the grammar cannot read is collected, not raised. One used to
     unwind the whole parse, so a truncated line below a confirmed security
     finding turned it into no verdict, which passes once. With something
     blocking beside it the commit is refused and the bad line named; with
     nothing blocking it is still no verdict, since an output the parser cannot
     read has not been read. In the *history* its id is recovered and merged at
     the strongest reading, because a finding whose effect cannot be read is not
     a finding that has been resolved.
  R12 a resolution declares something only in the trailing resolution run: the
     contiguous column-0 RESOLVED lines just above the output's last line, void
     if something fence-like ends that run. Three attempts to ask instead
     whether a line sat inside a code block each shipped one spelling short, two
     of them *inverting* the parser's idea of which side of a fence it was on.
     The polarity is the point, as it is in R10: ask where a resolution is
     allowed, never where it is forbidden, because the second is a denylist over
     the whole of Markdown.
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
#: Any leading run of non-word characters, which is what a marker *is*: `•`, `>`,
#: `-`, four spaces, a quote mark, or several of them. A set of characters was
#: the alternative and it is a denylist over the bullets of Markdown — `•` was
#: absent, so `• **FINDING** F1 | …` reached the dispatch with its bullet intact,
#: matched neither `KEYWORD` nor `EMBEDDED`, and was dropped **in silence**, the
#: one outcome this mechanism exists to refuse. It arrived as a reviewer's
#: *filtered* note, and measuring it is what turned it into a defect (round 17).
LEADING_NOISE = re.compile(r"^\W*")
#: What may sit between a grammar line's tokens: any run of non-word characters,
#: **and underscores**, which are word characters and are Markdown's other
#: emphasis mark. Written once and referred to by every rule that needs it, after
#: three rounds were spent on two copies of this question answered `\s+` in one
#: place and `\W*` in another — and each time the strict copy lost a finding.
GAP = r"[\W_]*"
#: One id, or a run of them joined by anything that is not a word — `F2, F3`.
#: Named for the same reason `GAP` is: `ID_RUN` took a run while `EMBEDDED` took
#: a single id, so `New: FINDING F1, F2 | …` matched neither and was dropped in
#: silence (round 20). Two copies of a rule is the defect; the regex is incidental.
ID_SEQUENCE = r"F\d+(?:[\W_]+F\d+)*"
#: After a keyword: not a letter or a digit. `\b` says "not a word character",
#: and `_` *is* one, so `__RESOLVED__ F1 | fixed` was not recognised as a
#: resolution at all — Markdown's other emphasis mark, missed in the one place
#: round 19 did not reach. `FINDINGS` is still prose, which is what this guards.
AFTER_KEYWORD = r"(?![A-Za-z0-9])"
#: Decoration between a header's tokens, normalised away so the strict grammar
#: can read the line. `strip` takes the opening `**` of `**FINDING F1**` off the
#: line's end and leaves the closing one *interior*, where nothing else reaches
#: it — after the keyword in `**FINDING** F1 | …` (round 17) and after the id in
#: `**FINDING F1** | …` (round 19). One substitution covering both gaps, since
#: handling them separately is how the second came to exist. The trailing
#: lookahead keeps it off a header whose id is genuinely missing.
HEADER_GAPS = re.compile(rf"^(FINDING|RESOLVED){GAP}?(F\d+){GAP}?(?=\|)")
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
#:
#: `GAP` after the keyword, not `\s+`, and the third place that split has cost a
#: round. Behind a prefix carrying a word character — `New:`, `[x]` — a
#: *decorated* keyword matched neither this nor `KEYWORD`, and the line was
#: dropped with **nothing on stderr**: the plain `note: FINDING F2 | …` reached
#: here and gave no verdict, while `New: **FINDING** F1 | …` was silent, so the
#: discriminator was the decoration rather than the prefix the ledger had named
#: (round 18).
EMBEDDED = re.compile(rf"(FINDING|RESOLVED){GAP}{ID_SEQUENCE}{GAP}\|")
#: Anything that **might** be a fence, at any indentation and behind an optional
#: list marker. Deliberately loose: it is no longer used to decide whether a line
#: sits in a code block, only to refuse a resolution run that one might reach, so
#: over-matching here costs a refusal and never a pass (R12 below).
FENCE = re.compile(r"^\s*(?:(?:[-*+]|\d+[.)])\s+)?(?:`{3,}|~{3,})")
#: **R10: a resolution is a declaration only where the grammar puts it.**
#:
#: Round 7 pasted a probe transcript into its report — a block holding a real
#: blocking `FINDING` line as evidence for a *different* finding — and
#: `_undecorated` took the indentation off with the rest of the Markdown, so the
#: quoted line was read as a declaration and the round was refused over a finding
#: nobody had raised. The mirror was worse and was measured: a quoted `RESOLVED
#: F1 | fixed` came back **exit 0, clean**, against a previous round holding a
#: real `security` + `CONFIRMED` blocking F1 — straight past R3, the rule the
#: owner made unconditional, with no attacker, since a reviewer quoting its own
#: earlier output is the ordinary case.
#:
#: **The first fix skipped quoted lines in both directions, and that was worse
#: than what it fixed.** A blocking finding inside a block — or after a fence
#: opened on a list marker, or indented four spaces under a nested bullet, all of
#: them ordinary Markdown — was *discarded*: eight shapes measured where the line
#: before the fix gave exit 1, each returning **no verdict**, which
#: `pr_review.sh` turns into exit 0 on a first offence. So the commit passed
#: unreviewed rather than passing as approved — `approved-tree` is not written on
#: that path, and this comment said it was for a round (the reviewer's F38). The
#: next commit is then refused, which is the only thing that stopped it being
#: silent. Worse again across rounds: an unclosed fence made the carried lines
#: `pr_review.sh` appends count as code, so the next round found nothing to carry
#: and silence cleared a confirmed security finding, which is exactly what R4
#: exists to refuse (F31 and F32, round 8).
#:
#: **The second fix read "not inside a code block" as the test, and that is a
#: denylist over Markdown.** Three more shapes walked past it — a fence opened on
#: `- `, one on `1. `, and a ```` ```text ```` line taken for a closing fence —
#: each clearing a confirmed security finding at exit 0 with nothing on stderr,
#: while the comment here claimed every detection error could only *ignore* a
#: resolution (F36). It cannot: under-detecting an open block is the direction
#: that counts one.
#:
#: **The third fix read "at column 0, outside any fence" as the test, and the
#: second half was still the denylist.** Two more shapes inverted the block flag
#: and then counted a column-0 resolution inside a block: a prose line opening
#: with a triple-backtick *inline span*, which Markdown does not treat as a fence
#: at all because its info string holds backticks, and a fence opened on a bullet
#: indented three and closed at five, past the three the pattern allowed. Both
#: make the **next** real opening fence read as a close (F36 again, round 10).
#:
#: That is the shape of the whole chain, and it is why block tracking is gone from
#: the decision: a single on/off flag can be *inverted*, so a rule that is too
#: strict at one line is too permissive at the next, and no amount of fence
#: grammar bounds it — CommonMark's fence rules are a specification, not a
#: predicate, and three rounds of approximating them each left one spelling.
#:
#: **R12: a resolution declares something only in the trailing resolution run** —
#: the contiguous stretch of column-0 `RESOLVED` lines and blank lines
#: immediately above the output's final line, and void if the line that ends that
#: stretch is anything a fence could be. No state is tracked, nothing is
#: balanced, and the walk is backwards from the end, so a block delimiter can
#: only ever *stop* the run and never open one inside it. A **finding** is still
#: read wherever it appears, so wrapping one can never discard it — quoting a
#: finding costs a false refusal, which is the safe direction, and the prompt says
#: how to avoid it.
#:
#: The cost is real and is stated rather than discovered: a code block directly
#: above the resolutions voids the run, so the prompt asks for the `RESOLVED`
#: lines under a heading at the end. A refusal is what that costs.
RESOLUTION_AT_COLUMN_0 = re.compile(rf"^[*_]{{0,2}}RESOLVED{AFTER_KEYWORD}")
#: A line that is *trying* to be a grammar line: the keyword as a whole word, so
#: a `## FINDINGS` heading is prose. Without the boundary it was read as a
#: finding header with no id, which is no verdict and, in the history, a branch
#: that never unlocks (F44).
KEYWORD = re.compile(rf"^(FINDING|RESOLVED){AFTER_KEYWORD}")
#: The **id field** of a finding header — everything between the keyword and the
#: first `|` — and the ids inside it. Ids are recovered from that field alone,
#: which is one rule where three were needed: it ignores an id in prose after the
#: pipe (`RESOLVED F3 | fixed, and see F7`), takes every id when a slip names
#: more than one (`FINDING F2, F3 | …`, where matching `FINDING\s+(F\d+)` found
#: only F2 and silently dropped F3), and sees through decoration (`FINDING
#: **F2** | …`) without stripping anything. F44 and F45, round 14. `GAP` rather
#: than `\s+` after the keyword, to match `ID_RUN` below: the two disagreed about
#: what may sit between keyword and id, and the stricter one lost the id of a
#: header carrying *both* an unknown prefix and a decorated keyword — `•
#: **FINDING** F1 | …`, which `_undecorated` leaves as `FINDING** F1 | …`. That
#: came in as a filtered note rather than a finding, so the measurement is what
#: promoted it (round 17).
ID_FIELD = re.compile(rf"FINDING{GAP}([^|]*)")
ID = re.compile(r"F\d+")
#: The **run of ids after a keyword**, for a malformed header carrying no `|` at
#: all — a separator slip such as `FINDING F2 - security - …`, whose ids are in
#: the one place the grammar puts them. The run stops at the first word that is
#: not an id, so `FINDING F2 shares a cause with F7` gives F2 and never F7, and
#: `FINDING: the three below …` gives nothing. It is **not** anchored at the
#: start: anchoring it assumed one header per line, and lost the second of
#: `FINDING F2 - … ; FINDING F3 - …` exactly as `search` had lost the second id
#: field a round earlier (round 17).
ID_RUN = re.compile(rf"FINDING{GAP}({ID_SEQUENCE})")


def _undecorated(line: str) -> str:
    """The line with Markdown taken off both ends, including a list marker.

    Two passes of `strip` around the marker, because `1. **FINDING …**` carries
    both and neither order alone removes them — and **noise on both sides of the
    marker too**, since `1. •` is a number followed by a bullet and one pass
    stopped at the number (round 18). Then the keyword's own trailing decoration,
    which no amount of stripping at the *ends* can reach once the opening half
    has gone — on either side of the id, since `**FINDING F1**` closes after it.
    """
    bare = LEADING_NOISE.sub("", line.strip())
    bare = LEADING_NOISE.sub("", LIST_MARKER.sub("", bare, count=1))
    return HEADER_GAPS.sub(r"\1 \2 ", bare.strip(DECORATION))


def _declarations(text: str) -> list[tuple[str, bool]]:
    """Each non-empty line, undecorated, paired with whether it is **in the
    trailing resolution run** and may therefore declare a resolution. Nothing
    else about a line is decided here, and a finding is never filtered by this
    flag — R12 above says why.

    The flag was "is this quoted" for two rounds, and that is not the same
    question. Quoting is a property of Markdown, with as many spellings as
    Markdown has, so testing for it is a denylist: five shapes walked past two
    attempts, the last two by *inverting* the block flag so that a rule which had
    been too strict became too permissive further down.

    A separate function because `parse` had too many branches with this inside
    it, which `ruff` says and is right about.

    The **sentinel** is deliberately read elsewhere, from every non-empty line,
    so a trailing quoted block after `REVIEW: clean` keeps giving no verdict
    exactly as it did.
    """
    raws = text.splitlines()
    allowed = _trailing_resolution_run(raws)
    return [(_undecorated(r), i in allowed) for i, r in enumerate(raws) if r.strip()]


def _trailing_resolution_run(raws: list[str]) -> set[int]:
    """Indices of the `RESOLVED` lines in the run just above the final line.

    Walk back from the last non-blank line — the sentinel — taking column-0
    `RESOLVED` lines and blanks. The first line that is neither ends the run, and
    **if that line could be a fence the run is void**, because then the
    resolutions may sit inside a code block. Nothing is balanced and no state
    survives a line, so a delimiter can only stop the run, never open one inside
    it: that is the property three rounds of fence grammar could not give.

    Reaching the start of the output is fine — a report that is nothing but
    resolutions is the ordinary shape of a round that fixed everything.
    """
    index = len(raws) - 1
    while index >= 0 and not raws[index].strip():
        index -= 1
    index -= 1  # the sentinel itself is not a resolution
    run: set[int] = set()
    while index >= 0:
        raw = raws[index]
        if not raw.strip():
            index -= 1
            continue
        if RESOLUTION_AT_COLUMN_0.match(raw) is None:
            return set() if FENCE.match(raw) else run
        run.add(index)
        index -= 1
    return run


def _is_misplaced_resolution(line: str, declares: bool) -> bool:
    """R12's one filter: a resolution outside the trailing run declares nothing.

    It says so on stderr rather than disappearing — "I did not read this" and
    "there was nothing to read" are H-1's two states. A **finding** is not
    filtered here and must not be, which is the whole asymmetry.
    """
    if declares or not (line.startswith("RESOLVED") and RESOLVED.match(line)):
        return False
    print(
        "pr-reviewer verdict: a resolution declares something only in the run of "
        "column-0 RESOLVED lines just above the final line, and not under a code "
        f"block; this one resolves nothing: {line!r}",
        file=sys.stderr,
    )
    return True


CLEAN, BLOCKED, NO_VERDICT = 0, 1, 2

# R2: a disagreement is only recordable once it has survived two rounds of
# review. Named rather than inline so the rule is greppable from the docstring.
RECORD_OPEN_FROM_ROUND = 3
EXPECTED_ARGV = 3  # CURRENT, PREVIOUS, ROUND


# There was a `Malformed` exception here until R11, raised on the first line the
# grammar could not read. Nothing raises it now — a bad line is collected and the
# caller decides — so it is gone rather than kept beside a handler that cannot
# fire, which is a branch nobody can reach pretending to be a safeguard (F38).


def parse(
    text: str,
) -> tuple[
    dict[str, tuple[str, str, str, str, str]], dict[str, str], str, list[tuple[str, str, str]]
]:
    """Findings, resolutions, the output's last line, and the lines it got wrong.

    Each bad line is `(keyword, reason, line)` — **the line itself, not only a
    formatted sentence**. The caller has to look at it again, for its id field
    and whether it holds a `|` at all, and reading those back out of our own
    message is the mistake F43 was one layer down; the keyword is carried for the
    same reason and cannot be re-derived, since a decorated line does not start
    with it. For two rounds this was half-applied — the keyword beside a
    formatted message — which fixed a resolution being reported as a finding
    (H-9 inside an answer, F41) and left the rest of the line to be re-read from
    prose.

    **A malformed line is collected, not raised**, which is R11: one of them used
    to discard every valid finding in the same output, because `Malformed`
    unwound the whole parse and `main` turned it into no verdict — which
    `pr_review.sh` turns into exit 0 on a first offence. Three shapes were
    measured doing it to a real `security` + `CONFIRMED` blocking finding
    standing above them (the reviewer's F37, round 9). The caller decides: a
    malformed line with something blocking beside it refuses on the blocking
    finding and names the bad line; with nothing blocking it is still no verdict,
    since an output the parser cannot read has not been read.
    """
    findings: dict[str, tuple[str, str, str, str, str]] = {}
    resolved: dict[str, str] = {}
    malformed: list[tuple[str, str, str]] = []
    lines = [
        line
        for line, declares in _declarations(text)
        if not _is_misplaced_resolution(line, declares)
    ]
    for line in lines:
        if (opening := KEYWORD.match(line)) is not None and opening.group(1) == "FINDING":
            m = FINDING.match(line)
            if not m:
                malformed.append(("FINDING", "unparseable finding line", line))
                continue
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
        elif opening is not None:
            m = RESOLVED.match(line)
            if not m:
                malformed.append(("RESOLVED", "unparseable resolution line", line))
                continue
            resolved[m.group(1)] = m.group(2)
        elif (shape := EMBEDDED.search(line)) is not None:
            # Normalised the same way a column-0 line is, or the decoration the
            # match above now tolerates would defeat the test right after it.
            tail = HEADER_GAPS.sub(r"\1 \2 ", line[shape.start() :])
            # A slip naming more than one id is a header with a bad id field, not
            # prose, so the run is normalised to its first id before the strict
            # grammar is asked. Round 20: `New: FINDING F1, F2 | …` matched
            # neither grammar, fell through to the prose branch below, and was
            # reported on stderr while the history never saw it.
            single = ID_RUN.sub(lambda m: f"FINDING {ID.findall(m.group(1))[0]}", tail, count=1)
            if FINDING.match(single) or RESOLVED.match(tail):
                # The *whole* grammar, to the end of the line, behind a prefix
                # `_undecorated` does not know: a finding somebody decorated in
                # an unanticipated way, never prose (F35). The keyword is the
                # one this match captured, never re-derived by asking which
                # grammar fits — a malformed finding fits neither, and asking
                # twice filed it under `RESOLVED`, where recovery skips it.
                behind = shape.group(1)
                malformed.append(
                    (
                        behind,
                        f"a {behind.lower()} line behind a prefix the grammar does not know",
                        line,
                    )
                )
                continue
            # Short of that, the shape inside a sentence: prose quoting a
            # finding, which every round of this review has done. Reported and
            # not refused, so the answer to F29 is "never silent" rather than
            # "never tolerated".
            print(
                f"pr-reviewer verdict: a finding shape inside prose, not read as a "
                f"finding line: {line!r}",
                file=sys.stderr,
            )
    # Every non-empty line, code blocks included, so R8 answers about where the
    # output actually stopped — see `_declarations` for why that is kept apart.
    ending = [_undecorated(raw) for raw in text.splitlines() if raw.strip()]
    return findings, resolved, (ending[-1] if ending else ""), malformed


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
) -> tuple[set[str], list[str], str, int, list[tuple[str, str, str]]]:
    findings, resolved, last, malformed = parse(current)
    blocked = {fid for fid, f in findings.items() if f[3] == "blocking"}
    carried: list[str] = []

    if previous is not None:
        prev_findings, _, _, prev_malformed = parse(previous)
        # **R11 across rounds, and leaving it out was the fix's own hole.** The
        # first version dropped the history's malformed lines on the reasoning
        # that what is wanted from a previous round is which findings blocked —
        # but a line the parser could not read is exactly a finding whose effect
        # is unknown, and before R11 it raised and refused the commit. So round A
        # could report a blocking finding whose header ended in `blocking (see
        # below)`, round B could stay silent about it, and the parse would lose
        # it with no message: R4 says dropping a finding resolves nothing (the
        # reviewer's F39, round 10).
        #
        # An id is recovered from the bad line and **merged into the history at
        # the strongest reading** — `security`, `CONFIRMED`, `introduced`,
        # blocking — so that the one loop below applies R3, R4, R6 and R7 to it
        # with no second code path. The first version kept a separate branch and
        # skipped an id that appeared readably in either round, on the reasoning
        # that the readable line decided it; three cases then walked past it —
        # a downgrade to `note` with no resolution line (R6), the same id listed
        # readably as a note *and* malformed as blocking (R7), and a recovered id
        # taken from the first `F\d+` anywhere in the line rather than the one
        # after the keyword, so `• follow-up to F1: FINDING F2 …` recovered F1
        # and lost F2 (F39, round 11). The merge is what removes the branch those
        # three got through; it is a smaller rule, not a longer one.
        #
        # **Recovery comes first and the keyword decides nothing until it finds
        # nothing**, which is the ordering and not a detail. Asking the keyword
        # first dropped a blocking finding that *shared a line with* a malformed
        # resolution — `RESOLVED F3 | fixed, but it exposed FINDING F2 | security
        # | CONFIRMED | introduced | blocking` — because the resolution's
        # `continue` ran before the id was ever looked for, and stderr then said
        # the line decided nothing while printing it (F43, round 13).
        #
        # It is **every id field on the line, and every id in each**, because one
        # line can carry more than one of either and losing one loses a finding
        # (R4). Both halves cost a round: `search` on the keyword-plus-id dropped
        # the second id of `FINDING F2, F3 | …` (F45, round 14), and the id field
        # that fixed it then dropped the second *header* of `FINDING F2 | … ;
        # FINDING F3 | …`, because `search` stops at the first field (F45 again,
        # round 15) — the fix for one id-shape narrowing the other. An id
        # recovered in
        # error can only refuse, so the loop is deliberately the generous one.
        #
        # A **finding header** with no recoverable id is no verdict, since a
        # finding nobody can name cannot be resolved by name either. Anything else
        # is only reported: `blocking_ids` never reads the history's resolutions,
        # and a line carrying no `|` is not an attempt at this grammar at all, so
        # nothing is lost by passing either over — and escalating them instead
        # locked the branch twice. A refused round whose report held `RESOLVED F9
        # | fixed (see above)` became the history, that line yielded no id, and
        # **every later clean round returned no verdict for ever**, since only a
        # refusal rewrites the findings file; the lock arrived once all the work
        # was done, and the two exits it offered were to fix a reviewer that was
        # not at fault or to commit unreviewed (F41, round 12). A `FINDING:` or
        # `RESOLVED —` sentence did the same thing a round later, because the
        # keyword alone was enough to be judged by a grammar the line was not
        # using (F44, round 14). Before R11 both gave no verdict and never became
        # the history, so this is R11's own hole for the fourth round running.
        for keyword, reason, bad in prev_malformed:
            # **The `|` chooses how much of the line to believe, and never
            # whether to look.** With one, the grammar's shape is present and the
            # reading is generous: every id in every id field. Without one, the
            # run of ids after each keyword — enough that a header written with
            # the wrong separator (`FINDING F2 - security - …`) keeps its
            # finding, and not enough to lift an id out of a sentence, where
            # `[^|]*` with nothing to stop it swallowed the rest of the line and
            # blocked an F7 nobody had reported (round 15).
            #
            # Gating the *look* on the `|` was the other half of that round's fix
            # and it lost a finding outright: a separator slip is exactly the kind
            # of malformed header this recovery exists for, and a header whose
            # pipes are dashes carries its id perfectly well (round 16). An id
            # recovered in error only refuses, and a refusal the reviewer can
            # clear by naming the id is the safe side of this trade; a dropped
            # finding is not.
            shaped = "|" in bad
            recovered = (
                [fid for field in ID_FIELD.finditer(bad) for fid in ID.findall(field.group(1))]
                if shaped
                else [fid for run in ID_RUN.finditer(bad) for fid in ID.findall(run.group(1))]
            )
            if not recovered:
                if keyword != "FINDING" or not shaped:
                    print(
                        f"pr-reviewer verdict: the previous round holds a line this grammar "
                        f"cannot read and decides nothing by — {reason}: {bad!r}",
                        file=sys.stderr,
                    )
                    continue
                malformed.append(
                    ("FINDING", "the previous round holds a finding line with no id", bad)
                )
                continue
            for fid in recovered:
                prev_findings[fid] = (
                    "security",
                    "CONFIRMED",
                    "introduced",
                    "blocking",
                    f"FINDING {fid} | security | CONFIRMED | introduced | blocking",
                )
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
    return blocked, carried, last, len(findings) + len(resolved), malformed


def _unreadable(last: str, parsed: int, malformed: list[tuple[str, str, str]]) -> str | None:
    """Why a non-blocking output still yields no verdict, or None if it does not.

    Both reasons say the same thing and are kept together for it: the parser did
    not read this report, which is not the same state as reading it and finding
    nothing. `main` had one `return` too many for `ruff` once R11 arrived, and
    collecting the two here is the answer it asked for.
    """
    if malformed:
        # Nothing blocking, and a line the parser could not read.
        return f"{len(malformed)} unreadable line(s) and nothing blocking beside them"
    if _undecorated(last) != "REVIEW: clean" and not parsed:
        # Nothing in the grammar at all, and a last line that does not claim a
        # clean review: the output was not written to the contract.
        return f"last line {last!r} and no finding in the grammar"
    return None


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
        blocked, carried, last, parsed, malformed = blocking_ids(current, previous, round_)
    except ValueError as exc:  # a round number that is not a number
        print(f"pr-reviewer verdict: {exc}", file=sys.stderr)
        return NO_VERDICT

    for _keyword, reason, bad in malformed:
        print(f"pr-reviewer verdict: {reason}: {bad!r}", file=sys.stderr)

    if blocked:  # R5: the computation wins
        # **R11, and it is tested before the malformed check below on purpose.**
        # A bad line used to unwind the parse and take every valid finding beside
        # it, so one truncated line in a long report turned a confirmed security
        # finding into no verdict, which passes once (F37).
        if last != "REVIEW: findings":
            print(f"pr-reviewer verdict: last line {last!r} ignored", file=sys.stderr)
        print(f"pr-reviewer verdict: blocking {', '.join(sorted(blocked))}", file=sys.stderr)
        for line in carried:
            print(line)
        return BLOCKED
    unreadable = _unreadable(last, parsed, malformed)
    if unreadable is not None:
        print(f"pr-reviewer verdict: {unreadable}", file=sys.stderr)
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
