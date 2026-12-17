import hashlib
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("build-agents-md.py")


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, SCRIPT, *args], check=False, capture_output=True, text=True
    )


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


def test_snippets_in_order(tmp_path: Path) -> None:
    a, b = tmp_path / "A.md", tmp_path / "B.md"
    a.write_text("# A\n- alpha\n")
    b.write_text("# B\n- beta\n")
    out = run(str(a), str(b))
    assert out.returncode == 0
    text = out.stdout
    assert "from: A.md B.md" in text
    assert "@AGENTS-THIS.md" in text
    order = [
        f"<!-- source: A.md sha256:{sha(a)} -->",
        "- alpha",
        f"<!-- source: B.md sha256:{sha(b)} -->",
        "- beta",
    ]
    positions = [text.index(s) for s in order]
    assert positions == sorted(positions)


def test_missing_file(tmp_path: Path) -> None:
    out = run(str(tmp_path / "NOPE.md"))
    assert out.returncode == 1
    assert "NOPE.md" in out.stderr
