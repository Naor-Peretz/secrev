#!/usr/bin/env python3
"""Emit a user-visible note and permit the call. The text arrives on stdin.

The third member of the family: `hook_input.py` reads a payload, `hook_ask.py`
puts a decision in front of the human, and this says something to them without
stopping anything.

**`systemMessage` and not stderr, which is the whole reason this file exists.**
A `PreToolUse` hook that exits 0 has its stderr discarded -- it reaches neither
the user nor the model, and is readable only with debug logging on. So the
obvious spelling of "warn but allow", `echo ... >&2; exit 0`, is not a warning
at all: it is silence with a comment in it. `systemMessage` is the one field
the protocol shows to the user on a permitted call.

**No `permissionDecision`.** This deliberately does not answer `allow`, which
would short-circuit the ordinary permission system -- the `ask` rules in
`settings.json` among them. The guard has nothing further to say; it is not
entitled to speak for every other rule that might.
"""

from __future__ import annotations

import json
import sys


def main() -> int:
    note = sys.stdin.read()
    if not note.strip():
        sys.stderr.write("hook_note.py: empty note — refusing to emit\n")
        return 2
    json.dump({"systemMessage": note.strip()}, sys.stdout)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
