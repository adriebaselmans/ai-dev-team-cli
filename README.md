# ai-dev-team-cli

Terminal frontend for the AI Dev Team skeleton.

## What It Does

This CLI helps you:

- create a new project repository
- fetch the latest `ai-dev-team-core` skeleton from GitHub and copy it into that repository
- launch an AI agent such as Codex, Claude Code, or VS Code in that project
- inspect project status without using tokens

The CLI is intended to bootstrap projects from the latest upstream skeleton on GitHub.

## Prerequisites

- Python 3.12+
- Git
- Optional: installed AI tools such as `codex`, `claude`, or `code`

## Start Locally From This Repo

On Windows, run:

```bat
start.bat
```

This launches the CLI directly from the repository without requiring a global install.

## Alternative: Install The CLI

If you want a reusable command, install it in editable mode:

```powershell
pip install -e .
```

Then run:

```powershell
adt
```

If the `adt` command is not on `PATH`, use:

```powershell
python -m adt
```

## First Run

On first start, the CLI creates a small preferences file at:

```text
%USERPROFILE%\.adt\config.yaml
```

This file stores only CLI preferences such as your default AI launcher. It does not store or require a local skeleton clone.

## Main Menu

The CLI currently supports:

- Create new project
- Open existing project
- Show project status
- Configure

## Intended Workflow

1. Start the CLI.
2. Choose `Create new project` or `Open existing project`.
3. Point the CLI at a target repository.
4. Let it fetch the latest dev team skeleton from GitHub and copy it into the repository.
5. Launch your selected AI tool in that repository.
6. The AI picks up `AGENTS.md` from the repo and works with the skeleton.

## Notes

- The CLI is currently optimized for Windows.
- `Show project status` reads state and artifact files from disk only.
- The repo-local launcher is designed to avoid global setup friction while iterating on the CLI itself.
- Each created project records the upstream skeleton repo URL and exact commit in `framework/init-metadata.json`.
