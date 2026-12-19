# Base dev container (meetup example)

## Prerequisites

Install on your machine:

- a container engine: **Docker Desktop**, **Podman** or **Docker Engine** (Linux);
- Visual Studio Code with the
  [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
  (`ms-vscode-remote.remote-containers`).

With Podman, set `dev.containers.dockerPath` to `podman` in the VS Code settings.

## Usage

Open the folder in VS Code, then run "Dev Containers: Reopen in Container".

1. **Image**: Microsoft `devcontainers/python:3.14-bookworm`
2. Example **feature**: GitHub CLI (`gh`)
3. **`.env`**: `.devcontainer/.env` (created from `.env.example`) is loaded with `--env-file`
4. **Named volumes** for the Python cache (`~/.cache`: pip and uv) and for Claude Code (`~/.claude`)
5. **Mount** of the host's `~/.ssh`, read-only
6. **postCreate** (`.devcontainer/setup.sh`): jq, uv, prek, then `uv sync` (including SQLFluff) and the hooks

Run the app:

```bash
uv run streamlit run src/demo/app.py    # http://localhost:8501
```
