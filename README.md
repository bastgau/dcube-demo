# Demo: pure Python business logic, served by Azure Functions (and elsewhere)

Targets: Azure Functions, AWS Lambda, Google Cloud Run functions and Vercel Functions, with the same
two HTTP routes everywhere (GET /stats and GET /file). Vercel is the only target with a free plan (Hobby).

**The scenario**: a `GET /stats?from=2000` call downloads the monthly CO2 record from Mauna Loa
(NOAA, a CSV of about 40 KB republished on GitHub by the open source project
[datasets/co2-ppm](https://github.com/datasets/co2-ppm)), computes statistics and returns them as
JSON: increase since the chosen year, minimum and maximum, median, mean by decade, average yearly
increase over 10 years. An invalid parameter returns 400, an unreachable source 502.

The **business logic** (`src/application`) is pure Python, **with no dependency at all** (standard
library: `urllib`, `csv`, `statistics`). Everything that touches the cloud is in one **adapter** per
platform, under `src/providers/`. Everything lives in a single dev container, which installs the four
CLIs.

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

**Verified on December 15, 2026** (Python 3.13.18, uv, azure-functions 2.4.0, functions-framework 3.10.3, ruff 0.17.7):

- `uv run pytest`: 15 tests pass, without network (the download is faked). They cover the business
  logic and the four adapters, called as the platform would call them (`func.HttpRequest` for Azure,
  a fake Function URL event for AWS, a Flask request for GCP, a real `http.server` for Vercel).
- With the real file: the GCP (`functions-framework`) and Vercel (`http.server`) adapters, run
  locally, downloaded the CSV and answered in under 0.3 s through `./demo.sh`; 824 measures from
  1958-03 to 2026-10, 426.69 ppm in October 2026, +2.63 ppm per year on average over 10 years.
- The guard rail: an `import boto3` in `src/application` makes `ruff check src/application` fail
  (rule TID251).
- After `scripts/build.sh`, each `src/providers/<cloud>` folder imports the copied business logic
  without anything else from the project.
- Supported Python versions (sources in the design doc): 3.13 is GA on Azure Functions, AWS Lambda
  (`python3.13`), Cloud Run (`python313`) and Vercel.

**Not verified** (no Core Tools, no Azurite and no cloud access in the environment where this was written):

- `func start`. With a single HTTP trigger, `AzureWebJobsStorage` is left empty in
  `local.settings.json`: assumed to be accepted by Core Tools for HTTP only, otherwise Azurite is needed.
- That each cloud can reach raw.githubusercontent.com outbound (expected, not tried).
- The dev container (`setup.sh` was not run), in particular Core Tools through npm on an Apple
  Silicon Mac (Linux arm64 container).
- The deployment scripts. The commands follow the documentation, but:
  - Azure: the Flex Consumption page that was read still shows Python 3.10 and 3.11 in its examples,
    while the languages page lists 3.13 as GA. Check first:
    `az functionapp list-flexconsumption-runtimes -l francecentral --runtime python` (command to be checked).
  - AWS: the public Function URL (`AuthType: NONE`), exact permissions to be checked.
  - GCP: `--set-env-vars` is not on the page that was read (a standard `gcloud run deploy` option).
  - Vercel: `vercel dev` was not tried. Assumed: that the business logic copied at the root of the
    project is bundled with the function (the docs say all reachable files are).

## Structure

```
src/application/                <- THE BUSINESS LOGIC: pure Python, standard library, no cloud import
  analysis.py                   <- pure computations: CSV text -> statistics
  parameters.py                 <- validation of ?from=
  source.py                     <- download (urllib), the only I/O of the business logic
  service.py                    <- compute_statistics() chains the three; called by the adapters
src/providers/azure/            <- AZURE FUNCTIONS ADAPTER: function_app.py (1 HTTP function), host.json
src/providers/amazon/           <- AWS LAMBDA ADAPTER: handler.py (Function URL) + template.yaml (SAM)
src/providers/google/           <- CLOUD RUN FUNCTIONS ADAPTER: main.py (functions-framework)
src/providers/vercel/           <- VERCEL ADAPTER: api/index.py (handler class), vercel.json
tests/application/              <- business logic tests
tests/providers/                <- adapter tests, without cloud or network
pyproject.toml                  <- dependencies = [] + ruff rule that bans azure/boto3/google
                                   in src/application (allowed in src/providers)
scripts/build.sh                <- copies src/application into each src/providers/<cloud>/application
scripts/deploy-*.sh             <- one CLI deployment per cloud
demo.sh                         <- same requests sent to each URL
```

Each `src/providers/<cloud>` folder is the root of what gets deployed to that cloud.
`scripts/build.sh` copies the business logic into it before each deployment (the copy is ignored by
git). Locally, `uv sync` installs `src/application` in editable mode: no copy needed.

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
uv sync                                   # done by setup.sh in the dev container
uv run pytest                             # business logic + adapters, no cloud, no network

# Azure Functions
source .venv/bin/activate && cd src/providers/azure && func start      # http://localhost:7071

# Cloud Run functions
uv run functions-framework --source src/providers/google/main.py --target statistics   # http://localhost:8080

# Vercel (not tested)
scripts/start-vercel.sh                                               # http://localhost:3000

./demo.sh http://localhost:7071 http://localhost:8080
```

`func start` needs to find the `application` package: it is installed in editable mode in `.venv`
(hence the `source .venv/bin/activate`). Otherwise, `scripts/build.sh` copies it.

`scripts/start-all.sh` runs the four providers at once (Ctrl+C stops them all). `scripts/stop-all.sh` stops
every local server still running, however it was started (`--list` only shows them).

The `bruno/` folder is a [Bruno](https://www.usebruno.com) collection with every call, one folder
per provider (Azure, Google, Amazon, Vercel) plus one per deployed app (Vercel cloud, Azure cloud, Google cloud, AWS cloud). Run a request, a folder or the whole collection.

## Deploy (CLI)

```bash
az login && scripts/deploy-azure.sh       # Flex Consumption, remote build
scripts/deploy-aws.sh                     # SAM, public Function URL
scripts/deploy-gcp.sh                     # gcloud run deploy --function
vercel login && scripts/deploy-vercel.sh  # vercel deploy --prod (free Hobby plan)
```

Each script prints its cleanup command. Do not forget it after the meetup.

## Suggested run (5 min)

1. The business logic: `src/application/analysis.py`, classic data Python (`csv`, `statistics`),
   then `uv run pytest`: tested without cloud and without network.
2. The adapters: `src/providers/azure/function_app.py` next to the three others, each a few lines
   that call `compute_statistics()`.
3. Locally: `func start`, then `./demo.sh http://localhost:7071`.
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
