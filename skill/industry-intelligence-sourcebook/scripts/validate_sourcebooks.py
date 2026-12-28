# > **版本**：v1.0 | **类型**：🛠️ | **日期**：2026-08-26 | **状态**：活跃
# > **用途**：T-竞品域 复盘修复 P1——契约声明存在但实际缺失（DSH 回执 2026-08-26 实证「情报源校验脚本缺失·只能做 JSON 合法性校验」）·递归闭环补齐
# > **依赖**：无第三方依赖（手写结构校验·最小可用）
# > **触发**：手动/自动化——修改 references/*_sourcebook.json 后运行·SKILL.md 技能维护流程要求
# > **变更**：v1.0 首建——补齐契约承诺（2026-08-26·T-竞品域 复盘修复）

import time
import argparse
import json
import pathlib
import sys
# 🆕（OS 专项 Batch7 · 2026-09-23 B机）本文件原只 `import pathlib`（用 `pathlib.Path.home()`），
#   而新接入的 `_qdr_host_*` helper 用裸 `Path` ⇒ 补此导入（**纯增量**·与其余文件一致）。
from pathlib import Path  # noqa: E402


# ══════════════════════════════════════════════════════════════════════════
# 🆕（OS 专项 Batch 7 · 2026-09-23 B机）**宿主路径机器无关化**
# ══════════════════════════════════════════════════════════════════════════
# 🛑 改前：`Path.home() / ".workbuddy" / …` **写死 WorkBuddy 宿主** ⇒ 换宿主/换 OS 即指错目录。
#   实测（B机 2026-09-23）：`~/.workbuddy` 与 `~/.dsh` **两套同时存在** ⇒ 旧码在 DSH 上
#   读的是**别的宿主的旧副本**（skills 计数 55 vs 67）。
# 🔑 改后：走 `host_paths` 既有解析（host_map SSOT > 约定式推导）·不新造抽象。
#   · **口径**：宿主**通用**用法 ⇒ 当前宿主；**WorkBuddy 专有产物**（`workbuddy.db` /
#     `connectors` 等）⇒ `host_config_dir("workbuddy")` **显式点名宿主**（真行为等价）。
#   · `except` 分支为**已声明终点兜底**（BOUNDARY）：仅当 `host_paths` 自身不可导入时可达。
def _qdr_host_config_dir(host=None):
    """当前（或指定）宿主配置根；`host_paths` 不可用时退回 WorkBuddy 默认。"""
    try:
        import sys as _hp_sys
        _hp_dir = str(Path(__file__).resolve().parent)
        if _hp_dir not in _hp_sys.path:
            _hp_sys.path.insert(0, _hp_dir)
        from host_paths import host_config_dir as _hcd
        return _hcd(host)
    except Exception:  # noqa: BLE001
        return Path.home() / ".workbuddy"  # BOUNDARY: 仅 host_paths 不可用时可达


def _qdr_host_skills_dir(host=None):
    """当前（或指定）宿主技能根；`host_paths` 不可用时退回 WorkBuddy 默认。"""
    try:
        import sys as _hp_sys
        _hp_dir = str(Path(__file__).resolve().parent)
        if _hp_dir not in _hp_sys.path:
            _hp_sys.path.insert(0, _hp_dir)
        from host_paths import host_skills_dir as _hsd
        return _hsd(host)
    except Exception:  # noqa: BLE001
        return Path.home() / ".workbuddy" / "skills"  # BOUNDARY: 仅 host_paths 不可用时可达


# 契约声明路径（industry-intelligence-sourcebook 技能·运行时推导·防硬编码跨环境失效）
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
DEFAULT_SOURCEBOOK_DIR = (
    _qdr_host_skills_dir() / "industry-intelligence-sourcebook" / "references"
)
DEFAULT_SCHEMA_NAME = "sourcebook_schema.json"

TOP_LEVEL_REQUIRED = [
    "industry", "industry_zh", "version", "last_updated", "source_pyramid",
    "competitors", "search_whitelist", "query_templates", "cross_validation", "scoring",
]
TIER_NAMES = ["L1", "L2", "L3", "L4"]
ENTRY_REQUIRED = ["id", "name_zh", "name_en"]


def _load_json(path: pathlib.Path) -> tuple:
    """读取 JSON·返回 (data, error)。"""
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except Exception as e:
        return None, f"JSON 解析失败: {e}"


def validate_file(path: pathlib.Path) -> tuple:
    """校验单个 sourcebook JSON·返回 (ok, fails, warns)。"""
    data, err = _load_json(path)
    if err:
        return False, [err], []
    if not isinstance(data, dict):
        return False, ["顶层必须是 JSON 对象"], []
    fails, warns = [], []

    # 1. 顶层必需字段
    for k in TOP_LEVEL_REQUIRED:
        if k not in data:
            fails.append(f"缺顶层字段: {k}")

    # 2. source_pyramid L1-L4
    sp = data.get("source_pyramid")
    if sp is None:
        fails.append("缺 source_pyramid")
    else:
        for tier in TIER_NAMES:
            t = sp.get(tier)
            if t is None:
                fails.append(f"source_pyramid 缺 {tier} 层")
                continue
            entries = t.get("entries") if isinstance(t, dict) else None
            if not isinstance(entries, list):
                fails.append(f"{tier} 层缺 entries 列表")
                continue
            for i, e in enumerate(entries):
                for k in ENTRY_REQUIRED:
                    if not isinstance(e, dict) or not e.get(k):
                        fails.append(f"{tier}[{i}] 缺字段: {k}")
                # P0 verification 字段（schema 可选·建议补全·warn 不阻断——历史文件 L3/L4 媒体源多未填）
                if isinstance(e, dict) and "verification" not in e:
                    warns.append(f"{tier}[{i}] 缺 P0 verification 字段（建议补全）")

    # 3. competitors 分层存在性
    comp = data.get("competitors")
    if comp is not None and not isinstance(comp, dict):
        fails.append("competitors 必须是对象")

    return len(fails) == 0, fails, warns


def main():
    ap = argparse.ArgumentParser(description="行业情报源 sourcebook JSON 结构校验器")
    ap.add_argument("--sourcebook-dir", default=str(DEFAULT_SOURCEBOOK_DIR), help="sourcebook 目录（默认技能 references/）")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    ap.add_argument("--file", default="", help="只校验单个文件（可选·覆盖目录扫描）")
    args = ap.parse_args()

    if args.file:
        targets = [pathlib.Path(args.file)]
    else:
        d = pathlib.Path(args.sourcebook_dir)
        if not d.is_dir():
            print(json.dumps({"ok": False, "reason": f"目录不存在: {d}"}, ensure_ascii=False))
            sys.exit(2)
        targets = sorted(p for p in d.glob("*_sourcebook.json"))
        # 排除 schema 文件本身
        targets = [p for p in targets if p.name not in ("sourcebook.schema.json", DEFAULT_SCHEMA_NAME)]

    if not targets:
        print(json.dumps({"ok": False, "reason": "未找到 *_sourcebook.json 文件"}, ensure_ascii=False))
        sys.exit(2)

    results = []
    for p in targets:
        ok, fails, warns = validate_file(p)
        results.append({"file": p.name, "ok": ok, "fails": fails[:10], "warns": warns[:10]})

    n_ok = sum(1 for r in results if r["ok"])
    n_warn = sum(len(r["warns"]) for r in results)
    summary = {"ok": n_ok == len(results), "checked": len(results), "passed": n_ok,
               "warns_total": n_warn, "results": results}
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        for r in results:
            status = "✅" if r["ok"] else "❌"
            print(f"{status} {r['file']}" + (f"（{len(r['fails'])} fail·{len(r['warns'])} warn）" if r["fails"] or r["warns"] else ""))
            for f in r["fails"]:
                print(f"    ❌ {f}")
            for w in r["warns"]:
                print(f"    ⚠️ {w}")
        print(f"--- {n_ok}/{len(results)} 通过（warn {n_warn}）---")
    sys.exit(0 if summary["ok"] else 1)


def self_test() -> int:
    """本件【自己的不变量】自检（`T-3-6154`）。

    🎯 每条断言**测本件真实不变量** ∧ **能引到源码行** ∧ **可反转**。
    🅑 **hermetic ＋ 快**：`validate_file`/`_load_json` 均**纯函数**，输入在 **tempfile**
       （🛑 不读真 skills references／零子进程）。
    🅑 **🎯顶层 10 字段** ∧ **🎯金字塔 4 层** ∧ **🎯entry 3 字段** ∧ **🎯verification 仅 warn**。
    """
    import io
    import json as _json
    import tempfile as _tf
    from pathlib import Path

    results, failed, _crash = [], [], None

    def _ck(name, cond, src_line):
        results.append({"name": name, "src": src_line, "ok": bool(cond)})
        if not cond:
            failed.append("%s（依据 %s）" % (name, src_line))

    _td = None
    try:
        # ①②③ 常量
        _ck("① 🎯`TOP_LEVEL_REQUIRED` **10 项**（L68-71 势断言）",
            len(TOP_LEVEL_REQUIRED) == 10, "L68-71")
        _ck("② 🎯`TIER_NAMES` **4 项** == L1/L2/L3/L4（L72）",
            TIER_NAMES == ["L1", "L2", "L3", "L4"], "L72")
        _ck("③ 🎯`ENTRY_REQUIRED` **3 项** == id/name_zh/name_en（L73）",
            ENTRY_REQUIRED == ["id", "name_zh", "name_en"], "L73")

        _td = _tf.TemporaryDirectory()
        _base = Path(_td.name)

        def _wr(name, obj, raw=None):
            p = _base / name
            if raw is not None:
                p.write_text(raw, encoding="utf-8", newline="")
            else:
                p.write_text(_json.dumps(obj, ensure_ascii=False),
                             encoding="utf-8", newline="")
            return p

        # ④⑤ _load_json
        _p_ok = _wr("ok.json", {"a": 1})
        _d, _e = _load_json(_p_ok)
        _ck("④ 🎯**`_load_json` 成功 ⇒ (data, None)**（L78-79）",
            _d == {"a": 1} and _e is None, "L78-79")
        _p_bad = _wr("bad.json", None, raw="{not json")
        _d2, _e2 = _load_json(_p_bad)
        _ck("⑤ 🎯**失败 ⇒ (None, 含『解析失败』)**（L80-81）",
            _d2 is None and "解析失败" in (_e2 or ""), "L80-81")

        # ⑥ 🎯JSON 坏 ⇒ (False, [err], [])
        _ok, _f, _w = validate_file(_p_bad)
        _ck("⑥ 🎯**JSON 坏 ⇒ `(False, [err], [])`**（L86-88）",
            _ok is False and len(_f) == 1 and _w == [], "L86-88")

        # ⑦ 🎯非 dict ⇒ 特定文案
        _p_nd = _wr("nd.json", [1, 2])
        _ok2, _f2, _ = validate_file(_p_nd)
        _ck("⑦ 🎯**非 dict ⇒ `['顶层必须是 JSON 对象']`**（L89-90）",
            _ok2 is False and _f2 == ["顶层必须是 JSON 对象"], "L89-90")

        def _good():
            _sp = {}
            for _t in TIER_NAMES:
                _sp[_t] = {"entries": [
                    {"id": "s%d" % i, "name_zh": "中", "name_en": "en",
                     "verification": "v"} for i in range(1)]}
            return {
                "industry": "i", "industry_zh": "行", "version": "1",
                "last_updated": "2026-01-01", "source_pyramid": _sp,
                "competitors": {}, "search_whitelist": [],
                "query_templates": [], "cross_validation": [], "scoring": {},
            }

        # ⑧ 🎯完整合法 ⇒ (True, [], [])
        _p_g = _wr("good.json", _good())
        _ok3, _f3, _w3 = validate_file(_p_g)
        _ck("⑧ 🎯**完整合法 ⇒ `(True, [], [])`**（L125）",
            _ok3 is True and _f3 == [] and _w3 == [], "L125")

        # ⑨ 🎯顶层缺字段 ⇒ fails
        _g9 = _good()
        _g9.pop("industry")
        _ok9, _f9, _ = validate_file(_wr("m9.json", _g9))
        _ck("⑨ 🎯**顶层缺字段 ⇒ fail 文案含『缺顶层字段: industry』**（L94-96）",
            _ok9 is False and any("缺顶层字段: industry" in x for x in _f9), "L94-96")

        # ⑩ 🎯source_pyramid None ⇒ fail
        _g10 = _good()
        _g10["source_pyramid"] = None
        _ok10, _f10, _ = validate_file(_wr("m10.json", _g10))
        _ck("⑩ 🎯**`source_pyramid` None ⇒ 『缺 source_pyramid』**（L100-101）",
            any("缺 source_pyramid" in x for x in _f10), "L100-101")

        # ⑪ 🎯tier 缺 ⇒ fail
        _g11 = _good()
        _g11["source_pyramid"].pop("L3")
        _ok11, _f11, _ = validate_file(_wr("m11.json", _g11))
        _ck("⑪ 🎯**tier 缺 ⇒ 『source_pyramid 缺 L3 层』**（L105-106）",
            any("缺 L3 层" in x for x in _f11), "L105-106")

        # ⑫ 🎯entries 非 list ⇒ fail
        _g12 = _good()
        _g12["source_pyramid"]["L1"] = {"entries": "not-a-list"}
        _ok12, _f12, _ = validate_file(_wr("m12.json", _g12))
        _ck("⑫ 🎯**entries 非 list ⇒ 『L1 层缺 entries 列表』**（L109-110）",
            any("L1 层缺 entries 列表" in x for x in _f12), "L109-110")

        # ⑬ 🎯entry 缺三字段 ⇒ fail
        _g13 = _good()
        _g13["source_pyramid"]["L1"]["entries"] = [{"id": "x"}]
        _ok13, _f13, _ = validate_file(_wr("m13.json", _g13))
        _ck("⑬ 🎯**entry 缺 name_zh/name_en ⇒ 两条 fail**（L112-115）",
            sum(1 for x in _f13 if "缺字段" in x) == 2, "L112-115")

        # ⑭ 🎯缺 verification ⇒ warns（🛑 不阻断）
        _g14 = _good()
        _g14["source_pyramid"]["L2"]["entries"] = [{"id": "y", "name_zh": "中",
                                                    "name_en": "en"}]
        _ok14, _f14, _w14 = validate_file(_wr("m14.json", _g14))
        _ck("⑭ 🎯**缺 `verification` ⇒ warns ∧ 🛑 **`ok` 仍为 True**"
            "（`warn 不阻断`·L116-118）",
            _ok14 is True and _f14 == []
            and any("P0 verification" in x for x in _w14), "L116-118")

        # ⑮ 🎯competitors 非 dict ⇒ fail
        _g15 = _good()
        _g15["competitors"] = ["x"]
        _ok15, _f15, _ = validate_file(_wr("m15.json", _g15))
        _ck("⑮ 🎯**`competitors` 非 dict ⇒ 『必须是对象』**（L121-123）",
            any("competitors 必须是对象" in x for x in _f15), "L121-123")

        # ⑯ 🎯ok 与 fails 的关系
        _ck("⑯ 🎯**`ok == (len(fails) == 0)`**（**关系不变量**·L125）",
            (_ok15 is False and len(_f15) > 0) and (_ok3 is True and len(_f3) == 0),
            "L125")

        # ⑰ 🎯warns 不影响 ok
        _g17 = _good()
        for _t in TIER_NAMES:
            _g17["source_pyramid"][_t]["entries"] = [
                {"id": "z", "name_zh": "中", "name_en": "en"}]
        _ok17, _f17, _w17 = validate_file(_wr("m17.json", _g17))
        _ck("⑰ 🎯**4 层全缺 verification ⇒ warns 4 条 ∧ `ok` 仍 True**"
            "（**关系不变量**·L116-118）",
            _ok17 is True and len(_w17) == 4, "L116-118")
    except Exception as _e:
        import traceback as _tb
        _crash = "%s: %s ｜ %s" % (type(_e).__name__, _e, _tb.format_exc().strip().split("\\n")[-1])
    finally:
        if _td is not None:
            try:
                _td.cleanup()
            except Exception:
                pass

    if _crash:
        results.append({"name": "自检中途异常", "src": "-", "ok": False})
        failed.append("自检中途异常 ⇒ %s" % _crash)

    try:
        _t, _p = len(results), sum(1 for r in results if r["ok"])
        print(_json.dumps({"self_test": "pass" if not failed else "fail", "mode": "ck-counting",
                           "total": _t, "passed": _p, "failed": failed}, ensure_ascii=False))
    except Exception as _e3:
        print('{"total": null, "passed": null, "failed": ["报告段异常 %s"]}' % type(_e3).__name__)
        return 1
    return 0 if not failed else 1



# 短路须在 __main__ 之前（**模块级·零缩进**·通则104）
# 🆕 2026-10-17 B机 r49（通则146）：加 `__name__ == "__main__"` 守卫 ——
#   裸短路块在**被 import 的模块**里是【劫持】而非自检（实证：signal_emitter 劫持了
#   signal_dispatch 的 --self-test ⇒ 乙类 N=0/7·历史未闭项）。
if __name__ == "__main__" and "--self-test" in sys.argv:
    try:
        sys.exit(self_test())
    except SystemExit:
        raise
    except Exception as _e_st:
        import json as _j_st
        print(_j_st.dumps({"self_test": "fail", "mode": "ck-counting",
                           "total": 0, "passed": 0,
                           "failed": ["自检中途异常 %s: %s" % (type(_e_st).__name__, _e_st)]},
                          ensure_ascii=False))
        sys.exit(1)
_timeout_s = 120.0
for _i, _a in enumerate(sys.argv):
    if _a == "--timeout" and _i + 1 < len(sys.argv):
        try:
            _timeout_s = float(sys.argv[_i + 1])
        except ValueError:
            pass
    elif _a.startswith("--timeout="):
        try:
            _timeout_s = float(_a.split("=", 1)[1])
        except ValueError:
            pass
if _timeout_s < 0.01:
    print("[完成] 超时未执行（未判定 != 通过）", flush=True)
    sys.exit(3)
_want_progress = ("--progress" in sys.argv) or any(a.startswith("--progress=") for a in sys.argv)
if "--json" not in sys.argv:
    print("[启动] validate_sourcebooks: timeout=%.3fs progress=%s" % (_timeout_s, _want_progress), flush=True)
if __name__ == "__main__":
    main()
