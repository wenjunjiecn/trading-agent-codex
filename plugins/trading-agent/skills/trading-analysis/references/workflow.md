# Trading Agent Workflow Mapping

This file explains how the original WorkBuddy plugin maps into a self-contained Codex plugin.

## Original WorkBuddy Structure

- `rules/trading-agent_rules.md`
- `skills/trading-analysis/SKILL.md`
- `agents/*.md`
- platform-owned team orchestration

## Codex Plugin Structure

- `.agents/plugins/marketplace.json`
  - repo-local marketplace entry for distribution
- `plugins/trading-agent/.codex-plugin/plugin.json`
  - installable Codex plugin manifest
- `plugins/trading-agent/skills/trading-analysis/SKILL.md`
  - main orchestrator workflow
- `plugins/trading-agent/skills/trading-analysis/references/roles/*.md`
  - long-form role cards used to build subagent prompts
- `plugins/trading-agent/skills/trading-analysis/scripts/*.py`
  - deterministic helpers for NeoData access, indicator calculations, and HTML rendering

## Migration Principles

1. The main Codex thread is the orchestrator.
2. Specialist work belongs to explicit generic subagents whose prompts are assembled from role cards.
3. Live-data calls route through one sanctioned in-plugin NeoData helper.
4. Output tags stay compatible with the original WorkBuddy phase handoffs.
5. Final output includes both Markdown and an HTML report.

## Role Inventory

Phase 1:

- `market-analyst`
- `fundamentals-analyst`
- `news-analyst`
- `sentiment-analyst`

Phase 2:

- `bull-researcher`
- `bear-researcher`
- `research-manager`

Phase 3:

- `trader`

Phase 4:

- `aggressive-risk-analyst`
- `conservative-risk-analyst`
- `neutral-risk-analyst`
- `risk-manager`

## Data Contract

The plugin keeps the original NeoData-first rule but makes the runtime more honest:

- If the NeoData wrapper works and returns recent data, the workflow proceeds normally.
- If the wrapper cannot run, the orchestrator should disclose the gap and downgrade conviction.

## Deliverable Contract

- Thread answer: concise summary
- File output: `deliverables/trading-agent/<symbol-lower>-analysis-<YYYY-MM-DD>.html`
