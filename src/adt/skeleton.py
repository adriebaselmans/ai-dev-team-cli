from __future__ import annotations

from contextlib import contextmanager
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Iterator

import yaml


DEFAULT_SKELETON_REPO = "https://github.com/adriebaselmans/ai-dev-team-core.git"


SKIP_PATTERNS = {".git"}
BOOTSTRAP_MANIFEST = Path(".ai-team/framework/runtime/bootstrap-manifest.yaml")
LEGACY_FRAMEWORK_PATHS = [
    Path("framework"),
    Path("flows"),
    Path("agents"),
    Path("team_orchestrator"),
    Path("state"),
]


@contextmanager
def cloned_latest_skeleton(repo_url: str = DEFAULT_SKELETON_REPO) -> Iterator[Path]:
    with tempfile.TemporaryDirectory(prefix="adt-skeleton-") as temp_dir:
        clone_dir = Path(temp_dir) / "ai-dev-team-core"
        result = subprocess.run(
            ["git", "clone", "--depth", "1", repo_url, str(clone_dir)],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            stderr = result.stderr.strip() or result.stdout.strip() or "git clone failed"
            raise RuntimeError(f"Could not fetch latest skeleton from {repo_url}: {stderr}")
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


def load_bootstrap_manifest(skeleton_dir: Path) -> dict[str, Any]:
    manifest_path = skeleton_dir / BOOTSTRAP_MANIFEST
    if not manifest_path.is_file():
        raise RuntimeError(f"Skeleton is missing bootstrap manifest: {BOOTSTRAP_MANIFEST}")
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
    if not isinstance(manifest, dict):
        raise RuntimeError(f"Bootstrap manifest {BOOTSTRAP_MANIFEST} must contain a mapping.")
    include_paths = manifest.get("include_paths", [])
    if not isinstance(include_paths, list) or not include_paths:
        raise RuntimeError(f"Bootstrap manifest {BOOTSTRAP_MANIFEST} must define include_paths.")
    return manifest


def bootstrap_include_paths(skeleton_dir: Path) -> list[Path]:
    manifest = load_bootstrap_manifest(skeleton_dir)
    include_paths: list[Path] = []
    for raw_path in manifest["include_paths"]:
        if not isinstance(raw_path, str) or not raw_path.strip():
            raise RuntimeError(f"Bootstrap manifest {BOOTSTRAP_MANIFEST} contains an invalid include path.")
        include_path = Path(raw_path.rstrip("/\\"))
        source = skeleton_dir / include_path
        if not source.exists():
            raise RuntimeError(f"Bootstrap include path does not exist in the skeleton: {include_path}")
        include_paths.append(include_path)
    return include_paths


def copy_skeleton(skeleton_dir: Path, target_dir: Path) -> int:
    copied = 0
    for relative_path in bootstrap_include_paths(skeleton_dir):
        item = skeleton_dir / relative_path
        dest = target_dir / relative_path
        if item.is_dir():
            shutil.copytree(item, dest, dirs_exist_ok=True)
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dest)
        copied += 1
    return copied


def cleanup_legacy_framework_layout(target_dir: Path) -> list[str]:
    removed: list[str] = []
    for relative_path in LEGACY_FRAMEWORK_PATHS:
        path = target_dir / relative_path
        if not path.exists():
            continue
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
        removed.append(str(relative_path))
    return removed


def stamp_metadata(
    target_dir: Path,
    *,
    skeleton_commit: str,
    skeleton_version: str,
    project_name: str,
    skeleton_repo: str = DEFAULT_SKELETON_REPO,
    target_stack: str = "",
) -> Path:
    metadata_path = target_dir / ".ai-team" / "framework" / "init-metadata.json"
    metadata_path.parent.mkdir(parents=True, exist_ok=True)

    data: dict[str, Any] = {}
    if metadata_path.is_file():
        data = json.loads(metadata_path.read_text(encoding="utf-8"))

    data.update({
        "name": project_name,
        "skeleton_repo": skeleton_repo,
        "skeleton_commit": skeleton_commit,
        "skeleton_version": skeleton_version,
        "target_stack": target_stack,
    })

    metadata_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return metadata_path


def read_metadata(project_dir: Path) -> dict[str, Any] | None:
    metadata_path = project_dir / ".ai-team" / "framework" / "init-metadata.json"
    if not metadata_path.is_file():
        return None
    return json.loads(metadata_path.read_text(encoding="utf-8"))


def is_adt_project(project_dir: Path) -> bool:
    return (project_dir / "AGENTS.md").is_file() and (project_dir / ".ai-team").is_dir()
