"""stderr from v8unpack and gcomp must stay on the exception callers log."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from parse_1c_build.base import bundled_v8unpack_path
from parse_1c_build.process_utils import ToolFailed, check_silent


def test_check_silent_includes_stderr_text() -> None:
    with pytest.raises(ToolFailed) as exc_info:
        check_silent(
            [
                sys.executable,
                "-c",
                "import sys; sys.stderr.write('tool failed: sample\\n'); raise SystemExit(3)",
            ]
        )

    error = exc_info.value
    assert isinstance(error, subprocess.CalledProcessError)
    assert error.returncode == 3
    assert "tool failed: sample" in str(error)
    assert "exit status 3" in str(error)


def test_check_silent_returns_when_exit_code_is_zero() -> None:
    check_silent([sys.executable, "-c", "import sys; sys.stderr.write('noise\\n')"])


@pytest.mark.skipif(sys.platform != "win32", reason="Windows vendor binary")
def test_check_silent_reports_v8unpack_reason(tmp_path: Path) -> None:
    v8unpack = bundled_v8unpack_path()
    if v8unpack is None:
        pytest.skip("bundled v8unpack is not present")

    garbage = tmp_path / "garbage.cfe"
    garbage.write_bytes(b"not-a-container")
    missing = tmp_path / "нет-файла.cfe"

    with pytest.raises(ToolFailed) as not_v8:
        check_silent([str(v8unpack), "-P", str(garbage), str(tmp_path / "out")])
    message = str(not_v8.value)
    assert "is not V8 file" in message
    assert str(not_v8.value.returncode) in message

    with pytest.raises(ToolFailed) as not_found:
        check_silent([str(v8unpack), "-P", str(missing), str(tmp_path / "missing-out")])
    assert "нет-файла.cfe" in str(not_found.value)
    assert "not found" in str(not_found.value)
