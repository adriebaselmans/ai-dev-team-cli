# ai-dev-team-cli

Terminal frontend for the AI Dev Team skeleton.

## What It Does

This CLI helps you:

- create a new project repository
- copy the `ai-dev-team-core` skeleton into that repository
- launch an AI agent such as Codex, Claude Code, or VS Code in that project
- inspect project status without using tokens

The CLI is intended to work with a local clone of `ai-dev-team-core`.

## Prerequisites

- Python 3.12+
- A local clone of `ai-dev-team-core`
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

On first start, the CLI asks for the path to your local `ai-dev-team-core` clone, for example:

```text
C:\github\ai-dev-team-core
```

That value is stored in:

```text
%USERPROFILE%\.adt\config.yaml
```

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
4. Let it copy the dev team skeleton into the repository.
5. Launch your selected AI tool in that repository.
6. The AI picks up `AGENTS.md` from the repo and works with the skeleton.

## Notes

- The CLI is currently optimized for Windows.
- `Show project status` reads state and artifact files from disk only.
- The repo-local launcher is designed to avoid global setup friction while iterating on the CLI itself.
