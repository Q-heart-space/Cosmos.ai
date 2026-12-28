#!/usr/bin/env python3
# > **版本**：v1.1 | **类型**：🔌 | **日期**：2026-11-06 | **状态**：活跃
# > **Role**: WorkBuddy 宿主薄适配器；共享实现由自举器派生到本目录 common/qdr_mcp_host_proxy.py
# > **边界**：只注入 WorkBuddy 配置，不复制 QDR 业务逻辑或绑定判定。
"""WorkBuddy launcher for the shared, parameterized QDR MCP proxy."""

from __future__ import annotations

import os
import sys
from pathlib import Path

COMMON = Path(__file__).resolve().parent / "common"
if str(COMMON) not in sys.path:
    sys.path.insert(0, str(COMMON))

from qdr_mcp_host_proxy import QDRHostProxy  # noqa: E402


class WorkBuddyProxy(QDRHostProxy):
    """Thin identity configuration only; protocol logic is shared."""

    def __init__(self, root: str | None = None) -> None:
        os.environ.setdefault("QDR_HOST_ID", "workbuddy")
        os.environ.setdefault("QDR_MCP_HOST_KEY", "WorkBuddy")
        os.environ.setdefault("QDR_MCP_CLIENT_NAME", "WorkBuddy")
        os.environ.setdefault("QDR_HOST_ADAPTER_ISSUER", "workbuddy-mcp-adapter")
        os.environ.setdefault("QDR_CALLER", "workbuddy:mcp")
        super().__init__(root=root)


def self_test() -> int:
    saved = {key: os.environ.get(key) for key in (
        "QDR_HOST_ID", "QDR_MCP_HOST_KEY", "QDR_MCP_CLIENT_NAME",
        "QDR_HOST_ADAPTER_ISSUER", "QDR_CALLER")}
    try:
        os.environ.update({
            "QDR_HOST_ID": "workbuddy", "QDR_MCP_HOST_KEY": "WorkBuddy",
            "QDR_MCP_CLIENT_NAME": "WorkBuddy",
            "QDR_HOST_ADAPTER_ISSUER": "workbuddy-mcp-adapter",
            "QDR_CALLER": "workbuddy:mcp",
        })
        proxy = WorkBuddyProxy(root=os.getcwd())
        init = proxy._prepare({"method": "initialize", "params": {
            "protocolVersion": "2024-11-05", "clientInfo": {"name": "fixture"}}})
        call = proxy._prepare({"method": "tools/call", "params": {
            "name": "qdr.status", "arguments": {"trace_id": "fixture-trace"}}})
        receipt = call["params"]["_meta"]["qdr_host_session_binding"]
        ok = (init["params"]["clientInfo"]["name"] == "WorkBuddy"
              and receipt["host_id"] == "workbuddy"
              and receipt["issuer"] == "workbuddy-mcp-adapter")
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    print('{"self_test":"%s","assertions":["shared proxy","WorkBuddy identity","receipt shape"]}'
          % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="WorkBuddy QDR MCP stdio 薄适配器")
    parser.add_argument("--self-test", action="store_true", help="运行纯内存自检")
    args = parser.parse_args()
    if args.self_test:
        raise SystemExit(self_test())
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    raise SystemExit(WorkBuddyProxy().run())
