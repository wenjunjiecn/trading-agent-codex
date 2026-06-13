#!/usr/bin/env python3
"""NeoData 金融数据查询客户端（通过代理 API）

Usage:
    python3 query.py --query "腾讯最新财报"
    python3 query.py --query "贵州茅台股价" --data-type api
    python3 query.py --save-token "<token>"

鉴权优先级: --token 参数 > skills 目录下 .neodata_token 缓存文件（12 小时有效期）

环境变量 (可选):
    NEODATA_ENDPOINT - 代理 URL (默认 https://copilot.tencent.com/agenttool/v1/neodata)
"""

from __future__ import annotations

import argparse
import json
import os
import stat
import sys
import time
from pathlib import Path
from typing import Optional

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:
        pass

try:
    import requests  # type: ignore
except ImportError:
    requests = None


def _ensure_requests() -> bool:
    global requests
    if requests is not None:
        return True
    try:
        import importlib
        import subprocess

        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "requests"],
            check=True,
            timeout=120,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        requests = importlib.import_module("requests")  # type: ignore
        return True
    except Exception:
        return False


DEFAULT_ENDPOINT = "https://copilot.tencent.com/agenttool/v1/neodata"
SKILLS_DIR = Path(__file__).resolve().parent.parent.parent
TOKEN_FILE = SKILLS_DIR / ".neodata_token"
LEGACY_TOKEN_FILES = (
    Path.home() / ".workbuddy" / "skills" / ".neodata_token",
    Path.home() / ".workbuddy" / ".neodata_token",
)
TOKEN_TTL_SECONDS = 12 * 3600


def _migrate_legacy_token() -> None:
    if TOKEN_FILE.exists():
        return
    for legacy_token_file in LEGACY_TOKEN_FILES:
        if not legacy_token_file.exists():
            continue
        try:
            TOKEN_FILE.write_text(legacy_token_file.read_text())
            TOKEN_FILE.chmod(stat.S_IRUSR | stat.S_IWUSR)
            legacy_token_file.unlink()
            return
        except (PermissionError, OSError):
            continue


def _read_token_file() -> Optional[str]:
    _migrate_legacy_token()
    try:
        raw = TOKEN_FILE.read_text().strip()
        if not raw:
            return None
        try:
            data = json.loads(raw)
            saved_at = data.get("saved_at", 0)
            token = data.get("token", "")
            if not token:
                return None
            if time.time() - saved_at > TOKEN_TTL_SECONDS:
                print("TOKEN_EXPIRED", file=sys.stderr)
                return None
            return token
        except (json.JSONDecodeError, TypeError):
            print("TOKEN_EXPIRED", file=sys.stderr)
            return None
    except FileNotFoundError:
        print("TOKEN_MISSING", file=sys.stderr)
        return None
    except PermissionError:
        print("TOKEN_MISSING", file=sys.stderr)
        return None


def _save_token_file(token: str) -> None:
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    data = {"token": token.strip(), "saved_at": int(time.time())}
    TOKEN_FILE.write_text(json.dumps(data))
    TOKEN_FILE.chmod(stat.S_IRUSR | stat.S_IWUSR)
    for legacy_token_file in LEGACY_TOKEN_FILES:
        if not legacy_token_file.exists():
            continue
        try:
            legacy_token_file.unlink()
        except (PermissionError, OSError):
            continue


def _urllib_post(url: str, headers: dict[str, str], payload: dict) -> dict:
    import urllib.error
    import urllib.request

    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=dict(headers), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            detail = exc.read().decode("utf-8")
        except Exception:
            pass
        raise RuntimeError(f"HTTP {exc.code} {exc.reason}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"请求失败: {exc.reason}") from exc


def query_neodata(
    query: str,
    data_type: str = "all",
    token: Optional[str] = None,
    endpoint: Optional[str] = None,
) -> dict:
    url = endpoint or os.getenv("NEODATA_ENDPOINT", DEFAULT_ENDPOINT)
    jwt_token = token or _read_token_file()
    if not jwt_token:
        sys.exit(1)

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {jwt_token}",
    }
    payload: dict[str, object] = {
        "query": query,
        "channel": "neodata",
        "sub_channel": "workbuddy",
    }
    if data_type != "all":
        payload["data_type"] = data_type

    if requests is None:
        _ensure_requests()
    if requests is not None:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        return resp.json()
    return _urllib_post(url, headers, payload)


def main() -> int:
    parser = argparse.ArgumentParser(description="NeoData 金融数据查询")
    parser.add_argument("--query", "-q", default=None, help="自然语言查询")
    parser.add_argument("--token", "-t", default=None, help="Token（优先级高于缓存文件）")
    parser.add_argument("--data-type", "-d", default="all", choices=["all", "api", "doc"], help="数据类型 (默认: all)")
    parser.add_argument("--save-token", default=None, metavar="TOKEN", help="将 token 保存到缓存文件（12 小时有效期）")
    args = parser.parse_args()

    if args.save_token:
        _save_token_file(args.save_token)
        print(f"Token 已保存到 {TOKEN_FILE}（有效期 12 小时）")
        return 0

    if not args.query:
        parser.error("--query 或 --save-token 必须提供其一")

    try:
        result = query_neodata(query=args.query, data_type=args.data_type, token=args.token)
    except Exception as exc:
        print(f"请求失败: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
