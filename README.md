# trading-agent-codex

A self-contained Codex trading-agent repository that includes:

- the portable `trading-agent` plugin under `plugins/trading-agent/`
- the project and global agent cards under `.codex/agents/`
- helper docs in `AGENTS.md`
- a one-command installer in `scripts/install_trading_agent.sh`

## Repository layout

```text
.agents/plugins/marketplace.json
.codex/agents/
AGENTS.md
plugins/trading-agent/
scripts/install_trading_agent.sh
```

The plugin itself is fully packaged under `plugins/trading-agent/`:

- `.codex-plugin/plugin.json`
- `skills/neodata-financial-search/SKILL.md`
- `skills/trading-analysis/SKILL.md`
- `skills/trading-analysis/references/roles/`
- `skills/neodata-financial-search/scripts/`
- `skills/trading-analysis/scripts/`

The repository-level `.codex/agents/` folder mirrors the same trading team as standalone Codex custom agents.

## One-command install

After this repository is published to GitHub, install with:

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/wenjunjiecn/trading-agent-codex/main/scripts/install_trading_agent.sh)
```

The installer will:

- clone or update the repository into `~/.codex/plugins/trading-agent-codex`
- register the repo as the `local-marketplace`
- enable `trading-agent@local-marketplace`
- copy the trading agent cards into `~/.codex/agents/`

After install, restart Codex if the marketplace does not refresh immediately.

## Manual local install

If you are working from a local checkout instead of GitHub:

```bash
codex plugin marketplace add .
```

Then enable the plugin and use either of these entry points in a new thread:

```text
$trading-analysis Analyze whether NVDA is a buy, sell, or hold.
@trading-team-lead Analyze whether NVDA is a buy, sell, or hold.
```

## NeoData token

Use the built-in NeoData query client and save a token once:

```bash
python3 plugins/trading-agent/skills/neodata-financial-search/scripts/query.py --save-token "<token>"
```

The client will also reuse a valid WorkBuddy NeoData token cache automatically when present. Cached tokens remain valid for up to 12 hours unless the upstream service expires them earlier.

## Validation

If your Codex installation includes the built-in validator scripts, run:

```bash
python3 "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" plugins/trading-agent/skills/trading-analysis
python3 "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" plugins/trading-agent/skills/neodata-financial-search
python3 "$HOME/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py" plugins/trading-agent
```
