#!/usr/bin/env bash

set -euo pipefail

REPO_URL="${TRADING_AGENT_REPO_URL:-https://github.com/wenjunjiecn/trading-agent-codex.git}"
INSTALL_DIR="${TRADING_AGENT_INSTALL_DIR:-$HOME/.codex/plugins/trading-agent-codex}"
CODEX_HOME_DIR="${CODEX_HOME_DIR:-$HOME/.codex}"
CONFIG_FILE="$CODEX_HOME_DIR/config.toml"
GLOBAL_AGENTS_DIR="$CODEX_HOME_DIR/agents"
PLUGIN_NAME="trading-agent"
MARKETPLACE_NAME="local-marketplace"

require_cmd() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Missing required command: $1" >&2
    exit 1
  fi
}

require_cmd git
require_cmd python3
require_cmd codex

mkdir -p "$(dirname "$INSTALL_DIR")"

if [ -d "$INSTALL_DIR/.git" ]; then
  echo "Updating existing repository at $INSTALL_DIR"
  git -C "$INSTALL_DIR" fetch --all --prune
  git -C "$INSTALL_DIR" checkout main
  git -C "$INSTALL_DIR" pull --ff-only
else
  echo "Cloning repository into $INSTALL_DIR"
  rm -rf "$INSTALL_DIR"
  git clone "$REPO_URL" "$INSTALL_DIR"
fi

echo "Registering marketplace"
codex plugin marketplace add "$INSTALL_DIR"

mkdir -p "$CODEX_HOME_DIR"
touch "$CONFIG_FILE"

python3 - "$CONFIG_FILE" "$INSTALL_DIR" "$PLUGIN_NAME" "$MARKETPLACE_NAME" <<'PY'
import pathlib
import re
import sys

config_path = pathlib.Path(sys.argv[1])
install_dir = sys.argv[2]
plugin_name = sys.argv[3]
marketplace_name = sys.argv[4]

text = config_path.read_text(encoding="utf-8") if config_path.exists() else ""

blocks = {
    f'[marketplaces.{marketplace_name}]': f'[marketplaces.{marketplace_name}]\nsource = "{install_dir}"\n',
    f'[plugins."{plugin_name}@{marketplace_name}"]': f'[plugins."{plugin_name}@{marketplace_name}"]\nenabled = true\n',
}

def upsert_block(body: str, header: str, replacement: str) -> str:
    pattern = re.compile(rf'(?ms)^{re.escape(header)}\n(?:.*?(?=^\[)|.*$)')
    if pattern.search(body):
      return pattern.sub(replacement, body, count=1)
    if body and not body.endswith("\n"):
      body += "\n"
    if body:
      body += "\n"
    return body + replacement

for header, replacement in blocks.items():
    text = upsert_block(text, header, replacement)

config_path.write_text(text, encoding="utf-8")
PY

if [ -d "$INSTALL_DIR/.codex/agents" ]; then
  echo "Installing global trading agents into $GLOBAL_AGENTS_DIR"
  mkdir -p "$GLOBAL_AGENTS_DIR"
  find "$INSTALL_DIR/.codex/agents" -type f -name '*.toml' -exec cp {} "$GLOBAL_AGENTS_DIR/" \;
else
  echo "No .codex/agents directory found in the repository clone. Skipping global agent install."
fi

echo
echo "Trading Agent install complete."
echo "Repository: $INSTALL_DIR"
echo "Marketplace: $MARKETPLACE_NAME"
echo "Plugin: $PLUGIN_NAME@$MARKETPLACE_NAME"
echo
echo "Next steps:"
echo "1. Restart Codex if the plugin list does not refresh immediately."
echo "2. Open a new thread and run: \$trading-analysis Analyze whether NVDA is a buy, sell, or hold."
