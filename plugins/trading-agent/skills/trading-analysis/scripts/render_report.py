#!/usr/bin/env python3
"""Render a self-contained HTML trading report from a JSON payload."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path


STYLE = """
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; max-width: 1100px; margin: 0 auto; padding: 24px; background: #f5f7fb; color: #111827; }
.decision-card { color: white; padding: 28px; border-radius: 18px; margin-bottom: 24px; }
.decision-card.buy { background: linear-gradient(135deg, #15803d, #22c55e); }
.decision-card.sell { background: linear-gradient(135deg, #b91c1c, #ef4444); }
.decision-card.hold { background: linear-gradient(135deg, #a16207, #f59e0b); }
.meta-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 20px; }
.meta-item { background: rgba(255,255,255,0.16); padding: 12px; border-radius: 12px; }
.section { background: white; border-radius: 16px; padding: 20px; margin-bottom: 20px; box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06); }
.section h2 { margin-top: 0; }
.two-col { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; }
.detail p, .detail li { line-height: 1.65; }
.disclaimer { color: #6b7280; font-size: 13px; padding-top: 18px; border-top: 1px solid #e5e7eb; }
@media (max-width: 900px) {
  .meta-grid, .two-col { grid-template-columns: 1fr; }
}
"""


def load_payload(path: Path) -> dict:
    payload = json.loads(path.read_text())
    if not isinstance(payload, dict):
        raise ValueError("Expected top-level JSON object.")
    return payload


def esc(value: object) -> str:
    return html.escape("" if value is None else str(value))


def json_for_script(value: object) -> str:
    return json.dumps(value, ensure_ascii=False)


def render(payload: dict) -> str:
    decision = str(payload.get("decision", "HOLD")).upper()
    decision_class = decision.lower() if decision.lower() in {"buy", "sell", "hold"} else "hold"
    title = esc(payload.get("title", "Trading Analysis Report"))
    symbol = esc(payload.get("symbol", "unknown"))
    analysis_date = esc(payload.get("analysis_date", ""))
    confidence = esc(payload.get("confidence", "中"))
    risk = esc(payload.get("risk_level", "中"))
    position = esc(payload.get("position_size", ""))
    entry = esc(payload.get("entry_price", ""))
    target = esc(payload.get("target_price", ""))
    stop = esc(payload.get("stop_loss", ""))
    summary = payload.get("summary_sentences", [])
    bullish = payload.get("bull_points", [])
    bearish = payload.get("bear_points", [])
    catalysts = payload.get("catalysts", [])
    risks = payload.get("risks", [])
    sections = payload.get("sections", {})

    radar = payload.get("radar_scores", {})
    price = payload.get("price_series", [])
    risk_scores = payload.get("risk_scores", {})

    summary_html = "".join(f"<p>{esc(line)}</p>" for line in summary)
    bullish_html = "".join(f"<li>{esc(item)}</li>" for item in bullish)
    bearish_html = "".join(f"<li>{esc(item)}</li>" for item in bearish)
    catalysts_html = "".join(f"<li>{esc(item)}</li>" for item in catalysts)
    risks_html = "".join(f"<li>{esc(item)}</li>" for item in risks)

    section_html = []
    for key in ("technical", "fundamentals", "news", "sentiment", "debate", "risk_review"):
        content = sections.get(key)
        if content:
            section_html.append(f"<h3>{esc(key)}</h3><p>{esc(content)}</p>")

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>{STYLE}</style>
</head>
<body>
  <div class="decision-card {decision_class}">
    <div>分析标的：{symbol}</div>
    <h1>{decision}</h1>
    <div>分析日期：{analysis_date}</div>
    <div class="meta-grid">
      <div class="meta-item"><strong>信心</strong><br>{confidence}</div>
      <div class="meta-item"><strong>风险</strong><br>{risk}</div>
      <div class="meta-item"><strong>建议仓位</strong><br>{position}</div>
      <div class="meta-item"><strong>入场 / 目标 / 止损</strong><br>{entry} / {target} / {stop}</div>
    </div>
  </div>

  <div class="section detail">
    <h2>核心结论</h2>
    {summary_html}
  </div>

  <div class="section two-col">
    <div>
      <h2>综合评分</h2>
      <canvas id="radarChart"></canvas>
    </div>
    <div>
      <h2>风险观点</h2>
      <canvas id="riskChart"></canvas>
    </div>
  </div>

  <div class="section">
    <h2>价格与关键位</h2>
    <canvas id="priceChart"></canvas>
  </div>

  <div class="section two-col">
    <div>
      <h2>多头论点</h2>
      <ul>{bullish_html}</ul>
    </div>
    <div>
      <h2>空头论点</h2>
      <ul>{bearish_html}</ul>
    </div>
  </div>

  <div class="section detail">
    <h2>详细分析</h2>
    {''.join(section_html)}
  </div>

  <div class="section two-col detail">
    <div>
      <h2>关键催化剂</h2>
      <ul>{catalysts_html}</ul>
    </div>
    <div>
      <h2>关键风险</h2>
      <ul>{risks_html}</ul>
    </div>
  </div>

  <div class="disclaimer">
    ⚠️ 本分析由 AI 基于输入数据生成，仅供参考，不构成投资建议。请结合实时行情与自身风险承受能力独立决策。
  </div>

  <script>
    const radarScores = {json_for_script(radar)};
    const priceSeries = {json_for_script(price)};
    const riskScores = {json_for_script(risk_scores)};

    new Chart(document.getElementById('radarChart'), {{
      type: 'radar',
      data: {{
        labels: Object.keys(radarScores),
        datasets: [{{ label: '评分', data: Object.values(radarScores), fill: true }}]
      }},
      options: {{ scales: {{ r: {{ min: 0, max: 10 }} }} }}
    }});

    new Chart(document.getElementById('riskChart'), {{
      type: 'radar',
      data: {{
        labels: Object.keys(riskScores),
        datasets: [{{ label: '风险视角', data: Object.values(riskScores), fill: true }}]
      }},
      options: {{ scales: {{ r: {{ min: 0, max: 10 }} }} }}
    }});

    new Chart(document.getElementById('priceChart'), {{
      type: 'line',
      data: {{
        labels: priceSeries.map(row => row.date),
        datasets: [
          {{ label: 'Close', data: priceSeries.map(row => row.close) }},
          {{ label: 'SMA20', data: priceSeries.map(row => row.sma20 ?? null) }},
          {{ label: 'SMA60', data: priceSeries.map(row => row.sma60 ?? null) }}
        ]
      }},
      options: {{ spanGaps: true }}
    }});
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Render an HTML trading report from JSON.")
    parser.add_argument("--input", required=True, help="Input JSON payload path.")
    parser.add_argument("--output", required=True, help="Output HTML path.")
    args = parser.parse_args()

    payload = load_payload(Path(args.input))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
