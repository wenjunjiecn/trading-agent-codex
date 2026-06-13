#!/usr/bin/env python3
"""Self-contained NeoData client for the trading-agent plugin."""

from __future__ import annotations

import argparse
import os
import json
import stat
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_ENDPOINT = "https://copilot.tencent.com/agenttool/v1/neodata"
DEFAULT_TOKEN_FILE = Path.home() / ".trading-agent-neodata-token.json"

try:
    import requests  # type: ignore
except ImportError:
    requests = None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a NeoData query directly from the trading-agent plugin.")
    parser.add_argument("--query", required=True, help="Natural-language NeoData query.")
    parser.add_argument("--token", help="NeoData access token. Falls back to NEODATA_TOKEN.")
    parser.add_argument("--data-type", choices=["all", "api", "doc"], default="all", help="Optional NeoData data type.")
    parser.add_argument("--endpoint", default=DEFAULT_ENDPOINT, help="NeoData endpoint URL.")
    parser.add_argument("--token-file", default=str(DEFAULT_TOKEN_FILE), help="Token cache file.")
    parser.add_argument("--save-token", metavar="TOKEN", help="Persist token for later calls.")
    return parser


def ensure_requests() -> bool:
    global requests
    if requests is not None:
        return True
    try:
        import importlib

        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "requests"],
            check=True,
            timeout=120,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        requests = importlib.import_module("requests")  # type: ignore
        return True
    except Exception:
        return False


def read_cached_token(path: Path) -> str | None:
    try:
        raw = path.read_text().strip()
    except FileNotFoundError:
        return None
    if not raw:
        return None
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return None
    token = payload.get("token")
    saved_at = payload.get("saved_at", 0)
    if not token:
        return None
    if int(time.time()) - int(saved_at) > 12 * 3600:
        return None
    return str(token)


def save_cached_token(path: Path, token: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"token": token.strip(), "saved_at": int(time.time())}))
    path.chmod(stat.S_IRUSR | stat.S_IWUSR)


def post_with_urllib(url: str, headers: dict[str, str], payload: dict) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} {exc.reason}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Request failed: {exc.reason}") from exc


def run_query(query: str, token: str, endpoint: str, data_type: str) -> dict:
    payload = {
        "query": query,
        "channel": "neodata",
        "sub_channel": "workbuddy",
    }
    if data_type != "all":
        payload["data_type"] = data_type

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
    }

    if requests is None:
        ensure_requests()
    if requests is not None:
        response = requests.post(endpoint, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    return post_with_urllib(endpoint, headers, payload)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    token_file = Path(args.token_file).expanduser()
    if args.save_token:
        save_cached_token(token_file, args.save_token)
        print(f"Saved token to {token_file}")
        return 0

    token = args.token or os.environ.get("NEODATA_TOKEN") or read_cached_token(token_file)
    if not token:
        parser.error("Missing NeoData token. Pass --token, set NEODATA_TOKEN, or save one with --save-token.")

    try:
        result = run_query(args.query, token, args.endpoint, args.data_type)
    except Exception as exc:
        print(f"Request failed: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
