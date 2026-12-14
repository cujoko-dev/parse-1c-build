"""Shared subprocess helpers for running external tools with suppressed stdout."""

import os
import subprocess
import sys


class ToolFailed(subprocess.CalledProcessError):
    """Non-zero exit from an external tool.

    ``str()`` includes stderr. Callers that only log the exception (the CLI,
    diff-1c, git hooks) otherwise see the exit code and lose the tool's reason.
    """

    def __str__(self) -> str:
        message = super().__str__().rstrip(".")
        detail = _decode_tool_stderr(self.stderr)
        if detail:
            return f"{message}: {detail}"
        return super().__str__()


def _decode_tool_stderr(stderr: bytes | str | None) -> str:
    """Decode native-tool stderr.

    v8unpack and gcomp write ``cerr`` in the Windows ANSI code page. CPython
    UTF-8 mode reports that locale as UTF-8, which mangles non-ASCII paths.
    """
    if not stderr:
        return ""
    if isinstance(stderr, str):
        return stderr.strip()
    if sys.platform == "win32":
        text = stderr.decode("mbcs")
    else:
        text = stderr.decode("utf-8", errors="replace")
    return text.strip()


def run_silent(args: list[str]) -> int:
    """Run subprocess with stdout suppressed. Returns exit code."""
    with open(os.devnull, "w", encoding="utf-8") as devnull:
        return subprocess.call(args, stdout=devnull)


def check_silent(args: list[str]) -> None:
    """Run subprocess with stdout suppressed; raise on non-zero exit.

    stderr is captured and attached to ``ToolFailed`` so the tool's own
    message stays with the exception instead of only appearing on the
    inherited console.
    """
    completed = subprocess.run(
        args,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        check=False,
    )
    if completed.returncode != 0:
        raise ToolFailed(completed.returncode, args, stderr=completed.stderr)
