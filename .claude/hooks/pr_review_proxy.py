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

**What this deliberately does not do, and what that leaves open.** It never opens
the TLS session: a CONNECT tunnel is spliced byte for byte, so the reviewer's
traffic to the API is private from the hook as well as from the network.

That leaves a route, and **this paragraph named the wrong one** until ruling 1 of
2026-12-31. It said "a reviewer told to put the diff in a message can do so" —
which is not exfiltration: such a message lands in the owner's own Anthropic
account and no attacker can read it. The route is anything that makes
**Anthropic's servers** fetch a destination the request names: the server tools
(`web_fetch`, `web_search`, `code_execution`), `mcp_servers`, a content block with
`source.type: "url"`, and the Files and Batches endpoints. A script the reviewer
runs can send its own request with the reviewer's key and `https://attacker/?d=…`
in a `web_fetch`, and the server fetches it — through this proxy, which sees
ciphertext.

Closing it means opening the TLS here and checking every request against an
allowlist, which is ledger item 49 and the next commit on this branch. It was
deferred to M8 while the channel was described wrongly, and a message only the
owner can read needs no mechanism — so the wrong description set the wrong plan.

Two modes, because the sandbox has no route to a host TCP port once the network
namespace is unshared:

    serve   --socket PATH --allow HOST:PORT --log PATH --ready PATH
            Runs on the host, outside the sandbox. Listens on a Unix socket,
            which is a file and therefore crosses into the sandbox through a
            bind mount rather than through the network.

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
import socket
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


def _handle(conn: socket.socket, allow: str, log: Path | None) -> None:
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
    conn: socket.socket, allow: str, log: Path | None, gate: threading.BoundedSemaphore
) -> None:
    """One connection, releasing its slot however it ends.

    `BoundedSemaphore` rather than `Semaphore` on purpose: a double release raises
    instead of quietly raising the ceiling, so a bug here is a crash in the log and
    not a limit that drifts upward unseen.
    """
    try:
        _handle(conn, allow, log)
    finally:
        gate.release()


def serve(sock_path: Path, allow: str, log: Path | None, ready: Path | None) -> int:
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
        threading.Thread(target=_serve_one, args=(conn, allow, log, gate), daemon=True).start()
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
        return serve(
            Path(args.socket),
            allow,
            Path(args.log) if args.log else None,
            Path(args.ready) if args.ready else None,
        )
    return forward(Path(args.socket), int(args.port), Path(args.ready) if args.ready else None)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
