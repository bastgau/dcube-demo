# Demo: pure Python business logic, served by Azure Functions (and elsewhere)

Targets: Azure Functions, AWS Lambda, a Google Cloud Run service and Vercel Functions, all running
the same FastAPI app. Vercel is the only target with a free plan (Hobby).

**The scenario**: a `GET /stats?from=2000` call downloads the monthly CO2 record from Mauna Loa
(NOAA, a CSV of about 40 KB republished on GitHub by the open source project
[datasets/co2-ppm](https://github.com/datasets/co2-ppm)), computes statistics and returns them as
JSON: increase since the chosen year, minimum and maximum, median, mean by decade, average yearly
increase over 10 years. An invalid parameter returns 400, an unreachable source 502.

The **business logic** (`src/application`) is pure Python, **with no dependency at all** (standard
library: `urllib`, `csv`, `statistics`). The **HTTP layer** (`src/http_api`) is written once with
FastAPI. Each folder under `src/providers/` only plugs that app into its platform: `AsgiFunctionApp`
on Azure, `Mangum` on AWS Lambda, `uvicorn` on Cloud Run, nothing on Vercel.

## Prerequisites

Everything runs in a dev container: install on your machine

- a container engine: **Docker Desktop**, **Podman** or **Docker Engine** (Linux);
- Visual Studio Code with the
  [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
  (`ms-vscode-remote.remote-containers`).

Open the folder in VS Code, then run **Dev Containers: Reopen in Container**. The first build takes a
few minutes: `.devcontainer/setup.sh` installs the tools. With Podman, set `dev.containers.dockerPath`
to `podman` in the VS Code settings.

## What was verified, and what was not

**Verified on December 16, 2026**, in the dev container (Linux ARM64):

- `uv run pytest`: 14 tests pass, without network.
- With the real file, locally: Azure (`func start`), Cloud Run (`uvicorn`), Lambda (emulated Function
  URL events) and Vercel (`vercel dev`).

**Not verified:** none of the four deployments. In particular: the Cloud Run build from the
`Procfile` and `.python-version`, the Vercel `index.py` entrypoint in production, and `sam build` without Docker.

## Structure

```
src/application/                <- THE BUSINESS LOGIC: pure Python, standard library, no cloud import
  analysis.py                   <- pure computations: CSV text -> statistics
  parameters.py                 <- validation of ?from=
  source.py                     <- download (urllib), the only I/O of the business logic
  service.py                    <- compute_statistics() chains the three; called by the adapters
src/http_api/                   <- THE HTTP LAYER: the FastAPI app (GET /stats, GET /file, errors, /docs)
src/providers/azure/            <- AZURE FUNCTIONS: function_app.py (AsgiFunctionApp), host.json
src/providers/amazon/           <- AWS LAMBDA: handler.py (Mangum) + template.yaml (SAM)
src/providers/google/           <- CLOUD RUN service: main.py + Procfile (uvicorn)
src/providers/vercel/           <- VERCEL: index.py (detected as a FastAPI app)
tests/application/              <- business logic tests
tests/providers/                <- adapter tests, without cloud or network
pyproject.toml                  <- dependencies = [] + ruff rule that bans azure/boto3/google
                                   in src/application (allowed in src/providers)
scripts/build.sh                <- copies src/application and src/http_api into each src/providers/<cloud>
scripts/deploy-*.sh             <- one CLI deployment per cloud
demo.sh                         <- same requests sent to each URL
```

Each `src/providers/<cloud>` folder is the root of what gets deployed to that cloud.
`scripts/build.sh` copies the shared code into it: the deploy and start scripts run it (`--quiet`);
the copies are ignored by git. Locally, `uv sync` installs it in editable mode: no copy needed.

## Vercel, the free option (checked on December 15, 2026 in the Vercel docs)

- **Price**: the Hobby plan is free. Per month: 1,000,000 invocations, 4 h of active CPU,
  360 GB-hrs of memory. Beyond that, the team can be paused for 30 days.
- **Python**: 3.12 (default), 3.13 and 3.14. The project pins 3.13 with
  `src/providers/vercel/.python-version`.
- **Useful limits**: 300 s per request, 1 h of logs.
- **Not verified**: that no credit card is asked at sign-up, and the non-commercial use terms of
  the Hobby plan.

## Dev container

Taken from the `base` branch (see `.devcontainer/devcontainer.json` and `.devcontainer/setup.sh`):
Microsoft Python image, `.env` loaded with `--env-file`, named volumes for the Python cache and for
Claude Code (`~/.claude`), the host's `~/.ssh` mounted read-only, jq, uv, prek, SQLFluff, ruff /
sqlfluff / prettier hooks, VS Code extensions, and `scripts/clear-workspace.sh` to start again from
scratch.

Added for the demo: Azure Functions Python **3.13** image (from shibayan/devcontainers) with Core
Tools pinned to **4.13.0** (4.14.0 and later are broken on Linux ARM64, see
Azure/azure-functions-core-tools#5772), AWS CLI and Node.js
features, then in `setup.sh`: AWS SAM CLI, Azure CLI, Azure Functions Core Tools, Vercel CLI, Google Cloud CLI
and zip. Forwarded ports: 3000 (vercel dev), 7071 (func start), 8080 (functions-framework). Two more
prek hooks: the business logic guard rail and pytest.

## Locally

```bash
uv sync                      # done by setup.sh in the dev container
uv run pytest                # business logic + adapters, no cloud, no network

scripts/start-all.sh         # everything below at once, Ctrl+C stops all
scripts/stop-all.sh          # stops every local server still running (--list only shows them)
scripts/start-api.sh         # http://localhost:8000, FastAPI alone, without any provider
scripts/start-azure.sh       # http://localhost:7071
scripts/start-gcp.sh         # http://localhost:8080
scripts/start-amazon.sh      # http://localhost:3002
scripts/start-vercel.sh      # http://localhost:3000, requires `vercel login`

./demo.sh http://localhost:7071 http://localhost:8080
```

To debug, press F5 and pick the provider. Saving a file then stops the server. `/docs` shows the API
documentation.

The `bruno/` folder is a [Bruno](https://www.usebruno.com) collection with every call, one folder
per server (FastAPI, Azure, Google, Amazon, Vercel) plus one per deployed app (Vercel cloud, Azure cloud, Google cloud, AWS cloud). Run a request, a folder or the whole collection.

## Deploy (CLI)

```bash
az login && scripts/deploy-azure.sh       # Flex Consumption, remote build
scripts/deploy-aws.sh                     # SAM, public Function URL
scripts/deploy-gcp.sh                     # gcloud run deploy, Cloud Run service
vercel login && scripts/deploy-vercel.sh  # vercel deploy --prod (free Hobby plan)
```

Each script prints its cleanup command. Do not forget it after the meetup.

## Suggested run (5 min)

1. The business logic: `src/application/analysis.py`, classic data Python (`csv`, `statistics`),
   then `uv run pytest`: tested without cloud and without network.
2. The HTTP layer, `src/http_api`, then the four adapters: a few lines each to plug it in.
3. Locally: `scripts/start-azure.sh`, then `./demo.sh http://localhost:7071`.
4. The cloud: `./demo.sh <azure-url> <aws-url> <gcp-url> <vercel-url>` (deployed the day before),
   same JSON everywhere, only `provider` changes.
5. The violation: add `import azure.functions` in `src/application`, the commit is refused.

## Where it gets tricky (good discussion topics)

- **Outbound network**: each call downloads the file again. If the source is slow or down, the API
  returns 502. Classic fix: a cache (for example a timer that drops the result in a storage),
  deliberately left out of the demo.
- **Size**: the file is 40 KB. With a file of several hundred MB, memory and the maximum duration of
  a function become the real limits (300 s on Vercel Hobby, verified; 230 s for an HTTP response on
  Azure Functions, figure taken from demo 1 and not re-checked).
