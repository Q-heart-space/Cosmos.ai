#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q博士 能力自举器（载体自带·stdlib only；Codex hooks 需治理者脚本根）。

用法：python install.py [--dry-run] [--dest <平台配置根>] [--force]
判据：逐文件 sha256 校验（清单≠实体 ⇒ 拒绝落位·fail-closed）；落位前备份到 `~/.qdr-deploy-backups/`。
"""
import argparse
import hashlib
import json
import os
import pathlib
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

HERE = pathlib.Path(__file__).resolve().parent


def _roots(dest=None, meta=None):
    home = pathlib.Path(os.path.expanduser("~"))
    configured = dest or os.environ.get("QDR_HOST_ROOT")
    convention = str((meta or {}).get("config_dir") or "")
    if not configured and convention.startswith("$"):
        configured = os.environ.get(convention[1:])
    if not configured and convention.startswith(".") and ".." not in pathlib.Path(convention).parts:
        configured = str(home / convention)
    if not configured:
        return None
    cfg = pathlib.Path(configured).expanduser().resolve()
    skills = os.environ.get("QDR_HOST_SKILLS_DIR") or os.environ.get("QDR_SKILLS_DIR")
    if skills:
        skills_root = pathlib.Path(skills).expanduser().resolve()
    else:
        skills_root = cfg / "skills"
    return {"${HOME}": str(home), "${PLATFORM_CONFIG_DIR}": str(cfg),
            "${QDR_HOST_SKILLS_DIR}": str(skills_root)}


def _manifest_errors(man):
    invalid = []
    for it in man["files"]:
        src = HERE.parent / it["src"]
        if not src.is_file():
            invalid.append("清单件缺失：%s" % it["src"])
            continue
        h = hashlib.sha256(src.read_bytes()).hexdigest()
        if it.get("sha256") and h != it["sha256"]:
            invalid.append("校验失败（清单≠实体）：%s" % it["src"])
    return invalid


def _render_codex_hooks(src, qdr_root):
    """从模板参数生成本机命令；缺治理者脚本时保持未判定。"""
    if not qdr_root:
        return None, "Codex hooks 需要 --qdr-root 或 QDR_ROOT"
    root = pathlib.Path(qdr_root).expanduser().resolve()
    if not root.is_dir():
        return None, "QDR_ROOT 不存在：%s" % root
    try:
        doc = json.loads(src.read_text(encoding="utf-8"))
        for event, groups in doc["hooks"].items():
            for group in groups:
                for hook in group.get("hooks", []):
                    if hook.get("type") != "command":
                        continue
                    argv = hook.pop("command_argv", None)
                    if not isinstance(argv, list) or not argv or not all(
                            isinstance(arg, str) and arg and "\x00" not in arg
                            and "\n" not in arg and "\r" not in arg for arg in argv):
                        return None, "command_argv 缺失或非法：%s" % event
                    args = [arg.replace("${PYTHON}", sys.executable)
                            .replace("${QDR_ROOT}", str(root)) for arg in argv]
                    if any("${" in arg for arg in args):
                        return None, "hook 占位符未解析：%s" % event
                    scripts = [pathlib.Path(arg) for arg in args if arg.lower().endswith(".py")]
                    if not scripts or not all(script.is_file() for script in scripts):
                        return None, "hook 脚本不存在：%s" % event
                    hook["command"] = (subprocess.list2cmdline(args) if os.name == "nt"
                                       else shlex.join(args))
    except (OSError, ValueError, KeyError, TypeError) as e:
        return None, "hooks 模板不可解析：%s" % type(e).__name__
    return (json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8"), None


def self_test(man):
    checks = [
        (not _manifest_errors(man), "实际清单与载荷摘要"),
    ]
    altered = json.loads(json.dumps(man))
    altered["files"][0]["sha256"] = "0" * 64
    checks.append((bool(_manifest_errors(altered)), "摘要漂移负控"))
    altered["files"][0]["src"] = "__t34500_missing__/not_present"
    checks.append((bool(_manifest_errors(altered)), "缺件负控"))
    roots = _roots(str(HERE), man.get("_meta"))
    checks.append((roots is not None and roots["${PLATFORM_CONFIG_DIR}"] == str(HERE),
                   "显式宿主根"))
    hooks_src = HERE.parent / "hooks.json"
    hooks = json.loads(hooks_src.read_text(encoding="utf-8"))
    commands = [h for groups in hooks.get("hooks", {}).values()
                for group in groups for h in group.get("hooks", []) if h.get("type") == "command"]
    checks.append((len(commands) == 9 and all(isinstance(h.get("command_argv"), list)
                                                and h["command_argv"] for h in commands),
                   "九事件结构化命令"))
    _, missing = _render_codex_hooks(hooks_src, None)
    checks.append((bool(missing), "缺治理者根拒绝渲染"))
    with tempfile.TemporaryDirectory(prefix="qdr-codex-installer-") as t:
        root = pathlib.Path(t) / "qdr root"
        (root / "scripts").mkdir(parents=True)
        _, script_missing = _render_codex_hooks(hooks_src, str(root))
        checks.append((bool(script_missing), "缺 hook 脚本拒绝渲染"))
        for hook in commands:
            for arg in hook["command_argv"]:
                if arg.startswith("${QDR_ROOT}/scripts/") and arg.endswith(".py"):
                    (root / "scripts" / arg.rsplit("/", 1)[1]).write_text(
                        "print('hook-ok')\n", encoding="utf-8")
        rendered, render_error = _render_codex_hooks(hooks_src, str(root))
        output = json.loads(rendered) if rendered else {}
        commands_out = [h for groups in output.get("hooks", {}).values()
                        for group in groups for h in group.get("hooks", [])]
        checks.append((render_error is None and len(commands_out) == 9
                       and all("command_argv" not in h and "${" not in h.get("command", "")
                               for h in commands_out), "本机九事件命令渲染"))
    print(json.dumps({"self_test": "pass" if all(ok for ok, _ in checks) else "fail",
                      "checks": {label: ok for ok, label in checks}}, ensure_ascii=False))
    return 0 if all(ok for ok, _ in checks) else 1


def main():
    ap = argparse.ArgumentParser(description="Q博士 能力自举器（载体自带）")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--self-test", action="store_true", help="验证包内清单、摘要及拒绝路径")
    ap.add_argument("--dest", default=None, help="平台配置根（默认 --host 对应目录）")
    ap.add_argument("--force", action="store_true", help="覆盖已存在且内容不同的文件（先备份）")
    ap.add_argument("--qdr-root", default=None, help="Codex hooks 所需的治理者根（或设置 QDR_ROOT）")
    a = ap.parse_args()
    man = json.loads((HERE.parent.parent / "manifest.json").read_text(encoding="utf-8"))
    if a.self_test:
        return self_test(man)
    roots = _roots(a.dest, man.get("_meta"))
    if roots is None:
        print("  ⏸ 宿主配置根未判定：请设置 --dest、QDR_HOST_ROOT 或 Hermes 的 HERMES_HOME")
        return 3
    bak = pathlib.Path(os.path.expanduser("~")) / ".qdr-deploy-backups" / time.strftime("%Y%m%d_%H%M%S")
    copied = skipped = backed = 0
    # 整单验真后才写，避免第 N 件缺失或漂移时前 N-1 件已落位。
    invalid = _manifest_errors(man)
    if invalid:
        for problem in invalid:
            print("  🛑 " + problem)
        print("自举拒绝：清单校验失败 **%d** 件，零写入" % len(invalid))
        return 1
    hook_items = [it for it in man["files"] if it.get("src") == "hooks.json"]
    if len(hook_items) != 1:
        print("  🛑 Codex hooks 清单缺失或重复；零写入")
        return 1
    rendered_hooks, err = _render_codex_hooks(
        HERE.parent / "hooks.json", a.qdr_root or os.environ.get("QDR_ROOT"))
    if err:
        print("  ⏸ " + err + "；零写入")
        return 3
    for it in man["files"]:
        src = HERE.parent / it["src"]
        dst = pathlib.Path(it["dst"])
        for k, v in roots.items():
            dst = pathlib.Path(str(dst).replace(k, v))
        payload = rendered_hooks if it["src"] == "hooks.json" else src.read_bytes()
        same = dst.is_file() and dst.read_bytes() == payload
        if same:
            skipped += 1; continue
        if dst.is_file() and not a.force:
            print("  🔵 已存在且不同（no-clobber·需 --force）：%s" % dst); skipped += 1; continue
        if a.dry_run:
            print("  ✏️ [dry-run] %s → %s" % (it["src"], dst)); copied += 1; continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.is_file():
            b = bak / it["src"]; b.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dst, b); backed += 1
        if it["src"] == "hooks.json":
            dst.write_bytes(payload)
        else:
            shutil.copy2(src, dst)
        copied += 1
    print("自举结果：新增/覆盖 **%d** ｜ 跳过（已同/no-clobber）**%d** ｜ 备份 **%d** ｜ 清单缺件 **%d**"
          % (copied, skipped, backed, 0))
    if not a.dry_run and backed:
        print("备份根：%s" % bak)
    return 0


if __name__ == "__main__":
    sys.exit(main())
