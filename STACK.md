# Stack & Environment Decisions — `security-review`

**Status:** v1.0 — binding
**Applies to:** every milestone. Read this before writing code for any brief.
**Companion documents:** `REQUIREMENTS_security-review-skill.md` (the PRD — *why*),
`BRIEF_M1.md` and successors (per-milestone scope — *what now*).

This file exists so implementation does not re-decide these per milestone. Where a brief and this
file disagree, this file wins. Where the PRD and this file disagree, the PRD wins on intent and
this file wins on mechanism.

---

## 1. Language and runtime

- **Python 3.11+** for all analysis logic. No 3.12-only syntax.
- **POSIX `sh`** — not `bash` — for the thin shell layer only.
- **Rule: prefer Python over shell.** Shell is used only for what is genuinely shell: invoking
  `git`, and glob expansion. File inventory, counting, and entry-point detection go in Python.
  This is not style preference — it removes an entire class of BSD/GNU divergence (§4).

## 2. Dependencies

| Package | Use | Status |
|---|---|---|
| `PyYAML` | catalog loading | required |
| `pytest` | tests | dev only |
| `ruff` | lint | dev only |
| `mypy` | types (`--strict`) | dev only |
| `pip-audit` | known-vulnerability audit (§2.2) | gate only, separate env |
| `pip-licenses` | licence allowlist (§2.2) | gate only, separate env |
| `gitleaks` | secret scanning (§2.2) | gate only, external binary |

`mypy` was configured in `pyproject.toml` and run as a gate stage while appearing nowhere in this
table, and `CLAUDE.md` asserted it was "recorded in `STACK.md` §2 with reasons". It was not. Recorded
now, with the reason: `--strict` on a tool whose output feeds a ledger other checks gate on, where a
silently-`Any` field is a wrong answer rather than a crash.

**No `jq`.** The harness originally shelled out to `jq` in six hooks. It is removed rather than
documented: it is a non-Python external dependency, which is exactly what §1's prefer-Python rule
exists to avoid, and an undeclared one in a repository that requires a written reason for every
dependency. Hooks parse JSON with `python3 -c` instead.

**Everything else is stdlib.** `re`, `ast`, `hashlib`, `pathlib`, `json`, `unicodedata`.

- **Regex engine: stdlib `re`.** An earlier draft called for the third-party `regex` package on
  the grounds that a seed pattern needed variable-length lookbehind. On re-inspection it needs
  only negative *lookahead*, which `re` supports. `regex` is therefore not adopted. If a future
  pattern genuinely requires variable-length lookbehind, adopting it is a one-line change and a
  note in this file — do not pre-empt it.
- **No new runtime dependency may be added without recording the reason here.** Every dependency
  is a supply-chain surface, and this is a tool whose entire purpose is to notice those.

### 2.1 Self-application (binding)

Per AC-10 the tool is reviewed by its own rules. Non-negotiable consequences:

- **`yaml.safe_load` only.** Never `yaml.load`, never `Loader=`. A scanner that flags `yaml.load`
  and then calls it is not credible.
- No `eval`, `exec`, `pickle`, or `shell=True` anywhere in the codebase.
- No `compile`, and no `marshal`. Dynamic compilation is `exec` with a longer path, and `marshal`
  is `pickle` with worse documentation; both are shapes the catalog asks about in targets. **Added
  in M4, after the enforcement had cited this list for two milestones without the list containing
  them:** `scripts/self_check.py` refuses both and names "STACK.md §2.1" as its reason, and
  `.claude/skills/secrev-invariants` repeated them as though they were here. The rules are right
  and were never in dispute; what was wrong is that two places attributed them to a paragraph that
  did not say them, which is how a rule becomes unfalsifiable.
- No `subprocess` with a shell string; argument lists only. **And no `subprocess` at all under
  `src/secrev/` — the rule is per tree, amended 2026-12-16 (M7, box E3).** `scripts/` must invoke
  `git`, `pip-audit` and the CodeQL CLI, and five of its modules do; the package has never imported
  it and `recon.py`'s docstring has advertised that since M1. One flat allowlist over both trees
  meant the package *inherited* a permission it does not use, so an `import subprocess` added to
  `src/secrev/` passed the gate in silence — measured, carried from `TASKS_M5.md` through two
  milestones' ledgers, and now enforced by `self_check.TREE_IMPORTS` rather than claimed in a
  docstring. The earlier wording is kept above because it still binds `scripts/`: an argument list
  there is correct, a shell string is not. A tree with no entry in that table gets the shared set
  and never the union, so an unlisted tree is refused its extras rather than granted them (H-1).
- No network calls at runtime (NFR-4). Tests included.
- No writes outside the workspace directory (§6).

### 2.2 Supply-chain gates (binding)

The gate checked whether the code was correct and said nothing about what it
depended on. Three questions were missing, and each is one this tool asks of the
targets it reviews — which under AC-10 is reason enough on its own:

| Question | Stage | Where it runs |
|---|---|---|
| Is a credential in the repository? | `gitleaks dir` | every commit, push, and CI run |
| Are the licences ones we accept? | `scripts/license_check.py` | every commit, push, and CI run |
| Do the declared dependencies carry advisories? | `scripts/deps_audit.py` | push and CI |
| Does untrusted input reach a dangerous sink? | `scripts/codeql_check.py` | CI; locally with `--sast` |

Binding consequences:

- **The audit tooling installs into `.venv-audit`, never `.venv`.** `pip-audit`
  and `pip-licenses` bring 29 transitive packages, among them `requests`,
  `urllib3` and `certifi` — a network client stack, in a project whose NFR-4
  keeps one out of the runtime and whose §2 requires a written reason per
  dependency. Both tools inspect another environment from outside it
  (`pip-licenses --python`, `pip-audit --path` / `-r`), so the environment that
  type-checks and tests the code stays the ten packages someone chose. Pinned in
  `.github/requirements/audit.txt`.
- **`gitleaks` is installed from a pinned, hash-verified release tarball.** Not
  `curl … | sh`, and not `gitleaks/gitleaks-action`: the first is
  `net.fetch_exec`, one of the code patterns this project ships, and the
  second is a third-party action with access to the checkout when a checksum
  achieves the same thing. It is an external binary rather than a Python
  dependency, so it is not in `pyproject.toml` and absent it the gate exits 2.
- **Allowlist, not denylist, for licences (P3).** A licence nobody has
  considered fails and names itself. `scripts/license_check.py` holds the set,
  with the reason beside each entry that is not plainly permissive.
- **A blocking "are the pins current" check is deliberately absent.** The
  project this gate was compared against has one and it blocks CI. Here it would
  contradict `.github/requirements/dev.txt`'s own reason for existing: a build
  that turns red because someone else published a release, with no diff in this
  repository to explain it. Dependabot answers the same question as a pull
  request a person reads (`.github/dependabot.yml`).
- **CodeQL is unconditional in CI and opt-in locally**, and carries no
  `continue-on-error`. A SAST job that stays green when it analysed nothing
  reports exactly like one that analysed everything and found nothing — H-1, in
  the stage most likely to be trusted without being read.
- **Each stage distinguishes "found nothing" from "could not check" (H-1).** A
  scanner that produced no report, an OSV query that could not reach the
  network, a missing binary: all exit 2. `scripts/deps_audit.py` reads the
  report file rather than the exit code for exactly this reason — `pip-audit`
  exits non-zero both when it finds a vulnerability and when the network is
  gone, and only the first writes a report.

## 3. Packaging and interface

- **Stdlib `venv` + `pip`**, with a `pyproject.toml`. `python3 -m venv .venv`, then
  `.venv/bin/pip install -e .`. `uv` is permitted but is not the default and nothing may depend on
  `uv`-specific features.

  This reverses an earlier decision in this file, and the reason is the tool's own subject matter.
  `uv`'s advertised install is `curl … | sh` — a fetched script piped straight into a shell, which
  is `net.fetch_exec`, one of the code patterns this project ships. A scanner that flags that
  construct and then installs itself with it cannot defend the finding. The objection is to the
  *method*, not the tool: `pipx install uv` or a distribution package carry none of it. But with
  four dev dependencies `uv` buys nothing over stdlib `venv`, so the tie goes to the option with no
  supply-chain surface at all.
- **One CLI entry point, `secrev`, with subcommands.** Not five standalone scripts. The PRD's
  `scripts/` listing describes modules, not executables.

  ```
  secrev recon    <target>            → recon.json
  secrev sweep    <target>            → hits.jsonl   (M1)
  secrev surfaces <target>            → hits.jsonl   (M2)
  secrev structure <target>           → hits.jsonl   (M4)
  secrev closure  <target>            → closure.json + hits.jsonl   (M5)
  secrev verify   <workspace>         → gate         (M7)
  secrev report   <workspace>         → report.md    (M9)
  ```

  **`closure` is its own command** (M5, owner decision; `BRIEF_M5.md` §6 Q5), for four reasons and
  not by preference. The PRD defines `closure.json` as an artifact in its own right. `recon`
  defines itself as declared metadata only and says deeper enumeration is not to be attempted
  there, while a closure is exactly the resolution of references. After Q1 the closure writes
  ledger records, so folding it into `recon` would make `recon` a candidate source and break the
  boundary P11 exists to keep. And every other thing that writes to the ledger has its own command
  and its own block.

  *The list above said six commands and the brief that raised Q5 said it listed five.* Both were
  read rather than counted; the brief's claim is the kind of error F2 exists to catch, found by the
  owner in review.

- **Exit codes** — fixed now so the gate is scriptable and hooks can rely on it:

  | Code | Meaning |
  |---|---|
  | 0 | Success; for `verify`, ledger is clean |
  | 1 | Gate failure — the run worked, the result is not acceptable (unresolved candidates remain) |
  | 2 | Usage or configuration error (bad arguments, malformed catalog, missing target) |
  | 3 | Internal error |

  The 0/1 split matters: a hook must distinguish "the tool broke" from "the tool worked and the
  answer is no."

- **Streams:** machine-readable output to **stdout**, human progress and diagnostics to
  **stderr**. `secrev sweep target > hits.jsonl` must produce a valid file.

- **How many ledger records an unresolved closure member earns** (owner decision, 2026-10-08).
  This is a contract rather than an implementation choice, because FR-4.3 gates report rendering on
  unresolved hits — so it decides what a reviewer is obliged to answer, and M7's triage inherits it.

  **Evidence of loading gets its own record.** A reference from code or from a manifest; and, in a
  file an agent loads *verbatim* — a declared entry point, so `SKILL.md`, `CLAUDE.md`, `AGENTS.md`
  and the rest of `closure._ROOT_BASENAMES` — a URL or a path leaving the target.

  **A path leaving the target follows the same rule as a URL** (owner decision, 2026-10-12,
  amending the above). It was unconditionally per-instance, on the argument that an escape is a
  fact about the review rather than a citation. That holds for a code file and fails for
  documentation, which the measurement below shows: it is where the volume of the shape went.

  **A citation in prose does not.** The paths one non-root prose file names and the target does not
  contain are grouped into **one record for that file**, listing them, windowed on the set of paths
  under the spec `citation-set` (§5). Still in `hits.jsonl`, so FR-4.3 still forces a decision on
  every one of them; `closure.json` still carries each reference individually, so no evidence is
  lost (P6). What changes is how many times a reviewer is asked, not whether they are asked.

  **Why, with the measurement.** Run on three real targets the source produced 1,597, 1,175 and 409
  records, between 58% and 86% of them prose citing paths it does not load — and a reviewer facing a
  thousand paragraphs reads none of them, which is H-1 arriving as volume rather than as a false
  green. The same three then produced 218, 242 and 50. The root exception is the one place where
  "prose" and "what the agent acts on" come apart: a URL in a skill body is usually an instruction.

  **Re-measured when the escape rule changed, because the earlier figures stopped being true.**
  Recognising absolute, home-relative and variable-rooted references added a shape the source had
  never seen, and with escapes per-instance it cost 387, 401 and 384 records on those targets.
  Following the URL rule instead gives **273, 315 and 381**, and this repository 1,293 → **1,227**.
  The last column is the one that shows the rule is not a discount: `servers` barely moves, because
  its escaping references are in shell scripts and TypeScript — code, which keeps every record.
  What the grouping removes is API routes and placeholders quoted in documentation.

  **The residual cost, stated rather than discovered:** a non-root member loaded on demand gets one
  record listing every URL it names, where a root file would get one each. FR-3.15's full read of
  the prose closure is what covers those individually, and that read is mandatory rather than hoped
  for. A manifest is a manifest before it is a root, so a `.mcp.json` entry point keeps every record.

## 4. Platforms

**Supported:** Linux and macOS. **Out of scope for v1:** Windows; the answer is WSL. Revisit only
if a real target demands it — Windows path and permission semantics would cost more than they
return at this stage.

Known divergences to design around rather than discover:

- `sed -i`, `find`, `stat`, and `grep -P` differ or are absent between BSD (macOS) and GNU
  (Linux). Mitigated by §1's prefer-Python rule.
- **Filesystem case sensitivity.** macOS defaults to case-insensitive; Linux is case-sensitive.
  This is not only a portability concern — it is a *finding class* in this domain. A denylist
  checking `.claude` blocks `.CLAUDE` on Linux and fails to block it on macOS. Path comparisons
  in agent-config rules must be case-insensitive, and a seed pattern covers the case-sensitivity
  assumption itself (see `BRIEF_M1.md`, `fs.agent_config_write`).

## 5. Determinism (implements NFR-3)

NFR-3 requires byte-identical output from generation scripts across runs and machines. That is
unachievable without fixing the following explicitly:

- **Traversal order** — collect paths, then `sorted()` on the POSIX path string. Never emit in
  `os.walk` order.
- **Filename Unicode** — normalise every path to **NFC** before use, comparison, or hashing.
  Without this the same target can hash differently on two machines and invalidate verifications
  for no reason (D-4).

  **The rule stands; the reason previously given for it was wrong.** This said "APFS/HFS+ store
  NFD, Linux stores NFC". That is true of HFS+, which stores a near-NFD form on disk, and false of
  APFS, which *preserves* whatever normalisation it was given and achieves insensitivity by
  hashing the normalised form for lookup. Linux is not "NFC" either — ext4 is normalisation-
  agnostic and stores the bytes it is handed. Checked rather than assumed, because a premise that
  names the wrong mechanism survives until someone acts on it: the fixture filename in this
  repository is stored NFC, so an APFS checkout yields the same bytes as an ext4 one, and the
  divergence the old sentence predicted would never have appeared.

  What actually makes the rule necessary is two different things:

  - **NFD names exist and travel.** Anything authored on HFS+, or by a tool that emits NFD,
    carries decomposed names that survive onto APFS and ext4 alike. Normalising on read is what
    makes those the same candidate as their composed twin.
  - **APFS insensitivity is a divergence normalisation cannot fix, and is the sharper one.** Two
    normalisation variants of one name *cannot coexist in one directory* on APFS, while on ext4
    they are simply two files. A tree holding both therefore has fewer entries on macOS than on
    Linux — a difference in the inventory's *contents*, not in how a string was spelled. No amount
    of NFC handling reconciles that; it is a fact about the target, and the cross-platform job is
    what would surface it.
- **Content decoding** — UTF-8 with `errors="replace"`. Record the decoding mode; never let a
  locale decide it.
- **Line endings** — normalise CRLF → LF *before hashing*. Report line numbers against the
  original file.
- **Hashing** — `window_sha256` is SHA-256 over the NFC-normalised, LF-normalised window text.
  No filenames, timestamps, or line numbers in the hash input: the hash answers "did this content
  change," and must not fire when the content merely moved.
- **Exclusions** — skip `.git/`, and any directory named `node_modules`, `.venv`, `.venv-audit`,
  `venv`, `__pycache__`, `dist`, `build`, `.mypy_cache`, `.ruff_cache`, `.pytest_cache`, `.tox`,
  `.nox`, `.eggs`. Recorded in `recon.json` as exclusions applied, not silently.

  The last six were added after the first recon run against a real repository, which is the
  check `BRIEF_M1.md` §7 opens with and which a fixture tree structurally cannot perform. This
  repository reported **1952 files and 703,763 lines**, and `by_language` claimed 1416 Python
  files for a project with about a dozen. The excess was `.venv-audit/` and the tool caches.

  Two things made it worse than a wrong number. `.venv` was excluded and `.venv-audit` was not,
  while §2.2 of this same document is what requires `.venv-audit` to exist — the two sections
  disagreed in effect, and neither was obviously wrong when read alone. And under P4 every
  candidate must be resolved, so a sweep dragging in vendored third-party code does not merely
  add noise: it makes the ledger unfinishable, which is the one failure this design cannot
  absorb.

  **Exact directory names, not a pattern.** `.venv*` and `*_cache` would each have caught more,
  and both are a denylist over a shape rather than a list of decisions (P3). A named directory is
  auditable, is reported verbatim in `recon.json`, and cannot quietly swallow a directory someone
  meant to review. The cost is that a cache family nobody has met yet is inventoried until
  someone adds it — which is visible in the output rather than silent, and is the direction this
  project prefers to be wrong in.
- **Binary files** — detected by the *proportion* of non-text bytes in the first 8 KiB, not by the
  presence of a single NUL; recorded in the inventory, not swept. Never guessed at by extension
  alone.

  **This read "detected by NUL byte in the first 8 KiB" until M3.5, and that rule was a
  scope-evasion hole.** A target placing one NUL in a comment in `install.sh` removed the file from
  the pattern sweep and the surface source entirely — one byte, chosen by the target, and the file
  is never reviewed. P11 says detection must not decide scope; this let a single byte decide it,
  and the review reported no findings there rather than reporting that it had not looked.

  **The rule.** A byte is *non-text* when it is a C0 control other than tab, newline, vertical tab,
  form feed, carriage return, escape, or the file/group/record separators U+001C–U+001E
  (`\t \n \v \f \r \x1b \x1c \x1d \x1e`). A file is binary when non-text bytes exceed **5%** of the
  first 8 KiB. It remains a pure function of those bytes, so NFR-3 is untouched and the
  classification cannot vary by machine.

  The separators are in that list because `split_lines` already treats them as text: it
  deliberately does not break on U+001C–U+001E. Two definitions of "text" in one codebase drift,
  so the line splitter and the binary detector share one.

  **Why 5% — measured, not chosen.** Every text file in this repository's fixture tree measures
  **0.00%** non-text. The smallest committed binary measures **8.51%**, and a real PNG header run
  **90.28%**. A crafted `install.sh` hiding one NUL in a comment measures **1.75%–3.33%** — the
  ratio depends on the file's length, which is why it is given as a range rather than as one figure
  no reader could reproduce. The separation between real text and real binaries is total, and 5% is
  placed in the empty band between the highest text file and the lowest binary, with margin on both
  sides. The measurements are recorded here with the number because a bound that exists only in
  code is one nobody agreed to.

  **A known edge, stated rather than discovered twice.** The rule is a proportion, so it is
  size-sensitive: in a very small file one legitimately non-text byte is a large fraction. A ten-byte
  file containing one 0x01 is 10% and classifies as binary. This is accepted — a ten-byte file hides
  very little, and it stays listed in `recon.json`'s `binary` array either way — but anything that
  later depends on small-file classification should set a minimum window rather than assume the
  proportion alone carries it.

  **What it costs a target.** Evading review now requires more than 5% of the first 8 KiB to be
  control bytes — on a full window, upwards of 400 of them — while the file still functions as
  whatever it claims to be. That is a real tax rather than a single byte, and it cannot be paid
  invisibly: the file stays listed in `recon.json`'s `binary` array either way, so the reviewer
  sees a file that was inventoried and not swept.
- **A file-size bound — `--max-file-bytes`, default 5 MiB.** A file larger than the bound is
  inventoried, recorded as skipped, and not swept. **Proposed in M3.5 and not yet implemented**;
  raised here before it exists in code, because a limit that appears only in code is one nobody
  agreed to.

  **Not a defence against superlinear time, which no longer exists.** M3.5 removed the quadratic
  `log.sensitive`, and the shipped catalog is now linear in every shape measured: crafted
  many-line input at ~1.7 ms/KiB, a single 4 MB line at the same per-byte cost, and ordinary
  minified source ~25× cheaper at ~0.067 ms/KiB. The bound exists so that a *hostile file* cannot
  consume unbounded time — 9.6 MB of crafted lines measured 14 seconds — not to rescue a rule that
  blows up.

  **No line-length bound, deliberately.** It was raised alongside this one and the measurements
  argue against it: one enormous line costs no more per byte than many small ones, so a line cap
  buys nothing the file cap does not, while adding a second limit to reason about and a second way
  to truncate a file silently.

  **5 MiB because the cost of the bound is a coverage gap.** Real source is rarely that large;
  minified bundles can be. A cap tight enough to exclude a genuine bundle would hide exactly the
  shipped artifact `dist/` already tempts a reviewer to skip, and this project's whole subject is
  not hiding code. At ~1.7 ms/KiB worst case, 5 MiB bounds a hostile file at roughly 8 seconds.

  **Skipping is recorded, never silent.** The path appears in `recon.json` beside `unreadable` and
  `not_regular`, for the reason those exist: a file absent from every list reads as reviewed and
  clean. A size cap that quietly drops a file would recreate the exact evasion A3 and C1 closed.
- **Symlinks** — never followed to read content, never followed to **classify**, and followed to
  **place** only where the link's own text does not already answer (owner decision, 2026-12-28).
  That last clause is a qualification and not a guarantee, and saying it as one was itself a finding:
  "never followed to place" is contradicted three paragraphs below by this very bullet, and placing
  the link is the only purpose of the `stat` and `resolve` calls that run for every link whose text
  leaves the question open — including `inside -> real.txt`, where the text answers *inside* and the
  resolver still confirms it. Each clause was separately untrue of the code, each was found by a
  different review round, and the remainder is stated here rather than left to the reader:
  - **Deciding whether a link escapes** called `stat()`, which follows the whole chain, so a link
    naming an autofs mount or a FUSE path was followed before anything asked whether its destination
    was in scope. `inventory._escapes` now collapses `.` and `..` on the **text** first and answers
    from it where it can.
  - **Enumerating the tree** followed every link. `os.walk` sorts entries with
    `DirEntry.is_dir()`, which resolves the link; `followlinks=False` only stops it descending. So
    the guarantee above was true of `_escapes` and false of the tool, which had already touched the
    destination before `_escapes` ran. `inventory._scandir_walk` classifies with `lstat`, so a
    symlink is a symlink whatever it points at.
  - **A lexical answer is not sound in either direction on its own.** The kernel applies `..` to a
    symlinked component's *destination*, not to its name, so collapsing text that crosses one lands
    where the kernel never goes: measured, a link the kernel opens **inside** the root was reported
    as escaping. Each prefix inside the tree is therefore `lstat`ed **as the text reaches it**, and
    text crossing a link declines to answer. Reached, not popped: a guard testing only the components
    a `..` removes had already asked about a prefix *below* an in-root link, which goes through it.
  Where the text says *outside*, the destination is untouched and nothing beyond the tree is asked
  about at all. Everywhere else — text that stays inside, and text that declines — the existing
  resolution runs and follows, so an in-root symlinked component **is** still followed, and **text
  naming a path outside the tree does not prevent that**: crossing such a component is what makes the
  text decline, so
  `l -> comp/../../../../outside`, with `comp` a link inside the root, is resolved and followed
  however plainly it points away. The first version of this paragraph said the opposite, which is a
  false bound on a remainder — worse than none, since a reader checks a stated bound rather than the
  code. The remainder is recorded in `TASKS_M7.md` and not described as closed.

  In the other direction the text **over-reports, and the rule is simply that any text leaving the
  tree is answered as escaping.** *Escaping*, not `outside`: since PRD §7 gained `destination` these
  shapes record `escapes_root: true` with `destination: unknown`, and the paragraph below is where
  that word comes from — the filesystem was never asked, so there is no resolved fact to report.
  This read "answered *outside*" for one commit, which was the boolean's direction wearing the name
  of a field value it never takes. Two shapes reach it and neither is a resolved fact:
  `l -> ../alias/real.txt`, where `alias` points back at the root, and `l -> ../sib/../tree/x`,
  where `sib` is an ordinary directory beside the root and both the text and the kernel land inside.
  Earlier wordings here described the *mechanism* instead — "each popped component is `lstat`ed" —
  and were wrong twice over: that mechanism was itself the defect round 27 replaced, and as a
  description it covered only the first shape, so the second read as a new breach rather than as the
  accepted cost. **A statement of mechanism goes stale the next time the mechanism changes; a
  statement of the rule does not.** The cost is not merely accepted, it is **forced**: the obvious
  refinement — skip the outside prefix without touching it and compare the landing at the end — loses
  an escape. `l -> ../awaylink/../tree/x`, where `awaylink` points **below** the root's own parent,
  lands at `<root>/x` by the text while the kernel reads a different file outside the tree; telling
  that from the `sib` shape means asking whether `<parent>/awaylink` is a link, which is a path we may
  not touch. So text passing through anything outside the tree is *unknown*, and unknown is a
  candidate. An extra candidate costs a paragraph and P4 resolves it; a missed one has no symptom. What would make that wrong is a target able to
  flood the ledger with false escaping candidates cheaply enough to bury the real ones. **Nothing
  reading such a candidate may present it as a resolved fact** — for any of them the filesystem was
  not asked. Recorded as
  symlinks with their target. A symlink pointing
  outside the target tree is itself a candidate (a closure question, per P9) — `closure.py` emits
  one `closure.escaping_symlink` record per escaping link, windowed on the link's own text under
  `link-target`. **This sentence was unimplemented from M1 until 2026-12-16** and the sentence was
  never the thing that was wrong: `recon.json` reported `escapes_root: true` and the ledger held no
  record, so under P4 the link had no exit and FR-4.3's gate could not see it. The rule id is named
  here so the claim is checkable rather than merely stated, which is what five milestones of it
  being true-on-paper argues for.
- **No timestamps or absolute paths in deterministic outputs.** Paths are relative to the target
  root. Run metadata with timestamps belongs in a separate `run.json`, which is explicitly exempt
  from NFR-3.
- **The window** — ±20 lines around the matched line, tightened to the enclosing function or
  block boundary where the language allows it. Fixed here rather than left to `window.sh`, because
  since the correction below `window_sha256` is *inside* the candidate id: the window definition
  now decides identity. Changing it later re-identifies every candidate in every ledger and
  invalidates every verification recorded against them (FR-4.6), so it is a versioned decision and
  a change to it is a migration, not a tuning knob.

  **The definition is therefore named and carried, not remembered.** Every candidate record and
  every verification record holds a `window_spec` — `lines-20` for the untightened form,
  `block-20` once a parser tightens it to the enclosing function or block — and a change to it is
  an invalidation trigger in FR-4.6 beside `catalog_version`. Two window specs describe two
  different spans, so their `window_sha256` values are not comparable at all: comparing them
  answers "did this content change" when that question was never asked of the same content, and
  answers it wrongly in the direction that looks like success.

  **M1 ships `lines-20`.** Tightening to a block requires an AST, and `BRIEF_M1.md` §1 defers AST
  analysis to M4 with a reason. Tightening the *pattern* window to `block-20` still re-identifies
  every candidate and still invalidates every verification recorded against them — that is
  unchanged and it is still a migration. What changes is that the tool detects it, rather than it
  depending on someone reading this paragraph in six months.

  **That migration is not M4's**, and this paragraph said it was until M4 was scoped. M4 builds the
  parser and ships `block-20` on **structural** records, which are new and re-identify nothing.
  Re-windowing the pattern source is a separate act with a separate blast radius — every existing
  `hits.jsonl` id moves and every verification against one expires — and folding it into the
  milestone that introduces a third source would mean that when an id moved, nobody could say
  whether the new source or the re-windowing did it. It gets its own milestone, on the owner's
  decision, and `sweep.py` keeps `lines-20` until then.

  **M2 adds `decl-20`** for surface candidates: the same ±20 lines, anchored on the line that
  declares the entry point. PRD FR-4.1 says surface candidates are "traced rather than windowed" —
  a surface is resolved by an account of what the entry point reaches, not by reading a span — so
  the span is not what anyone judges. It still has to exist, because the id derives from
  `window_sha256` and an entry point whose declaration changes must become a new candidate. The
  distinct name is what keeps that honest: two specs are never comparable, so a surface window
  cannot be mistaken for a pattern window that happens to cover the same lines (`TASKS_M2.md`,
  C-2).

  **M5 adds `digest-pair`**, for the one record the closure emits that has no line to anchor on: a
  file whose bytes changed between the inventory read and the closure read. Its span is the two
  digests rather than lines of text, which is why it is a name of its own rather than `lines-20` —
  C-2 keeps differently *shaped* spans from ever being compared, and this one is not a span of a
  file at all. Windowing the file would be worse than useless: the finding is that the content's
  provenance is unknown, so `window_sha256` over it would identify the very bytes nobody has
  established the origin of, and the id would move on every later edit while the question stayed
  the same.

  **M5 also adds `citation-set`**, for the grouped record §3 defines: one record per referring file
  carrying every path that file cites and the target does not contain. Its span is the sorted set of
  those paths, which is a name of its own under C-2 for the same reason as `digest-pair` — it is not
  a span of a file. The span is chosen so FR-4.6 expires the right verification: a reviewer who reads
  a file's citations and concludes they are mentions has judged *that set*, so adding a citation must
  expire it and editing unrelated prose in the same file must not. Keying on the file's content would
  re-identify the record on every edit; keying on a line would be false, since a grouped record has
  none.

  The closure's *other* records carry `lines-20` unchanged, anchored on the line that names the
  unresolved member. That is `lines-20`'s shape and anchor exactly as a pattern record's is, and
  unlike a surface candidate a closure verification *is* a judgment of that span — the reference is
  what a reviewer reads. Two spans of the same shape sharing a name is what the name is for.

- **Stable IDs** — candidate `id` is derived from
  **`(relative_path, rule_id, window_sha256, ordinal)`**, not from a counter over traversal, and
  the `ordinal` ranges over *byte-identical windows only* — never over every match of the rule in
  the file. IDs must survive an unrelated file being added.

  This corrects an earlier version of this rule, which derived the id from
  `(relative_path, line, rule_id, ordinal)`. The reasoning is recorded because the correction is
  the kind someone reverts in six months while tidying:

  - **`line` had to go.** PRD FR-4.5 says a verification "anchored only to a line number is lost
    the moment the content moves". An id containing `line` anchors it to exactly that, so the
    mechanism defeated the requirement it existed to serve — one added import shifts every line
    below it and re-identifies every candidate in the file. Precedence gives the PRD intent; this
    file was wrong.
  - **A rule-wide `ordinal` had to go.** Two matches of one rule at lines 40 and 90: delete the
    first and the second moves from ordinal 1 to 0. Nothing about the surviving match changed.
  - **What each surviving component is for.** `window_sha256` answers "did this content change",
    which is the question FR-4.6 invalidates on, so putting it in the id makes that structural
    rather than a separate check that can be forgotten. The `ordinal` exists only because D-6
    requires two byte-identical matches in one file to stay two candidates, and nothing in their
    content can tell them apart.

  **The residue, stated rather than discovered.** Two byte-identical windows in one file are the
  one case where an id can still move: delete the first and the second's ordinal shifts. That is
  irreducible — the two are indistinguishable by content, so any identity separating them is
  positional, and positional identity shifts. It is bounded (identical windows only, same file)
  where the old scheme's instability was not, and it is the price of D-6.

  `line` remains a field on the candidate record, for a reader locating the hit. It simply takes
  no part in the identity.

## 6. Workspace layout

Never inside the reviewed target (G-4).

```
~/.security-review/
└── <target-slug>/
    └── <version>/
        ├── run.json          # timestamps, tool version, rule-file versions (NFR-3 exempt)
        ├── recon.json
        ├── closure.json
        ├── hits.jsonl        # the ledger — the three detection sources and the closure
        ├── findings.json
        ├── poc/
        └── report.md
```

- `<target-slug>` — normalised from the source identity; `<version>` — the resolved tag or SHA.
- The per-version directory is what makes re-review (D-4) and lifecycle tracking (D-8) possible
  later. Build the layout now even though nothing reads across versions until M7.
- Overridable with `--workspace`; the default is never the current directory.

## 7. Analysis coverage by source

The three candidate sources (D-11) have different language reach. State this honestly in the
report rather than implying uniform coverage.

| Source | Reach | v1 |
|---|---|---|
| Pattern | Any text; language packs reduce false positives, they are not a prerequisite | All languages |
| Structural | Requires a parser | **Python only** |
| Surface | Requires entry-point conventions per ecosystem | Python, plus manifest-declared surfaces (MCP **servers**, skill activation, hook bindings) |

  **Corrected in M2 (TASKS_M2.md C-3).** This row said "MCP tools" among the manifest-declared
  surfaces. A manifest declares the *server* — the command that starts it, or the URL it lives at —
  and the tools are declared in the server's own code, by decorator. Taking only one of the two
  would have missed either every code-defined tool or every server with no Python in the tree, so
  M2 ships both kinds and this row names the half a manifest actually carries.

- **`structure.py` must sit behind a `Parser` interface**, with `ast` as the first implementation.
  Adding tree-sitter later must not require touching rule logic. Do not adopt tree-sitter in v1 —
  Python-only is an acceptable v1 position; a half-built multi-language layer is not.
- Where a closure member is in a language with no structural coverage, `recon.json` records it and
  the report states it as a coverage gap (FR-3.8). Silence here would be exactly the false
  assurance this project exists to prevent.

## 8. Harness discipline

The `.claude/` harness — hooks, agents, settings — is subject to the same standards as the tool.
It is in scope for AC-10, and the rules below are binding on it.

- **H-1 — A check that cannot run exits 2, never 0.** No `|| true` on a quality gate. "I did not
  check" and "I checked and it is fine" are different states, and collapsing them produces a green
  report from a harness that verified nothing. This mirrors the `deferred` / `verified-ok`
  distinction the tool itself enforces (FR-4.4).
- **H-2 — Guard by allowlist, not by denylist (P3).** A `PreToolUse` guard on `Bash` must permit a
  known-safe set of read-only commands against protected paths and refuse everything else. Do not
  enumerate write verbs: `tee`, heredocs, `sed -i`, `>`, `>>`, `cp`, `mv`, `install`, `python -c`,
  and `dd` are not a closeable list. Adding another verb to a block list is the signal that the
  polarity is wrong.

  **What this guard is, stated so nothing is built on it.** A guardrail against mistakes, not a
  control. Its trigger asks whether a command *mentions* a protected path, which is a test over
  spellings, and spellings do not close: a glob, a variable, a `cd`, or `find -delete` defeats it
  (`bash_guard.py`'s own KNOWN LIMIT lists more). Against an agent that is not trying to evade it,
  friction plus a visible refusal is worth having. Enforcement of the harness's own files belongs
  to layers that do not read shell text — tool-permission rules, a CI check on protected paths,
  and file ownership — recorded in `.claude/TASKS_M2.md` under "Carried beyond M2".
- **H-3 — Guards cover every tool that can write, not every tool that usually writes.**
  `Write|Edit|MultiEdit` alone leaves `Bash` as an open path. Under P7 a write is an execution
  primitive regardless of which tool performed it.
- **H-4 — Protected paths are `src/`, `patterns/`, `surfaces/`, `structure/`, `scripts/`,
  `threat-models/`, `tests/golden/`, `skills/security-review/` and `.claude/`.**
  `threat-models/` joined in M3 (`TASKS_M3.md` D-1), in the change that created it.

  **`skills/security-review/` joined in M6** (`BRIEF_M6.md` §6 Q4), again in the change that
  created it, and it is this rule reaching the one thing above the data: `SKILL.md` carries the
  phase order and the Phase 2 gate, so an unreviewed edit removes a check from every later review
  while every run still reports success. That is the `threat-models/` argument exactly — prose a
  reviewing agent reads — and P8 is the project's own reason for taking it seriously, since it is
  what this tool asserts about everyone else's prose.

  **Two segments, and the reason is a collision rather than breadth.** A bare `skills` would also
  protect `tests/fixtures/skills/quiet/SKILL.md`, which is data for a test. The standing remedy —
  a fixture directory is never named like a protected path — was available and was declined on
  cost: that directory's name is not load-bearing, but renaming it re-identifies two goldens,
  because a candidate id is keyed on the relative path. The real path being known is what makes
  the over-match unnecessary, which is `tests/golden/`'s reasoning rather than a new one. A
  *second* skill directory is not covered and joins this list in the change that creates it.

  **The directory rather than the file**, so the `references/` and `templates/` that land beside
  `SKILL.md` in M9 are covered by construction rather than by someone remembering to add a line.

  **`structure/` joined in M4** (`BRIEF_M4.md` §6 Q1), likewise in the change that created it and
  on the same argument as `patterns/` and `surfaces/`: the structural rules are the tool's input.
  Their parameters decide which calls count as sinks and which functions count as validating, so an
  unreviewed edit is a structural check that stops firing while every run still reports success. It
  needs its own entry only because the owner placed the file in a directory of its own rather than
  under `patterns/`, correcting the §7 tree — had it landed where the PRD tree put it, `patterns/`
  would already have covered it.
  Its case is not identical to the two below it and the difference is stated rather than glossed:
  the catalog and the kinds are data a script reads, while an overlay is prose a reviewing agent
  reads. The failure mode is what transfers — a mandatory question deleted from an overlay is a
  check that disappears from every later review of that archetype. **Protection alone does not
  close it:** it gates an *unreviewed* edit, and an approved edit that drops a question is equally
  silent. Each mandatory question therefore carries a stable id and a test fails when one vanishes
  without the golden being updated, which is the same discipline the artifact goldens use.

  **`tests/golden/` joined in M3, as the consequence of where that pin had to live.** AC-4 requires
  a new archetype to cost one file and **no script change**, and NFR-6 says the same in other
  words, so pinning the ids in Python would have made every added archetype a code change. The pin
  is therefore data — `tests/golden/question_ids.json` — read by a test that names no overlay and
  discovers them instead (owner decision, 2026-09-16). Discovery alone would defeat the pin, since
  an expected set computed from what is found shrinks in step with a deletion and stays green; the
  golden is what makes removal loud. But a pin that can be edited without review is protection one
  step away from the thing it protects, so the file has to be protected for the guarantee to mean
  anything. The rest of `tests/golden/` inherits it, and that is right rather than incidental: a
  golden edited without review is a comparison that stops comparing, which is this rule's own
  argument applied to the artifact goldens M1 and M2 already depend on. The cost is stated rather
  than discovered — regenerating any golden now needs the owner to stage it.
  `patterns/` and `surfaces/` especially: they are the tool's input. The catalog decides which
  questions are asked; the surface kinds decide which entry points enter the ledger at all (P11,
  NFR-6), so a kind edited without review narrows the review's scope with nothing reporting it. A
  rule or kind added without review is a check that silently disappears. `surfaces/` joined in M2
  (`TASKS_M2.md`, C-1), in the same change that created it — protecting an input after it exists
  leaves a window in which it is not. `.claude/` is **refused to `Bash` and asked about for
  `Write`/`Edit`** — a write there is never blocked, so repairing the harness from the session that
  noticed the breakage remains possible; `scope-guard.sh` **reports**, so it remains visible. It
  asked until 2026-11-29 and this sentence still said so until 2026-12-28, which H-10 four
  paragraphs below had contradicted for a month: the stale permission claim this document binds
  other files against, in the document itself. A dialog per edit was the single largest reason the
  harness had to come off to get work done — a session repairing a guard, which is exactly the
  session the branch exists to permit, paid for every edit. Those two
  halves were written together here and only the first was built: until M4's fifth review a write
  to a guard produced silence, and the look came at commit, after the session had already run with
  the changed guard. The question is answered ahead of the per-milestone dispatch — a milestone
  branch written before a directory existed permits it by silence (`TASKS_M3.md` D-1), and
  repairing a guard is the same act under every milestone. Scoping the directory *without* that
  ordering makes M0, and any milestone with no rules, refuse the repair. Nothing guarded the harness itself: a
  `sed -i` on `bash-guard.sh` removed the control, and no component was defective on its own. That
  is composition risk in the sense of FR-0.8, found in the reviewer rather than the reviewed.
- **H-5 — Path globs carry no leading anchor.** Use `src/secrev/*.py|*/src/secrev/*.py`, not
  `*/src/secrev/*.py` alone. The latter depends on the client always sending absolute paths — true
  today, undocumented, and not something to rely on.

  This rule previously said `*src/secrev/*.py`. That form does drop the dependency on absolute
  paths and also matches `foosrc/secrev/x.py`; the `scripts/` equivalent matched `transcripts/` and
  `descripts/`. The two-alternative form meets the stated rationale without the over-match. The
  failure was closed rather than open — it refused writes to paths this repository does not contain
  — but a control that fires on the wrong file teaches people to work around it.
- **H-6 — A guard with no rules for the current state refuses.** When `MILESTONE` advances past
  what a scope guard knows, it exits 2 with a message. It does not exit 0.
- **H-7 — Single source of truth.** Agent definitions reference this file; they never restate its
  content. A copied stack section goes stale silently, which is the failure mode this file exists
  to prevent.
- **H-8 — Guards are verified by attempting the bypass.** After any guard change, deliberately try
  the thing it should block. A guard nobody has tried to defeat is an assumption, not a control.
- **H-9 — A guard answers in the protocol's vocabulary, and reads the state it gates on rather
  than assuming it.** Two shapes of the same error, both found in M0.

  A hook that exits with a value the event gives no meaning to has not answered. `jq`'s
  parse-error code reaching the caller through `set -eu` produced `exit 5` from three `PreToolUse`
  guards, where only 0 and 2 carry meaning. It looked like neither a refusal nor a pass.

  A hook that cannot read the state it gates on refuses; it does not substitute a default.
  `MILESTONE=$(cat … || echo M1)` assumed the one milestone the guard had rules for — the most
  permissive reading available of a total failure to read anything.

  H-1 covers a check that cannot run. This covers the two ways a check can appear to have run
  without having done so, which is harder to see and worth naming separately.

  And a guard that runs someone else's check does not report in its own name. Its message must
  separate "I failed" from "what I ran failed", because a reader who cannot tell them apart looks
  at the wrong file. `determinism-guard.sh` invokes `determinism_check.py`; when that fails, the
  assertion said "PostToolUse guard must not block", which named the guard for a defect in the
  thing under it. Attribution is part of the answer, not decoration on it.
- **H-10 — The `Write`/`Edit` guards report. They do not ask and they do not refuse.** Owner
  decision, 2026-11-29, and it is a **relaxation stated as such**: three guards that blocked or
  asked now emit a `systemMessage` and exit 0. `scope-guard.sh`, `spec-guard.sh` and
  `self-application-guard.sh`.

  **The reason is the one that decides whether this harness exists at all.** Installed as it was,
  the project could not be developed: a dialog on every write to `.claude/`, another on every edit
  to a binding document, several per file per session. The only way to get work done was to take
  the harness off, and a control that gets uninstalled protects nothing — it is H-1's collapse
  arriving by a social route rather than a technical one. An earlier version of this rule asked
  once per session and reported thereafter; that was a compromise on the *quantity*, and the
  complaint was about the design. A refusal is the same cost in a harder form, which is why it
  goes too rather than being kept as the strict half.

  **What a note is, mechanically**, because this is the part that is easy to get wrong: a
  `PreToolUse` hook that exits 0 has its stderr discarded by the protocol, reaching neither the
  user nor the model. So `echo … >&2; exit 0` — the obvious spelling of "warn but allow" — is
  silence with a comment in it. The note goes out through `hook_note.py` as a `systemMessage`,
  which is the field the protocol shows a user on a permitted call, and an assertion holds that it
  is not on stderr.

  **One refusal class survives in each of the three, and it is not a judgment about the write.**
  A missing library, an unreadable payload, a note that cannot be emitted: the guard is reporting
  that it cannot speak, and `exit 2` is the only way it can be heard. H-1 is unchanged by this
  rule — "I did not check" must still never read as "I checked and it is fine", and a guard whose
  reporting path is broken says so loudly rather than permitting quietly.

  **What holds the line instead**, since this rule removes checks and must say what replaces them:

  - `scripts/check.sh`, run by `.githooks/pre-commit` as `--fast` — format, lint, types, the
    self-application check, secrets, licences — and in full by `pre-push` and by CI on every push.
    The self-application stage is deliberately in the fast half, so an `eval` is caught at the
    commit that would have introduced it. The window the keystroke-level block used to cover is
    now one commit's worth of work.
  - `commit-review.sh`, which **prints the staged set at every `git commit` and, since
    2026-12-26, no longer asks** (owner decision). It survived the H-10 conversion on the
    argument recorded here — one look at thirty hunks in a readable diff rather than thirty looks
    at one hunk each, the better look and not merely the cheaper one, and a guard that asks once
    per commit is not the thing that made the tool unusable. That argument is still true and the
    owner's is narrower: a dialog the owner is not present to answer is friction and not a
    control, so the look it offered was not being taken. **The record remains and the decision is
    gone**, and with it the last approval any guard in `.claude/` asked for — `hook_ask.py` now
    has no caller. What answers for a protected path changed without a Write or Edit is
    `pr-reviewer`, which refuses the commit on a finding, and the printed record — which names a
    **tracked** file and shows nothing at all for an **ignored** one, `settings.local.json`
    included, which is where a grant auto-approving everything would be written.
    **`scripts/protected_snapshot.py` does not answer for it at all**, and two versions of this
    sentence said otherwise: the first listed it beside the commit, which overstates the control
    inside the argument for removing one; the second said it "answers afterwards" because it wraps
    pytest and `--fast` skips pytest, which is true and is not the reason. It compares a snapshot
    taken before a child command with one taken after, so a write made before it starts is its
    *baseline* rather than a change — whatever gate runs it, and its own docstring says "a plant
    made outside a watched run is not seen by this at all" (M7 item 45). `pr-reviewer` had never run when this was decided, which is stated here rather than in
    a commit message because the gap is the cost; it has now, and `TASKS_M7.md` items 22, 24 and 25
    carry what its rounds refused.
  - `bash-guard.sh`, which is **unchanged in polarity**: `Bash` against a protected path still
    refuses. Write/Edit are watched by guards that can see the content; a shell command is not,
    which is the asymmetry BRIEF_M0.md §1 is about.

  **The cost is stated rather than argued away.** A milestone writing outside its remit is now a
  line of text, and nothing stops an agent that does not read it. What that buys is a harness that
  is still installed when it matters — and the guards' own messages are the record of which rule
  was crossed, which is what makes the commit review something other than a wall of diff.

## 9. Testing

- **`pytest`**, with golden-file tests for every generation script: a small fixture tree, a
  committed expected output, byte-comparison. This is how NFR-3 stops being aspirational.
- At least one golden test must include a filename with non-ASCII characters, to keep the NFC
  rule honest.
- Every pattern in the catalog ships with a positive and a negative fixture. A pattern with no
  negative fixture will drift into over-matching and nobody will notice.

## 10. Distribution terms (binding)

§2.2 asks what terms arrive with every dependency and fails a build over an answer nobody has
read. It said nothing about the terms this project ships under, and there were none:
`scripts/license_check.py` skips its own distribution and printed
`secrev itself carries none and is skipped` on every green run. The check that refuses an
unrecognised licence, shipping without one, is the shape of AC-10 failure this project exists to
notice — a scanner that flags `yaml.load` and then calls it.

- **The licence is PolyForm Noncommercial 1.0.0**, in `LICENSE`, verbatim from upstream with a
  `Required Notice:` line as §Notices requires. Any noncommercial purpose is permitted, and the
  licence names personal, research, educational, charitable, public-safety and government use
  explicitly. Commercial use needs a separate grant.
- **It is source-available, not open source, and is described that way everywhere.** The
  noncommercial restriction fails the Open Source Definition's field-of-use criterion. Calling it
  open source would be false, and the consequences are concrete rather than semantic: GitHub
  reports the repository as *Other* with no licence badge, there is no PyPI trove classifier for
  it, and distributions that only package OSI-approved terms cannot carry it. Those are accepted,
  not worked around.
- **Encoded as `license = { text = … }`, not PEP 639's SPDX string.** The string form requires
  `setuptools >= 77`; the build-system pin admits 68, where it is a hard error rather than a
  warning. The table form is deprecated and functions across the entire range the pin claims to
  support, which is the range that matters. Verified rather than assumed: a build on current
  setuptools emits `License: PolyForm-Noncommercial-1.0.0` with `Metadata-Version: 2.4`, and picks
  up `LICENSE` through the default `license-files` glob with nothing declared. Revisit when the
  floor moves — that is a change to the pin first, and this section second.
- **The allowlist in `scripts/license_check.py` is not the place this is recorded.** That set
  governs what may be *depended on*; these are the terms secrev is *offered under*, and the two
  questions have different answers. The `SELF` skip stays, with its comment corrected to say the
  project now carries terms rather than that it carries none.
- **`SECURITY.md` distinguishes a vulnerability from a coverage gap.** For a scanner those are
  routinely confused, and the confusion runs both ways: an embargoed report about a missed pattern
  helps nobody, and a public issue about a credential surviving redaction (G-3) or a target
  escaping the workspace (G-4) is a disclosure. The reporting route is GitHub private vulnerability
  reporting, which is a repository setting and not only a file — the file is inert until the
  setting is on.
- **`CONTRIBUTING.md` carries `git config core.hooksPath .githooks`.** Before this it appeared only
  in `CLAUDE.md`, which is read by the agent harness and not by a person cloning the repository.
  A contributor who missed it committed and pushed with no gate running locally at all — H-1 one
  layer up, where the absent check is the whole gate rather than one stage of it.
