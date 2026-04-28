# ai-dev-team-cli

Terminal frontend for the [`ai-dev-team-core`](https://github.com/adriebaselmans/ai-dev-team-core) skeleton.

## What It Does

- Create a new project from the latest skeleton on GitHub
- Pin to a specific branch or tag (e.g. `release/3.1`)
- Update the skeleton in an existing project (with diff preview)
- Launch your AI agent (Claude Code, Copilot CLI, VS Code, or a custom command)
- Inspect project status without spending tokens

## Prerequisites

- Python 3.12+
- Git
- Optional: an installed AI agent (`claude`, `copilot`, or `code`)

## Run From This Repo

Windows:
```bat
start.bat
```

macOS / Linux:
```bash
./start.sh
```

## Install Globally

```powershell
pip install -e .
adt
```

If `adt` isn't on `PATH`:
```powershell
python -m adt
```

## Interactive Menu

The default invocation (`adt` with no arguments) opens a menu:

- Create new project
- Open existing project
- Update skeleton
- Show project status
- Configure
- Exit

## Non-Interactive Commands

```powershell
# Create a project pinned to a release branch, no agent launched
adt create --name demo --target .\demo --stack "Python 3.12" --ref release/3.1

# Refresh the skeleton in an existing project (preview unless --yes)
adt update --project .\demo --ref release/3.1
adt update --project .\demo --yes

# Print status (read-only, no tokens)
adt status --project .\demo
```

## Configuration

Preferences are stored at:
```text
%USERPROFILE%\.adt\config.yaml   (Windows)
~/.adt/config.yaml               (macOS / Linux)
```

Stored fields:
- `default_agent` — `Claude Code`, `Copilot CLI`, `VS Code`, or `Custom`
- `custom_agent_command` — used when `default_agent` is `Custom` (parsed with `shlex`)
- `default_skeleton_ref` — branch/tag the menu pre-fills

## How It Works

On every create/update the CLI:

1. Performs a shallow `git clone` of the skeleton repo (optionally `--branch <ref>`)
2. Copies all files except `.git/`, `__pycache__/`, and `.tmp-pytest-workspace/`
3. Stamps `.ai-team/framework/init-metadata.json` with the exact upstream commit, version, and ref
4. Runs the project's own `init.py` if present
5. (Create only) Optionally launches the chosen AI agent

The skeleton tree under `.ai-team/` and `phase_artifacts/` is the same layout the core repo ships.

## Tests

```powershell
pip install -e ".[dev]"
pytest -q
```
