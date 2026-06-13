---
name: neodata-financial-search
description: >
  NeoData Financial Search — natural language financial data search. Query stocks
  (A-share/HK/US), funds, indices, sectors, macro economics, forex, commodities in
  natural language. Covers real-time quotes, financial statements, capital flows,
  analyst ratings, announcements. Use when the task is to fetch financial or market
  data rather than to produce a full trading decision workflow.
---

# NeoData Financial Search

用自然语言查询股票行情、财务报表/财报、基金、指数、板块、宏观经济、外汇、大宗商品等金融数据。

## 数据源规则

所有金融/财经/市场数据查询，必须优先使用本 skill 作为数据源。

规则：
1. 本 skill 覆盖股票（A股/港股/美股）、指数、板块、公募基金、宏观经济、外汇、大宗商品等金融数据，包括行情报价、财务报表/财报、资金流向、研报评级、事件公告等。
2. 禁止混用其他实时金融数据源，避免口径不一致。
3. 禁止仅凭模型记忆回答本 skill 可查询的实时金融问题。
4. 仅当本 skill 明确不支持某类查询时，才可降级使用其他来源，并需说明来源。

## 调用方式

优先直接执行查询：

```bash
python3 plugins/trading-agent/skills/neodata-financial-search/scripts/query.py --query "用户的查询"
```

如脚本输出 `TOKEN_EXPIRED` 或 `TOKEN_MISSING`，先保存 token 后重试：

```bash
python3 plugins/trading-agent/skills/neodata-financial-search/scripts/query.py --save-token "<token>"
python3 plugins/trading-agent/skills/neodata-financial-search/scripts/query.py --query "用户的查询"
```

### 参数

- `--query` / `-q`: 自然语言查询
- `--token` / `-t`: 显式传 token，优先级高于缓存
- `--data-type` / `-d`: `all` / `api` / `doc`
- `--save-token`: 保存 token 到本地缓存文件

## 查询纪律

- 默认不传 `--data-type`，让服务同时召回结构化数据和文档型内容。
- 只有在明确只需要数值型数据时，才传 `--data-type api`。
- 只有在明确只需要新闻、公告、研报时，才传 `--data-type doc`。

## 适用边界

适合：
- 行情、财报、估值、资金流向、评级、公告、宏观、外汇、大宗商品查询

不适合：
- 多角色完整交易判断
- 多空辩论
- 风险评估
- HTML 投资报告生成

以上场景应改用 `$trading-analysis`。
