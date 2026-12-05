"""The reply format: files written as one stream, and read back.

A stream holds each file after a line of its own naming its path,
between ===== and =====. A prompt's context is written in it; a chat's
reply with task files is read from it. A patch reply holds a commit
message line and a unified diff, fenced or not.
"""

import re
import sys

from workplan.git import Fail

FILE_HEADER = re.compile(r"^=====\s*(\S+)\s*=====\s*$", re.M)
FENCE = re.compile(r"^```(?:diff|patch)?[ \t]*\n(.*?)^```", re.S | re.M)
OMITTED = re.compile(r"^=====\s*\S+\s+\(left out: [^)]*\)\s*=====\s*\n?", re.M)


def block(path, text: str) -> str:
    """One file in the stream."""
    return f"===== {path} =====\n{text.rstrip()}\n"


def omitted(path, reason: str) -> str:
    """A file named in the stream and left out of it."""
    return f"===== {path} (left out: {reason}) ====="


def files(text: str) -> dict[str, str]:
    """Every file in a stream, keyed by path; a fence around a file is
    dropped. Text before the first path line, and the lines of files
    left out, are ignored."""
    parts = FILE_HEADER.split(OMITTED.sub("", text))
    found = {}
    for path, body in zip(parts[1::2], parts[2::2]):
        body = re.sub(r"^\s*```[a-z]*\n|\n```\s*$", "", body.strip("\n"))
        found[path] = body.strip("\n") + "\n"
    return found


def patch(text: str, tid: str) -> tuple[str, str]:
    """The commit message line and the diff in a patch reply. The diff is
    the first fenced block holding one, else the text from its first
    line. The message is the first line before it that starts with a
    task id of the workplan; it may name another task."""
    diff, start = "", len(text)
    for m in FENCE.finditer(text):
        if re.search(r"^(diff --git|--- )", m[1], re.M):
            diff, start = m[1], m.start()
            break
    if not diff:
        m = re.search(r"^(diff --git|--- )", text, re.M)
        diff, start = (text[m.start():], m.start()) if m else ("", start)
    if diff and not diff.endswith("\n"):
        diff += "\n"

    message = ""
    wid = tid.rsplit("/", 1)[0]
    for line in text[:start].splitlines():
        line = line.strip().strip("`")
        line = re.sub(r"^(COMMIT_MSG|Commit message)\s*:\s*", "", line, flags=re.I)
        if re.match(rf"{re.escape(wid)}/\d{{4}} ", line):
            message = line
            break
    return message, diff


def read(source: str | None, interactive: bool) -> str:
    """A reply: on the CLI, the file named, or standard input when none
    is or it is -; over HTTP, the text itself. A request never names a
    file."""
    if not interactive:
        if not source:
            raise Fail("the reply is empty")
        return source
    if source and source != "-":
        try:
            return open(source).read()
        except OSError as e:
            raise Fail(f"{source}: {e.strerror}") from e
    return sys.stdin.read()
