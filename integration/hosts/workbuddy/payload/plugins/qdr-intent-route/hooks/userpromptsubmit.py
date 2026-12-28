#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q博士 跨宿主意图识别 —— WorkBuddy `UserPromptSubmit` hook 适配器（v1.3）。

【为什么要它·一手】WorkBuddy `settings.json` 顶层键实测＝`autoLaunchDesired/claw/enableModelOptimization/
enabledPlugins/officeFileAssociationsRepairMarker/sandbox/skillOverrides` —— **无 `hooks` 键**、也无
`hooks.json`；而「跨宿主意图识别」概念**声明**走三宿主官方机制（WorkBuddy/Codex `UserPromptSubmit` +
DSH Cordis 订阅）⇒ 🎯 **前半段（AI 是否主动调 `qdr_router.py`）没接线**：不说「Q博士/qdr」触发词时
整条治理链路等于不存在（＝使用者体感的「时灵时不灵」，根因在**宿主侧 hook 未装**，不在路由器）。

【平台契约·一手证据（🛑 不猜）】
  · 载体形态：插件包内 `hooks/hooks.json`（实机样例：`financial-analysis`／`ppt-implement`／`hookify`）；
  · 事件名：`UserPromptSubmit`（`hookify/commands/help.md` 逐字列举四事件之一）；
  · 命令占位符：`${CODEBUDDY_PLUGIN_ROOT}`／`${CODEBUDDY_PROJECT_DIR}`（样例逐字）；
  · 入参：**stdin JSON**，提示词键＝**`user_prompt`**（`hookify/core/rule_engine.py:228`
    `return input_data.get('user_prompt', '')` 逐字）；
  · 出参：**stdout JSON**（`systemMessage` ／ `hookSpecificOutput`；`hookify/hooks/userpromptsubmit.py`
    逐字 `print(json.dumps(result))`）；
  · 纪律：**恒 `exit 0`**（同一脚本逐字 `finally: sys.exit(0)`）⇒ hook **绝不得阻塞使用者输入**。

【单一实现（🛑 `#117`）】路由判定**不在此重写**：调既有唯一实现 `scripts/qdr_router.py`（`qdr.intent.route`）。
  本件只是**宿主适配层**：取词 → 调路由 → 注入提示 ＋ 落回执。

【回执（可复算验收）】每次调用追加一行 JSON 到
  已配置治理者根内的运行期 hook 回执账本（由 `RECEIPT_REL` 解析）
  ⇒ 验收判据：输入含「Q博士」后该文件出现 `matched=true` 行（`leg=workbuddy.hook`）。
  🛑 不可用（没装 QDR／路由超时）⇒ 落 `state=unavailable` 行（**未判定 ≢ 通过**），仍 `exit 0`。
"""
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

# 🆕 2026-11-03（黑框根治·对齐 B 机 `8c5efe873` / main 仓 `winhide` 口径）：WorkBuddy 的 hook runner
#   无可见控制台 ⇒ 本适配器 spawn 的 `qdr_router.py` 会新分配**可见**控制台（Windows Terminal 黑窗）。
#   ⇒ 所有子进程统一补 CREATE_NO_WINDOW（仅 Windows；其他平台为 0）。
_NO_WIN = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0

# 🆕 2026-10-01（B机 r1535·`HO-089`·**GBK 载荷族·跨分支面**）：**防御式 stdout/stderr reconfigure**——
#   本件 print 载荷含 GBK 不可编码字符（🛑/✅/🔴 等），在 **GBK 控制台**下抛 `UnicodeEncodeError`
#   ⇒ 判据内容对但**出口读数不可信**（主仓同族已修 5 例·本分支此前**不在判据扫描域内**）。
if hasattr(sys.stdin, "reconfigure"):
    sys.stdin.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


TRIGGERS = ("q博士", "qdr", "博士/qdr")
RECEIPT_REL = Path("governance") / "data" / "perception" / "hook_receipts" / "qdr_intent_route.jsonl"


def _qdr_root():
    """由显式环境或 WorkBuddy 已部署的 QDR 服务配置解析根目录。"""
    def valid_root(value):
        if not isinstance(value, str) or not value.strip():
            return None
        root = Path(value).expanduser()
        return root if (root / "scripts" / "qdr_router.py").is_file() else None

    for key in ("QDR_ROOT", "QDR_HOME"):
        root = valid_root(os.environ.get(key))
        if root is not None:
            return root
    try:
        config = json.loads((Path.home() / ".workbuddy" / "mcp.json").read_text(encoding="utf-8"))
        qdr_env = config["mcpServers"]["qdr"]["env"]
        for key in ("QDR_ROOT", "QDR_HOME"):
            root = valid_root(qdr_env.get(key))
            if root is not None:
                return root
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return None


def _receipt(root, payload, matched, route, state, note=""):
    if root is None:
        return
    try:
        p = root / RECEIPT_REL
        p.parent.mkdir(parents=True, exist_ok=True)
        row = {"ts": datetime.now(timezone.utc).isoformat(), "leg": "workbuddy.hook",
               "hook": "UserPromptSubmit", "matched": bool(matched), "route": route,
               "state": state, "prompt_len": len(payload or ""), "note": note}
        with p.open("a", encoding="utf-8", newline="") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:                                          # noqa: BLE001 —— 回执失败绝不阻塞
        pass


def _route(root, prompt, timeout=5.0):
    """调**唯一实现** `qdr_router.py <prompt> --json` ⇒ `(info_dict, err)`。

    🛑 键**逐字取自实跑输出**（一手：`channel`／`action_type`／`target`／`confidence`／`description`／`prompt`），
      🛑 不猜、不另立契约；`channel=fallback` **不是失败**（＝路由器「意图不明确⇒兜底通道」，仍属 QDR 域）。
    """
    try:
        r = subprocess.run([sys.executable, str(root / "scripts" / "qdr_router.py"), prompt, "--json"],
                           cwd=str(root), capture_output=True, timeout=timeout, creationflags=_NO_WIN)
        if r.returncode != 0:
            return None, "router_exit_rc=%s" % r.returncode
        doc = json.loads(r.stdout.decode("utf-8", "replace") or "{}")
        if not isinstance(doc, dict):
            return None, "router_output_not_object"
        info = {"channel": doc.get("channel"), "action_type": doc.get("action_type"),
                "target": doc.get("target"), "confidence": doc.get("confidence"),
                "description": doc.get("description")}
        if not info["channel"] and not info["target"]:
            return None, "router_no_route_key(rc=%s)" % r.returncode
        return info, ""
    except Exception as e:                                     # noqa: BLE001
        return None, "%s: %s" % (type(e).__name__, str(e)[:80])


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:                                          # noqa: BLE001
        data = {}
    prompt = ""
    if isinstance(data, dict):
        prompt = str(data.get("user_prompt") or data.get("prompt") or data.get("message") or "")
    low = prompt.lower()
    root = _qdr_root()
    if not prompt.strip():
        _receipt(root, prompt, False, None, "empty_prompt")
        sys.exit(0)
    if not any(t in low or t in prompt for t in TRIGGERS):
        # 🛑 未命中 ⇒ **静默**（不注入·不影响使用者）——但**仍留回执**（证明 hook 在跑·可复算）
        _receipt(root, prompt, False, None, "no_trigger")
        sys.exit(0)
    if root is None:
        _receipt(None, prompt, True, None, "unavailable")
        print(json.dumps({"systemMessage": "Q博士 hook：QDR 根不可解析（未装治理者）⇒ 本机无路由能力"
                                          "（🛑 未判定 ≢ 通过）"}, ensure_ascii=False))
        sys.exit(0)
    route, err = _route(root, prompt)
    _receipt(root, prompt, True, (route or {}).get("channel") or (route or {}).get("target"),
             "ok" if route else "unavailable", err)
    if not route:
        print(json.dumps({"systemMessage": "Q博士 hook：命中触发词但路由不可用（%s）⇒ 请人工调 "
                                          "`python scripts/qdr_router.py \"<你的输入>\" --json`" % (err or "?"),
                          "hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                                 "additionalContext": "QDR_ROUTE_UNAVAILABLE"}},
                         ensure_ascii=False))
        sys.exit(0)
    _ch = route.get("channel") or "—"
    _tg = route.get("target") or "—"
    _desc = str(route.get("description") or "")[:80]
    ctx = ("🛑 Q博士治理链路命中（意图识别·workbuddy `UserPromptSubmit` hook）："
           "`qdr.intent.route` ⇒ channel=`%s` ｜ action_type=`%s` ｜ target=`%s` ｜ confidence=%s ｜ %s。"
           "执行体＝`python scripts/qdr_router.py \"<原始输入>\" --json`（🛑 同源唯一实现·勿凭记忆拼装能力面）。"
           % (_ch, route.get("action_type") or "—", _tg, route.get("confidence"), _desc))
    print(json.dumps({"systemMessage": ctx,
                      "hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                                             "additionalContext": ctx}},
                     ensure_ascii=False))
    sys.exit(0)


def self_test():
    """隔离真进程验证路由注入、第三态、非命中静默和无根降级。"""
    with tempfile.TemporaryDirectory(prefix="qdr-workbuddy-hook-") as td:
        temp = Path(td)
        root = temp / "qdr fixture"
        scripts = root / "scripts"
        scripts.mkdir(parents=True)
        router = scripts / "qdr_router.py"
        env = os.environ.copy()
        for key in ("QDR_ROOT", "QDR_HOME"):
            env.pop(key, None)
        env["HOME"] = str(temp / "home")
        env["USERPROFILE"] = str(temp / "home")
        env["QDR_ROOT"] = str(root)

        def probe(prompt, custom_env=None):
            return subprocess.run([sys.executable, str(Path(__file__).resolve())],
                                  input=json.dumps({"user_prompt": prompt}, ensure_ascii=False),
                                  env=custom_env or env, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=12)

        router.write_text("import json\nprint(json.dumps({"
                          "'channel':'skill','action_type':'skill','target':'fixture-target',"
                          "'confidence':1.0,'description':'fixture'}))\n", encoding="utf-8")
        routed = probe("Q博士 帮我看链路")
        try:
            context = json.loads(routed.stdout)["hookSpecificOutput"]["additionalContext"]
        except (ValueError, KeyError, TypeError):
            context = ""
        receipt = root / RECEIPT_REL
        rows = [json.loads(line) for line in receipt.read_text(encoding="utf-8").splitlines()] if receipt.is_file() else []
        positive = routed.returncode == 0 and "fixture-target" in context and rows[-1]["state"] == "ok" if rows else False

        router.write_text("import sys\nsys.exit(3)\n", encoding="utf-8")
        undecided = probe("Q博士 帮我看链路")
        rows = [json.loads(line) for line in receipt.read_text(encoding="utf-8").splitlines()]
        third_state = (undecided.returncode == 0 and "不可用" in undecided.stdout
                       and rows[-1]["state"] == "unavailable")

        unmatched = probe("普通问题")
        rows = [json.loads(line) for line in receipt.read_text(encoding="utf-8").splitlines()]
        quiet = (unmatched.returncode == 0 and not unmatched.stdout.strip()
                 and rows[-1]["state"] == "no_trigger")

        no_root_env = env.copy()
        no_root_env.pop("QDR_ROOT", None)
        missing = probe("Q博士 帮我看链路", no_root_env)
        no_root = missing.returncode == 0 and "根不可解析" in missing.stdout
        checks = [positive, third_state, quiet, no_root]
        print("workbuddy hook self-test: %d/%d %s" %
              (sum(checks), len(checks), "PASS" if all(checks) else "FAIL"))
        return all(checks)


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(0 if self_test() else 1)
    main()
