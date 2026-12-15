"""What the code sees inside the dev container: run `uv run streamlit run src/demo/app.py`."""

import os
import platform
import shutil
import subprocess
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Dev container", page_icon="🐳")

# 1. Variables coming from .devcontainer/.env (via --env-file)
st.title(os.environ.get("APP_TITLE", "APP_TITLE missing: the .env file is not loaded"))
st.caption(f"Environment: {os.environ.get('APP_ENV', 'not set')}")

# 2. Python and tools installed by the image, the feature and setup.sh
st.header("Tools")
st.write(
    f"Python {platform.python_version()} ({platform.system()} {platform.machine()})"
)
tools = {
    "uv": ["uv", "--version"],
    "prek": ["prek", "--version"],
    "jq": ["jq", "--version"],
    "gh (feature)": ["gh", "--version"],
    "git": ["git", "--version"],
}
rows = []
for name, cmd in tools.items():
    if shutil.which(cmd[0]):
        out = subprocess.run(cmd, check=False, capture_output=True, text=True).stdout
        rows.append({"tool": name, "version": out.splitlines()[0] if out else "?"})
    else:
        rows.append({"tool": name, "version": "❌ missing"})
st.table(rows)

# 3. Mounts: host SSH keys and cache volume
st.header("Mounts")
ssh = Path.home() / ".ssh"
if ssh.is_dir():
    files = sorted(p.name for p in ssh.iterdir())
    writable = os.access(ssh, os.W_OK)
    st.success(
        f"~/.ssh mounted: {len(files)} file(s), {'writable' if writable else 'read-only'}"
    )
else:
    st.warning("~/.ssh is not mounted")

cache = Path.home() / ".cache"
size = (
    sum(f.stat().st_size for f in cache.rglob("*") if f.is_file())
    if cache.is_dir()
    else 0
)
st.info(f"Cache volume ~/.cache: {size / 1_000_000:.1f} MB (survives rebuilds)")

# 4. A bit of interactivity, for the demo
st.header("Try it")
name = st.text_input("Your first name", "meetup")
st.write(f"Hello {name} 👋")
