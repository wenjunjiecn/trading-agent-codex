---
name: trading-analysis
description: Run a multi-role trading analysis workflow for stocks, ETFs, indexes, or funds when the user asks whether an asset is a buy, sell, or hold, wants a full investment analysis, wants bull-vs-bear debate, wants risk review, or wants an HTML trading report. Use for full-scope trading decisions; do not use for a one-line quote lookup.
---

# Trading Analysis

Use this skill to run a fully self-contained trading-analysis workflow packaged inside this plugin.

This skill is the **orchestrator**. It should not impersonate specialists. Instead, it should:

1. classify the request mode,
2. gather market data through the local helper script,
3. explicitly spawn bounded subagents with role-specific prompts derived from this plugin's role cards,
4. wait for the required reports,
5. pass tagged outputs phase by phase,
6. render the final HTML report.

## Plugin Building Blocks

- Role reference cards: `references/roles/`
- Helper scripts:
  - `scripts/query_neodata.py`
  - `scripts/calc_indicators.py`
  - `scripts/render_report.py`

Because Codex only spawns subagents when asked directly, always make child prompts explicit and embed the role's mission, inputs, output tag, and boundaries in each prompt.

## Data Policy

### Primary source

Use `scripts/query_neodata.py` as the only approved live-data entry point in this repo.

The wrapper expects one of:

- `NEODATA_TOKEN` in the environment
- `--token ...` passed explicitly

By default it calls the NeoData HTTP endpoint directly and can optionally persist a cached token in a standalone user-home token file.

### Degrade honestly

If the NeoData token, upstream script, or returned data is missing or stale:

- say that the analysis is not fully live-verified,
- avoid overstating conviction,
- prefer `HOLD`, `观察`, or `暂缓` over a strong buy call unless the user explicitly wants a hypothetical analysis.

## Mode Selection

Choose one workflow:

- **Full mode**: default for "该不该买", "完整分析", "买卖建议", "full analysis"
- **Quick mode**: if the user says "快速", "简要", "quick"
- **Debate mode**: if the user already provides the Phase 1 source reports
- **Risk-only mode**: if the user only wants risk review or trade review
- **Single-dimension mode**: if the user asks only about technicals, fundamentals, news, sentiment, or a trade plan

## Explicit Subagent Rules

- Never spawn a `trading-team-lead` child agent.
- Use generic Codex subagents. If your Codex surface supports child naming, name each child after the role id. If not, put the role id on the first line of the child prompt.
- Ask for bounded outputs and require each child to end with its output tag.
- For parallel phases, explicitly tell Codex to spawn all listed subagents, wait for all of them, and then summarize or forward their full outputs.
- For sequential phases, do not overlap agents that depend on previous outputs.
- Before spawning a role, read `references/roles/<role>.md` and embed its essential instructions into the subagent prompt.

## Phase Workflow

### Phase 0: Target confirmation

Clarify or infer:

- symbol / asset name
- exchange / market when ambiguous
- analysis mode
- language to answer in

If the symbol is ambiguous, resolve it before analysis.

### Phase 1: Data collection and specialist analysis

For **full mode**, explicitly spawn these four subagents in parallel and wait for all of them:

- `market-analyst`
- `fundamentals-analyst`
- `news-analyst`
- `sentiment-analyst`

Give each subagent:

- asset identity
- current date
- the instruction to use `python3`
- the instruction to use `scripts/query_neodata.py`
- the role brief synthesized from `references/roles/<role>.md`
- the required output tag

Expected tags:

- `[市场技术分析报告]`
- `[基本面分析报告]`
- `[新闻分析报告]`
- `[情绪分析报告]`

For **quick mode**, only spawn:

- `market-analyst`
- `fundamentals-analyst`

For **single-dimension mode**, spawn only the matching specialist and stop after a concise final answer.

### Phase 2: Bull vs bear debate

For modes that include debate, run sequentially:

1. `bull-researcher`
2. `bear-researcher`
3. `research-manager`

Forward the full Phase 1 reports and the accumulated debate text.

Required tags:

- `Bull Analyst: [多头论证]`
- `Bear Analyst: [空头论证]`
- `[投资计划]`

If the user explicitly asks for a deep debate, run one extra bull/bear round before `research-manager`.

### Phase 3: Trade proposal

Spawn `trader` with:

- `[投资计划]`
- all relevant Phase 1 reports
- the role brief from `references/roles/trader.md`

Required outputs:

- a visible `FINAL TRANSACTION PROPOSAL: **BUY** / **SELL** / **HOLD**`
- trailing tag `[交易员决策]`

### Phase 4: Risk review

For full mode and risk-only mode:

1. spawn these three subagents in parallel and wait for all:
   - `aggressive-risk-analyst`
   - `conservative-risk-analyst`
   - `neutral-risk-analyst`
2. then run `risk-manager`

For every child, embed the corresponding role brief from `references/roles/<role>.md`.

Required tags:

- `Aggressive Analyst: [激进派论证]`
- `Conservative Analyst: [保守派论证]`
- `Neutral Analyst: [中性派论证]`
- `[最终交易决策]`

### Phase 5: Final synthesis and HTML report

Produce both:

1. a concise in-thread Markdown summary
2. a self-contained HTML report under `deliverables/trading-agent/`

Before rendering:

- `mkdir -p deliverables/trading-agent`
- assemble a JSON payload for `scripts/render_report.py`
- call:

```bash
python3 plugins/trading-agent/skills/trading-analysis/scripts/render_report.py \
  --input <payload.json> \
  --output deliverables/trading-agent/<symbol-lower>-analysis-<YYYY-MM-DD>.html
```

The HTML report should include:

- top decision card
- radar chart
- price chart with moving averages and key levels
- bull vs bear comparison chart
- risk comparison chart
- detailed text sections
- disclaimer

## Markdown Summary Contract

Use this structure in the conversation:

```markdown
## [标的] 投资分析摘要

| 项目 | 内容 |
|------|------|
| 最终决策 | BUY / SELL / HOLD |
| 信心水平 | 高 / 中 / 低 |
| 风险等级 | 高 / 中 / 低 |
| 建议仓位 | X% |
| 入场价 | ... |
| 目标价 | ... |
| 止损价 | ... |

### 核心结论
...

### 多空交锋焦点
- 多头：...
- 空头：...
- 裁决：...

### 关键风险
1. ...
2. ...
3. ...

HTML 报告：`deliverables/trading-agent/<symbol-lower>-analysis-<YYYY-MM-DD>.html`
```

## References To Read

- Read `references/workflow.md` when you need the packaging and orchestration design.
- Read `references/roles/<role>.md` before revising or debugging a specific specialist.
