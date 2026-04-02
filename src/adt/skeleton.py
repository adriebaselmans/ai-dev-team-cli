from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


SKIP_PATTERNS = {".git"}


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


def copy_skeleton(skeleton_dir: Path, target_dir: Path) -> int:
    copied = 0
    for item in skeleton_dir.iterdir():
        if item.name in SKIP_PATTERNS:
            continue
        dest = target_dir / item.name
        if item.is_dir():
            shutil.copytree(item, dest, dirs_exist_ok=True)
        else:
            shutil.copy2(item, dest)
        copied += 1
    return copied


def stamp_metadata(
    target_dir: Path,
    *,
    skeleton_commit: str,
    skeleton_version: str,
    project_name: str,
    target_stack: str = "",
) -> Path:
    metadata_path = target_dir / "framework" / "init-metadata.json"
    metadata_path.parent.mkdir(parents=True, exist_ok=True)

    data: dict[str, Any] = {}
    if metadata_path.is_file():
        data = json.loads(metadata_path.read_text(encoding="utf-8"))

    data.update({
        "name": project_name,
        "skeleton_commit": skeleton_commit,
        "skeleton_version": skeleton_version,
        "target_stack": target_stack,
    })

    metadata_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return metadata_path


def read_metadata(project_dir: Path) -> dict[str, Any] | None:
    metadata_path = project_dir / "framework" / "init-metadata.json"
    if not metadata_path.is_file():
        return None
    return json.loads(metadata_path.read_text(encoding="utf-8"))


def is_adt_project(project_dir: Path) -> bool:
    return (project_dir / "AGENTS.md").is_file() and (project_dir / "framework").is_dir()
