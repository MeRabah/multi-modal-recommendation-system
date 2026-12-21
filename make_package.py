"""Build the folder required on the flash drive.

Only committed files are packaged, plus the video and the filled evaluation
forms, which stay out of Git. ``03_CODE`` becomes a Git repository of its own
with its full history. Usage::

    python make_package.py <group number>
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tarfile
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FOLDERS = ["01_REPORT", "02_DOCUMENTATION", "04_DEFENSE", "05_DATASETS", "06_PEER_EVALUATION", "07_EXTRA"]
NOT_IN_GIT = ["04_DEFENSE/demo_video.mp4"] + [f"06_PEER_EVALUATION/member{i}_evaluation.pdf" for i in (1, 2, 3)]


def git(*args: str, cwd: Path = ROOT) -> bytes:
    """Run a Git command and return its output."""
    return subprocess.run(["git", *args], cwd=cwd, check=True, stdout=subprocess.PIPE).stdout


def main() -> None:
    """Command-line entry point."""
    if len(sys.argv) != 2:
        sys.exit("usage: python make_package.py <group number>")
    if git("status", "--porcelain"):
        sys.exit("Commit your changes first: only committed files are packaged.")
    out = ROOT / "dist" / f"PROJECT_{sys.argv[1]}_Multimodal_Recommendation"
    if out.exists():
        sys.exit(f"{out} already exists; move it away first.")
    out.mkdir(parents=True)

    with tarfile.open(fileobj=BytesIO(git("archive", "HEAD", "--", *FOLDERS))) as tar:
        tar.extractall(out, filter="data")

    code = out / "03_CODE"
    commit = git("subtree", "split", "--quiet", "--prefix=03_CODE", "HEAD").decode().strip()
    git("init", "--quiet", "-b", "main", str(code))
    git("fetch", "--quiet", str(ROOT), commit, cwd=code)
    git("reset", "--quiet", "--hard", "FETCH_HEAD", cwd=code)

    for name in NOT_IN_GIT:
        if (ROOT / name).exists():
            shutil.copy2(ROOT / name, out / name)
        else:
            print(f"missing: {name}")
    print(f"ready: {out}\nNow compress this folder with WinRAR (only .rar is accepted).")


if __name__ == "__main__":
    main()
