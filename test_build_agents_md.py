import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("build-agents-md.py")


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, SCRIPT, *args], check=False, capture_output=True, text=True
    )


def test_snippets_in_order(tmp_path: Path) -> None:
    a, b = tmp_path / "A-v1.md", tmp_path / "B-v2.md"
    a.write_text("# A\n- alpha\n")
    b.write_text("# B\n- beta\n")
    out = run(str(a), str(b))
    assert out.returncode == 0
    text = out.stdout
    assert "from: A-v1.md B-v2.md" in text
    assert "@AGENTS-THIS.md" in text
    order = [
        "<!-- source: A-v1.md -->",
        "- alpha",
        "<!-- source: B-v2.md -->",
        "- beta",
    ]
    positions = [text.index(s) for s in order]
    assert positions == sorted(positions)


def test_missing_file(tmp_path: Path) -> None:
    out = run(str(tmp_path / "NOPE.md"))
    assert out.returncode == 1
    assert "NOPE.md" in out.stderr
