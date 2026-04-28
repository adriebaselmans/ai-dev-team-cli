from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
import filecmp
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Iterator


DEFAULT_SKELETON_REPO = "https://github.com/adriebaselmans/ai-dev-team-core.git"
DEFAULT_REF = ""  # empty = remote default branch

SKIP_PATTERNS = {".git", "__pycache__", ".tmp-pytest-workspace"}

# Skeleton-relative paths the CLI reads from / writes to.
SKELETON_ROOT = Path(".ai-team")
METADATA_RELPATH = SKELETON_ROOT / "framework" / "init-metadata.json"
STATE_RELPATH = SKELETON_ROOT / "runtime" / "state.json"
ARTIFACTS_DIR = Path("phase_artifacts")
MEMORY_RECORDS_DIR = SKELETON_ROOT / "memory" / "records"
AGENTS_FILE = Path("AGENTS.md")


@contextmanager
def cloned_skeleton(
    repo_url: str = DEFAULT_SKELETON_REPO,
    ref: str = DEFAULT_REF,
) -> Iterator[Path]:
    """Shallow-clone the skeleton repo, optionally at a specific ref."""
    with tempfile.TemporaryDirectory(prefix="adt-skeleton-") as temp_dir:
        clone_dir = Path(temp_dir) / "ai-dev-team-core"
        cmd = ["git", "clone", "--depth", "1"]
        if ref:
            cmd += ["--branch", ref]
        cmd += [repo_url, str(clone_dir)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            stderr = result.stderr.strip() or result.stdout.strip() or "git clone failed"
            ref_part = f" @ {ref}" if ref else ""
            raise RuntimeError(f"Could not fetch skeleton from {repo_url}{ref_part}: {stderr}")
        yield clone_dir


def get_skeleton_commit(skeleton_dir: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=skeleton_dir,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def get_skeleton_version(skeleton_dir: Path) -> str:
    version_file = skeleton_dir / "VERSION"
    if version_file.is_file():
        return version_file.read_text(encoding="utf-8").strip()
    return "unknown"


@dataclass
class CopyReport:
    added: list[str] = field(default_factory=list)
    modified: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)

    @property
    def total_changed(self) -> int:
        return len(self.added) + len(self.modified)


def _iter_skeleton_files(skeleton_dir: Path) -> Iterator[Path]:
    for path in skeleton_dir.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(skeleton_dir)
        if any(part in SKIP_PATTERNS for part in rel.parts):
            continue
        yield path


def copy_skeleton(skeleton_dir: Path, target_dir: Path, *, dry_run: bool = False) -> CopyReport:
    """Copy skeleton tree into target.

    Returns a report describing files that were added, modified, or left untouched.
    When ``dry_run`` is True, performs the same comparison without writing.
    """
    report = CopyReport()
    target_dir.mkdir(parents=True, exist_ok=True)
    for src in _iter_skeleton_files(skeleton_dir):
        rel = src.relative_to(skeleton_dir)
        dest = target_dir / rel
        if dest.is_file():
            if filecmp.cmp(src, dest, shallow=False):
                report.unchanged.append(str(rel).replace("\\", "/"))
                continue
            report.modified.append(str(rel).replace("\\", "/"))
        else:
            report.added.append(str(rel).replace("\\", "/"))
        if not dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
    return report


def stamp_metadata(
    target_dir: Path,
    *,
    skeleton_commit: str,
    skeleton_version: str,
    skeleton_ref: str = "",
    project_name: str | None = None,
    skeleton_repo: str = DEFAULT_SKELETON_REPO,
    target_stack: str | None = None,
) -> Path:
    metadata_path = target_dir / METADATA_RELPATH
    metadata_path.parent.mkdir(parents=True, exist_ok=True)

    data: dict[str, Any] = {}
    if metadata_path.is_file():
        try:
            data = json.loads(metadata_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            data = {}

    update: dict[str, Any] = {
        "skeleton_repo": skeleton_repo,
        "skeleton_commit": skeleton_commit,
        "skeleton_version": skeleton_version,
        "skeleton_ref": skeleton_ref,
    }
    if project_name is not None:
        update["name"] = project_name
    if target_stack is not None:
        update["target_stack"] = target_stack
    data.update(update)

    metadata_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return metadata_path


def read_metadata(project_dir: Path) -> dict[str, Any] | None:
    metadata_path = project_dir / METADATA_RELPATH
    if not metadata_path.is_file():
        return None
    try:
        return json.loads(metadata_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def is_adt_project(project_dir: Path) -> bool:
    return (project_dir / AGENTS_FILE).is_file() and (project_dir / SKELETON_ROOT).is_dir()
