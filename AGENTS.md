# Trading Agent Project

This repository ships the `trading-agent` Codex plugin and an optional project-level custom-agent layer.

## Preferred Entry Points

- Use `$trading-analysis` for the portable, plugin-native workflow.
- Use `trading-team-lead` when you want the same workflow exposed as a project custom agent.
- Use specialist agents in `.codex/agents/` only for scoped work such as technicals, fundamentals, debate, risk review, or trade execution.

## Agent Inventory

- `trading-team-lead`
- `market-analyst`
- `fundamentals-analyst`
- `news-analyst`
- `sentiment-analyst`
- `bull-researcher`
- `bear-researcher`
- `research-manager`
- `trader`
- `aggressive-risk-analyst`
- `conservative-risk-analyst`
- `neutral-risk-analyst`
- `risk-manager`

## Team Rules

- Keep output tags intact so phase handoffs remain machine-readable.
- Use `$neodata-financial-search` as the primary live-data entry point for this repo.
- If live data is missing, stale, or token-gated, downgrade conviction explicitly instead of forcing a strong buy or sell call.
- Do not spawn `trading-team-lead` as a child when a parent agent is already orchestrating the workflow.
