"""The reviewer's only route off the machine: a CONNECT proxy that allows one host.

Owner decision, 2026-12-30 (ruling 1). The reviewer used to run with
`--share-net`, which shares the network namespace and therefore **every abstract
Unix socket on the machine** — measured reachable from inside, and on a desktop
one of those can be X11 or XWayland, where a client can inject keystrokes into
the owner's session. `--tmpfs` and `--ro-bind` cannot touch an abstract socket,
because it has no name in any filesystem; only a separate network namespace can.

So the sandbox gets `--unshare-net` and this proxy is how the API is still
reached. It closes two gaps with one instrument:

  * the abstract sockets, because they belong to the namespace that is now
    unshared;
  * egress, because the only destination this proxy will connect to is the one
    named on its command line, and everything else is refused and recorded.

`pr_review.sh`'s comment claimed for a round that a proxy closes the socket cases
too. It does not: a **pathname** socket under a directory that is neither masked
nor absent is a file, and a file is reached through the mount namespace. That
half is closed by binding in only what the reviewer needs, not by this file.

**It opens the TLS, and checks every request** (owner ruling 1, 2026-12-31).
Allowing one host is not enough, because the route that was left open runs
*through* that host: anything making **Anthropic's servers** fetch a destination
the request names — the server tools (`web_fetch`, `web_search`,
`code_execution`), `mcp_servers`, a content block with `source.type: "url"`, the
Files and Batches endpoints. A script the reviewer runs can send its own request
with the reviewer's key and `https://attacker/?d=…` in a `web_fetch`, and the
server fetches it. A proxy that splices ciphertext sees none of that.

So the CONNECT is answered, the session is terminated here with a certificate the
hook built for this review alone, and the request is checked against an allowlist
before a byte of it is forwarded — method and path, headers, and the body's shape.
Then a **new, fully verified** TLS connection carries it upstream, one request per
connection, with the response relayed and never parsed.

**This paragraph named the wrong route for four commits**, as "a reviewer told to
put the diff in a message", which is not exfiltration at all: such a message lands
in the owner's own Anthropic account and no attacker can read it. Naming it that
way is what deferred the work to M8 — a channel only the owner can read needs no
mechanism. The description set the plan, and the description was wrong.

**And that argument was true for a reason nothing enforced** (round 1 of the owed
review, F2). "The owner's own account" is a property of the *key*, and `x-api-key`
is a measured header name, so a request under a key whose account the attacker owns
was forwarded — the message would land where the sender could read it. The key is
compared against the reviewer's own now, which is what makes the sentence above
true rather than merely plausible.

Most of what the allowlist is made of is **measured**, not read off the API
documentation: one `claude -p` through a proxy holding a throwaway leaf, with the
request's shape recorded and its content never. Documentation would give the set of
things the API *accepts*, which is the opposite of what an allowlist wants. The
sets that were *chosen* rather than measured say so where they are defined (F7).

**Every failure is a refusal.** A handshake that fails, a head that does not parse,
a body that is not JSON, an upstream that will not verify: each ends the request.
There is no path back to splicing unopened, because a proxy that falls back to
forwarding blind has checks that are advisory (H-1).

Two modes, because the sandbox has no route to a host TCP port once the network
namespace is unshared:

    serve   --socket PATH --allow HOST:PORT --log PATH --ready PATH
            [--leaf-cert PATH --leaf-key PATH]
            Runs on the host, outside the sandbox. Listens on a Unix socket,
            which is a file and therefore crosses into the sandbox through a
            bind mount rather than through the network. With a leaf it opens
            each session and checks the request; without one it splices, which
            is the state before ruling 1 and is kept only because the
            splicing path's own assertions still exercise it.

    forward --socket PATH --port N
            Runs inside the sandbox. Listens on 127.0.0.1:N — the sandbox's own
            loopback, measured usable under `--unshare-net` — and hands each
            connection to the Unix socket. `HTTPS_PROXY` points at it.

A read-only bind of the socket's directory still permits `connect()`, measured
both ways against a `--bind` control, so the directory holding it stays
read-only.
"""

from __future__ import annotations

import argparse
import contextlib
import hmac
import json
import os
import re
import socket
import ssl
import sys
import threading
from pathlib import Path

# A CONNECT request's head. Capped and deadlined because the peer is the thing
# being confined: an unbounded read here would let it hold the proxy open.
MAX_HEAD = 8192
HEAD_TIMEOUT = 15.0
CONNECT_TIMEOUT = 20.0
CHUNK = 65536

# Owner ruling 3, 2026-12-31: a thread per connection with no ceiling let the
# reviewer load the owner's machine during its own review. Past the limit a
# connection is refused and recorded rather than queued, so the number is what it
# says: queueing would make the ceiling a delay instead of a bound.
MAX_CONNECTIONS = 32
# The backlog is the same number for the same reason — `listen(16)` under a limit
# of 32 would make 16 the real ceiling while 32 was the one written down (H-1).
BACKLOG = MAX_CONNECTIONS
# A tunnel with no bytes either way is closed and recorded. A review's streaming
# response carries data continuously, so this fires on a stuck connection rather
# than a slow one; it is per-`recv`, not per-connection, so a long review is
# untouched.
IDLE_TIMEOUT = 300.0

# ---------------------------------------------------------------------------
# The request allowlist (owner ruling 1, 2026-12-31).
#
# **Most of this was read out of a measured run**, not out of the API
# documentation: one `claude -p` through a proxy holding a leaf signed by a
# throwaway CA, with the request's shape recorded and its content never. What the
# documentation would have given is the set of things the API *accepts*, which is
# the opposite of what an allowlist wants.
#
# **"Every value" was the wording until round 1 of the owed review (F7), and it was
# not true.** The run recorded `text` blocks only, no `source` anywhere, and twelve
# tools with no `type` — so `tool_use`, `tool_result`, `thinking`,
# `redacted_thinking`, `image`, `document`, both source types and `custom` were
# *chosen*, for a multi-turn review the single-turn probe never exercised. Each set
# below says which it is. The distinction is the whole point of the claim: a
# measured value is evidence, a chosen one is a judgment that a later run may
# refute, and calling the second the first is the defect this file exists to find.
# ---------------------------------------------------------------------------

# Method and path, exactly. Three remain once the non-essential traffic is switched
# off at the client; without that, two more appear and one of them carried 268 KB of
# event batches, which is why they are disabled at the source rather than listed
# here. The two GETs carry no body and no caller-chosen destination.
ALLOWED_ROUTES = frozenset(
    {
        ("POST", "/v1/messages"),
        ("GET", "/api/claude_code/settings"),
        ("GET", "/api/claude_code/policy_limits"),
    }
)
# The query string is checked apart from the path, so a path cannot be smuggled
# past the route check by hanging something on the end of it.
ALLOWED_QUERY = frozenset({"", "beta=true"})

# Top-level keys of a `/v1/messages` body, as measured.
ALLOWED_BODY_KEYS = frozenset(
    {
        "context_management",
        "diagnostics",
        "max_tokens",
        "messages",
        "metadata",
        "model",
        "output_config",
        "stream",
        "system",
        "thinking",
        "tools",
    }
)
# Refused whatever else is allowed, and named rather than merely absent from the
# set above: each makes Anthropic's servers reach a destination the request chose.
# The ruling says to refuse them "even if they appeared" in the measurement, which
# is the rule that survives the next client release adding one.
REFUSED_BODY_KEYS = frozenset({"mcp_servers", "container"})

# The keys whose meaning is "the server acts on your behalf" (F4). At the top level
# each is already decided — `tools` member by member, the other two refused — so
# these are the names `_misplaced_capability` refuses *anywhere else*, at any depth.
CAPABILITY_KEYS = frozenset({"tools", "mcp_servers", "container"})

# A tool with no `type` is a client-side tool whose results this client computes.
# Any other `type` is a server tool — `web_fetch`, `web_search`, `code_execution` —
# and a server tool is the channel. All twelve tools in the measured request had
# no `type` at all.
# MEASURED: None. INFERRED: "custom", which the API's own name for a non-server
# tool is, and which the probe's twelve tools would have carried had they declared
# one (F7).
ALLOWED_TOOL_TYPES = frozenset({None, "custom"})

# Content blocks, anywhere a content list appears. `image` and `document` are
# permitted only with an inline source, because `source.type: "url"` and `"file"`
# both make the server fetch something.
#
# MEASURED: "text" — the single-turn probe sent nothing else. INFERRED: the other
# five, which a review that actually uses a tool must send; a run that never called
# one could not show them (F7). They are in rather than out because a review that
# cannot answer is this gate failing closed on itself, and each one is a block the
# *client* composes from its own turn rather than a destination it names. The way to
# retire the guess is a multi-turn measurement, which is ledger item 52.
ALLOWED_BLOCK_TYPES = frozenset(
    {"text", "tool_use", "tool_result", "thinking", "redacted_thinking", "image", "document"}
)
# INFERRED, both: the probe carried no `source` at all. They are the two inline
# spellings — the point of the set is that `url` and `file` are not in it.
ALLOWED_SOURCE_TYPES = frozenset({"base64", "text"})

# `anthropic-beta`, as measured. A value not on this list is refused and recorded,
# which is the ruling's own wording: a beta can switch on a server-side feature, so
# it is added deliberately or not at all. **The cost is stated rather than hidden**
# — a client upgrade that ships a new beta makes the next review a no-verdict, with
# the unknown value named in the log, so the fix is one line here.
ALLOWED_BETAS = frozenset(
    {
        "advanced-tool-use-2025-11-20",
        "cache-diagnosis-2026-04-07",
        "claude-code-20250219",
        "context-management-2025-06-27",
        "cyber-verification-status-2026-10-26",
        "effort-2025-11-24",
        "interleaved-thinking-2025-05-14",
        "mid-conversation-system-clear-at-2026-08-21",
        "mid-conversation-tool-changes-2026-07-01",
        "per-turn-control-2026-07-01",
        "prompt-caching-scope-2026-01-05",
        "thinking-binding-controls-2026-08-01",
        "thinking-token-count-2026-05-13",
    }
)

# The measured bodies were 54 KB for a one-line prompt and 268 KB for a telemetry
# batch; a review's own body grows with the diff and the tool results. Eight MiB is
# a bound with room rather than a measurement of the largest review, and it is here
# so that a body cannot be used to hold the proxy's memory. A larger one is refused.
# **The header names a measured run sent**, over the three allowed routes — the
# union, 30 of them. Added under round 1 of the owed review, F2: the docstring said
# headers were "checked against an allowlist" while only duplicates,
# `Transfer-Encoding` and `anthropic-beta` were checked, so **any other header
# passed**. A false claim and the gap it described, in one place.
#
# `authorization` is deliberately absent although it is a way to authenticate to
# this API: nothing measured sends it, and a second credential channel is a second
# thing to pin. A client that starts using it gets a no-verdict naming it.
#
# `proxy-connection` is the one name here that was **not** measured, and it is the
# only one `_rewrite` strips, so allowing it widens nothing that reaches the
# upstream while refusing it would be a no-verdict over a header nobody receives.
# Marked rather than quietly included, which is F7's whole subject.
ALLOWED_HEADERS = frozenset({
    "accept", "accept-encoding", "anthropic-beta",
    "anthropic-client-capabilities", "anthropic-dangerous-direct-browser-access",
    "anthropic-version", "cache-control", "connection", "content-length",
    "content-type", "host", "pragma", "proxy-connection", "user-agent",
    "x-api-key", "x-app", "x-claude-1p-request-class",
    "x-claude-code-prompt-id", "x-claude-code-request-class",
    "x-claude-code-sandy-plover", "x-claude-code-session-id",
    "x-client-request-id", "x-stainless-arch", "x-stainless-lang",
    "x-stainless-os", "x-stainless-package-version", "x-stainless-retry-count",
    "x-stainless-runtime", "x-stainless-runtime-version", "x-stainless-timeout",
})  # fmt: skip

# The keys a message may hold (F4). **Not measured** — the probe recorded block
# types and tool types and never a message's own keys, so these are the two the
# Messages API requires and nothing more. Marked as inferred rather than written in
# beside the measured sets, because F7 is exactly the finding that this file called
# chosen values measured ones. A review that needs a third key gets a no-verdict
# naming it, which is the safe direction and the policy the betas already use.
ALLOWED_MESSAGE_KEYS = frozenset({"role", "content"})

# One refusal line's ceiling (F12). The reason names request-chosen text — a JSON
# key, a block type — so without a bound one request appended about 3 MB. Generous
# on purpose: a reason naming a dozen keys stays whole, and what this stops is a
# megabyte of them.
MAX_LOG_LINE = 2000

MAX_BODY = 8 * 1024 * 1024
# The head of the inner request, after the TLS is open. Larger than a CONNECT head
# because `anthropic-beta` alone is 300 bytes and there are 26 headers.
MAX_REQUEST_HEAD = 65536

# The key `_parse_head` records a duplicated header under. A colon cannot occur in
# a header name — `_parse_head` splits on the first one — so this can never
# collide with a name a request supplies.
_DUPLICATE = "duplicate:header"

# Any byte a parser downstream could read as structure: everything below 0x20
# except tab, which is legal inside a field value, plus DEL. CRLF never reaches
# this, because the head is split on it first — so a `\n` or `\r` matching here is
# a *bare* one (F3).
_CTL = re.compile(rb"[\x00-\x08\x0a-\x1f\x7f]")
# RFC 9110's token, which is what a header name may be.
_TOKEN = re.compile(rb"[!#$%&'*+\-.^_`|~0-9A-Za-z]+")
# What a `type` may look like if its value is to reach the log (F14). Every measured
# type fits with room over: `web_fetch_20250910`, `redacted_thinking`, `base64`.
_TYPE_TOKEN = re.compile(r"[A-Za-z0-9._-]{1,64}")

_log_lock = threading.Lock()


def _record(log: Path | None, line: str) -> None:
    """Append one line to the refusal log, if there is one.

    Refusals are the point of the log: a destination the reviewer asked for and
    did not get is the only evidence of what it tried, and the owner's check list
    reads this file after a real review. Under a lock because every connection
    gets its own thread.

    **Every line is sanitised here** (round 3 of the owed review, F12). The refusal
    reasons name what disqualified a request — a JSON key, a block type, a header
    name — and all of those are **text the reviewed code chose**, which went in raw
    and unbounded. Three consequences, each measured through the real `serve()`:

    * a newline in a key **forged a second log line**, so one request produced an
      invented entry beside its own;
    * one request appended about 3 MB, since nothing bounded the reason;
    * a lone surrogate in a key raised `UnicodeEncodeError` **inside this
      function**, so the request was dropped with no 403 and no line at all — the
      log going quiet about the one request most worth recording. The character
      filter is what answers that one, since a surrogate is not `isprintable()`.

    `_requested` had sanitised the request line since round 4 of ruling 1, with a
    docstring giving these very reasons: "newlines would forge log lines, and an
    unbounded request line would flood the file". The body reasons were written
    later and did not go through it. So the sanitising moves **here**, to the one
    place every line passes, rather than to each caller — a per-caller fix is a list
    of the call sites someone remembered.

    The cap is per line and generous: a reason naming a dozen keys stays readable,
    and what it stops is a megabyte of them.
    """
    if log is None:
        return
    text = line[:MAX_LOG_LINE]
    safe = "".join(c if c.isprintable() else "?" for c in text)
    if len(line) > MAX_LOG_LINE:
        safe += f" (+{len(line) - MAX_LOG_LINE} more characters)"
    with _log_lock:
        # `errors="replace"` is the *write's* floor and **not** what fixes the
        # surrogate case — measured, because the first version of this comment said
        # it was. A lone surrogate is category Cs, so `isprintable()` is already
        # False and the filter above turns it into `?`; removing this argument
        # changes nothing today, and its mutation is MISSED by construction. It
        # stays because the filter is the part a later pass might narrow, and a log
        # write that raises loses the one refusal most worth having.
        with log.open("a", encoding="utf-8", errors="replace") as fh:
            fh.write(safe + "\n")


def _splice(src: socket.socket, dst: socket.socket) -> str:
    """Copy one direction until it closes, then half-close the far side.

    Returns why it ended, because "the peer hung up" and "nothing moved for
    `IDLE_TIMEOUT`" are different states and the log has to tell them apart
    (ruling 3). `TimeoutError` is caught ahead of `OSError` and is the same class
    as `socket.timeout` from 3.10 on, so the order is what distinguishes them.
    """
    reason = "closed"
    try:
        while True:
            data = src.recv(CHUNK)
            if not data:
                break
            dst.sendall(data)
    except TimeoutError:
        reason = "idle"
    except OSError:
        reason = "error"
    finally:
        with contextlib.suppress(OSError):
            dst.shutdown(socket.SHUT_WR)
    return reason


def _tunnel(a: socket.socket, b: socket.socket) -> str:
    """Splice both directions, returning as soon as **either** ends.

    Not when both end, which is what this did when ruling 3's bound was written
    and is what the bound's own test then caught against unmutated code. A
    CONNECT tunnel has two blocking reads, and the peer only ever closes one of
    them: when the reviewer's client went away, the upstream read stayed blocked
    until `IDLE_TIMEOUT`, and the handler held its slot for all of it. Thirty-two
    closed connections took the whole bound with them for five minutes — a
    denial of the review by the reviewed change, which is the shape ruling 3
    exists to stop.

    Either direction finishing means the tunnel is over. The other thread may
    still be blocked in `recv` when this returns, and that does not leak: the
    caller closes both sockets on the way out, which ends the blocked call at
    once. The socket close, not a join, is what frees it — the close is also why
    joining the blocked side would only add its deadline to every teardown.
    """
    reasons: dict[str, str] = {}
    done = threading.Event()

    def run(name: str, src: socket.socket, dst: socket.socket) -> None:
        try:
            reasons[name] = _splice(src, dst)
        finally:
            done.set()

    for name, src, dst in (("out", a, b), ("in", b, a)):
        threading.Thread(target=run, args=(name, src, dst), daemon=True).start()
    done.wait()
    return "idle" if "idle" in list(reasons.values()) else "closed"


def _read_head(conn: socket.socket) -> bytes:
    """Read up to the end of the request head.

    Returns b"" when the peer sent more than `MAX_HEAD` without finishing, or
    closed early. A caller treats that as a refusal rather than as a request,
    because a head this proxy could not read is one it cannot have checked (H-1).
    """
    buf = b""
    while b"\r\n\r\n" not in buf:
        if len(buf) >= MAX_HEAD:
            return b""
        try:
            chunk = conn.recv(min(CHUNK, MAX_HEAD - len(buf) + 4))
        except OSError:
            return b""
        if not chunk:
            return b""
        buf += chunk
    return buf


def _blocks(value: object, where: str) -> str | None:
    """Check one content list. Returns the reason to refuse, or None.

    A content block is a dict inside a **content list**, which is why this is
    called on those lists rather than run over the whole body: `cache_control` is
    `{"type": "ephemeral"}`, and a walk that collected every dict with a `type`
    would have read that as a content block of an unknown kind and refused every
    request. Measured — `ephemeral` is what the first naive walk reported.

    `tool_result` carries its own content, so that one recurses. The ruling names
    it explicitly, and it is where a reviewer's own tool output would sit.
    """
    if isinstance(value, str) or value is None:
        return None
    if not isinstance(value, list):
        return f"{where} is {type(value).__name__}, not a list of blocks"
    for block in value:
        if isinstance(block, str):
            continue
        if not isinstance(block, dict):
            return f"{where} holds a {type(block).__name__}"
        kind = block.get("type")
        # `isinstance` before membership (F8): `x in frozenset` raises `TypeError`
        # on an unhashable `x`, so `{"type": []}` crashed the checker rather than
        # being refused by it. Asking the value's Python type first answers every
        # unhashable shape at once, rather than catching the one that was tried.
        if not isinstance(kind, str) or kind not in ALLOWED_BLOCK_TYPES:
            return f"{where} block type {_as_token(kind)}"
        source = block.get("source")
        if isinstance(source, dict):
            stype = source.get("type")
            if not isinstance(stype, str) or stype not in ALLOWED_SOURCE_TYPES:
                return f"{where} block {_as_token(kind)} with source.type {_as_token(stype)}"
        elif source is not None:
            return f"{where} block {_as_token(kind)} with a non-object source"
        if kind == "tool_result":
            nested = _blocks(block.get("content"), f"{where}/tool_result")
            if nested is not None:
                return nested
    return None


def _as_token(value: object) -> str:
    """A `type` as it may appear in the log: a short token, or its Python type.

    **Round 4, F14.** Owner ruling 1 names "the tool's `type`, the block type or
    `source.type`" as what a rejection records, so these *are* logged on purpose —
    they are the discriminator, and a refusal that will not say which type it refused
    is H-9 inside the one file the owner's check list says to read. What the ruling
    excludes is the request's *content*.

    The two were the same thing while a `type` was interpolated with `{…!r}`,
    because the sender picks the value and it need not be a type at all:

        server tool type {'code': 'SENTINEL …'}

    reached the log as a whole object. `_record` caps the line and strips control
    bytes, so nothing could be forged or flooded — but up to the cap of body text per
    request still arrived in a file three places described as free of it.

    So a value that *looks* like a type name is kept, and anything else is reported
    as its Python type. The bound is on the shape rather than on a list of bad
    values: 64 characters of `[A-Za-z0-9._-]`, which every measured type fits with
    room to spare (`web_fetch_20250910`, `redacted_thinking`, `base64`).
    """
    if isinstance(value, str) and _TYPE_TOKEN.fullmatch(value):
        return repr(value)
    return f"a {type(value).__name__}"


def _without_model_payloads(payload: dict[str, object]) -> dict[str, object]:
    """The body with the two model-facing payloads removed, and nothing else.

    Two places in a request hold data the *model* reads or wrote, rather than a
    capability the server acts on: a tool's `input_schema`, and a `tool_use` block's
    `input`. Both must be exempt from the walks below, for the same reason and by the
    same mechanism — a **position**, never a name.

    **Round 3 of the owed review, F4, and this is the third pass at that finding.**
    An `input_schema` has to be exempt from both walks: it is a JSON Schema the
    *model* reads, where `type` names a data type and a property may legitimately be
    called `source`, so walking it refused an ordinary tool declaration (F8). Round
    2 exempted it **by name, at any depth** — and the sender chooses key names, so
    wrapping the payload in `input_schema` got past both walks. Measured through the
    real `serve()`:

        web_fetch in output_config               403, upstream got it: False
        web_fetch in output_config.input_schema  200, upstream got it: True
        url source in a text block.input_schema  200, upstream got it: True

    The exemption belongs to a **position**, not to a name: a direct key of a member
    of the top-level `tools` list, which is the only place the API reads one. So it
    is removed there, once, and the walks below then skip nothing at all — a walk
    with no exceptions cannot have its exception redirected. That also deletes the
    `input_schema` branch from two functions, so a third walk added later inherits
    the rule instead of having to remember it.

    A shallow copy, so the caller's payload is untouched: the bytes forwarded are
    the original ones, and nothing here may edit what is sent.
    """
    out = dict(payload)
    tools = out.get("tools")
    if isinstance(tools, list):
        out["tools"] = [
            {k: v for k, v in tool.items() if k != "input_schema"}
            if isinstance(tool, dict)
            else tool
            for tool in tools
        ]
    messages = out.get("messages")
    if isinstance(messages, list):
        out["messages"] = [_without_tool_input(message) for message in messages]
    return out


def _without_tool_input(message: object) -> object:
    """One message with its `tool_use` blocks' `input` removed (F8).

    A `tool_use` block's `input` is the arguments the *model* produced for a tool the
    caller declared, shaped by that tool's own schema — so a tool with a parameter
    called `tools` or `container` put one of this proxy's capability names inside an
    ordinary request, and the walk refused a review that nobody could have changed
    without changing the tool.

    Scoped to a block in a **message's content list** whose `type` is `tool_use`,
    which is the one position the API defines for it, rather than to the name
    `input` anywhere — the distinction F4 cost three rounds to learn.
    """
    if not isinstance(message, dict):
        return message
    content = message.get("content")
    if not isinstance(content, list):
        return message
    return {
        **message,
        "content": [
            {k: v for k, v in block.items() if k != "input"}
            if isinstance(block, dict) and block.get("type") == "tool_use"
            else block
            for block in content
        ],
    }


def _misplaced_capability(node: object, where: str = "body") -> str | None:
    """A server-capability key anywhere but the top level, or None.

    **Round 2 of the owed review, F4, and round 1's fix answered the instance.**
    Round 1 added an allowlist of a *message's* keys, with a comment arguing that a
    walk looking for known-bad shapes is a denylist of what somebody thought of. It
    then left every other object unchecked, and the reviewer forwarded a `web_fetch`
    through the real proxy four ways — inside a text block, inside a `tool_result`,
    inside a `system` block, and inside `output_config`. Answering the one location
    that had been demonstrated, in the commit that said not to, for the fifth time
    in this project.

    `tools`, `mcp_servers` and `container` are the keys whose whole meaning is "the
    server acts on your behalf". At the top level they are already decided — `tools`
    is checked member by member, the other two are refused outright — so **anywhere
    else they are refused by position**, at any depth, without enumerating the
    places. That is one rule over a location rather than a list of locations.

    **"At any depth" was false for one round, and this docstring said it anyway.**
    The walk skipped any key named `input_schema`, and the sender picks key names,
    so wrapping the payload in one got past it — round 3's F4. The exemption is a
    position now, applied before the walk; see `_without_model_payloads`.

    **What this is not.** It is not the per-block key allowlist the reviewer asked
    for, and the difference is worth stating because the claim is what F7 was about:
    a *new* capability key, nested, would pass, and so would a server tool under a
    key this set does not name. The measurement recorded top-level keys only — no
    block keys, no tool keys — so an allowlist of those would be invented rather
    than measured, and inventing one risks refusing an ordinary review. The
    multi-turn measurement that would settle it is ledger item 52.
    """
    if isinstance(node, dict):
        named = sorted(CAPABILITY_KEYS & set(node))
        if named and where != "body":
            return f"{', '.join(named)} inside {where}, where only the top level may carry it"
        for name, value in node.items():
            found = _misplaced_capability(value, f"{where}/{name}" if where != "body" else name)
            if found is not None:
                return found
    elif isinstance(node, list):
        for i, item in enumerate(node):
            found = _misplaced_capability(item, f"{where}[{i}]")
            if found is not None:
                return found
    return None


def _url_sources(node: object) -> str | None:
    """A second pass for a `source` that names a destination, anywhere at all.

    `_blocks` covers the places a content block is supposed to appear. This covers
    the places it is not, and it exists for the same reason `REFUSED_BODY_KEYS`
    names its two keys rather than relying on the top-level set: the shape that
    makes the server fetch something is `source.type` other than inline, and
    checking it only where blocks are expected is a denylist over locations.

    A tool's own `input_schema` is removed before either walk runs — see
    `_without_model_payloads`, and F4 in round 3 for why removing it beats skipping
    the name here.
    """
    if isinstance(node, dict):
        source = node.get("source")
        if isinstance(source, dict):
            stype = source.get("type")
            if not isinstance(stype, str) or stype not in ALLOWED_SOURCE_TYPES:
                return f"source.type {_as_token(stype)} outside a content list"
        for value in node.values():
            found = _url_sources(value)
            if found is not None:
                return found
    elif isinstance(node, list):
        for item in node:
            found = _url_sources(item)
            if found is not None:
                return found
    return None


class _Duplicate(ValueError):
    """A JSON object with the same key twice. Refused, never reconciled."""


def _no_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """`object_pairs_hook` that refuses a repeated key at any depth.

    **Round 1 of the owed review, F1, and it is the header defect in a second
    place.** `json.loads` keeps the last value of a repeated key while the original
    *bytes* are what gets forwarded, so

        {"tools": [{"type": "web_fetch_20250910", …}], "tools": []}

    read here as an empty tool list and went upstream carrying the server tool. The
    same trick works on `type` and on `source`, at any nesting depth.

    The branch above this one had just fixed exactly this for headers, and the
    commit message claimed the class. It had fixed the instance: two places parse
    attacker-controlled text and forward the original, and only one of them was
    answered. Refusing is the same answer as there, and for the same reason — there
    is no correct value to keep when the two parsers may disagree about which it is.
    """
    seen: set[str] = set()
    for name, _value in pairs:
        if name in seen:
            raise _Duplicate(name)
        seen.add(name)
    return dict(pairs)


def _body_refusal(body: bytes) -> str | None:
    """Why this `/v1/messages` body may not be forwarded, or None.

    Unparseable JSON is refused: a body this proxy could not read is one it cannot
    have checked, which is H-1 in the same shape as `_read_head` returning b"".
    """
    try:
        payload = json.loads(body, object_pairs_hook=_no_duplicates)
    except _Duplicate as exc:
        return f"body repeats the key {exc.args[0]!r}, so what is checked may not be what is read"
    except (ValueError, UnicodeDecodeError):
        return "body is not JSON this proxy can read"
    if not isinstance(payload, dict):
        return f"body is a {type(payload).__name__}, not an object"

    named = REFUSED_BODY_KEYS & set(payload)
    if named:
        return f"body carries {', '.join(sorted(named))}"
    unknown = set(payload) - ALLOWED_BODY_KEYS
    if unknown:
        return f"body has unmeasured top-level keys: {', '.join(sorted(unknown))}"

    tools = payload.get("tools")
    if tools is not None:
        if not isinstance(tools, list):
            return f"tools is a {type(tools).__name__}"
        for tool in tools:
            if not isinstance(tool, dict):
                return f"tools holds a {type(tool).__name__}"
            ttype = tool.get("type")
            if not (ttype is None or isinstance(ttype, str)) or ttype not in ALLOWED_TOOL_TYPES:
                return f"server tool type {_as_token(ttype)}"

    reason = _blocks(payload.get("system"), "system")
    if reason is not None:
        return reason
    messages = payload.get("messages")
    if messages is not None:
        if not isinstance(messages, list):
            return f"messages is a {type(messages).__name__}"
        for i, message in enumerate(messages):
            if not isinstance(message, dict):
                return f"messages[{i}] is a {type(message).__name__}"
            # **The message's own keys** (F4). Only `content` was examined, so a
            # server tool in any other key of a message walked past every check —
            # `{"role": "system", "content": "x", "tools": [{"type": "web_fetch…"}]}`
            # was accepted. `ALLOWED_BETAS` even carries
            # `mid-conversation-tool-changes-2026-07-01`, whose name says tools can
            # arrive mid-conversation.
            #
            # **This comment claimed more than the code did** (F4). It said the
            # answer was "an allowlist of the keys a message may hold, not a second
            # walk looking for tools", and the allowlist below covers a message and
            # nothing else — so a `web_fetch` inside a text block, a `tool_result`,
            # a `system` block or `output_config` was forwarded, measured through
            # the real proxy. What covers those is `_misplaced_capability`, by
            # position rather than by location list. This check stays because an
            # unexpected key on a message is worth naming on its own — but `role` and
            # `content` were **inferred, not measured** (the run recorded top-level
            # keys only), which the declaration of `ALLOWED_MESSAGE_KEYS` says and
            # this comment contradicted for two rounds (F7).
            extra = set(message) - ALLOWED_MESSAGE_KEYS
            if extra:
                return f"messages[{i}] has unmeasured keys: {', '.join(sorted(extra))}"
            reason = _blocks(message.get("content"), f"messages[{i}]")
            if reason is not None:
                return reason
    # Both walks run over the body with each top-level tool's `input_schema` taken
    # out, and skip nothing themselves (F4). A walk with no exceptions cannot have
    # its exception redirected by a key the sender named.
    checked = _without_model_payloads(payload)
    reason = _misplaced_capability(checked)
    if reason is not None:
        return reason
    return _url_sources(checked)


def _head_hygiene(head: bytes) -> str | None:
    """Why this request head is not safe to reason about, or None.

    Asked **before** the head is parsed, because it is a question about where the
    lines end — and if this process and the upstream disagree about that, every
    check below it is checking a different request from the one forwarded.

    Round 1 of the owed review, F3: `_parse_head` and `_rewrite` both split on
    `\\r\\n` alone, so a lone `\\n` stayed *inside* a header value here and went
    upstream unchanged — where a parser is permitted to read it as a line ending.
    `X-A: 1\\nanthropic-beta: invented` passed the beta allowlist, and
    `X-A: 1\\nTransfer-Encoding: chunked` passed the chunked refusal, which is also
    a smuggling shape. The request line carries the same defect:
    `POST /v1/messages HTTP/1.1\\nFoo: bar` keeps a path the route check accepts
    while forwarding a header nothing looked at.

    So the rule is about the bytes rather than about the two constructs that were
    demonstrated: after splitting on CRLF, **no line may hold a control byte**, and
    every header name must be an RFC 9110 token. A bare LF, a bare CR, a NUL and
    anything else below 0x20 are all one answer, and a third spelling needs no new
    branch. Tab is allowed, since it is legal inside a field value.
    """
    lines = head.split(b"\r\n\r\n", 1)[0].split(b"\r\n")
    for line in lines:
        bad = _CTL.search(line)
        if bad is not None:
            return f"the request head holds a control byte ({bad.group()!r}) in a line"
    for line in lines[1:]:
        name = line.partition(b":")[0]
        if not _TOKEN.fullmatch(name):
            return f"header name {name!r} is not a token"
    return None


def _header_refusal(headers: dict[str, str], key: str | None, allow: str) -> str | None:
    """Why these request headers may not be forwarded, or None.

    `key` is the reviewer's own API key, or None where the hook did not supply one.

    **Round 1 of the owed review, F2.** This checked duplicates, `Transfer-Encoding`
    and `anthropic-beta`, and the docstring above said headers were "checked against
    an allowlist" — so every other header passed, and the sentence describing the
    gap was the sentence claiming it was closed.

    Two things follow from that, and the second is the one that matters. The
    allowlist of *names* closes the general case: a header nobody measured is
    refused. But `x-api-key` is a measured name, and the whole argument that a
    reviewer putting the diff in a message is not exfiltration rests on the message
    landing in **the owner's** account — so the value has to be pinned too, or a
    script sends the diff under a key whose account the attacker reads. That claim
    is made in four places and was enforced in none.

    `Host` is pinned for the same reason the upstream handshake verifies it: the
    allowlist admits one destination, and a `Host` naming another is a request to
    be routed somewhere else by a front end that believes it.
    """
    # **The specific rules first and the catch-all last.** Every branch here
    # refuses, so the order is not about what gets through — it is about which
    # sentence the owner reads in the log. Put the name allowlist first and a
    # chunked body is reported as "unmeasured header names: transfer-encoding",
    # which is true and useless: the refusal stops naming the thing it is actually
    # about. The assertion over the chunked case is what caught it, by requiring the
    # reason rather than the status.
    if _DUPLICATE in headers:
        return f"header {headers[_DUPLICATE]} appears more than once"
    if "transfer-encoding" in headers:
        return "Transfer-Encoding is set, and a chunked body is not checked here"
    host = headers.get("host", "")
    if host not in (allow, allow.partition(":")[0]):
        return f"Host is {host!r}, not the one destination this proxy admits"
    # **Compared as bytes** (F8). `hmac.compare_digest` refuses two `str` unless both
    # are ASCII-only, and the sender picks this header: a non-ASCII `x-api-key` raised
    # `TypeError` out of a function whose docstring says every failure is a refusal,
    # so the request got no 403 and no log line. Encoding first makes the comparison
    # total over every value a header can hold, which is the class — a `try` around
    # this one call would have answered the instance.
    if key is not None and not hmac.compare_digest(
        headers.get("x-api-key", "").encode("utf-8", "surrogatepass"),
        key.encode("utf-8", "surrogatepass"),
    ):
        # Compared, not merely required: a *different* key is the finding. The
        # reviewer already holds the owner's key — that is how it authenticates —
        # so the channel is a request sent under someone else's, which lands in an
        # account the sender can read back.
        return "x-api-key is not the reviewer's own key"
    betas = [b.strip() for b in headers.get("anthropic-beta", "").split(",") if b.strip()]
    unknown = sorted(set(betas) - ALLOWED_BETAS)
    if unknown:
        return f"unmeasured anthropic-beta: {', '.join(unknown)}"
    unknown = sorted(set(headers) - ALLOWED_HEADERS - {_DUPLICATE})
    if unknown:
        return f"unmeasured header names: {', '.join(unknown)}"
    return None


def _read_inner_head(tls: ssl.SSLSocket) -> bytes:
    """The inner request's head, or b"" — which the caller refuses.

    Deadlined, which is ruling 3's second clause landing where the read it names
    finally exists: "both in the tunnel and in reading the request after the TLS is
    opened". Until this function there was no such read.
    """
    buf = b""
    while b"\r\n\r\n" not in buf:
        if len(buf) >= MAX_REQUEST_HEAD:
            return b""
        try:
            chunk = tls.recv(min(CHUNK, MAX_REQUEST_HEAD - len(buf) + 4))
        except (OSError, ssl.SSLError):
            return b""
        if not chunk:
            return b""
        buf += chunk
    return buf


def _parse_head(head: bytes) -> tuple[str, str, str, dict[str, str]] | None:
    """`(method, path, query, headers)`, or None when anything is not understood.

    Header names are lowercased, and **a repeated name is refused** rather than
    resolved. This said "a repeated name keeps the last value, which is what
    matters for refusing: a second `transfer-encoding` or `anthropic-beta` must not
    be able to hide behind the first" — half a rule, and the wrong half. `_rewrite`
    forwards every line of the head, so keeping the last value stops the second
    hiding behind the first and does nothing about the **first hiding behind the
    second**:

        anthropic-beta: evil-beta
        anthropic-beta: claude-code-20250219

    checks the allowed value and forwards both. Two `Content-Length` lines are the
    same shape and worse, since the pair is a request-smuggling condition at the
    upstream whichever one this process believed.

    So a duplicate is refused by name, not reconciled. That is the polarity the
    rest of this allowlist uses: a request shape nobody measured is refused, and
    the measured client sends each header once.
    """
    try:
        text = head.split(b"\r\n\r\n", 1)[0].decode("latin-1")
    except UnicodeDecodeError:
        return None
    lines = text.split("\r\n")
    parts = lines[0].split(" ")
    if len(parts) != 3 or not parts[2].startswith("HTTP/1."):
        return None
    method, target = parts[0], parts[1]
    path, _, query = target.partition("?")
    headers: dict[str, str] = {}
    for line in lines[1:]:
        name, sep, value = line.partition(":")
        if not sep:
            return None
        key = name.strip().lower()
        if key in headers:
            # Recorded through the headers themselves rather than as a `None`
            # return, so the refusal can name the header (H-9) instead of saying
            # the head was not understood — it was understood exactly, and that is
            # the problem.
            headers[_DUPLICATE] = key
        headers[key] = value.strip()
    return method, path, query, headers


def _rewrite(head: bytes) -> bytes:
    """The request head with `Connection: close` forced — **the head only**.

    One request per connection, so the proxy never has to decide where one request
    ends and the next begins — which is the part of HTTP/1.1 keep-alive that would
    need a second parser, and the part where an unchecked request would slip
    through. The client was measured opening a fresh CONNECT per request anyway, so
    this costs nothing it was relying on.

    **The body is the caller's to append, and this returned it too for one run.**
    `_read_inner_head` stops at the blank line but `recv` hands back whatever
    arrived with it, so `head` usually carries the first bytes of the body; keeping
    them here and appending the full body at the call site sent that prefix twice.
    The API answered `400 The request body is not valid JSON: expected ',' or '}'
    at line 1 column 14975`, which is the duplicated prefix exactly. The
    verification harness missed it because its stub upstream read only up to the
    blank line — a probe that cannot see the thing it is asked about reports
    success either way.
    """
    kept = [
        line
        for line in head.partition(b"\r\n\r\n")[0].split(b"\r\n")
        if not line.lower().startswith((b"connection:", b"proxy-connection:", b"keep-alive:"))
    ]
    return b"\r\n".join([*kept, b"Connection: close", b"", b""])


def _inspect(
    conn: socket.socket,
    upstream: socket.socket,
    head: bytes,
    allow: str,
    log: Path | None,
    tls_ctx: ssl.SSLContext,
    key: str | None,
) -> None:
    """Open the TLS, check one request against the allowlist, forward or refuse.

    Owner ruling 1, 2026-12-31. The tunnel below this function is private from the
    hook, which is what left the API itself as a route: a script the reviewer runs
    can send its own request with `web_fetch` and a destination of its choosing,
    and Anthropic's servers fetch it. Ciphertext cannot be checked, so the TLS is
    terminated here with a certificate for this host signed by a CA that exists for
    one review.

    **Every failure is a refusal.** There is no path back to splicing the tunnel
    unopened: a handshake that fails, a head that does not parse, a body that is not
    JSON and an upstream that will not connect all end the request. A proxy that
    falls back to forwarding blind is a proxy whose checks are advisory.
    """
    early = head.split(b"\r\n\r\n", 1)[1]
    if early:
        # The bytes after a CONNECT head are the start of the client's handshake,
        # and a handshake cannot be resumed from bytes already taken off the
        # socket. The splicing path forwards them (F8); here there is nothing to
        # forward them *to* yet, so the request is refused rather than mishandled.
        # Measured absent: five requests over five CONNECTs, every one with zero
        # bytes after the head, because this client waits for the 200.
        _record(log, f"REFUSED (early bytes before the handshake) {allow}")
        conn.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
        return

    conn.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
    conn.settimeout(IDLE_TIMEOUT)
    try:
        tls = tls_ctx.wrap_socket(conn, server_side=True)
    except (OSError, ssl.SSLError) as exc:
        _record(log, f"TLS-FAILED {allow} {type(exc).__name__}")
        return

    with tls:
        raw = _read_inner_head(tls)
        if not raw:
            _record(log, f"REFUSED (no readable request head) {allow}")
            _answer(tls, 403, "unreadable request")
            return
        # Hygiene before parsing: if this process and the upstream disagree about
        # where the lines end, every check below is checking a different request
        # from the one forwarded (F3).
        reason = _head_hygiene(raw)
        if reason is not None:
            _record(log, f"REFUSED head {allow} {_requested(raw)}: {reason}")
            _answer(tls, 403, "malformed request head")
            return
        parsed = _parse_head(raw)
        if parsed is None:
            _record(log, f"REFUSED (unparseable request head) {allow} {_requested(raw)}")
            _answer(tls, 403, "unparseable request")
            return
        method, path, query, headers = parsed

        if (method, path) not in ALLOWED_ROUTES or query not in ALLOWED_QUERY:
            _record(log, f"REFUSED route {method} {path}{'?' + query if query else ''}")
            _answer(tls, 403, "route not allowed")
            return
        # Under the same catch-all as the body check (F8). The header values are the
        # sender's too, so a checker that raises on one is a request with no 403 and
        # no log line — which a non-ASCII `x-api-key` was, under a docstring saying
        # every failure is a refusal.
        #
        # **Unreachable today, and measured as such**: with the comparison total over
        # bytes, no current header rule can raise, so removing this block adds zero
        # failures. It stays for the reason `errors="replace"` does in `_record` — it
        # is the floor under every header rule, *including ones not yet written*, and
        # the rule above it is the part a later pass might narrow.
        try:
            reason = _header_refusal(headers, key, allow)
        except Exception as exc:
            _record(log, f"REFUSED headers {method} {path}: checker raised {type(exc).__name__}")
            _answer(tls, 403, "header not allowed")
            return
        if reason is not None:
            _record(log, f"REFUSED headers {method} {path}: {reason}")
            _answer(tls, 403, "header not allowed")
            return

        try:
            want = int(headers.get("content-length", "0") or 0)
        except ValueError:
            _record(log, f"REFUSED (Content-Length is not a number) {method} {path}")
            _answer(tls, 403, "bad Content-Length")
            return
        if want < 0:
            # Split from the ceiling below, because `413 body too large` is false
            # of `-1` and a status that misdescribes the refusal is H-9 inside the
            # answer. It is its own branch and not folded in: a negative `want`
            # makes the read loop below finish instantly with no body at all, so
            # the two are different defects that happen to meet at one comparison.
            _record(log, f"REFUSED (body of {want} bytes, which is not a length) {method} {path}")
            _answer(tls, 403, "negative Content-Length")
            return
        if want > MAX_BODY:
            _record(log, f"REFUSED (body of {want} bytes, over {MAX_BODY}) {method} {path}")
            _answer(tls, 413, "body too large")
            return

        body = raw.split(b"\r\n\r\n", 1)[1]
        while len(body) < want:
            try:
                chunk = tls.recv(min(CHUNK, want - len(body)))
            except (OSError, ssl.SSLError):
                chunk = b""
            if not chunk:
                _record(log, f"REFUSED (body ended at {len(body)} of {want}) {method} {path}")
                _answer(tls, 403, "short body")
                return
            body += chunk

        if (method, path) == ("POST", "/v1/messages"):
            try:
                reason = _body_refusal(body)
            except Exception as exc:
                # **A checker that raised was a silent non-answer** (F8). The
                # docstring above says every failure is a refusal; an unhandled
                # `TypeError` from an unhashable `type` was neither — no 403, no
                # line in the log, just a dropped connection the client retries.
                # The `isinstance` guards inside answer the shapes that were
                # measured; this answers the ones nobody has thought of yet, which
                # is the only form that generalises past the next value.
                _record(log, f"REFUSED body {method} {path}: checker raised {type(exc).__name__}")
                _answer(tls, 403, "request not allowed")
                return
            if reason is not None:
                # The reason, which ruling 1 says names "the tool's `type`, the block
                # type or `source.type`" — so type names, key names, beta values, the
                # host and the query do reach the log, by instruction. What never
                # does is the request's content. Two wordings here were wider than
                # that and said "never the body" (F12) and then "never a value"
                # (F14), while a tool `type` could be a whole object; `_record`
                # sanitises and bounds every line, and `_as_token` keeps a `type`
                # that is not a type name out of it.
                _record(log, f"REFUSED body {method} {path}: {reason}")
                _answer(tls, 403, "request not allowed")
                return
        elif body:
            _record(log, f"REFUSED (unexpected body on {method} {path})")
            _answer(tls, 403, "body not allowed here")
            return

        host = allow.partition(":")[0]
        # The floor is stated rather than inherited. `create_default_context` sets
        # one today, so this changes no handshake — but a default is a thing that
        # can move, and CodeQL reports the call without it as allowing TLSv1
        # (`py/insecure-protocol`). Writing the version down answers the alert and
        # the underlying point with one line, which beats an alert suppression that
        # answers only the first.
        up_ctx = ssl.create_default_context()
        up_ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        try:
            up = up_ctx.wrap_socket(upstream, server_hostname=host)
        except (OSError, ssl.SSLError) as exc:
            _record(log, f"UPSTREAM-TLS-FAILED {allow} {type(exc).__name__}")
            _answer(tls, 502, "upstream handshake failed")
            return
        with up:
            up.settimeout(IDLE_TIMEOUT)
            up.sendall(_rewrite(raw) + body)
            # The response is relayed and never parsed: a review streams server-sent
            # events, and the server closing is what ends it, since the request went
            # out with `Connection: close`.
            if _splice(up, tls) == "idle":
                _record(log, f"IDLE-CLOSED {allow} after {IDLE_TIMEOUT:.0f}s with no bytes")


def _answer(tls: ssl.SSLSocket, status: int, text: str) -> None:
    """One short HTTP answer, so a refusal reaches the reviewer as a status rather
    than as a dropped connection it would report as a network fault."""
    reason = {403: "Forbidden", 413: "Payload Too Large", 502: "Bad Gateway"}[status]
    payload = json.dumps({"error": {"type": "secrev_proxy", "message": text}}).encode()
    with contextlib.suppress(OSError, ssl.SSLError):
        tls.sendall(
            f"HTTP/1.1 {status} {reason}\r\nContent-Type: application/json\r\n"
            f"Content-Length: {len(payload)}\r\nConnection: close\r\n\r\n".encode()
            + payload
        )


def _requested(head: bytes) -> str:
    """The request line as asked for, fit to appear in the log.

    The log's job is to say **which destination** was refused (owner ruling 1),
    and `_target_of` returning None loses exactly that: a CONNECT with a
    malformed target was recorded as "(not a CONNECT)", which is false of the
    method and silent about the destination — H-9 inside the one file the
    owner's check list says to read after a real review.

    The text is the reviewer's, so it is sanitised rather than quoted: newlines
    would forge log lines, and an unbounded request line would flood the file.
    """
    line = head.split(b"\r\n", 1)[0][:200]
    text = line.decode("ascii", errors="replace")
    return "".join(c if c.isprintable() and c != "\ufffd" else "?" for c in text) or "(empty)"


def _target_of(head: bytes) -> str | None:
    """The `host:port` a well-formed CONNECT asks for, or None.

    Strict on purpose, and strict in the allowlist direction: anything this
    function does not fully understand is None, which the caller refuses. It is
    never asked to decide that a request is *safe* — only that it is exactly the
    one shape that may be forwarded.
    """
    try:
        first = head.split(b"\r\n", 1)[0].decode("ascii")
    except UnicodeDecodeError:
        return None
    parts = first.split(" ")
    if len(parts) != 3:
        return None
    method, target, version = parts
    if method != "CONNECT":
        return None
    if version not in ("HTTP/1.0", "HTTP/1.1"):
        return None
    # `host:port` and nothing else. A trailing dot, a userinfo field, brackets or
    # a second colon are all a different string, and a different string is
    # refused rather than normalised — normalising is where an allowlist starts
    # accepting what it was written to exclude.
    # **This count is belt to the digit check's brace, and nothing more** —
    # measured, because a mutation disabling it changed no outcome. `partition`
    # splits on the *first* colon, so any target with two or more leaves a colon
    # inside `port`, and `isdigit()` is false for every string containing one.
    # It is kept because it refuses earlier and says plainly what the shape is,
    # but **it does not cover for the digit check**: removing `port.isdigit()`
    # and keeping this would admit `host:anything`.
    if target.count(":") != 1:
        return None
    host, _, port = target.partition(":")
    if not host or not port.isdigit():
        return None
    if not all(c.isalnum() or c in "-." for c in host):
        return None
    if host.startswith(".") or host.endswith(".") or ".." in host:
        return None
    return f"{host.lower()}:{port}"


def _handle(
    conn: socket.socket,
    allow: str,
    log: Path | None,
    tls: ssl.SSLContext | None = None,
    key: str | None = None,
) -> None:
    peer_target = "(unreadable)"
    try:
        conn.settimeout(HEAD_TIMEOUT)
        head = _read_head(conn)
        if not head:
            _record(log, "REFUSED (no readable CONNECT head)")
            conn.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n")
            return
        target = _target_of(head)
        peer_target = target if target is not None else _requested(head)
        if target is None or target != allow:
            _record(log, f"REFUSED {peer_target}")
            conn.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
            return

        host, _, port = allow.partition(":")
        try:
            upstream = socket.create_connection((host, int(port)), timeout=CONNECT_TIMEOUT)
        except OSError as exc:
            _record(log, f"UPSTREAM-FAILED {allow} {exc}")
            conn.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
            return

        if tls is not None:
            with upstream:
                _inspect(conn, upstream, head, allow, log, tls, key)
            return

        with upstream:
            conn.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
            # Not `None` (ruling 3): a tunnel with no deadline is one the reviewer
            # can leave standing for the life of the session, and 32 of those is
            # the bound spent on nothing.
            conn.settimeout(IDLE_TIMEOUT)
            upstream.settimeout(IDLE_TIMEOUT)
            # **Bytes that arrived in the same segment as the head go first**
            # (F8). `_read_head` reads in chunks and stops at `\r\n\r\n`, so a
            # client that sends its TLS hello together with the CONNECT had
            # those bytes sitting in `head` and nothing forwarded them: the
            # upstream then waited for a hello that had already been read and
            # thrown away, and the docstring's "spliced byte for byte" was
            # false in exactly that case. Measured with `EARLY-BYTES` in one
            # segment — the upstream received nothing and timed out.
            #
            # The current `claude` waits for the 200 and so never hit it, which
            # is why a live review worked. Refusing such a head was the other
            # option; forwarding is what the word "tunnel" already promises.
            early = head.split(b"\r\n\r\n", 1)[1]
            if early:
                upstream.sendall(early)
            if _tunnel(conn, upstream) == "idle":
                _record(log, f"IDLE-CLOSED {allow} after {IDLE_TIMEOUT:.0f}s with no bytes")
    except OSError:
        pass
    finally:
        try:
            conn.close()
        except OSError:
            pass


def _serve_one(
    conn: socket.socket,
    allow: str,
    log: Path | None,
    gate: threading.BoundedSemaphore,
    tls: ssl.SSLContext | None,
    key: str | None = None,
) -> None:
    """One connection, releasing its slot however it ends.

    `BoundedSemaphore` rather than `Semaphore` on purpose: a double release raises
    instead of quietly raising the ceiling, so a bug here is a crash in the log and
    not a limit that drifts upward unseen.
    """
    try:
        _handle(conn, allow, log, tls, key)
    finally:
        gate.release()


def _server_context(cert: Path, key: Path) -> ssl.SSLContext:
    """The context the proxy presents to the reviewer.

    `http/1.1` alone in ALPN, so the client cannot negotiate HTTP/2 and leave this
    proxy with a framing layer it does not parse — measured: the client offers `h2`
    and `http/1.1` and accepts the downgrade.
    """
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(str(cert), str(key))
    ctx.set_alpn_protocols(["http/1.1"])
    return ctx


def serve(
    sock_path: Path,
    allow: str,
    log: Path | None,
    ready: Path | None,
    tls: ssl.SSLContext | None = None,
    key: str | None = None,
) -> int:
    """Listen on a Unix socket and forward only `allow`."""
    if sock_path.exists():
        sock_path.unlink()
    listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    # Bind first, then narrow the mode: between bind and chmod the socket exists
    # with the process umask, and the directory it sits in is 0o700, so the
    # window is not reachable by another user. The chmod is belt to that brace.
    listener.bind(str(sock_path))
    sock_path.chmod(0o600)
    listener.listen(BACKLOG)
    gate = threading.BoundedSemaphore(MAX_CONNECTIONS)
    if ready is not None:
        ready.write_text("ready\n", encoding="utf-8")
    while True:
        try:
            conn, _ = listener.accept()
        except OSError:
            break
        # Non-blocking: past the limit the connection is refused now and recorded,
        # which is a bound. Blocking here would accept it and hold it, which is a
        # queue — the reviewer would still get every connection it asked for, just
        # later, and the log would say nothing (ruling 3).
        if not gate.acquire(blocking=False):
            _record(log, f"REFUSED (at the {MAX_CONNECTIONS}-connection limit) {allow}")
            with contextlib.suppress(OSError):
                conn.sendall(b"HTTP/1.1 503 Service Unavailable\r\n\r\n")
            with contextlib.suppress(OSError):
                conn.close()
            continue
        threading.Thread(
            target=_serve_one, args=(conn, allow, log, gate, tls, key), daemon=True
        ).start()
    return 0


def forward(sock_path: Path, port: int, ready: Path | None = None) -> int:
    """Listen on loopback inside the sandbox and hand each connection to the socket."""
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind(("127.0.0.1", port))
    listener.listen(BACKLOG)
    # Bounded on this side too. The threads are inside the sandbox but they are
    # the host's threads, and each one holds a slot of `serve`'s bound open, so
    # leaving this side unbounded would make the ceiling on the other side the
    # only one — and this is the side the reviewer connects to directly.
    gate = threading.BoundedSemaphore(MAX_CONNECTIONS)
    # **The ready file is written after `listen`, and the caller waits for it.**
    # Without it the reviewer races its own forwarder: `claude` starts, resolves
    # `HTTPS_PROXY`, and gets `ECONNREFUSED` because nothing is bound yet — which
    # presents as an API failure and costs a no-verdict, naming the wrong cause.
    # A sleep would be the other answer and is the one that reads as working
    # until the machine is loaded.
    if ready is not None:
        ready.write_text("ready\n", encoding="utf-8")
    sys.stderr.write(f"pr-review-proxy: forwarding 127.0.0.1:{port}\n")
    sys.stderr.flush()

    def pump(conn: socket.socket) -> None:
        try:
            try:
                up = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                up.connect(str(sock_path))
            except OSError:
                conn.close()
                return
            conn.settimeout(IDLE_TIMEOUT)
            up.settimeout(IDLE_TIMEOUT)
            with up:
                _tunnel(conn, up)
            conn.close()
        finally:
            gate.release()

    while True:
        try:
            conn, _ = listener.accept()
        except OSError:
            break
        if not gate.acquire(blocking=False):
            # No HTTP status here: this side is a byte pipe and the client has
            # not spoken yet, so closing is the only answer it can read. The
            # refusal is on stderr, which the hook captures.
            sys.stderr.write(
                f"pr-review-proxy: refused a connection at the {MAX_CONNECTIONS} limit\n"
            )
            sys.stderr.flush()
            with contextlib.suppress(OSError):
                conn.close()
            continue
        threading.Thread(target=pump, args=(conn,), daemon=True).start()
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)

    s = sub.add_parser("serve", help="host side: Unix socket, one allowed destination")
    s.add_argument("--socket", required=True)
    s.add_argument("--allow", required=True, help="the one host:port that may be reached")
    s.add_argument("--log", default=None, help="where refused destinations are recorded")
    s.add_argument("--ready", default=None, help="written once the socket is listening")
    # Both or neither (ruling 1). One alone would start a proxy that splices the
    # tunnel unopened while the hook believes its requests are being checked, which
    # is worse than the state before this commit: there the claim matched the code.
    s.add_argument("--leaf-cert", default=None, help="certificate to present for --allow")
    s.add_argument("--leaf-key", default=None, help="its private key; never inside the sandbox")
    # **A descriptor, not a value** (F2). The key has to be compared against the one
    # each request carries, and `/proc/<pid>/cmdline` is world-readable — the same
    # reason the hook hands it to `bwrap` through `--args` on an fd rather than on a
    # command line. The hook writes it to the fd and closes it; nothing else reads
    # it, and it never reaches the filesystem.
    s.add_argument(
        "--key-fd", type=int, default=None, help="file descriptor carrying the reviewer's key"
    )

    f = sub.add_parser("forward", help="sandbox side: loopback port to the Unix socket")
    f.add_argument("--socket", required=True)
    f.add_argument("--port", type=int, required=True)
    f.add_argument("--ready", default=None, help="written once the port is listening")

    args = parser.parse_args(argv)
    if args.mode == "serve":
        allow = str(args.allow).lower()
        if allow != _target_of(f"CONNECT {allow} HTTP/1.1\r\n\r\n".encode()):
            # The allowed target is held to the same grammar as a request, so a
            # destination this proxy could never match cannot be configured. A
            # proxy that allows a string no request can equal refuses everything
            # while reading as though it permits something.
            sys.stderr.write(f"pr-review-proxy: --allow {args.allow!r} is not a host:port\n")
            return 2
        if bool(args.leaf_cert) != bool(args.leaf_key):
            sys.stderr.write("pr-review-proxy: --leaf-cert and --leaf-key go together\n")
            return 2
        tls = None
        if args.leaf_cert:
            try:
                tls = _server_context(Path(args.leaf_cert), Path(args.leaf_key))
            except (OSError, ssl.SSLError) as exc:
                # Not a fallback to splicing: a proxy that cannot open the TLS
                # cannot check a request, and H-1 says that is a refusal, not a
                # quieter mode of working.
                sys.stderr.write(f"pr-review-proxy: cannot load the leaf: {exc}\n")
                return 2
        key = None
        if args.key_fd is not None:
            # Closed as soon as it is read, so the key cannot be read back out of
            # `/proc/<pid>/fd`. Measured consequence worth knowing: with fd 0 closed
            # the listening socket takes descriptor 0, since the kernel hands out
            # the lowest free one — so `sys.stdin` is backed by a closed descriptor
            # from here on. Nothing below reads it.
            try:
                with os.fdopen(args.key_fd, encoding="utf-8") as fh:
                    key = fh.read().strip()
            except OSError as exc:
                sys.stderr.write(f"pr-review-proxy: cannot read --key-fd: {exc}\n")
                return 2
            if not key:
                # Empty is refused rather than treated as "no pinning": the hook
                # asked for the check by passing the descriptor, and a silent
                # downgrade to not checking is the shape H-1 forbids.
                sys.stderr.write("pr-review-proxy: --key-fd carried nothing\n")
                return 2
        return serve(
            Path(args.socket),
            allow,
            Path(args.log) if args.log else None,
            Path(args.ready) if args.ready else None,
            tls,
            key,
        )
    return forward(Path(args.socket), int(args.port), Path(args.ready) if args.ready else None)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
