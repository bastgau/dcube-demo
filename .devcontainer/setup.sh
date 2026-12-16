#!/usr/bin/env bash
# Runs once, when the dev container is created (postCreateCommand).
set -euo pipefail

# Colors (ANSI): step titles in blue, command output in grey italic, results in green,
# program details and versions in yellow, errors in red.
TITLE=$'\033[1;34m'
INFO=$'\033[3;90m'
OK=$'\033[0;32m'
VERSION=$'\033[38;5;179m'   # soft yellow (256 colors)
ERROR=$'\033[1;31m'
RESET=$'\033[0m'
export NO_COLOR=1   # keep the tools (uv, prek...) from overriding the grey with their own colors

# title "Name" "text": the title, then the text describing the step (\n starts a new line).
# It leaves the grey italic style on, for the output of the commands that follow; ok ends it.
title() {
  printf '\n%s- %s%s\n\n' "$TITLE" "$1" "$RESET"
  printf '%s%b%s\n' "$VERSION" "$2" "$RESET"
  printf '\n%s' "$INFO"
}
# "ok tight" skips the blank line before "Done.", for a step whose commands print nothing.
ok() {
  printf '%s' "$RESET"
  if [ "${1:-}" != tight ]; then printf '\n'; fi
  printf '%s✔ Done.%s\n' "$OK" "$RESET"
}

trap 'printf "\n%s%s✘ Setup failed at line %s%s\n" "$RESET" "$ERROR" "$LINENO" "$RESET" >&2' ERR

title "Ownership of the volumes" \
  "Docker hands us these folders locked to root. Let's take back the keys."
sudo chown -R "$(id -u):$(id -g)" "$HOME/.cache" "$HOME/.claude"
ok tight

# jq already ships with the devcontainers/python image: install it anyway so we don't rely on that.
title "jq via apt-get" \
  "The Swiss army knife for JSON: small, sharp and always handy."
sudo apt-get update
sudo apt-get install -y --no-install-recommends jq zip   # zip: packaging for scripts/deploy-azure.sh
ok

title "uv via curl" \
  "A very fast Python package manager. Blink and you might miss it."
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"   # uv install directory, for the rest of the script
ok

title "prek via github" \
  "Runs the Git hooks, so that mistakes get caught before they are committed."
uv tool install prek
ok

title "AWS SAM CLI via uv" \
  "Builds and deploys the Lambda function (src/providers/amazon)."
uv tool install aws-sam-cli
ok

title "Azure CLI via apt-get" \
  "Creates the Azure resources and deploys the function (scripts/deploy-azure.sh)."
curl -fsSL https://packages.microsoft.com/keys/microsoft.asc \
  | sudo gpg --dearmor --yes -o /usr/share/keyrings/microsoft-prod.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/microsoft-prod.gpg] https://packages.microsoft.com/repos/azure-cli/ noble main" \
  | sudo tee /etc/apt/sources.list.d/azure-cli.list >/dev/null
sudo apt-get update
sudo apt-get install -y --no-install-recommends azure-cli
ok

title "Azure Functions Core Tools via apt-get" \
  "Runs the Azure function on your machine with func start, before it goes to the cloud."
# Pinned: 4.14.0 and later miss files of the Python worker on Linux ARM64
# (https://github.com/Azure/azure-functions-core-tools/issues/5772).
# Not a devcontainer feature: with Podman, apt cannot write to /tmp while the image is built.
curl -fsSL https://packages.microsoft.com/keys/microsoft.asc \
  | sudo gpg --dearmor --yes -o /usr/share/keyrings/microsoft-prod.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/microsoft-prod.gpg] https://packages.microsoft.com/ubuntu/24.04/prod noble main" \
  | sudo tee /etc/apt/sources.list.d/azure-functions-core-tools.list >/dev/null
sudo apt-get update
sudo apt-get install -y --no-install-recommends libicu-dev azure-functions-core-tools=4.13.0-1
ok

title "Azurite via npm" \
  "Emulates Azure Storage on your machine, for func start (scripts/start-azure.sh)."
npm install -g azurite
ok

title "Vercel CLI via npm" \
  "Deploys the demo to Vercel, the free hosting option."

npm install -g vercel
ok

title "Google Cloud CLI via apt-get" \
  "Deploys the Cloud Run function (src/providers/google)."
curl -fsSL https://packages.cloud.google.com/apt/doc/apt-key.gpg \
  | sudo gpg --dearmor --yes -o /usr/share/keyrings/cloud.google.gpg
echo "deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main" \
  | sudo tee /etc/apt/sources.list.d/google-cloud-sdk.list >/dev/null
sudo apt-get update
sudo apt-get install -y --no-install-recommends google-cloud-cli
ok

title "Install dependencies" \
  "Building the virtual environment. Good time to stretch your legs."
uv sync --locked   # exact versions from uv.lock (fails if the lock is outdated)
ok

title "Activate the virtual environment in bash" \
  "Every new terminal will start inside the venv, with nothing to type."
activate="[ -f '$PWD/.venv/bin/activate' ] && source '$PWD/.venv/bin/activate'"
grep -qxF "$activate" "$HOME/.bashrc" || echo "$activate" >> "$HOME/.bashrc"   # added only once
ok tight

title "Add Git hooks via Prek" \
  "Setting up the guardians that check each commit."
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  prek install
  prek install-hooks   # download the hook environments now rather than at the first commit
  ok
else
  ok
fi

title "Installed versions" \
  "All aboard! Here is what you are working with."
# row "tool" "output of its --version": keeps only the version number.
row() { printf '│ %-24s │ %-24s │\n' "$1" "$(grep -oE '[0-9]+(\.[0-9]+)+' <<<"$2" | head -n 1)"; }
printf '%s┌──────────────────────────┬──────────────────────────┐\n' "$VERSION"
printf '│ %-24s │ %-24s │\n' "Tool" "Version"
printf '├──────────────────────────┼──────────────────────────┤\n'
row jq "$(jq --version)"
row uv "$(uv --version)"
row prek "$(prek --version)"
row sqlfluff "$(uv run sqlfluff --version)"
row gh "$(gh --version)"
row "func (Core Tools)" "$(func --version)"
row az "$(az version --query '"azure-cli"' -o tsv)"
row aws "$(aws --version)"
row sam "$(sam --version)"
row gcloud "$(gcloud --version | head -n 1)"
row vercel "$(vercel --version 2>/dev/null)"   # hides the banner it prints on stderr
printf '└──────────────────────────┴──────────────────────────┘%s\n' "$RESET"
ok

echo ""
