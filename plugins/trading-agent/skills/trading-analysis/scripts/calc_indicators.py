#!/usr/bin/env python3
"""Calculate common technical indicators from normalized OHLCV JSON."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def load_rows(path: Path) -> list[dict]:
    rows = json.loads(path.read_text())
    if not isinstance(rows, list):
        raise ValueError("Expected a JSON array of OHLCV rows.")
    return rows


def sma(values: list[float], window: int) -> float | None:
    if len(values) < window:
        return None
    return sum(values[-window:]) / window


def ema(values: list[float], window: int) -> float | None:
    if len(values) < window:
        return None
    alpha = 2 / (window + 1)
    result = values[0]
    for value in values[1:]:
        result = value * alpha + result * (1 - alpha)
    return result


def rsi(values: list[float], window: int = 14) -> float | None:
    if len(values) <= window:
        return None
    gains = []
    losses = []
    for prev, curr in zip(values[-(window + 1) : -1], values[-window:]):
        delta = curr - prev
        gains.append(max(delta, 0.0))
        losses.append(max(-delta, 0.0))
    avg_gain = sum(gains) / window
    avg_loss = sum(losses) / window
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def stddev(values: list[float]) -> float:
    mean = sum(values) / len(values)
    variance = sum((value - mean) ** 2 for value in values) / len(values)
    return math.sqrt(variance)


def bollinger(values: list[float], window: int = 20) -> dict[str, float] | None:
    if len(values) < window:
        return None
    sample = values[-window:]
    middle = sum(sample) / window
    deviation = stddev(sample)
    return {
        "middle": middle,
        "upper": middle + 2 * deviation,
        "lower": middle - 2 * deviation,
    }


def atr(rows: list[dict], window: int = 14) -> float | None:
    if len(rows) <= window:
        return None
    true_ranges = []
    for previous, current in zip(rows[-(window + 1) : -1], rows[-window:]):
        high = float(current["high"])
        low = float(current["low"])
        prev_close = float(previous["close"])
        true_ranges.append(max(high - low, abs(high - prev_close), abs(low - prev_close)))
    return sum(true_ranges) / window


def main() -> int:
    parser = argparse.ArgumentParser(description="Calculate technical indicators from OHLCV JSON.")
    parser.add_argument("--input", required=True, help="Path to normalized OHLCV JSON.")
    parser.add_argument("--output", help="Optional output path. Defaults to stdout.")
    args = parser.parse_args()

    rows = load_rows(Path(args.input))
    closes = [float(row["close"]) for row in rows]

    ema12 = ema(closes, 12)
    ema26 = ema(closes, 26)
    macd_line = None if ema12 is None or ema26 is None else ema12 - ema26

    result = {
        "sma20": sma(closes, 20),
        "sma50": sma(closes, 50),
        "sma60": sma(closes, 60),
        "sma200": sma(closes, 200),
        "ema10": ema(closes, 10),
        "ema12": ema12,
        "ema26": ema26,
        "macd_line": macd_line,
        "rsi14": rsi(closes, 14),
        "bollinger20": bollinger(closes, 20),
        "atr14": atr(rows, 14),
    }

    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(payload)
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
