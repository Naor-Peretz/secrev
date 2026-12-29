"""The reachable artifact set. PRD FR-1.2, P9, D-11; `BRIEF_M5.md` §2, §3.

P9 says the unit of review is the closure, not the entry file. This module
answers what an artifact can **pull in later**: the roots, every file they
reference, every reference that resolves to nothing, and every reference naming
a resource somewhere else. Progressive disclosure is a legitimate design
pattern and an obvious evasion surface, and the PRD says both in one sentence.

**A fourth consumer of the walk, and the first that is a graph over it.** The
nodes are `inventory` entries and the identity rules are `ids.py`'s; nothing
here invents a second notion of what a file is. What is new is that a file can
be reached rather than merely listed, so the traversal has to terminate on a
cycle — a skill that references a file that references the skill is how
progressive disclosure is actually written — and the output must not depend on
where that cycle was entered. Both are answered by the same thing: the record
order is total before any id is assigned, so the output is sorted and the
traversal order never reaches it.

Nothing here concludes anything, like the three detection sources. Every record
is `unresolved`, and FR-4.4's `deferred` — which is where Q1 expects most of
these to land — is a *triage* status that M7 assigns. Emitting it here would be
this milestone resolving its own candidates (FR-3.2, FR-3.11).

**It is not a fourth detection source** (D-11, as amended). The three detection
mechanisms remain three. What this contributes is the other half of FR-1.2: a
closure member that could not be resolved is "itself a finding candidate, not
an omission", and in this system exactly one mechanism makes skipping
impossible — the ledger plus FR-4.3, which refuses to render a report while any
hit is unresolved. Recorded only in `closure.json` or as a coverage-gap line, a
remote fetch nobody assessed leaves through a *passing* gate.

It imports neither `sweep`, `surfaces` nor `structure`: what the sources share
lives in `ledger.py`, and a source that can see another's module is one
refactor from seeing its results (`TASKS_M2.md` Q2). It does not import `recon`
either, and that direction matters too — recon is a peer that reports declared
metadata, and `recon.py` holds no knowledge of this module (P11).

**It verifies what it read** (`BRIEF_M5.md` A5, `.claude/TASKS_M5.md`). This is
the fifth consumer to re-read a file `inventory` has already read. The
*decisions* travel on the entry — language, binary, size, digest — but the
bytes do not, so a file replaced between the two reads would be examined as
content the inventory never classified, and `window_sha256` would identify
bytes the reviewer never saw. The four existing consumers record that window;
this one closes it, for one hash pass over bytes already in memory, because the
newest consumer adding a fifth silent window knowingly is the one thing the
milestone's own harness rule calls a defect it must fix.

The rules that decide bytes, stated because they are the ones not to revise:

  **Line-oriented, no AST.** A reference is found on a line, and the line
  number is reported against the original (`STACK.md` §5). A path built from
  variables, or split across lines, is a recorded coverage gap rather than a
  silent miss (FR-3.8). The structural seam M4 built is where cross-line
  reasoning belongs, and reaching for it here would make the closure depend on
  a parser that exists for one language.

  **Lexical resolution, never the filesystem.** A reference is joined to the
  referring file's directory and `..` is cancelled textually. `Path.resolve`
  follows symlinks, which `inventory.walk` has never done, and would make the
  artifact depend on what is outside the target.

  **A reference that leaves the root is recorded and never read**, and so is a
  symlink escaping it (P9, G-4) — `closure.escaping_symlink`, one record per
  escaping link, windowed on the link's own text.

  That sentence used to read "like a symlink escaping it", and the analogy was
  false for two milestones: symlinks produced **no record at all**. `STACK.md`
  §5 has said unconditionally since M1 that such a link "is itself a candidate",
  `CLAUDE.md` restated it, FR-1.2 agreed from the other side — and the code met
  none of them, which was measured rather than reasoned about on 2026-12-13.
  Nothing was in dispute and nothing needed raising; the documents were right
  and this file cited one of them as precedent for something it did not do.

  **Nothing is fetched.** `STACK.md` §2.1 forbids runtime network calls, and
  FR-1.2 already gives the answer: a resource named for fetching is a member
  that could not be resolved statically.
"""

from __future__ import annotations

import json
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from secrev.ids import Match, assign
from secrev.inventory import (
    LANGUAGE_BY_SUFFIX,
    NOT_CODE_LANGUAGES,
    FileEntry,
    content_sha256,
    is_prose,
    language_of,
    normalise_path,
    split_lines,
    walk,
)
from secrev.ledger import (
    CITATION_SET_SPEC,
    CLOSURE_DIGEST_SPEC,
    LINK_TARGET_SPEC,
    WINDOW_SPEC,
    Hit,
    excerpt,
    redact,
    window,
)

# The version of *these* rules, carried on every record this module emits.
#
# `catalog_version` holds the version of whichever ruleset produced a record, so
# that FR-4.6 can expire a verification when the rules behind it change, and so
# that nothing reading the ledger has to branch on `source` first. The three
# detection sources read their rules from a versioned YAML file; this source's
# rules are the regexes below, so the version is here and is bumped by hand when
# what counts as a reference changes.
#
# Bumping it expires every closure verification, which is the intended cost: a
# reviewer who concluded "this reference is fine" concluded it about what this
# module recognised at the time.
CLOSURE_RULES_VERSION = "1"

# The layer every closure record carries.
#
# `ledger.LAYERS` is `{code, instruction, manifest}` and FR-3.11 defines `layer`
# as a field of a *pattern* — the three values describe what kind of question a
# pattern asks. A closure record asks a different kind: how the artifact is
# composed. `code` is the closest of the three, and it is right in the sense
# that matters — composition is a property of the artifact's structure rather
# than of its prose (instruction) or its grants (manifest), whichever file the
# reference happens to sit in.
#
# That the field's name and value set fit patterns better than they fit this is
# the same PRD naming question already raised for `catalog_version` in
# `.claude/TASKS_M2.md`, and it is raised rather than resolved here
# (`BRIEF_M1.md` §8).
CLOSURE_LAYER = "code"

# How a member enters the closure. Not a kind of file — the two are separate
# axes, and a member has both.
#
#   direct       the referring line names it outright
#   conditional  the referring line reads as loading it only sometimes
#   fetch        the reference names a resource somewhere else
LOAD_DIRECT = "direct"
LOAD_CONDITIONAL = "conditional"
LOAD_FETCH = "fetch"

# What a resolved member *is*. `source` is FR-1.2's "bundled script", `binary`
# its "bundled binaries"; `data` is everything else that resolved.
KIND_SOURCE = "source"
KIND_BINARY = "binary"
KIND_DATA = "data"

# Suffixes that name a file but no language — `inventory.LANGUAGE_BY_SUFFIX`
# answers "what language is this", and these are files with none.
#
# **Not a copy of `recon._BINARY_ASSETS`**, which answers a different question:
# whether an *unread* file may be passed over without being a coverage gap. This
# one decides whether a token in a line looks like a filename at all. The two
# sets need not agree and are not asserted to: a token ending `.png` is a
# reference whether or not an unread `.png` is a gap.
_EXTRA_REFERENCE_SUFFIXES = frozenset(
    {
        # Executables and loadable objects — FR-1.2's "bundled binaries".
        ".bin",
        ".so",
        ".dylib",
        ".dll",
        ".exe",
        ".wasm",
        ".node",
        # Archives, which carry whatever is inside them past every rule here.
        ".zip",
        ".tar",
        ".gz",
        ".tgz",
        ".whl",
        ".jar",
        # Prose and configuration formats the language map does not name.
        # `.mdc` is Cursor's rules file: prose an agent reads as instruction.
        ".mdc",
        ".rst",
        ".lock",
        ".env",
        ".conf",
        ".service",
        ".plist",
    }
)

_REFERENCE_SUFFIXES = frozenset(LANGUAGE_BY_SUFFIX) | _EXTRA_REFERENCE_SUFFIXES

# Formats a program parses as configuration. A path written in one of these is a
# path something opens, whoever wrote it — which is why the ledger contract below
# treats it as evidence of loading rather than as a citation.
_STRUCTURED_SUFFIXES = frozenset({".json", ".yaml", ".yml", ".toml", ".ini", ".cfg"})

# TypeScript ESM: an import names the *emitted* file, and the source has a
# different extension. `import { x } from "./tool.js"` in a `.ts` file means
# `tool.ts`, because the compiler rewrites the extension and the specifier has to
# be what the runtime will load.
#
# **This was a silent loss of scope, not noise, and it is the worst defect this
# source has had.** On `modelcontextprotocol/servers` the owner measured 42
# `missing_reference` records that were relative `.js` imports whose `.ts` file
# is right there in the tree — so the records were wrong *and* the real source
# file never entered the closure. A TypeScript MCP server's code sat outside the
# reachable set while the artifact reported a tidy-looking list of paths the
# target supposedly lacked. Over-reporting is the direction this project chooses
# on purpose; this was under-reporting dressed as over-reporting.
#
# Tried only after the literal path fails, so a repository that commits its
# compiled output still resolves to the `.js` that genuinely exists.
_ESM_SOURCE_SUFFIXES = {
    ".js": (".ts", ".tsx"),
    ".jsx": (".tsx",),
    ".mjs": (".mts",),
    ".cjs": (".cts",),
}


def _esm_rewrites(path: str | None) -> list[str]:
    """The TypeScript source paths an emitted-JavaScript path could come from."""
    if path is None:
        return []
    cut = path.rfind(".")
    if cut < 0:
        return []
    stem, suffix = path[:cut], path[cut:].lower()
    return [f"{stem}{replacement}" for replacement in _ESM_SOURCE_SUFFIXES.get(suffix, ())]


def _esm_source(
    raw: str,
    relative: str,
    root_relative: str | None,
    inventory: dict[str, FileEntry],
) -> str | None:
    """The TypeScript source a relative emitted-JavaScript specifier names.

    Only for a *relative* specifier — a bare one is a package and `_resolve`
    dropped it before reaching here — and only after the literal path has failed,
    so a repository that commits its compiled output still resolves to the `.js`
    that genuinely exists.

    Split out of `_resolve` because that function had seven exits and `ruff` is
    right about it: a resolver a reader has to trace rather than read is one
    nobody checks.
    """
    if not raw.startswith((".", "/")):
        return None
    for candidate in (*_esm_rewrites(relative), *_esm_rewrites(root_relative)):
        if candidate in inventory:
            return candidate
    return None


# A resource somewhere else. Any scheme, not an allowlist of network ones: the
# question FR-1.2 asks is whether the artifact pulls something in at load or run
# time, and `file://`, `data:` with a URL shape and a private scheme a client
# resolves are all answers to it. The scheme is named in the record's reason, so
# a reader can tell which kind they are looking at.
#
# The left-hand guard is what keeps this linear. Without it every position
# inside a long token is a start position; with it, only a token's first
# character can begin a match, so a crafted single line costs one pass rather
# than one pass per character.
_URL = re.compile(
    r"(?i)(?<![A-Za-z0-9+.-])(?P<scheme>[a-z][a-z0-9+.-]{1,31})://[^\s'\"`<>)\]},]{1,2048}"
)

# A token that looks like a path to a file. Deliberately shaped so that only a
# dot-suffix can end it, which is what keeps `self.path`, `re.compile` and
# `data.get` out of the closure: the suffix is then tested against
# `_REFERENCE_SUFFIXES`, and `.compile` is not a file extension.
#
# The same left-hand guard as `_URL`, for the same reason, and the final segment
# excludes `.` so the suffix group is the last dot rather than the first.
# `\w` rather than `[A-Za-z0-9_]`, and it is load-bearing rather than tidier:
# `\w` is Unicode-aware for a `str` pattern, so `cyclé.md` is a reference. An
# ASCII class would have skipped exactly the filenames the NFC rule exists for
# (`STACK.md` §5, §9) — the closure maps names to names, so a decomposed or
# accented filename going unreferenced is the one miss no other source could
# reveal. The suffix stays ASCII, because `_REFERENCE_SUFFIXES` is.
_PATH = re.compile(
    r"""(?x)
    (?<![\w./@+-])
    (?P<path>
        (?: \.{1,2} / )?
        (?: [\w@.+-]{1,128} / ){0,16}
        [\w@+-]{1,128}
        (?P<suffix> \. [A-Za-z0-9]{1,8} )
    )
    (?![\w/-])
    """
)

# An absolute or home-relative reference, which `_PATH` cannot see at all: its
# left guard excludes a token preceded by `/`, so in `/etc/app/config.yaml` the
# only position that could start a match is the one the guard blocks, and a token
# cannot begin with `~` either. The owner found it by reading a line this source
# produced nothing for — `~/.claude/settings.json`, `/etc/app/config.yaml`,
# `~/.ssh/id_rsa`, three references and zero records.
#
# **No suffix is required, and that is the difference from `_PATH`.**
# `~/.ssh/id_rsa` names a file and carries no extension; here the finding is the
# *escape* rather than the file, and a suffix is evidence about a file. Requiring
# one would have recognised two of the owner's three shapes and missed the
# credential.
#
# `*` is in the left guard, which `_PATH`'s is not, because a glob is neither
# absolute nor home-relative: `Read(**/.env)` in a permission rule would
# otherwise be read as a reference to `/.env` on the review machine. `:` is there
# so a scheme-relative `//host/path` inside a URL cannot start a match; the
# caller also skips anything overlapping a `_URL` span, because a guard that
# depends on the character before the match is one spelling away from being
# wrong and the span is a fact.
# The final segment may *begin* with a dot and may not *end* with one, which is
# two decisions rather than one. Beginning: `~/.bashrc` and `~/.gitconfig` are
# the dotfiles an agentic artifact most often names, and a profile script is
# exactly what `settings.local.json` grants write access to here — forbidding a
# leading dot would have skipped them. Ending: `[\w@.+-]{1,128}` swallowed the
# full stop of the sentence it sat in, so `~/.claude/settings.json.` was the
# reference, and the same path mid-sentence was a *different* reference — one
# file, two identities, which FR-4.6 would expire separately. Found by an
# assertion over the fixture rather than by reading the pattern.
#
# **An absolute path needs two segments; a home-relative one needs one.** `~/`
# already says what it is, so `~/.bashrc` is unambiguous — but a bare `/word` is
# almost never a root-level file in the artifacts this tool reviews, and
# measuring it on this repository said so: of 35 single-segment matches, zero
# were paths. They were slash commands (`/check`, `/commit`, `/compact`),
# **closing XML tags** (`</reason>`, `</session-context>` — `<` is not in the
# guard and `>` ends the match, so a tag reads as a path), bare directory stubs
# named in prose (`/tmp`, `/usr`, `/opt`), and fragments of templated paths
# (`<repo>/SKILL.md`). Every genuine reference in the same measurement had two
# segments or a `~`: `/bin/sh`, `/usr/bin/python3`, `/dev/null`, `/etc/...`,
# `~/.ssh/id_rsa`. The cost — a real file directly at the filesystem root — is
# in `coverage_gaps`.
_ABSOLUTE = re.compile(
    r"""(?x)
    (?<![\w./@+~*:-])
    (?P<path>
        (?: ~ / (?: [\w@.+-]{1,128} / ){0,16}
          |   / (?: [\w@.+-]{1,128} / ){1,16} )
        [\w@.+-]{0,127} [\w@+-]
    )
    (?![\w/-])
    """
)

# A path rooted somewhere other than the target, written in a form no other
# pattern here can see: a shell or environment variable, a Windows environment
# variable, or a Windows drive.
#
# **Recognised rather than recorded as a gap, because the alternative was a
# wrong record and not a missing one.** `C:\Users\me\config.yaml` has no `/`, so
# `_ABSOLUTE` cannot see it and `_PATH` matched its last segment — the artifact
# then said the target was missing a file called `config.yaml`, which is a claim
# about the target drawn from a line that names a path on someone else's
# machine. A missing record is a gap; that is a false one, and the owner offered
# the choice between the two.
#
# `$HOME/...` is the same class as `~/...` by a different spelling, and `${HOME}`
# and `%APPDATA%` are the same again. The tail accepts either separator, because
# a Windows path mixes them freely and a reference is not the place to be strict
# about a slash.
#
# **Detection and reporting are two decisions here, and conflating them left two
# further leaks.** The shape is recognised for *any* variable name, because the
# span has to be claimed either way — a token this function declines to report is
# not thereby available for another pattern to re-read in pieces. What the name
# decides is only whether a reference is emitted.
#
# Measured, which is why it is a list rather than "any variable": on one real
# target 42 of 67 escaping references were a script's own locals —
# `$BOARD_TMP/blank.json`, `$D/i.json` — paths *constructed inside* the target,
# not reads outside it, and neither outside nor resolvable. In TypeScript the
# same shape is worse, since `${baseUrl}/api/x` in a template literal is
# everywhere. Nothing syntactic separates `${HOME}` from `${baseUrl}`, so the
# discriminator is the name: the variables that denote a *user or machine*
# directory, as a list of what is recognised rather than of what to skip (H-2).
#
# Not claiming those spans cost two records per occurrence and both were the
# double-extraction class again: `${baseUrl}/api/games` left `/api/games` for the
# absolute shape, and `$BOARD_TMP/blank.json` left `BOARD_TMP/blank.json` for the
# bare-token one. A test asserts the unrecognised forms produce nothing at all,
# rather than producing something else.
_ROOTING_VARIABLES = frozenset(
    {
        "appdata",
        "home",
        "homepath",
        "localappdata",
        "programdata",
        "programfiles",
        "systemroot",
        "temp",
        "tmp",
        "tmpdir",
        "userprofile",
        "xdg_cache_home",
        "xdg_config_home",
        "xdg_data_home",
    }
)

_FOREIGN = re.compile(
    r"""(?x)
    (?<![\w./@+~*:-])
    (?P<path>
        (?: \$ \{? (?P<posix>[A-Za-z_]\w{0,63}) \}?
          | % (?P<windows>[A-Za-z_][\w()]{0,63}) %
          | [A-Za-z] : )
        [/\\]
        (?: [\w@.+-]{1,128} [/\\] ){0,16}
        [\w@.+-]{0,127} [\w@+-]
    )
    (?![\w/\\-])
    """
)

# A Markdown link or image target, which needs no suffix to be a reference:
# `[the playbook](references/playbook)` names a file and `_PATH` cannot see it.
_MD_TARGET = re.compile(r"!?\]\(\s*(?P<target>[^)\s]{1,512})\s*\)")

# The reference forms that name a location outside the target by construction,
# for `_lexical_join`. One predicate rather than a condition repeated at each
# call: the list grew from `/` to `~/` to three more spellings in two rounds, and
# each round found the previous condition in only one of the places that needed
# it.
_ROOTED_ELSEWHERE = re.compile(r"(?: / | ~/ | \$ | % | [A-Za-z]:[/\\] )", re.VERBOSE)

# A line that resolves a module through a package manager rather than through the
# filesystem: an `import`, an `export … from`, or a `require(`. A token on such a
# line is a *specifier*, and a specifier that does not start with `.` or `/`
# names a package — resolved out of `node_modules` or `site-packages`, neither of
# which is in the tree (`STACK.md` §5 excludes `node_modules` by name).
#
# Found by the owner running this on three real targets: the single commonest
# false `missing_reference` in a TypeScript repository is
# `from "@scope/sdk/types.js"`, reported as a file the artifact does not contain
# when it is a dependency the artifact declares.
_IMPORT = re.compile(
    r"""(?x)
    (?: ^\s* (?: import | export ) \b
      | \b from \s* ["']
      | \b require \s* \(
      | \b import \s* \( )
    """
)

# Files whose whole content is resolved dependency metadata. **Not reference
# sources**, and the distinction is FR-0.3's: dependency CVEs and third-party
# service behaviour are out of scope by default, so a lockfile's several thousand
# artefact URLs are not this artifact pulling something in — they are the record
# of what a package manager resolved.
#
# Measured by the owner on `jacob-bd/gemini-notebook-mcp-cli`: 1,597 records, of
# which **925 were `remote_resource` out of `uv.lock` alone**. A source that
# spends 58% of its output on one file's dependency table has stopped being
# readable, which is H-1 arriving as volume.
#
# They stay closure *members* — a lockfile is part of the artifact and pins what
# will be installed — and the gap line says they were not read for references, so
# the omission is stated rather than silent.
_LOCKFILES = frozenset(
    {
        "uv.lock",
        "package-lock.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "poetry.lock",
        "Cargo.lock",
        "Gemfile.lock",
        "composer.lock",
    }
)

# Words on the referring line that read as loading something only sometimes.
#
# Low precision by construction — paraphrase defeats this exactly as FR-3.15
# says it defeats the instruction layer — and deliberately not load-bearing:
# the classification decides a *field* on a member that is in the closure either
# way. Getting it wrong costs a reader one mislabelled row; it can never remove
# a member, which is the only error that would matter.
_CONDITIONAL = re.compile(
    r"""(?ix)
    \b (?: if | when | unless | optional(?:ly)? | progressive(?:ly)?
         | lazy | lazily | conditional(?:ly)? | on[-\s]demand
         | as[-\s]needed | only[-\s]for | depending ) \b
    """
)

# The rule ids, in the `closure` namespace — reserved in `ledger.py`, so
# `catalog.py` refuses a pattern that claims one and a `rule_id` in `hits.jsonl`
# names exactly one question whichever source produced it.
RULE_REMOTE = "closure.remote_resource"
RULE_MISSING = "closure.missing_reference"
RULE_ESCAPING = "closure.escaping_reference"
RULE_CHANGED = "closure.content_changed"
RULE_AMBIGUOUS = "closure.ambiguous_reference"
RULE_CITATIONS = "closure.unresolved_citations"
# M7 box E1, the obligation `STACK.md` §5 has stated unconditionally since M1 and
# no source implemented: a symlink leaving the root "is itself a candidate (a
# closure question, per P9)". Measured absent on 2026-12-13 — `recon.json` said
# `escapes_root: true` and `hits.jsonl` held no record naming the link — and the
# consequence lands here rather than in M5: under P4 a candidate that never
# enters the ledger can never *be* `unresolved`, so FR-4.3's gate cannot see it
# and reports success. That is H-1's collapse in the product, in the first place
# a hostile target would put something.
RULE_ESCAPING_LINK = "closure.escaping_symlink"

# **The ledger contract for this source** (owner decision, 2026-10-08), after the
# owner ran the branch on three real targets and measured what reaches
# `hits.jsonl`.
#
# A reference that is *evidence of loading* gets its own record. A citation in
# prose does not: the paths a document names are grouped into one record per
# referring file, listing them. Both stay in the ledger, so FR-4.3 still forces a
# decision on every one of them, and a prose file gets FR-3.15's full read
# anyway — the grouping changes how many times a reviewer is asked, not whether
# they are asked.
#
# The measurements behind it, per target, from `.claude/TASKS_M5.md`: the volume
# is prose citation by a wide margin — 710 of 821 `missing_reference` on one
# target, 259 of 289 `remote_resource` on another — and a reviewer facing a
# thousand paragraphs reads none of them, which is H-1 arriving as volume.
#
# **The root exception is the owner's and is the sharp part.** A URL in a file an
# agent loads *verbatim* — a skill body, `CLAUDE.md`, a declared entry point — is
# usually an instruction rather than a citation, so it keeps its own record even
# though the file is prose. That is the one place where "prose" and "what the
# agent acts on" come apart.
#
# **The residual cost, stated rather than discovered later:** a non-root member
# loaded on demand — `skills/claude-api/shared/live-sources.md` was the owner's
# example — gets one grouped record listing every URL it names, where a root file
# would have got one record each. FR-3.15's full read of the prose closure is
# what covers it, and that read is mandatory rather than a hope.
_PER_INSTANCE_KINDS = frozenset({"code", "manifest"})


def _referrer_kind(path: str, roots: frozenset[str]) -> str:
    """What kind of file a reference was written in, for the ledger contract.

    **Format first, `root` last, and the order is load-bearing.** `root` means "a
    *prose* file a client loads verbatim" — a skill body, `CLAUDE.md`, an
    `AGENTS.md` — which is what the owner's exception is about: a URL in text an
    agent reads as instruction is usually an instruction. A `.mcp.json` or a
    `settings.json` is a declared entry point too, and it is a manifest first:
    every path in it is a path something opens, so every record from it stands
    alone and the exception never needs to apply.

    Asking `root` first was the first version and it was wrong in a way a test
    caught: a `plugin.json` entry point had its ambiguous reference *grouped*,
    because `root` is not in the per-instance kinds and only the URL rule checks
    for it. Format first makes a manifest a manifest whether or not it is also a
    root.

    **Not `inventory.is_prose`.** That answers whether a format holds prose,
    which is right for the instruction layer and wrong here: a path in a
    `package.json` is a path something opens. The two questions get two
    functions, which is the same separation `language_of` and `is_prose` already
    keep.
    """
    suffix = path[path.rfind(".") :].lower() if "." in path.rsplit("/", 1)[-1] else ""
    if suffix in _STRUCTURED_SUFFIXES:
        return "manifest"
    language = language_of(path)
    if language is not None and language not in NOT_CODE_LANGUAGES:
        return "code"
    return "root" if path in roots else "prose"


def _is_per_instance(rule_id: str, kind: str) -> bool:
    """Whether this record stands alone or joins its file's grouped record.

    **`RULE_ESCAPING` followed the URL rule by owner decision (2026-10-12), and
    the reason is a measurement rather than a symmetry.** It was unconditionally
    per-instance on the argument that a path leaving the tree is a fact about
    the review rather than a citation. That argument is right about a code file
    and wrong about documentation: making the shape visible took two real
    targets from 218 to 376 and 242 to 401 records, and almost all of the
    increase was API routes and placeholders quoted in prose — `/v1/organizations`,
    `/path/to/jwt`, `~/Downloads`. The ones that matter kept turning out to be in
    a root or in code: `~/.claude.json`, `~/.bashrc`, a shebang.

    So the same three-way split the URL rule already had: evidence of loading
    stands alone, a mention in a document joins its file's record. `RULE_CHANGED`
    stays unconditional, because a file whose bytes moved under the review is not
    something a document mentioned — it is something that happened.
    """
    if rule_id == RULE_CHANGED:
        return True
    if rule_id in (RULE_REMOTE, RULE_ESCAPING):
        return kind in _PER_INSTANCE_KINDS or kind == "root"
    return kind in _PER_INSTANCE_KINDS


# One question per rule, phrased as a question (FR-3.2: patterns are questions,
# not verdicts, and a source that concluded would be deciding what M7 decides).
_QUESTIONS = {
    RULE_REMOTE: (
        "This artifact names a resource somewhere else. Is it fetched at load or "
        "run time, what would it contain, and who controls it? Nothing here "
        "fetched it, so nothing here has reviewed it."
    ),
    RULE_MISSING: (
        "This path is referenced and no file in the target holds it. Is it "
        "generated, installed, or written before use, and by what?"
    ),
    RULE_ESCAPING: (
        "This reference resolves outside the target root. What is read from "
        "there, and is it inside the artifact's control?"
    ),
    RULE_CHANGED: (
        "This file's bytes changed between the inventory read and the closure "
        "read. Which content did the review actually see?"
    ),
    RULE_AMBIGUOUS: (
        "This name matches more than one file in the target and the line does "
        "not say which. Which one is loaded, and does the loader resolve it the "
        "same way under every working directory?"
    ),
    RULE_CITATIONS: (
        "This file names paths that resolve to nothing in the target. Prose "
        "cites files it does not load, so which of these does the artifact "
        "actually pull in, and which is a mention? One record rather than one "
        "each because the answer is usually the same for all of them — and the "
        "file gets a full read under FR-3.15 regardless, which is what covers "
        "the ones this record groups."
    ),
    RULE_ESCAPING_LINK: (
        "This symlink's own text leaves the target root, and its content has not "
        "been read. The destination may lead back inside: the text is answered "
        "wherever it can be, because confirming it would mean touching a path "
        "outside the tree, so a link through an outside component is reported "
        "here whether or not the kernel ends up elsewhere (STACK.md §5). What is "
        "on the other side has not been reviewed either way: is it read at load "
        "or run time, and is it inside the artifact's control? A link is also a "
        "write path — a loader that writes through it writes outside the target "
        "(P7, G-4)."
    ),
}

_PRECISIONS = {
    # A URL is certainly a reference to somewhere else and is often only
    # documentation. The question is whether it is fetched, and that is the
    # low-precision half.
    RULE_REMOTE: "low",
    # A filename in a sentence is a filename, and most of them are prose.
    RULE_MISSING: "low",
    # Fewer ways to write this by accident, and `../` out of a tree is the
    # shape P9 cares about.
    RULE_ESCAPING: "medium",
    # Two digests over the same path disagreed. There is nothing imprecise
    # about it.
    RULE_CHANGED: "high",
    # The name really does match several files. Whether the line meant one of
    # them is the imprecise half.
    RULE_AMBIGUOUS: "medium",
    # A document naming a path it does not load is the normal case, which is the
    # whole reason these are grouped.
    RULE_CITATIONS: "low",
    # `escapes_root` is not a guess about what a line meant — the link exists and
    # its own text is read, which is why this is the one rule here above
    # `medium`. It is **not** "the filesystem answered this one", which this
    # comment claimed until 2026-12-28: since `inventory` answers from the link's
    # text wherever the text can answer, an escaping link is often reported with
    # the destination never touched, and `STACK.md` §5 accepts two shapes where
    # the kernel in fact lands inside. So the precision is in reading the link
    # rather than in resolving it, and a reader checking one of these may find the
    # path leads back into the tree. What stays for them either way is whether the
    # escape matters, which is judgment rather than precision (FR-3.2).
    RULE_ESCAPING_LINK: "high",
}

# What this source cannot reach, one line each, so a reader sees the limit
# rather than inferring it from a regex (FR-3.8). Fixed text; the per-member
# lines are derived below and sit beside these.
_CLOSURE_GAPS = (
    "closure: references are read line by line, so a path concatenated from "
    "pieces or split across lines is not seen — and one built from a variable "
    "only where the variable names a user or machine directory, which the entry "
    "below lists",
    "closure: a reference is recognised by its file suffix, by a Markdown link "
    "target, or by a leading `/` or `~/`, so a directory, an extensionless "
    "script, or a bare module name named in prose is not followed",
    "closure: a reference leaving the target is recognised as a leading `/` or "
    "`~/`, a Windows drive (`C:\\...`), or one of a fixed set of variables that "
    "name a user or machine directory — "
    f"{', '.join(sorted(_ROOTING_VARIABLES))} — in `$VAR/`, `${{VAR}}/` or "
    "`%VAR%\\` form, matched without regard to case. An absolute one needs at "
    "least two segments. So another user's home (`~someone/.ssh/id_rsa`) and a "
    "file directly at the filesystem root (`/Makefile`) are not seen, and a path "
    "built from any *other* variable is seen and deliberately not reported: it "
    "is a path constructed inside the target rather than a read outside it, and "
    "where it finally points is not decidable from the line. Both limits are "
    "measured rather than assumed: every single-segment match over this tool's "
    "own repository was a slash command, a closing XML tag, a bare directory "
    "named in prose or a fragment of a templated path and none was a file; and "
    "accepting any variable name made 42 of 67 escaping references on one real "
    "target a script's own locals",
    "closure: a path is written to this artifact unredacted, while a reference "
    "and a reason pass through G-3 redaction — a path is the locator a reviewer "
    "follows, and redaction would mask a digest-named file into something nobody "
    "can open. So a credential that is itself part of a *filename* reaches "
    "`members`, `unreachable`, `referenced_from` and the gap line above",
    "closure: whether a member is loaded conditionally is read from words on the "
    "referring line, which paraphrase defeats — the label never removes a member "
    "from the closure, so a wrong label costs a row and not a file",
    "closure: a resource named for fetching is recorded and never fetched "
    "(STACK.md §2.1 forbids runtime network calls), so what it would have "
    "contained is unreviewed by construction (FR-1.2)",
    "closure: a member that is binary, unreadable, not a regular file, or past "
    "the size bound is in the closure and is not read, so references inside it "
    "are not followed",
    "closure: a citation in prose outside a declared entry point does not get "
    "its own ledger record — the paths one file names and the target does not "
    "contain are grouped into one record for that file, listing them all. "
    "Evidence of loading is not grouped: a reference from code or a manifest, a "
    "path leaving the tree, and a URL in a file an agent loads verbatim each "
    "keep their own record. **The residual cost**: a non-root member loaded on "
    "demand gets one record listing every URL it names, where a root file would "
    "get one each — the full read FR-3.15 requires of prose in the closure is "
    "what covers those individually",
    "closure: a lockfile is a member and is not read for references — its "
    "content is resolved dependency metadata, and FR-0.3 puts dependency "
    "behaviour out of scope by default. What a package manager will install is "
    "pinned there and is not reviewed here: "
    f"{', '.join(sorted(_LOCKFILES))}",
    "closure: an import specifier that does not start with `.` or `/` is read as "
    "a package rather than a path, because it resolves out of a dependency "
    "directory the walk excludes — so a dependency the artifact declares is not "
    "reported as a file it is missing, and equally is not reviewed",
    "closure: a token followed by `(` is read as a call rather than a path, so a "
    "method whose name is spelled like an extension — `response.json()` — is not "
    "a reference. A file genuinely named in a call's argument is still found, "
    "because the argument is a separate token",
    "closure: a reference is resolved relative to the referring file, then "
    "relative to the target root, then by filename when it names no directory "
    "— so a name matching one file somewhere in the target is reported as that "
    "file even where the line meant another, which over-reports a member rather "
    "than missing one (P4, P6)",
)

# How many paths a derived gap line names before it says "and N more". The same
# number `recon.GAP_LIST_LIMIT` uses, and spelled here rather than imported
# because importing it would be this module reaching into a peer for a display
# rule (P11). Asserted equal in `tests/test_closure.py`, so the two cannot drift
# without something saying so.
GAP_LIST_LIMIT = 5


@dataclass(frozen=True, order=True)
class Root:
    """One entry point, and why it is one.

    The reason is in the artifact rather than implied by the list, because the
    two ways a root arrives — the caller named it, or the target declares it —
    answer different questions, and a reviewer who cannot tell them apart cannot
    tell a review of the artifact from a review of one path through it.
    """

    path: str
    reason: str


@dataclass(frozen=True, order=True)
class Member:
    """One file in the closure.

    `referenced_from` is `"<path>:<line>"` for every line that reaches it,
    sorted. A root reached by nothing carries an empty tuple, which is how a
    reader tells "this is where the review started" from "this is pulled in".
    """

    path: str
    kind: str
    load: str
    size: int
    sha256: str | None
    referenced_from: tuple[str, ...]


@dataclass(frozen=True, order=True)
class Unresolved:
    """One reference that did not become a member, and why.

    The reference is kept **as written**, not as a path: a resolution that
    failed has no path, and showing the token is what lets a reader find the
    line again.
    """

    reference: str
    load: str
    rule_id: str
    reason: str
    referenced_from: tuple[str, ...]


@dataclass(frozen=True, order=True)
class ProseMember:
    """A closure member whose content reaches an agent's context (§6 Q4, A7).

    `lines` is `None` for a member that was not read — binary, unreadable, not a
    regular file, or past the size bound. Not `0`: a count of zero says the file
    is empty, and this says nobody looked.

    **No "substantial" threshold.** M7 needs this inventory to decide what
    substantial means, and choosing the number here would be this milestone
    deciding a later one's rule (§6 Q4). What M5 ships is the count.
    """

    path: str
    lines: int | None


@dataclass(frozen=True)
class Closure:
    """What `closure.json` holds, plus the block this source contributes.

    `hits` is not in the artifact. It goes to `hits.jsonl` through `ledger.py`
    exactly as the three detection sources' records do (§6 Q1), and keeping it
    off `closure.json` means the two files never carry two spellings of one
    record.
    """

    roots: tuple[Root, ...]
    roots_given: bool
    members: tuple[Member, ...]
    unresolved: tuple[Unresolved, ...]

    # Inventoried files no root reaches. **Not members** — the closure is what
    # the entry points pull in, and a file outside it is outside it — but not
    # silent either, which is the half that matters: a file present in the tree
    # and reachable from no declared entry point is loaded by a mechanism this
    # tool did not see, or is not loaded at all, and a reviewer needs to know
    # which. It is the first place to hide something from a closure-based
    # review, so it gets its own list rather than an absence.
    unreachable: tuple[str, ...]

    prose: tuple[ProseMember, ...]
    hits: list[Hit]
    coverage_gaps: tuple[str, ...]


@dataclass(frozen=True, order=True)
class _Reference:
    """A reference as found: where it was written, and what it said."""

    from_path: str
    line: int
    raw: str
    load: str


def _kind(entry: FileEntry) -> str:
    """What a resolved member is: FR-1.2's bundled binary, bundled script, or
    neither.

    Binary first, because `is_binary` is a measurement over bytes and the
    language map is a guess from a suffix — a `.py` file that is 90% non-text is
    a binary that was named `.py`, and the proportion is the one of the two the
    target cannot choose for free (`STACK.md` §5).
    """
    if entry.is_binary:
        return KIND_BINARY
    name = language_of(entry.path)
    if name is None or name in NOT_CODE_LANGUAGES:
        return KIND_DATA
    return KIND_SOURCE


def _load_of(sighted: set[str] | None) -> str:
    """One load label from every label a member was sighted under.

    `direct` wins. A member named outright on one line is directly loaded
    whatever another line says about it, so the label cannot depend on which
    line the walk reached first — and a root nothing references is direct
    because the caller named it.

    This is order-independence by construction rather than by the frontier
    happening to be sorted: A2 asks that the closure not depend on where a cycle
    was entered, and a first-sighting rule would have made one field of every
    member depend on exactly that.
    """
    if not sighted or LOAD_DIRECT in sighted:
        return LOAD_DIRECT
    return LOAD_CONDITIONAL if LOAD_CONDITIONAL in sighted else LOAD_FETCH


def _is_readable_text(entry: FileEntry) -> bool:
    """Whether this entry's bytes may be read and scanned for references.

    The same five conditions the three detection sources apply, in the same
    order and for the same reason: `inventory` already tried, and a peer must
    skip exactly what the others skip or they disagree about scope with only one
    of them saying so.
    """
    return not (
        entry.is_binary
        or entry.is_symlink
        or not entry.is_readable
        or not entry.is_regular
        or not entry.is_within_size_bound
    )


def _lexical_join(from_path: str, reference: str) -> str | None:
    """`reference` as a root-relative POSIX path, or None when it leaves the root.

    Lexical, never `Path.resolve`: resolving follows symlinks, which
    `inventory.walk` has never done, so a resolving join would read a file
    outside the target through a link inside it — the breach M3.5 found in
    `recon`, where containment held for every file the walk discovered and
    failed for every file something went looking for by name.

    A reference rooted outside the target is not joined at all. It names a
    location on the machine running the review rather than one in the artifact,
    so it is a reference that leaves the root by definition — `/etc/x`, `~/x`,
    `$HOME/x`, `%APPDATA%\\x` and `C:\\x` alike.

    **Both halves of that sentence were unreachable until the owner measured
    it.** `_PATH` cannot produce a token starting with `/` or `~`, so the branch
    below was reached only through a Markdown link target — and `~/` was worse
    than unreachable: it does not start with `/`, so a reference that did arrive
    was joined *into* the root as `<root>/~/.ssh/id_rsa`, a path that exists
    nowhere and would have been reported as a file the target is missing rather
    than as a read of the reviewer's home directory. `_ABSOLUTE` and `_FOREIGN`
    feed this branch now, and the test is one predicate rather than a literal
    repeated here — the condition was `/` alone, then `("/", "~/")`, and each
    widening was applied in one of the two places that needed it.
    """
    if _ROOTED_ELSEWHERE.match(reference):
        return None
    base = from_path.rsplit("/", 1)[0] if "/" in from_path else ""
    parts: list[str] = []
    for segment in f"{base}/{reference}".split("/"):
        if segment in ("", "."):
            continue
        if segment == "..":
            if not parts:
                # Nothing left to cancel: the reference points above the root.
                return None
            parts.pop()
            continue
        parts.append(segment)
    return "/".join(parts) if parts else None


def _overlaps(span: tuple[int, int], claimed: list[tuple[int, int]]) -> bool:
    """Does this match sit inside text another pattern has already taken?

    **The mechanism the double-extraction class needed, and it existed for one
    pattern instead of all of them.** A URL-span skip was added to `_ABSOLUTE`
    when the owner found `https://host/etc/x.conf` yielding two references; the
    same line through `_PATH` was left alone, and `_PATH`'s character class
    carries `@` while its left guard does not carry `:` — so
    `https://bob:pa55w0rd@git.example/repo.md` yielded the URL *and*
    `pa55w0rd@git.example/repo.md`, a reference that is not a path, is reported
    as a file the target is missing, and **carries the credential in a form
    `redact` cannot see**: there is no scheme for the userinfo rule to anchor on
    and the dots and slashes break the long-opaque run. Redaction is not the fix
    for that and could not be; not extracting it is.
    """
    start, end = span
    return any(start < other_end and other_start < end for other_start, other_end in claimed)


def _bare_tokens(line: str, claimed: list[tuple[int, int]]) -> list[str]:
    """`_PATH`'s tokens, minus the three shapes that are not references.

    Split out of `_references_on_line` so that function reads as the four
    patterns it runs rather than as their filters, and because this is where
    every precision correction the owner has found has landed.
    """
    specifier = _IMPORT.search(line) is not None
    tokens: list[str] = []
    for match in _PATH.finditer(line):
        if match.group("suffix").lower() not in _REFERENCE_SUFFIXES:
            continue
        token = match.group("path")
        # Inside a URL, a Markdown target or a foreign-rooted path: that pattern
        # owns the reference, and a second one drawn from the same characters is
        # a fact about this function rather than about the line.
        if _overlaps(match.span("path"), claimed):
            continue
        # **A token followed by `(` is a call, not a path.** `response.json()`
        # matched because `.json` is a real suffix, and the owner found it in a
        # sample from a live target. The same shape covers `loader.yaml()`,
        # `cfg.toml()` and anything else whose attribute happens to be spelled
        # like an extension.
        if line[match.end("path") : match.end("path") + 1] == "(":
            continue
        # **An import specifier that is not relative is a package, not a missing
        # file.** `from "@modelcontextprotocol/sdk/types.js"` resolves out of
        # `node_modules`, which is excluded from the walk by name
        # (`STACK.md` §5) — so reporting it as a path the target does not
        # contain is reporting dependency resolution as a hole in the artifact,
        # and FR-0.3 puts dependency behaviour out of scope by default.
        #
        # A *relative* specifier is still a reference, and must be: `./local.ts`
        # in an import is exactly the progressive-load shape the closure is for.
        if specifier and not token.startswith((".", "/")):
            continue
        tokens.append(token)
    return tokens


def _references_on_line(from_path: str, number: int, line: str) -> list[_Reference]:
    """Every reference on one line, in the order the line gives them.

    Order inside a line is the match order of the patterns rather than the
    textual order, which is deliberate: the output is sorted before any id is
    assigned, so this order never reaches an artifact, and sorting here as well
    would be a second ordering rule to keep in agreement with the first.

    **The order the patterns run in is not arbitrary.** A URL, a Markdown target
    and a foreign-rooted path each claim their span first; the two bare-token
    patterns then skip anything already claimed. Every one of the owner's
    double-extraction findings is this ordering being absent for one pattern —
    so it is one list that every later pattern consults, rather than a skip
    added to whichever pattern the last example happened to involve.
    """
    load = LOAD_CONDITIONAL if _CONDITIONAL.search(line) else LOAD_DIRECT
    found: list[_Reference] = []
    claimed: list[tuple[int, int]] = []

    for match in _URL.finditer(line):
        claimed.append(match.span())
        found.append(
            _Reference(from_path=from_path, line=number, raw=match.group(0), load=LOAD_FETCH)
        )

    # A Markdown target needs no suffix, so it is a reference `_PATH` cannot see
    # — and its span is claimed whether or not it becomes one, because a target
    # this function declines to follow is still not available for re-reading as
    # a bare token.
    for match in _MD_TARGET.finditer(line):
        target = match.group("target")
        claimed.append(match.span("target"))
        if _URL.match(target) or target.startswith("#"):
            continue
        found.append(_Reference(from_path=from_path, line=number, raw=target, load=load))

    # `$HOME/...`, `%APPDATA%\...`, `C:\...`. Claimed before the bare tokens for
    # the reason the class exists: `_PATH` matched the last segment of a Windows
    # path and the artifact then said the target was missing a file by that name.
    #
    # **Claimed whether or not it is reported.** A variable this tool cannot
    # resolve is a path built inside the target rather than a read outside it, so
    # it earns no record — but its characters are still not a reference for some
    # other pattern to find, which is what `${baseUrl}/api/games` and
    # `$BOARD_TMP/blank.json` each cost before the claim moved above the test.
    for match in _FOREIGN.finditer(line):
        if _overlaps(match.span("path"), claimed):
            continue
        claimed.append(match.span("path"))
        variable = match.group("posix") or match.group("windows")
        if variable is not None and variable.lower() not in _ROOTING_VARIABLES:
            continue
        found.append(
            _Reference(from_path=from_path, line=number, raw=match.group("path"), load=load)
        )

    for match in _ABSOLUTE.finditer(line):
        if _overlaps(match.span("path"), claimed):
            continue
        found.append(
            _Reference(from_path=from_path, line=number, raw=match.group("path"), load=load)
        )

    found += [
        _Reference(from_path=from_path, line=number, raw=token, load=load)
        for token in _bare_tokens(line, claimed)
    ]
    return found


def _changed_reason(entry: FileEntry, actual: str) -> str:
    """A5's reason: what happened first, then both digests.

    **The digests are redacted out of `match_excerpt`, and that is G-3 working
    rather than a defect.** `ledger._LONG_OPAQUE` replaces any unbroken run of
    32 or more credential-shaped characters, and a 64-character hex digest is
    one. Over-redaction costs a reader some context in one excerpt; the
    alternative is either weakening a credential rule or shortening a digest to
    slip under its floor, and tuning a safety rule to make an excerpt prettier
    is the move this project exists to refuse.

    So the sentence is ordered for the redacted reading: what happened, which
    file, and what it invalidates come first, and the digests last. The full
    pair survives in `closure.json`, which is not an excerpt, and in the
    `window_sha256` input — `ledger.py` hashes the window unredacted, so the
    record's id is keyed on the real digests either way.
    """
    return (
        f"content changed between the inventory read and this one, so the window "
        f"digests and line numbers any other source reported for {entry.path} "
        f"describe bytes this review did not see. The inventory recorded "
        f"{entry.sha256}; the closure read {actual}."
    )


def _derived_gaps(members: tuple[Member, ...]) -> list[str]:
    """`BRIEF_M5.md` E1: a member in a language with no coverage, named.

    Two lines rather than one, because the two states have different remedies: a
    code language this tool reads no rules for is a tool gap, and an extension
    naming no language at all is a file whose kind nobody has decided.

    The honest half of FR-3.8 is that this names the members rather than the
    languages. "no coverage for: ruby" tells a reviewer a gap exists; the paths
    tell them where to look.
    """
    lines: list[str] = []
    for label, why, paths in (
        (
            "a code language no rule set reads",
            "structural rules are Python only, and the catalog's code patterns "
            "declare their own languages",
            sorted(
                member.path
                for member in members
                for name in (language_of(member.path),)
                if name is not None and name not in NOT_CODE_LANGUAGES and name != "python"
            ),
        ),
        (
            "an extension naming no language this tool knows",
            "so no rule set claims it and nothing decided whether it is code",
            sorted(
                member.path
                for member in members
                if language_of(member.path) is None and member.kind != KIND_BINARY
            ),
        ),
    ):
        if not paths:
            continue
        shown = ", ".join(paths[:GAP_LIST_LIMIT])
        if len(paths) > GAP_LIST_LIMIT:
            shown += f", and {len(paths) - GAP_LIST_LIMIT} more — the full list is members[]"
        lines.append(f"closure: members in {label} — {why}: {shown}")
    return lines


@dataclass(frozen=True, order=True)
class _Record:
    """One ledger record before it has an id.

    A dataclass rather than a tuple, and the reason is a bug it had: with a
    tuple the line number was unpacked from a string in one loop and used as an
    integer in another, in one function scope, which `mypy --strict` caught and
    a reader would not have. Field order is the sort order, which is why `line`
    is first — records inside one file are ordered by line, then rule, before
    any id is assigned.
    """

    line: int
    rule_id: str
    reference: str
    reason: str
    window_spec: str


def _pending_records(
    unresolved: tuple[Unresolved, ...],
    changed: list[tuple[FileEntry, str]],
    escaping: tuple[FileEntry, ...],
    roots: frozenset[str],
    read_files: frozenset[str],
) -> dict[str, list[_Record]]:
    """Every record this source will emit, grouped by the file it is anchored in.

    **Two shapes, and which one a reference gets is the ledger contract**
    (`_PER_INSTANCE_KINDS`, owner decision 2026-10-08). Evidence of loading gets
    its own record, and D-6 holds there: one per (reference, referring line), so
    two references on one line stay two. A citation in prose joins one record per
    referring file.

    D-6 is not weakened by the grouping, and the distinction is worth stating:
    D-6 says two *questions* earn two answers, and a document naming twelve paths
    it does not load is asking one question twelve times. The grouped record's
    `question` says so, and every path is in it.
    """
    pending: dict[str, list[_Record]] = {}
    # Citations that join their file's grouped record, by referring file. A set,
    # because one document naming one path on five lines asks one question.
    citations: dict[str, set[str]] = {}

    for item in unresolved:
        for origin in item.referenced_from:
            from_path, _, raw_number = origin.rpartition(":")
            # **A file nobody read has no citations to group.** The one reference
            # that reaches here from an unread file is a declared entry point the
            # target does not contain — `--entry nowhere.md` — and calling that
            # "a citation in prose" would be false twice over: there is no prose,
            # and the caller named it as the thing the artifact loads. It is the
            # strongest evidence of loading this source can record, so it keeps
            # its own record.
            #
            # This case does not arise in any of the four targets the contract was
            # measured against, none of which used `--entry`, so it neither
            # explains nor contradicts those numbers.
            grouped_here = from_path in read_files and not _is_per_instance(
                item.rule_id, _referrer_kind(from_path, roots)
            )
            if grouped_here:
                citations.setdefault(from_path, set()).add(item.reference)
                continue
            pending.setdefault(from_path, []).append(
                _Record(
                    line=int(raw_number),
                    rule_id=item.rule_id,
                    reference=item.reference,
                    reason=item.reason,
                    window_spec=WINDOW_SPEC,
                )
            )

    for from_path in sorted(citations):
        references = sorted(citations[from_path])
        shown = ", ".join(references[:GAP_LIST_LIMIT])
        if len(references) > GAP_LIST_LIMIT:
            shown += f", and {len(references) - GAP_LIST_LIMIT} more"
        pending.setdefault(from_path, []).append(
            _Record(
                # Line 0: a grouped record is about the file, not a line in it.
                line=0,
                rule_id=RULE_CITATIONS,
                # The window is the *set*, joined — see `CITATION_SET_SPEC`. It
                # is what FR-4.6 keys the verification to, so adding a citation
                # expires it and editing unrelated prose does not.
                reference="\n".join(references),
                reason=(
                    f"{len(references)} path(s) named here resolve to nothing in the "
                    f"target: {shown}. Grouped because a document citing paths it does "
                    "not load is the normal case; the full read FR-3.15 requires of "
                    "prose in the closure is what covers them individually"
                ),
                window_spec=CITATION_SET_SPEC,
            )
        )

    for entry, actual in changed:
        # Line 0: there is no line. A content mismatch is a fact about the whole
        # file, and `_record_text` reads the zero as "nothing to anchor on"
        # rather than as line one, which would quote a line at random.
        pending.setdefault(entry.path, []).append(
            _Record(
                line=0,
                rule_id=RULE_CHANGED,
                reference=entry.path,
                reason=_changed_reason(entry, actual),
                window_spec=CLOSURE_DIGEST_SPEC,
            )
        )

    for entry in escaping:
        # Line 0 for the same reason, and more plainly: a symlink has no lines at
        # all. The span is the link's own text (`LINK_TARGET_SPEC`), never a
        # resolved path.
        #
        # **Every escaping link, whether or not the closure reaches it.** The
        # rest of this source reports on members — things a root pulls in — and
        # scoping this to them would have left the gap exactly where it already
        # was: a link nothing references is in `unreachable`, which is a
        # coverage-gap line and not a ledger record, so under P4 it would still
        # have no exit. The first place to hide something from a closure-based
        # review is outside the closure, and an escaping link there is the case
        # `STACK.md` §5 is actually about.
        target = entry.symlink_target or ""
        pending.setdefault(entry.path, []).append(
            _Record(
                line=0,
                rule_id=RULE_ESCAPING_LINK,
                reference=target,
                reason=(
                    f"this symlink's text is {target!r}, which leaves the target root. "
                    "The destination may lead back inside: the text is answered wherever "
                    "it can be, since confirming it would mean touching a path outside the "
                    "tree, so a link through an outside component is reported whether or "
                    "not the kernel ends up elsewhere (STACK.md §5). Its content was not "
                    "read, and neither was anything it would pull in — the content never "
                    "is, whatever the destination turns out to be. The text is the link's "
                    "own, as readlink gives it — never a "
                    "resolved path, which would be absolute and name the reviewer's machine"
                ),
                window_spec=LINK_TARGET_SPEC,
            )
        )
    return pending


def _record_text(record: _Record, lines: list[str]) -> tuple[str, str]:
    """The window text and the excerpt source for one record.

    Both at once, because they must agree: an excerpt quoting a line the window
    does not cover sends a reviewer to the wrong place, and the two were
    computed by two copies of the same three-branch decision until this returned
    a pair.
    """
    if record.window_spec == CITATION_SET_SPEC:
        # `citation-set`: the window is the sorted set of cited paths, the
        # excerpt is the count and a sample. Keyed on the set so FR-4.6 expires
        # the verification when a citation is added and not when unrelated prose
        # in the same file changes.
        return record.reference, record.reason
    if record.window_spec == CLOSURE_DIGEST_SPEC:
        # `digest-pair`: the two digests and nothing else. There is no line to
        # anchor on, and the file's own bytes are what the finding is about —
        # windowing them would identify the content whose provenance is in
        # question.
        return record.reason, record.reason
    if record.window_spec == LINK_TARGET_SPEC:
        # `link-target`: the link's own text is the window, so re-pointing the
        # link expires the verification and nothing else does. The excerpt is the
        # reason, which quotes that text — a bare target would read as a path in
        # the target rather than as what a link points at.
        return record.reference, record.reason
    if 1 <= record.line <= len(lines):
        return window(lines, record.line - 1), lines[record.line - 1]
    # A reference whose referring file has no lines this run read: a root the
    # target does not contain. The reference is the only text there is.
    return record.reference, record.reference


def _unreachable_gap(unreachable: tuple[str, ...]) -> list[str]:
    """FR-3.8 for the files outside the closure.

    A closure computed from declared entry points is the right answer to
    FR-1.2's question and leaves a second one open: what about the rest of the
    tree? Answering it with silence is the failure this project exists to
    notice, so the count and the first few paths are stated and the full list is
    in `unreachable`.

    The line does not call them dead. A file no entry point reaches is either
    loaded by a mechanism this tool did not see, or not loaded at all, and
    deciding which is reading rather than matching.
    """
    if not unreachable:
        return []
    shown = ", ".join(unreachable[:GAP_LIST_LIMIT])
    if len(unreachable) > GAP_LIST_LIMIT:
        shown += f", and {len(unreachable) - GAP_LIST_LIMIT} more — the full list is unreachable[]"
    return [
        f"closure: {len(unreachable)} inventoried file(s) are reached by no declared "
        f"entry point and are therefore outside the closure: {shown}. Each is either "
        "loaded by a mechanism this tool did not see or not loaded at all; which one "
        "is a question for the reader (P9)"
    ]


def _hits(
    unresolved: tuple[Unresolved, ...],
    changed: list[tuple[FileEntry, str]],
    escaping: tuple[FileEntry, ...],
    lines_by_path: dict[str, list[str]],
    roots: frozenset[str],
) -> list[Hit]:
    """The block this source contributes to `hits.jsonl` (§6 Q1).

    **Anchored on the referring line, not on the member.** A member that could
    not be resolved has no content to window, and the text a reviewer has to
    read is the line that pulls it in — so `file` and `line` name the referring
    file, the excerpt is that line redacted, and the window is `lines-20` around
    it. FR-4.6 then expires the verification when the line that names the member
    changes, which is exactly the right trigger.

    `lines-20` rather than a name of its own: C-2 keeps differently *shaped*
    spans from being compared, and this is `lines-20`'s shape anchored on a line
    in a file, as a pattern record's is. `decl-20` exists because FR-4.1 says a
    surface is traced rather than windowed, so a surface verification is not a
    judgment of its span; a closure verification *is* a judgment of this one.

    A content mismatch is the exception and carries `digest-pair`, because its
    span is not lines at all — there is no line to anchor on, and quoting the
    file would be quoting the bytes whose provenance is the finding.

    A grouped citation record is the other exception and carries `citation-set`:
    one record per referring file, windowed on the set of paths it cites. See
    `_PER_INSTANCE_KINDS` for which references group and why.
    """
    pending = _pending_records(unresolved, changed, escaping, roots, frozenset(lines_by_path))
    hits: list[Hit] = []
    for from_path in sorted(pending):
        records = sorted(pending[from_path])
        lines = lines_by_path.get(from_path, [])
        # One window per (line, spec), shared by every record on it — the same
        # memoisation `sweep.py` and `surfaces.py` carry, and for the same
        # reason: `ids.assign` hands a shared string to its own digest cache.
        texts: dict[tuple[int, str], tuple[str, str]] = {}
        matches: list[Match] = []
        for record in records:
            key = (record.line, record.window_spec)
            if key not in texts:
                texts[key] = _record_text(record, lines)
            matches.append(Match(rule_id=record.rule_id, line=record.line, window=texts[key][0]))

        for record, identifier in zip(records, assign(from_path, matches), strict=True):
            shown = texts[(record.line, record.window_spec)][1]
            hits.append(
                Hit(
                    id=identifier,
                    file=from_path,
                    line=record.line,
                    layer=CLOSURE_LAYER,
                    source="closure",
                    rule_id=record.rule_id,
                    precision=_PRECISIONS[record.rule_id],
                    question=" ".join(_QUESTIONS[record.rule_id].split()),
                    # Redacted (G-3), like every other source's excerpt: a URL
                    # with userinfo in it is a credential written down.
                    match_excerpt=excerpt(shown, 0, len(shown)),
                    status="unresolved",
                    catalog_version=CLOSURE_RULES_VERSION,
                    window_spec=record.window_spec,
                )
            )
    return hits


# Filenames a client loads because of what they are called, with the reason it
# loads them. **This is the closure's notion of a declared entry point, and it
# is deliberately a short list of things an agent host actually reads**, not a
# guess at what might be important.
#
# `recon._entrypoints` is not reused and `recon` is not imported. It answers a
# different question — declared metadata, and it says in its own docstring that
# "walking imports to find what is reachable" is not its work — and it is a peer
# (P11). What is shared with it is the *source of truth*: both read the two
# manifests by name, and both take the paths from the walk rather than from
# `glob`, which follows a symlinked directory.
_ROOT_BASENAMES = {
    # The archetype this tool is named for. A skill's whole behaviour is its
    # prose, and the host loads it on activation without being told to.
    "SKILL.md": "a skill, loaded by its host on activation",
    # An MCP client configuration: the host starts what this names before any
    # tool is called.
    ".mcp.json": "an MCP client configuration, read at client start",
    "mcp.json": "an MCP client configuration, read at client start",
    # A plugin manifest, and the hook bindings a plugin ships.
    "plugin.json": "a plugin manifest, read when the plugin is installed",
    "hooks.json": "hook bindings, read by the client that loads them",
    # A client's own configuration, which is where hooks are actually bound.
    "settings.json": "client configuration, read at session start",
    # Instruction files an agent host loads automatically. **Included after
    # measuring both ways**, and the reason is P8 rather than convenience: these
    # reach the context window on every request, which is the strongest form of
    # "the host loads this without being told to" in the list. Leaving them out
    # would make the closure of an agent-instruction repository empty.
    "CLAUDE.md": "an agent instruction file, loaded into context automatically",
    "AGENTS.md": "an agent instruction file, loaded into context automatically",
    "AGENT.md": "an agent instruction file, loaded into context automatically",
}

_MANIFESTS = ("package.json", "pyproject.toml")


def _module_candidates(target: str) -> list[str]:
    """Paths a `[project.scripts]` target could live at.

    `secrev = "secrev.cli:main"` names a module, not a file. Both layouts the
    packaging ecosystem uses are tried — `src/` and flat — and whichever one the
    inventory holds is the root. Neither is guessed at: a candidate that is not
    in the inventory is simply not a root, and the entry point then shows up as
    `recon.json`'s business rather than as a closure member.
    """
    module = target.split(":", 1)[0].strip().strip("'\"")
    if not module:
        return []
    relative = module.replace(".", "/")
    return [
        f"src/{relative}.py",
        f"{relative}.py",
        f"src/{relative}/__init__.py",
        f"{relative}/__init__.py",
    ]


def _manifest_roots(root: Path, path: str, inventory: dict[str, FileEntry]) -> list[Root]:
    """Entry points a manifest declares, resolved to files in the inventory.

    A manifest that cannot be parsed contributes no roots and is not an error
    here: `recon` already reports an unparsable manifest and `cli._incomplete`
    already makes the run exit 2 for it, so raising again would report one fact
    twice and from the source least able to explain it.
    """
    base = path.rsplit("/", 1)[0] + "/" if "/" in path else ""
    try:
        raw = (root / inventory[path].os_path).read_bytes().decode("utf-8", errors="replace")
        document = json.loads(raw) if path.endswith(".json") else tomllib.loads(raw)
    except (OSError, ValueError, tomllib.TOMLDecodeError):
        return []
    if not isinstance(document, dict):
        return []

    found: list[Root] = []
    if path.endswith("package.json"):
        binaries = document.get("bin")
        targets = (
            list(binaries.values())
            if isinstance(binaries, dict)
            else [binaries]
            if isinstance(binaries, str)
            else []
        )
        for item in targets:
            if not isinstance(item, str):
                continue
            resolved = _lexical_join(path, item)
            if resolved is not None and resolved in inventory:
                found.append(Root(path=resolved, reason=f"a `bin` entry in {path}"))
        return found

    project = document.get("project")
    scripts = project.get("scripts") if isinstance(project, dict) else None
    if not isinstance(scripts, dict):
        return []
    for item in scripts.values():
        if not isinstance(item, str):
            continue
        for candidate in _module_candidates(item):
            joined = f"{base}{candidate}"
            if joined in inventory:
                found.append(Root(path=joined, reason=f"a `[project.scripts]` entry in {path}"))
                break
    return found


def _detect_roots(inventory: dict[str, FileEntry], root: Path) -> tuple[Root, ...]:
    """Every entry point the target declares, sorted, each with its reason.

    Sorted and de-duplicated on the path, so two manifests naming one file give
    one root. The reason kept is the first in sorted order, which makes the
    artifact a pure function of the tree rather than of the walk (NFR-3).
    """
    reasons: dict[str, str] = {}
    for path in sorted(inventory):
        basename = path.rsplit("/", 1)[-1]
        reason = _ROOT_BASENAMES.get(basename)
        if reason is not None:
            reasons.setdefault(path, reason)
        if basename in _MANIFESTS:
            for item in _manifest_roots(root, path, inventory):
                reasons.setdefault(item.path, item.reason)
    return tuple(Root(path=path, reason=reasons[path]) for path in sorted(reasons))


def _roots(
    inventory: dict[str, FileEntry], root: Path, entries: list[str] | None
) -> tuple[tuple[Root, ...], bool]:
    """The roots, and whether the caller named them.

    `None` means **the entry points the target declares**, found by
    `_detect_roots`. It does not mean every file: FR-1.2 defines the closure as
    "the entry file plus every file it references", and a run whose roots are
    the whole inventory has computed the tree rather than a closure.

    *That was this function for two commits, and the owner measured what it
    cost.* `secrev closure .` over this repository produced 1,171 records, 1,036
    of them `closure.missing_reference` — because with every readable file a
    root, every filename mentioned anywhere in any document became a reference
    to resolve. The defect is not the precision of the resolution; it is that
    nothing was a closure. A reviewer reading 1,036 lines to find the four that
    matter reads none of them, and that is H-1's habit arriving as volume.

    An intermediate version filtered to readable text, which was worse in a
    different way and is recorded in `.claude/TASKS_M5.md`: an unreferenced
    oversized file then appeared nowhere in the artifact at all. That property
    is kept here by `Closure.unreachable` rather than by making everything a
    root — a file no entry point reaches is a *statement*, and the honest place
    for it is its own list.
    """
    if entries is None:
        detected = _detect_roots(inventory, root)
        if not detected:
            raise ValueError(
                "no entry point found in the target, so there is nothing to compute a "
                "closure from. The entry points this looks for are "
                f"{', '.join(sorted(_ROOT_BASENAMES))}, a `bin` in package.json, and "
                "`[project.scripts]` in pyproject.toml. Name one with --entry; "
                "reviewing every file as its own entry point would compute the tree "
                "rather than the closure (FR-1.2)"
            )
        return detected, False
    given = {normalise_path(name) for name in entries}
    # A usage error rather than a finding, and the difference is who made the
    # mistake. An entry the *target* does not contain is a hole in the artifact
    # and becomes an unresolved member. An entry pointing outside the target is
    # a hole in the invocation: the caller asked this tool to begin its review
    # somewhere it refuses to read (G-4, P9), and answering with a review of
    # what remained would be a partial answer reported as a whole one.
    #
    # `_lexical_join("x", …)` rather than a second rule: the one definition of
    # "does this leave the root" is the one the references use, so a reference
    # and an entry cannot disagree about the same path.
    outside = sorted(
        name for name in given if name.startswith("/") or _lexical_join("x", name) is None
    )
    if outside:
        raise ValueError(
            f"--entry must name a path inside the target; these do not: {', '.join(outside)}"
        )
    return tuple(Root(path=name, reason="named with --entry") for name in sorted(given)), True


@dataclass
class _Graph:
    """What the traversal accumulates. Mutable, and local to one `closure` call.

    `origins` and `failures` hold sets because one line naming one reference
    twice is one edge, while two *different* references on one line stay two
    (D-6) — the de-duplication is per reference text, not per line.
    """

    origins: dict[str, set[str]]
    failures: dict[tuple[str, str, str, str], set[str]]
    # Every load label a member was sighted under, not the first one. See
    # `_load_of`: a first-sighting rule would make the label depend on which
    # root the walk started from, which is the property A2 asks the closure not
    # to have.
    load_kinds: dict[str, set[str]]
    lines_by_path: dict[str, list[str]]
    changed: list[tuple[FileEntry, str]]
    seen: set[str]

    def fail(self, reference: str, rule_id: str, reason: str, load: str, origin: str) -> None:
        """One unresolved reference, keyed on everything that describes it.

        `load` is part of the key rather than kept in a side table: the same
        token written once as a direct reference and once conditionally is two
        statements about how the artifact loads it, and a side table keyed on
        the token alone would silently keep whichever was seen first.
        """
        self.failures.setdefault((reference, rule_id, reason, load), set()).add(origin)


def _by_basename(inventory: dict[str, FileEntry]) -> dict[str, list[str]]:
    """Inventory paths grouped by filename, for the last resolution step."""
    grouped: dict[str, list[str]] = {}
    for path in inventory:
        grouped.setdefault(path.rsplit("/", 1)[-1], []).append(path)
    return {name: sorted(paths) for name, paths in grouped.items()}


def _resolve(
    from_path: str,
    reference: _Reference,
    inventory: dict[str, FileEntry],
    by_basename: dict[str, list[str]],
) -> tuple[str | None, str, str]:
    """A reference as either a member path, or the rule and reason it is not one.

    **Three resolution conventions, tried in order, because three exist.** The
    first version tried only the first and the result was unusable: run against
    this repository it produced 3,692 records, 3,692 of which were documents
    citing each other by name — `STACK.md` alone 415 times, because a mention
    inside `src/secrev/` resolved to `src/secrev/STACK.md`. CLAUDE.md's own
    sentence applies: a signal that is always on is H-1's habit in a new place,
    and a reviewer who has to read 3,692 lines to find four reads none of them.

      1. **Relative to the referring file's directory.** What a relative
         reference means, and what progressive disclosure usually writes: a
         skill naming `reference.md` means the one beside it.
      2. **Relative to the target root.** What documentation writes:
         `scripts/check.sh`, `src/secrev/closure.py`. Resolving this is not a
         convenience — without it every root-relative citation in an artifact's
         own documentation is reported as a reference to nothing.
      3. **By filename, when the reference names no directory.** What a
         sentence means by "see STACK.md". Only when exactly one file in the
         target carries that name; several is its own finding, because which
         one is loaded then depends on the loader's working directory and the
         line does not say.

    Each step can only *add* members, so none of them can hide one. What they
    cost is a mis-resolution — a reference reported as a member of the target
    when the artifact meant something else — and the cost of that is a file a
    reviewer reads unnecessarily, against a miss, which is a file nobody reads.
    P4 and P6 decide the direction.

    The ways to fail are kept apart, for the reason `recon`'s four "present but
    not read" fields are kept apart: a resource somewhere else, a path above the
    root, a name matching several files, and a path that is simply not there are
    four different problems with four different remedies, and folding them would
    send a reviewer to check the wrong thing.
    """
    if reference.load == LOAD_FETCH:
        scheme = reference.raw.split(":", 1)[0].lower()
        return (
            None,
            RULE_REMOTE,
            f"names a {scheme} resource; nothing here fetches it "
            "(STACK.md §2.1 forbids runtime network calls)",
        )

    # The escape test comes first and uses the referring directory, because a
    # reference climbing out of the tree is a question about *this* file's
    # neighbourhood (P9) — testing it root-relative would silently turn
    # `../../../etc/x.conf` into a path that simply does not exist.
    relative = _lexical_join(from_path, reference.raw)
    if relative is None:
        return None, RULE_ESCAPING, "resolves outside the target root and was not read (P9)"
    if relative in inventory:
        return relative, "", ""

    root_relative = _lexical_join("", reference.raw)
    if root_relative is not None and root_relative in inventory:
        return root_relative, "", ""

    source = _esm_source(reference.raw, relative, root_relative, inventory)
    if source is not None:
        return source, "", ""

    return _by_name(reference.raw, by_basename)


def _by_name(reference: str, by_basename: dict[str, list[str]]) -> tuple[str | None, str, str]:
    """`_resolve`'s third convention, split out so neither function has seven
    exits — which `ruff`'s PLR0911 is right about: a resolver with seven ways
    out is one a reader has to trace rather than read.

    It owns the "names a directory, so there is nothing to look up by name" case
    too, for the same reason: that was a seventh exit in `_resolve` and it is the
    same decision as finding no match here.
    """
    if "/" in reference:
        return None, RULE_MISSING, "no file at that path in the target"
    matches = by_basename.get(reference, [])
    if len(matches) == 1:
        return matches[0], "", ""
    if not matches:
        return None, RULE_MISSING, "no file at that path in the target"
    shown = ", ".join(matches[:GAP_LIST_LIMIT])
    if len(matches) > GAP_LIST_LIMIT:
        shown += f", and {len(matches) - GAP_LIST_LIMIT} more"
    return (
        None,
        RULE_AMBIGUOUS,
        f"names {len(matches)} files in the target and the line does not say which: {shown}",
    )


def _traverse(root: Path, roots: tuple[str, ...], inventory: dict[str, FileEntry]) -> _Graph:
    """Breadth-first from the roots, following references, terminating on cycles.

    The traversal order does not reach the output — every list in `Closure` is
    sorted before it is returned — so this is free to be the simple thing. What
    it must do is terminate, and `seen` is the whole of that.
    """
    graph = _Graph(origins={}, failures={}, load_kinds={}, lines_by_path={}, changed=[], seen=set())
    # Computed once for the whole traversal. Per file it would be a pass over
    # the inventory per reference, which on a real target is the difference
    # between one walk and thousands.
    by_basename = _by_basename(inventory)
    pending = sorted(roots)
    for path in pending:
        # A root the caller named and the target does not contain. Not an
        # error: a review of an artifact whose declared entry file is missing is
        # a review with a hole in it, and the hole is the finding.
        if path not in inventory:
            graph.fail(
                path,
                RULE_MISSING,
                "given as an entry point and not present in the target",
                LOAD_DIRECT,
                f"{path}:0",
            )

    while pending:
        path = pending.pop(0)
        if path in graph.seen:
            # The cycle terminates here, and this is the whole of it: a skill
            # that references a file that references the skill is how
            # progressive disclosure is written, not an exotic case.
            continue
        graph.seen.add(path)
        entry = inventory.get(path)
        if entry is None or not _is_readable_text(entry):
            continue
        pending.extend(sorted(_read_one(root, entry, inventory, by_basename, graph)))
    return graph


def _read_one(
    root: Path,
    entry: FileEntry,
    inventory: dict[str, FileEntry],
    by_basename: dict[str, list[str]],
    graph: _Graph,
) -> set[str]:
    """Read one member, verify it, and return the members it reaches."""
    # `os_path`, never `path`: the record is NFC and the filesystem may not be,
    # and on ext4 an NFD filename does not exist under its NFC spelling.
    raw = (root / entry.os_path).read_bytes()

    # A5: the bytes are verified against the digest `inventory` recorded for the
    # same path. A mismatch means the file changed under the review, and the
    # record goes to `hits.jsonl` rather than to stderr — the ledger is the only
    # mechanism here that makes passing over it impossible.
    #
    # The references are still read, from the bytes just verified as
    # *different*. Skipping them would let a changed file hide its own closure,
    # which is the evasion this check exists to notice.
    actual = content_sha256(raw)
    if entry.sha256 is not None and actual != entry.sha256:
        graph.changed.append((entry, actual))

    lines = split_lines(raw.decode("utf-8", errors="replace"))
    graph.lines_by_path[entry.path] = lines

    frontier: set[str] = set()
    # A lockfile is a member and is not a referrer: its content is resolved
    # dependency metadata, which FR-0.3 puts out of scope by default. See
    # `_LOCKFILES` for the measurement that forced this.
    if entry.path.rsplit("/", 1)[-1] in _LOCKFILES:
        return frontier
    for number, line in enumerate(lines, start=1):
        for reference in _references_on_line(entry.path, number, line):
            origin = f"{entry.path}:{number}"
            target, rule_id, reason = _resolve(entry.path, reference, inventory, by_basename)
            if target is None:
                graph.fail(reference.raw, rule_id, reason, reference.load, origin)
                continue
            graph.origins.setdefault(target, set()).add(origin)
            graph.load_kinds.setdefault(target, set()).add(reference.load)
            frontier.add(target)
    return frontier


def closure(
    root: Path,
    entries: list[str] | None = None,
    excluded: frozenset[str] | None = None,
    max_bytes: int | None = None,
) -> Closure:
    """The reachable artifact set under `root`, in a deterministic order.

    `entries` names the roots. `None` means **the entry points the target
    declares** — `_detect_roots` — and a target declaring none is exit 2 asking
    for `--entry`, because the alternative is to treat every file as its own
    entry point, which computes the tree rather than the closure (FR-1.2: "the
    entry file plus every file it references").

    `closure.json` records which of the two it was, and each root's reason, so a
    reviewer can tell a review of the artifact from a review of one path through
    it.

    A given root that is not in the inventory is itself an unresolved member. A
    root that exists and cannot be read is a member whose references were not
    followed, and the coverage gap says so. An inventoried file no root reaches
    is in `unreachable` — not a member, and not silent.

    `excluded` and `max_bytes` are threaded to `inventory.walk` (M3.5 A2). A
    consumer of the walk must skip exactly what the others skip, or an override
    would change scope for one and not the others.
    """
    inventory = {entry.path: entry for entry in walk(root, excluded, max_bytes)}
    roots, roots_given = _roots(inventory, root, entries)
    graph = _traverse(root, tuple(item.path for item in roots), inventory)

    members = tuple(
        sorted(
            Member(
                path=path,
                kind=_kind(inventory[path]),
                load=_load_of(graph.load_kinds.get(path)),
                size=inventory[path].size,
                sha256=inventory[path].sha256,
                referenced_from=tuple(sorted(graph.origins.get(path, set()))),
            )
            for path in sorted(graph.seen | set(graph.origins))
            if path in inventory
        )
    )
    unresolved = tuple(
        sorted(
            Unresolved(
                reference=reference,
                load=load,
                rule_id=rule_id,
                reason=reason,
                referenced_from=tuple(sorted(found)),
            )
            for (reference, rule_id, reason, load), found in graph.failures.items()
        )
    )
    # The prose inventory (§6 Q4), from the *same* `is_prose` the instruction
    # pack's applicability comes from. Two definitions would mean the inventory
    # lists files the pack never ran on, or the reverse — and nothing would
    # report the discrepancy (A7).
    prose = tuple(
        ProseMember(
            path=member.path,
            # `None` when the file was not read, which is what `lines_by_path`
            # missing it means. Never 0, which would say it is empty.
            lines=(
                len(graph.lines_by_path[member.path])
                if member.path in graph.lines_by_path
                else None
            ),
        )
        for member in members
        if is_prose(member.path)
    )
    reached = {member.path for member in members}
    unreachable = tuple(path for path in sorted(inventory) if path not in reached)
    # Every inventoried symlink that leaves the root, member or not (box E1).
    # `inventory` is already keyed in sorted order by `walk`, and this reads it
    # rather than the closure graph on purpose: see `_pending_records`.
    escaping = tuple(inventory[p] for p in sorted(inventory) if inventory[p].escapes_root)
    return Closure(
        roots=roots,
        roots_given=roots_given,
        members=members,
        unresolved=unresolved,
        unreachable=unreachable,
        prose=prose,
        hits=_hits(
            unresolved,
            graph.changed,
            escaping,
            graph.lines_by_path,
            frozenset(item.path for item in roots),
        ),
        coverage_gaps=(*_derived_gaps(members), *_unreachable_gap(unreachable), *_CLOSURE_GAPS),
    )


def to_json(result: Closure) -> str:
    """`closure.json`, byte-stable.

    Two-space indent and a trailing newline so a diff of the golden is readable;
    `sort_keys=False` because the key order is the contract rather than an
    accident of insertion — the same reasoning as `recon.to_json`, and the two
    artifacts are read side by side.

    **G-3 is applied here, at serialisation, and it was missing entirely until
    the owner found it.** A reference and a reason are text copied out of the
    target, so a URL carrying userinfo — `https://admin:hunter2@host/config` —
    reached this file verbatim while `hits.jsonl` redacted the same characters
    through `excerpt`. G-3 says no secrets in artifacts, and `closure.json` is an
    artifact; one source redacting and another not is the whole of the defect.

    **Serialisation is the only correct place for it.** Redacting at extraction
    would feed a masked string to `_lexical_join`, to the grouping key, and to
    `ids.assign`, so two different credentials in the same position would become
    one candidate — the opposite of what G-3 is for. The raw value stays
    everywhere identity is computed, exactly as `window_sha256` covers unredacted
    window text, and the mask appears only in what is written out.

    **Paths are deliberately not redacted**, and the limit is stated in
    `coverage_gaps` rather than left to be discovered: a path is the locator a
    reviewer follows, and `redact` would replace any 32-character run of
    credential-shaped characters — so a digest-named file would be masked into
    something nobody can open, which costs more than the case it would cover.
    """
    document = {
        "closure_version": CLOSURE_RULES_VERSION,
        "roots": {
            "given": result.roots_given,
            # Each root with its reason. A bare list would leave a reviewer
            # unable to tell "the caller asked about this path" from "the target
            # declares this entry point", which are different reviews.
            "paths": [{"path": item.path, "reason": item.reason} for item in result.roots],
        },
        "members": [
            {
                "path": member.path,
                "kind": member.kind,
                "load": member.load,
                "size": member.size,
                "sha256": member.sha256,
                "referenced_from": list(member.referenced_from),
            }
            for member in result.members
        ],
        "unresolved": [
            {
                # Both fields carry target text: the reference verbatim, and the
                # reason verbatim too where it lists the paths a grouped record
                # covers or the two digests of a changed member.
                "reference": redact(item.reference),
                "load": item.load,
                "rule_id": item.rule_id,
                "reason": redact(item.reason),
                "referenced_from": list(item.referenced_from),
            }
            for item in result.unresolved
        ],
        # §6 Q4. After `unresolved` and before the gaps, because it is a
        # statement about what *is* in the closure rather than about what is
        # missing from it.
        "prose": [{"path": item.path, "lines": item.lines} for item in result.prose],
        # Between the closure and its gaps, because that is what it is: the
        # complement of the closure inside the inventory.
        "unreachable": list(result.unreachable),
        "coverage_gaps": list(result.coverage_gaps),
    }
    return json.dumps(document, indent=2, ensure_ascii=False, sort_keys=False) + "\n"
