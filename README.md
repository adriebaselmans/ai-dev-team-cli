# ai-dev-team-cli

Repository lifecycle CLI for projects built from `ai-dev-team-core`.

## What It Does

This CLI is useful even when you already work inside Codex or VS Code Copilot. It focuses on managing skeleton-based repositories rather than acting like a launcher shell.

The CLI helps you:

- bootstrap a new project from the latest `ai-dev-team-core` slim runtime footprint
- sync an existing ADT project to the latest upstream slim runtime footprint
- inspect workflow state, artifacts, and stored metadata
- run structural health checks against an ADT repository

Launcher preferences are still available as a convenience, but they are no longer the center of the product.

## Prerequisites

- Python 3.12+
- Git
- Optional: installed tools such as `codex`, `claude`, or `code`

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

## Commands

Interactive mode:

```powershell
adt
```

Subcommands:

```powershell
adt bootstrap C:\work\my-project --name "My Project" --stack "React + TypeScript"
adt sync-core C:\work\my-project
adt status C:\work\my-project
adt doctor C:\work\my-project
adt configure --default-agent "VS Code"
```

## First Run

On first start, the CLI creates a small preferences file at:

```text
%USERPROFILE%\.adt\config.yaml
```

This file stores only local CLI preferences. It does not store tokens and does not require a local skeleton clone.

## Intended Workflow

1. Run `adt bootstrap` for a new repository, or `adt sync-core` for an existing ADT project.
2. Let the CLI fetch the latest upstream skeleton from GitHub and stamp project metadata.
3. Open the target repo in your active Codex or VS Code Copilot workspace.
4. Use `adt status` and `adt doctor` to inspect workflow health and project structure over time.

## Notes

- The CLI is currently optimized for Windows.
- Bootstrapped repos receive a manifest-defined app-facing layout with framework internals isolated under `.ai-team/`.
- Sync removes the legacy top-level ADT framework directories (`framework/`, `flows/`, `agents/`, `team_orchestrator/`, `state/`) when present.
- `status` reads state and artifact files from disk only.
- `doctor` checks required ADT contract files and metadata provenance.
- Each bootstrapped or synced project records the upstream skeleton repo URL and exact commit in `.ai-team/framework/init-metadata.json`.
