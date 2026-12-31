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

What the allowlist is made of is **measured**, not read off the API documentation:
one `claude -p` through a proxy holding a throwaway leaf, with the request's shape
recorded and its content never. Documentation would give the set of things the API
*accepts*, which is the opposite of what an allowlist wants.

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
import json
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
# **Every value here was read out of a measured run**, not out of the API
# documentation: one `claude -p` through a proxy holding a leaf signed by a
# throwaway CA, with the request's shape recorded and its content never. What the
# documentation would have given is the set of things the API *accepts*, which is
# the opposite of what an allowlist wants.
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

# A tool with no `type` is a client-side tool whose results this client computes.
# Any other `type` is a server tool — `web_fetch`, `web_search`, `code_execution` —
# and a server tool is the channel. All twelve tools in the measured request had
# no `type` at all.
ALLOWED_TOOL_TYPES = frozenset({None, "custom"})

# Content blocks, anywhere a content list appears. `image` and `document` are
# permitted only with an inline source, because `source.type: "url"` and `"file"`
# both make the server fetch something.
ALLOWED_BLOCK_TYPES = frozenset(
    {"text", "tool_use", "tool_result", "thinking", "redacted_thinking", "image", "document"}
)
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
MAX_BODY = 8 * 1024 * 1024
# The head of the inner request, after the TLS is open. Larger than a CONNECT head
# because `anthropic-beta` alone is 300 bytes and there are 26 headers.
MAX_REQUEST_HEAD = 65536

# The key `_parse_head` records a duplicated header under. A colon cannot occur in
# a header name — `_parse_head` splits on the first one — so this can never
# collide with a name a request supplies.
_DUPLICATE = "duplicate:header"

_log_lock = threading.Lock()


def _record(log: Path | None, line: str) -> None:
    """Append one line to the refusal log, if there is one.

    Refusals are the point of the log: a destination the reviewer asked for and
    did not get is the only evidence of what it tried, and the owner's check list
    reads this file after a real review. Under a lock because every connection
    gets its own thread.
    """
    if log is None:
        return
    with _log_lock:
        with log.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")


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
        if kind not in ALLOWED_BLOCK_TYPES:
            return f"{where} block type {kind!r}"
        source = block.get("source")
        if isinstance(source, dict):
            stype = source.get("type")
            if stype not in ALLOWED_SOURCE_TYPES:
                return f"{where} block {kind!r} with source.type {stype!r}"
        elif source is not None:
            return f"{where} block {kind!r} with a non-object source"
        if kind == "tool_result":
            nested = _blocks(block.get("content"), f"{where}/tool_result")
            if nested is not None:
                return nested
    return None


def _url_sources(node: object) -> str | None:
    """A second pass for a `source` that names a destination, anywhere at all.

    `_blocks` covers the places a content block is supposed to appear. This covers
    the places it is not, and it exists for the same reason `REFUSED_BODY_KEYS`
    names its two keys rather than relying on the top-level set: the shape that
    makes the server fetch something is `source.type` other than inline, and
    checking it only where blocks are expected is a denylist over locations.
    """
    if isinstance(node, dict):
        source = node.get("source")
        if isinstance(source, dict) and source.get("type") not in ALLOWED_SOURCE_TYPES:
            return f"source.type {source.get('type')!r} outside a content list"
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


def _body_refusal(body: bytes) -> str | None:
    """Why this `/v1/messages` body may not be forwarded, or None.

    Unparseable JSON is refused: a body this proxy could not read is one it cannot
    have checked, which is H-1 in the same shape as `_read_head` returning b"".
    """
    try:
        payload = json.loads(body)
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
            if tool.get("type") not in ALLOWED_TOOL_TYPES:
                return f"server tool type {tool.get('type')!r}"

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
            reason = _blocks(message.get("content"), f"messages[{i}]")
            if reason is not None:
                return reason
    return _url_sources(payload)


def _header_refusal(headers: dict[str, str]) -> str | None:
    """Why these request headers may not be forwarded, or None."""
    if _DUPLICATE in headers:
        return f"header {headers[_DUPLICATE]} appears more than once"
    if "transfer-encoding" in headers:
        return "Transfer-Encoding is set, and a chunked body is not checked here"
    betas = [b.strip() for b in headers.get("anthropic-beta", "").split(",") if b.strip()]
    unknown = sorted(set(betas) - ALLOWED_BETAS)
    if unknown:
        return f"unmeasured anthropic-beta: {', '.join(unknown)}"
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
        reason = _header_refusal(headers)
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
            reason = _body_refusal(body)
            if reason is not None:
                # The reason and never the body: it carries the code under review
                # and the prompt, and a log is not where either belongs (ruling 1).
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
    conn: socket.socket, allow: str, log: Path | None, tls: ssl.SSLContext | None = None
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
                _inspect(conn, upstream, head, allow, log, tls)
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
) -> None:
    """One connection, releasing its slot however it ends.

    `BoundedSemaphore` rather than `Semaphore` on purpose: a double release raises
    instead of quietly raising the ceiling, so a bug here is a crash in the log and
    not a limit that drifts upward unseen.
    """
    try:
        _handle(conn, allow, log, tls)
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
        threading.Thread(target=_serve_one, args=(conn, allow, log, gate, tls), daemon=True).start()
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
        return serve(
            Path(args.socket),
            allow,
            Path(args.log) if args.log else None,
            Path(args.ready) if args.ready else None,
            tls,
        )
    return forward(Path(args.socket), int(args.port), Path(args.ready) if args.ready else None)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
