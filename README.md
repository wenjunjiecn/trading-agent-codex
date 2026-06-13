# trading-agent-codex

A self-contained Codex plugin repository for staged trading analysis.

## Repository layout

```text
.agents/plugins/marketplace.json
plugins/trading-agent/
```

The plugin itself is fully packaged under `plugins/trading-agent/`:

- `.codex-plugin/plugin.json`
- `skills/trading-analysis/SKILL.md`
- `skills/trading-analysis/references/roles/`
- `skills/trading-analysis/scripts/`

It does not depend on repository-root `.codex/agents` or `AGENTS.md`.

## Install locally in Codex

1. Open this repository in Codex.
2. Add or refresh the repo marketplace if needed:

```bash
codex plugin marketplace add .
```

3. Restart Codex if the local marketplace does not appear immediately.
4. Open Plugins and install `trading-agent` from `local-marketplace`.
5. Start a new thread and invoke:

```text
$trading-analysis Analyze whether NVDA is a buy, sell, or hold.
```

## NeoData token

You can either:

- export `NEODATA_TOKEN`, or
- save a token once:

```bash
python3 plugins/trading-agent/skills/trading-analysis/scripts/query_neodata.py --save-token "<token>"
```

## Validation

If your Codex install includes the built-in validator scripts, run the validator paths from your local Codex installation. For example:

```bash
python3 "$HOME/.codex/skills/.system/skill-creator/scripts/quick_validate.py" plugins/trading-agent/skills/trading-analysis
python3 "$HOME/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py" plugins/trading-agent
```
