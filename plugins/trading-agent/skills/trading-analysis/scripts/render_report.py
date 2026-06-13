#!/usr/bin/env python3
"""Render a self-contained HTML trading report from a JSON payload."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path


STYLE = """
:root {
  --bg: #f4f6fb;
  --card: #ffffff;
  --text: #111827;
  --muted: #6b7280;
  --line: #e5e7eb;
  --green-1: #166534;
  --green-2: #22c55e;
  --red-1: #991b1b;
  --red-2: #ef4444;
  --amber-1: #92400e;
  --amber-2: #f59e0b;
  --blue: #2563eb;
  --cyan: #0891b2;
  --violet: #7c3aed;
}
* { box-sizing: border-box; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", sans-serif;
  max-width: 1160px;
  margin: 0 auto;
  padding: 24px;
  background: radial-gradient(circle at top left, #ffffff 0%, var(--bg) 42%, #eef2ff 100%);
  color: var(--text);
}
.decision-card {
  color: white;
  padding: 32px;
  border-radius: 20px;
  margin-bottom: 24px;
  box-shadow: 0 18px 50px rgba(15, 23, 42, 0.16);
}
.decision-card.buy { background: linear-gradient(135deg, var(--green-1), var(--green-2)); }
.decision-card.sell { background: linear-gradient(135deg, var(--red-1), var(--red-2)); }
.decision-card.hold { background: linear-gradient(135deg, var(--amber-1), var(--amber-2)); }
.eyebrow { opacity: 0.9; font-size: 14px; letter-spacing: 0.04em; text-transform: uppercase; }
.decision-title {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 16px;
  margin: 10px 0 8px;
}
.decision-title h1 { margin: 0; font-size: 48px; line-height: 1; }
.subtitle { font-size: 16px; line-height: 1.65; max-width: 880px; opacity: 0.96; }
.badge-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 18px;
}
.badge {
  background: rgba(255, 255, 255, 0.18);
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 999px;
  padding: 8px 12px;
  font-size: 13px;
}
.meta-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-top: 22px;
}
.meta-item {
  background: rgba(255, 255, 255, 0.16);
  padding: 14px;
  border-radius: 14px;
  min-height: 88px;
}
.meta-item strong {
  display: block;
  margin-bottom: 8px;
  font-size: 13px;
  letter-spacing: 0.02em;
}
.section {
  background: var(--card);
  border-radius: 18px;
  padding: 22px;
  margin-bottom: 22px;
  box-shadow: 0 12px 36px rgba(15, 23, 42, 0.08);
}
.section h2 { margin: 0 0 14px; font-size: 24px; }
.section h3 { margin: 0 0 10px; font-size: 17px; }
.section p, .section li { line-height: 1.7; }
.section-head {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 14px;
}
.section-note { color: var(--muted); font-size: 13px; }
.grid-2 {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 22px;
}
.grid-3 {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}
.chart-card {
  background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
  border: 1px solid #eef2f7;
  border-radius: 16px;
  padding: 18px;
}
.price-levels, .weights-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 14px;
}
.price-levels th, .price-levels td, .weights-table th, .weights-table td {
  padding: 10px 12px;
  border-bottom: 1px solid var(--line);
  text-align: left;
  vertical-align: top;
}
.price-levels th, .weights-table th {
  color: var(--muted);
  font-weight: 600;
  font-size: 13px;
}
.pill {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}
.pill.buy { background: rgba(34, 197, 94, 0.12); color: var(--green-1); }
.pill.sell { background: rgba(239, 68, 68, 0.12); color: var(--red-1); }
.pill.hold { background: rgba(245, 158, 11, 0.14); color: var(--amber-1); }
.argument-list {
  list-style: none;
  padding: 0;
  margin: 0;
}
.argument-list li {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 0;
  border-bottom: 1px dashed var(--line);
}
.argument-text { flex: 1; }
.weight { min-width: 52px; text-align: right; color: var(--muted); font-weight: 700; }
.details-wrap details {
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 14px 16px;
  background: #fbfcff;
}
.details-wrap details + details { margin-top: 12px; }
.details-wrap summary {
  cursor: pointer;
  font-weight: 700;
  list-style: none;
}
.details-wrap summary::-webkit-details-marker { display: none; }
.details-content { color: #1f2937; margin-top: 12px; white-space: pre-wrap; }
.source-box {
  background: #f8fafc;
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: 14px 16px;
  color: var(--muted);
  font-size: 13px;
}
.disclaimer {
  color: var(--muted);
  font-size: 13px;
  padding-top: 18px;
  border-top: 1px solid var(--line);
  margin-top: 20px;
}
.mono { font-family: ui-monospace, "SFMono-Regular", Menlo, monospace; }
canvas { width: 100% !important; }
@media (max-width: 960px) {
  .meta-grid, .grid-2, .grid-3 { grid-template-columns: 1fr; }
  .decision-title { flex-direction: column; align-items: start; }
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


def to_float(value: object) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def as_list(raw: object) -> list:
    return raw if isinstance(raw, list) else []


def normalize_argument_points(raw: object, prefix: str) -> list[dict[str, object]]:
    points: list[dict[str, object]] = []
    for index, item in enumerate(as_list(raw), start=1):
        if isinstance(item, dict):
            label = str(item.get("label") or item.get("text") or item.get("point") or f"{prefix}{index}").strip()
            weight = to_float(item.get("weight"))
        else:
            label = str(item).strip()
            weight = None
        if not label:
            continue
        points.append(
            {
                "label": label,
                "weight": round(weight if weight is not None else max(10 - index + 1, 3), 2),
            }
        )
    return points


def normalize_scores(raw: object, default_labels: list[str]) -> dict[str, float]:
    if isinstance(raw, dict):
        result: dict[str, float] = {}
        for label in default_labels:
            value = to_float(raw.get(label))
            if value is not None:
                result[label] = max(0.0, min(10.0, value))
        return result
    return {}


def normalize_price_series(raw: object) -> list[dict[str, object]]:
    series: list[dict[str, object]] = []
    for row in as_list(raw):
        if not isinstance(row, dict):
            continue
        date = str(row.get("date") or row.get("time") or row.get("label") or "").strip()
        close = to_float(row.get("close"))
        if not date or close is None:
            continue
        series.append(
            {
                "date": date,
                "close": close,
                "sma20": to_float(row.get("sma20")),
                "sma60": to_float(row.get("sma60")),
                "ema10": to_float(row.get("ema10")),
                "ema20": to_float(row.get("ema20")),
            }
        )
    return series


def normalize_numeric_list(raw: object) -> list[float]:
    result: list[float] = []
    for item in as_list(raw):
        value = to_float(item)
        if value is not None:
            result.append(value)
    return result


def normalize_sections(raw: object) -> dict[str, str]:
    if not isinstance(raw, dict):
        return {}
    result: dict[str, str] = {}
    for key, value in raw.items():
        text = str(value).strip()
        if text:
            result[str(key)] = text
    return result


def normalize_payload(payload: dict) -> dict:
    decision = str(payload.get("decision", "HOLD")).upper()
    if decision not in {"BUY", "SELL", "HOLD"}:
        decision = "HOLD"

    summary = [str(item).strip() for item in as_list(payload.get("summary_sentences")) if str(item).strip()]
    sections = normalize_sections(payload.get("sections"))
    bull_points = normalize_argument_points(payload.get("bull_points"), "多头论点")
    bear_points = normalize_argument_points(payload.get("bear_points"), "空头论点")
    price_series = normalize_price_series(payload.get("price_series"))
    radar_scores = normalize_scores(
        payload.get("radar_scores"),
        ["技术面", "基本面", "新闻面", "情绪面", "风险面"],
    )
    risk_scores = normalize_scores(payload.get("risk_scores"), ["激进", "中性", "保守"])
    entry = to_float(payload.get("entry_price"))
    target = to_float(payload.get("target_price"))
    stop = to_float(payload.get("stop_loss"))
    current = to_float(payload.get("current_price"))
    if current is None and price_series:
        current = to_float(price_series[-1].get("close"))

    supports = normalize_numeric_list(payload.get("support_levels"))
    resistances = normalize_numeric_list(payload.get("resistance_levels"))

    missing_elements: list[str] = []
    if not bull_points:
        missing_elements.append("多头权重点")
    if not bear_points:
        missing_elements.append("空头权重点")
    if len(risk_scores) < 3:
        missing_elements.append("三方风险评分")
    if not price_series:
        missing_elements.append("价格序列")

    return {
        "title": str(payload.get("title", "投资分析报告")),
        "symbol": str(payload.get("symbol", "unknown")),
        "asset_name": str(payload.get("asset_name", payload.get("symbol", "unknown"))),
        "market": str(payload.get("market", "")),
        "analysis_date": str(payload.get("analysis_date", "")),
        "decision": decision,
        "confidence": str(payload.get("confidence", "中")),
        "risk_level": str(payload.get("risk_level", "中")),
        "position_size": str(payload.get("position_size", "")),
        "entry_price": payload.get("entry_price", ""),
        "target_price": payload.get("target_price", ""),
        "stop_loss": payload.get("stop_loss", ""),
        "current_price": current,
        "summary_sentences": summary,
        "summary_headline": str(payload.get("summary_headline", summary[0] if summary else "")),
        "bull_points": bull_points,
        "bear_points": bear_points,
        "catalysts": [str(item).strip() for item in as_list(payload.get("catalysts")) if str(item).strip()],
        "risks": [str(item).strip() for item in as_list(payload.get("risks")) if str(item).strip()],
        "sections": sections,
        "radar_scores": radar_scores,
        "price_series": price_series,
        "risk_scores": risk_scores,
        "support_levels": supports,
        "resistance_levels": resistances,
        "source_note": str(payload.get("source_note", "数据来源：NeoData 金融数据服务")),
        "missing_elements": missing_elements,
        "entry_value": entry,
        "target_value": target,
        "stop_value": stop,
    }


def render(payload: dict) -> str:
    data = normalize_payload(payload)
    decision = data["decision"]
    decision_class = decision.lower()

    summary_html = "".join(f"<p>{esc(line)}</p>" for line in data["summary_sentences"])
    catalysts_html = "".join(f"<li>{esc(item)}</li>" for item in data["catalysts"])
    risks_html = "".join(f"<li>{esc(item)}</li>" for item in data["risks"])

    section_order = [
        ("technical", "技术面"),
        ("fundamentals", "基本面"),
        ("news", "新闻面"),
        ("sentiment", "情绪面"),
        ("debate", "多空辩论"),
        ("risk_review", "风险评估"),
    ]
    details_html = []
    for key, label in section_order:
        content = data["sections"].get(key, "")
        if content:
            details_html.append(
                f"<details open><summary>{esc(label)}</summary><div class=\"details-content\">{esc(content)}</div></details>"
            )

    bull_list_html = "".join(
        "<li><span class=\"argument-text\">{}</span><span class=\"weight\">{:.1f}</span></li>".format(
            esc(item["label"]), float(item["weight"])
        )
        for item in data["bull_points"]
    )
    bear_list_html = "".join(
        "<li><span class=\"argument-text\">{}</span><span class=\"weight\">{:.1f}</span></li>".format(
            esc(item["label"]), float(item["weight"])
        )
        for item in data["bear_points"]
    )

    level_rows = [
        ("当前价", data["current_price"]),
        ("入场价", data["entry_value"]),
        ("目标价", data["target_value"]),
        ("止损价", data["stop_value"]),
        ("支撑位", ", ".join(str(item) for item in data["support_levels"]) or None),
        ("压力位", ", ".join(str(item) for item in data["resistance_levels"]) or None),
    ]
    levels_html = "".join(
        f"<tr><th>{esc(label)}</th><td>{esc(value)}</td></tr>" for label, value in level_rows if value not in (None, "")
    )

    missing_html = ""
    if data["missing_elements"]:
        missing_html = (
            "<div class=\"source-box\"><strong>未完整提供的结构化数据：</strong> "
            + esc("、".join(data["missing_elements"]))
            + "。报告已按现有输入生成，未对缺失项做虚构补全。</div>"
        )

    badge_market = f"<span class=\"badge\">市场：{esc(data['market'])}</span>" if data["market"] else ""

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(data["title"])}</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>{STYLE}</style>
</head>
<body>
  <div class="decision-card {decision_class}">
    <div class="eyebrow">Trading Analysis Report</div>
    <div class="decision-title">
      <div>
        <div>分析标的：{esc(data["asset_name"])} <span class="mono">{esc(data["symbol"])}</span></div>
        <h1>{esc(decision)}</h1>
      </div>
      <span class="pill {decision_class}">{esc(data["confidence"])} 信心 / {esc(data["risk_level"])} 风险</span>
    </div>
    <div class="subtitle">{esc(data["summary_headline"])}</div>
    <div class="badge-row">
      <span class="badge">分析日期：{esc(data["analysis_date"])}</span>
      {badge_market}
      <span class="badge">建议仓位：{esc(data["position_size"])}</span>
    </div>
    <div class="meta-grid">
      <div class="meta-item"><strong>入场价</strong>{esc(data["entry_price"])}</div>
      <div class="meta-item"><strong>目标价</strong>{esc(data["target_price"])}</div>
      <div class="meta-item"><strong>止损价</strong>{esc(data["stop_loss"])}</div>
      <div class="meta-item"><strong>当前价</strong>{esc(data["current_price"])}</div>
    </div>
  </div>

  <div class="section">
    <div class="section-head">
      <h2>核心结论</h2>
      <div class="section-note">Markdown 摘要和 HTML 报告共用同一组结构化输入</div>
    </div>
    {summary_html}
  </div>

  <div class="section">
    <div class="grid-2">
      <div class="chart-card">
        <div class="section-head">
          <h3>综合评分雷达图</h3>
          <div class="section-note">技术面 / 基本面 / 新闻面 / 情绪面 / 风险面</div>
        </div>
        <canvas id="radarChart"></canvas>
      </div>
      <div class="chart-card">
        <div class="section-head">
          <h3>风险评估三方对比</h3>
          <div class="section-note">激进 / 中性 / 保守</div>
        </div>
        <canvas id="riskChart"></canvas>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="grid-2">
      <div class="chart-card">
        <div class="section-head">
          <h3>价格走势图与关键位</h3>
          <div class="section-note">Close / SMA20 / SMA60 / EMA10 / 当前价 / 目标价 / 止损价</div>
        </div>
        <canvas id="priceChart"></canvas>
      </div>
      <div class="chart-card">
        <div class="section-head">
          <h3>关键位表</h3>
          <div class="section-note">支撑位与压力位来自上游报告，不做虚构补全</div>
        </div>
        <table class="price-levels">
          <tbody>{levels_html}</tbody>
        </table>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="grid-2">
      <div class="chart-card">
        <div class="section-head">
          <h3>多空论点权重对比图</h3>
          <div class="section-note">权重建议为 1-10，越高表示论点越关键</div>
        </div>
        <canvas id="debateChart"></canvas>
      </div>
      <div class="chart-card">
        <div class="grid-2">
          <div>
            <h3>多头论点</h3>
            <ul class="argument-list">{bull_list_html}</ul>
          </div>
          <div>
            <h3>空头论点</h3>
            <ul class="argument-list">{bear_list_html}</ul>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="section details-wrap">
    <div class="section-head">
      <h2>详细分析文本区</h2>
      <div class="section-note">四维分析摘要 / 多空辩论 / 风险评估</div>
    </div>
    {''.join(details_html)}
  </div>

  <div class="section">
    <div class="grid-2">
      <div class="chart-card">
        <h3>关键催化剂</h3>
        <ul>{catalysts_html}</ul>
      </div>
      <div class="chart-card">
        <h3>关键风险事件</h3>
        <ul>{risks_html}</ul>
      </div>
    </div>
  </div>

  <div class="section">
    {missing_html}
    <div class="source-box">{esc(data["source_note"])}</div>
    <div class="disclaimer">
      ⚠️ 本分析由 AI 基于输入数据生成，仅供参考，不构成投资建议。请结合实时行情、事件变化与自身风险承受能力独立决策。
    </div>
  </div>

  <script>
    const radarScores = {json_for_script(data["radar_scores"])};
    const priceSeries = {json_for_script(data["price_series"])};
    const riskScores = {json_for_script(data["risk_scores"])};
    const bullPoints = {json_for_script(data["bull_points"])};
    const bearPoints = {json_for_script(data["bear_points"])};
    const priceLevels = {json_for_script({
        "current": data["current_price"],
        "entry": data["entry_value"],
        "target": data["target_value"],
        "stop": data["stop_value"],
        "supports": data["support_levels"],
        "resistances": data["resistance_levels"],
    })};

    const levelPlugin = {{
      id: 'horizontalLevels',
      afterDraw(chart, args, pluginOptions) {{
        const levels = pluginOptions || {{}};
        const y = chart.scales.y;
        const area = chart.chartArea;
        if (!y || !area) return;
        const ctx = chart.ctx;

        const drawLine = (value, color, label, dash = []) => {{
          if (value === null || value === undefined || Number.isNaN(Number(value))) return;
          const py = y.getPixelForValue(Number(value));
          if (py < area.top || py > area.bottom) return;
          ctx.save();
          ctx.strokeStyle = color;
          ctx.lineWidth = 1.4;
          ctx.setLineDash(dash);
          ctx.beginPath();
          ctx.moveTo(area.left, py);
          ctx.lineTo(area.right, py);
          ctx.stroke();
          ctx.fillStyle = color;
          ctx.font = '12px -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif';
          ctx.textAlign = 'right';
          ctx.fillText(`${{label}} ${{Number(value).toFixed(2)}}`, area.right - 6, py - 4);
          ctx.restore();
        }};

        drawLine(levels.current, '#0f172a', '当前', [3, 3]);
        drawLine(levels.entry, '#2563eb', '入场', [5, 3]);
        drawLine(levels.target, '#16a34a', '目标', []);
        drawLine(levels.stop, '#dc2626', '止损', []);
        (levels.supports || []).forEach((value, index) => drawLine(value, '#0891b2', `支撑${{index + 1}}`, [2, 4]));
        (levels.resistances || []).forEach((value, index) => drawLine(value, '#7c3aed', `压力${{index + 1}}`, [2, 4]));
      }}
    }};

    const chartDefaults = {{
      responsive: true,
      maintainAspectRatio: false,
      plugins: {{
        legend: {{
          labels: {{
            font: {{ family: '-apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif' }}
          }}
        }}
      }}
    }};

    new Chart(document.getElementById('radarChart'), {{
      type: 'radar',
      data: {{
        labels: Object.keys(radarScores),
        datasets: [{{
          label: '综合评分',
          data: Object.values(radarScores),
          fill: true,
          backgroundColor: 'rgba(37, 99, 235, 0.18)',
          borderColor: '#2563eb',
          pointBackgroundColor: '#2563eb'
        }}]
      }},
      options: {{
        ...chartDefaults,
        scales: {{
          r: {{
            min: 0,
            max: 10,
            ticks: {{ stepSize: 2 }},
            pointLabels: {{ font: {{ size: 13 }} }}
          }}
        }}
      }}
    }});

    new Chart(document.getElementById('riskChart'), {{
      type: 'radar',
      data: {{
        labels: Object.keys(riskScores),
        datasets: [{{
          label: '风险评分',
          data: Object.values(riskScores),
          fill: true,
          backgroundColor: 'rgba(124, 58, 237, 0.16)',
          borderColor: '#7c3aed',
          pointBackgroundColor: '#7c3aed'
        }}]
      }},
      options: {{
        ...chartDefaults,
        scales: {{
          r: {{
            min: 0,
            max: 10,
            ticks: {{ stepSize: 2 }},
            pointLabels: {{ font: {{ size: 13 }} }}
          }}
        }}
      }}
    }});

    new Chart(document.getElementById('priceChart'), {{
      type: 'line',
      plugins: [levelPlugin],
      data: {{
        labels: priceSeries.map(row => row.date),
        datasets: [
          {{
            label: 'Close',
            data: priceSeries.map(row => row.close),
            borderColor: '#111827',
            backgroundColor: 'rgba(17, 24, 39, 0.08)',
            tension: 0.2,
            pointRadius: 0
          }},
          {{
            label: 'SMA20',
            data: priceSeries.map(row => row.sma20 ?? null),
            borderColor: '#2563eb',
            tension: 0.2,
            pointRadius: 0,
            spanGaps: true
          }},
          {{
            label: 'SMA60',
            data: priceSeries.map(row => row.sma60 ?? null),
            borderColor: '#0891b2',
            tension: 0.2,
            pointRadius: 0,
            spanGaps: true
          }},
          {{
            label: 'EMA10',
            data: priceSeries.map(row => row.ema10 ?? null),
            borderColor: '#7c3aed',
            tension: 0.2,
            pointRadius: 0,
            borderDash: [6, 4],
            spanGaps: true
          }}
        ]
      }},
      options: {{
        ...chartDefaults,
        plugins: {{
          ...chartDefaults.plugins,
          horizontalLevels: priceLevels
        }},
        scales: {{
          x: {{
            ticks: {{
              maxTicksLimit: 8
            }}
          }},
          y: {{
            ticks: {{
              callback: (value) => Number(value).toFixed(2)
            }}
          }}
        }}
      }}
    }});

    const debateLabels = [
      ...bullPoints.map((item, index) => `多头${{index + 1}}`),
      ...bearPoints.map((item, index) => `空头${{index + 1}}`)
    ];
    const debateValues = [
      ...bullPoints.map(item => item.weight),
      ...bearPoints.map(item => item.weight)
    ];
    const debateColors = [
      ...bullPoints.map(() => 'rgba(22, 163, 74, 0.78)'),
      ...bearPoints.map(() => 'rgba(220, 38, 38, 0.78)')
    ];
    const debateTexts = [
      ...bullPoints.map(item => item.label),
      ...bearPoints.map(item => item.label)
    ];

    new Chart(document.getElementById('debateChart'), {{
      type: 'bar',
      data: {{
        labels: debateLabels,
        datasets: [{{
          label: '论点权重',
          data: debateValues,
          backgroundColor: debateColors,
          borderRadius: 8
        }}]
      }},
      options: {{
        ...chartDefaults,
        indexAxis: 'y',
        scales: {{
          x: {{
            min: 0,
            max: 10
          }}
        }},
        plugins: {{
          ...chartDefaults.plugins,
          tooltip: {{
            callbacks: {{
              label: (ctx) => `${{debateTexts[ctx.dataIndex]}} | 权重 ${{ctx.raw}}`
            }}
          }}
        }}
      }}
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
