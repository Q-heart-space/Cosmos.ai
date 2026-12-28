#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# > **版本**：v1.0 | **类型**：🛠️ | **日期**：2026-11-24 | **状态**：活跃
# > **依赖**：标准库；可选 jsonschema（缺失时打印 SCHEMA SKIPPED·🛑 不得读作通过）
# > **用途**：随技能分发，任何宿主可 `python references/sourcebook_contract_selftest.py` 复算
# > **变更**：v1.0 首建（2026-11-24·承接"契约有声明无判据"族：#117）
"""sourcebook_contract_selftest.py — 契约自检（正控 + 负控）。

为什么存在
──────────
业务空间侧的 validate_sourcebooks.py 是**另一个空间的工具**，技能分发到任何宿主后都不带它；
且它有两处**声明 ≠ 实现**的盲区（2026-11-24 一手实测）：
  ① `redundant_with` 的目标 id **从不校验存在性**（填 `nonexistent` 一样 PASS）
  ② `unique_coverage` 与 `redundant_with` **同时存在**也不报错（anyOf 是"或"，但语义是二选一）
⇒ 本脚本把这两条补上，并用**负控**证明"检测器真的会红"——🛑 只有正控全绿的检测器等于没检测。

判据设计（第一性原理）
──────────
每个源的收录理由只有两种：① `unique_coverage`（不可替代）② `redundant_with`（承认冗余）。
"没想过"不是答案。🛑 本脚本**不逼人编造独特价值**，只判"二选一是否给了、且自洽"。

用法
────
    python references/sourcebook_contract_selftest.py            # 全量正控 + 负控
    python references/sourcebook_contract_selftest.py --ref DIR  # 指定 references 目录
    python references/sourcebook_contract_selftest.py --json     # 机读
退出码：0=全通过 ／ 1=有失败 ／ 3=判据不可用（目录或文件缺失）
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator
    HAS_JSONSCHEMA = True
except ImportError:                      # 降级必须可见，且不得自称通过
    Draft202012Validator = None
    HAS_JSONSCHEMA = False

BOOKS = ("ipc_sourcebook.json", "maritime_sourcebook.json", "ai_agent_sourcebook.json")
MIN_TIER_RATIONALE = 20
MIN_UNIQUE = 8
# 🆕 2026-11-24：跨行业约定（改它须独立裁决·禁止顺手放宽）
WEIGHT_CONVENTION = {"L1": 3, "L2": 2.5, "L3": 2, "L4": 1}


# ── 纯函数判据（正控与负控共用同一实现 —— 防止"两套判据只有一套真跑"）──────
def validate_book(book: dict) -> list[str]:
    """返回问题列表（空 = 通过）。不写盘、不改入参。"""
    issues: list[str] = []
    pyramid = book.get("source_pyramid") or {}
    comp = book.get("competitors") or {}

    # ⓪ 权重：跨行业约定（此前**零判据**——ai_agent 长期 3/2/1/0 无人发现）
    for lv, want in WEIGHT_CONVENTION.items():
        got = (pyramid.get(lv) or {}).get("weight")
        if lv in pyramid and got != want:
            issues.append(f"{lv}: weight={got} 与跨行业约定 {want} 不一致（改权重须独立裁决）")

    # ① 层级理由
    for lv, tier in pyramid.items():
        txt = str((tier or {}).get("inclusion_rationale") or "").strip()
        if len(txt) < MIN_TIER_RATIONALE:
            issues.append(
                f"{lv}: inclusion_rationale 缺失或过短（{len(txt)} < {MIN_TIER_RATIONALE}）")

    entries = [(lv, e) for lv, t in pyramid.items()
               for e in (t or {}).get("entries") or [] if isinstance(e, dict)]
    local = [("local_domestic", e) for e in comp.get("local_domestic") or []
             if isinstance(e, dict)]
    everything = entries + local
    known_ids = {e.get("id") for _, e in everything if e.get("id")}

    # ② 二选一（且互斥）
    for where, e in everything:
        uc = str(e.get("unique_coverage") or "").strip()
        rw = str(e.get("redundant_with") or "").strip()
        tag = f"{where}/{e.get('id', '?')}"
        if not uc and not rw:
            issues.append(f"{tag}: 缺收录理由（unique_coverage 或 redundant_with 必居其一）")
        elif uc and rw:
            issues.append(f"{tag}: unique_coverage 与 redundant_with 同时存在（语义二选一）")
        elif uc and len(uc) < MIN_UNIQUE:
            issues.append(f"{tag}: unique_coverage 过短（{len(uc)} < {MIN_UNIQUE}）")
        elif rw and rw not in known_ids:
            # 🛑 业务侧 validate_sourcebooks.py **不查**这一条（一手实测盲区）
            issues.append(f"{tag}: redundant_with={rw!r} 在本文件内不存在（孤立冗余指向）")

    # ③ 形态：索引键 = id 字符串；内联档案 = 对象
    for cat in ("primary", "secondary", "watch"):
        for i, x in enumerate(comp.get(cat) or []):
            if isinstance(x, dict):
                issues.append(
                    f"competitors.{cat}[{i}] 是对象，本键要求 id 字符串（内联档案请放 local_domestic）")
    for i, x in enumerate(comp.get("local_domestic") or []):
        if isinstance(x, str):
            issues.append(
                f"competitors.local_domestic[{i}] = {x!r} 是 id 字符串，本键要求对象"
                f"（要引用请把 id 放进 primary/secondary/watch）")
        elif isinstance(x, dict) and not x.get("id"):
            issues.append(f"competitors.local_domestic[{i}] 缺 id")
    return issues


def clone(book: dict) -> dict:
    return json.loads(json.dumps(book, ensure_ascii=False))


def first_entry(book: dict):
    for lv, t in (book.get("source_pyramid") or {}).items():
        for e in (t or {}).get("entries") or []:
            if isinstance(e, dict):
                return lv, e
    return None, None


# ── 负控：每条注入一个缺陷，判据必须"变红"──────────────────────────────
def negative_controls(book: dict) -> list[tuple[str, bool, str]]:
    out: list[tuple[str, bool, str]] = []

    def case(name: str, mutate, expect_kw: str) -> None:
        b = clone(book)
        mutate(b)
        issues = validate_book(b)
        hit = [i for i in issues if expect_kw in i]
        out.append((name, bool(hit), (hit or issues or ["（判据没有报错 = 假绿）"])[0]))

    # N0 正控（防"全红检测器"）：未变异必须 PASS
    issues = validate_book(clone(book))
    out.append(("N0 原样不改必须通过", not issues, (issues or ["PASS"])[0]))

    def m_no_tier(b):
        for t in (b.get("source_pyramid") or {}).values():
            t.pop("inclusion_rationale", None)
            break

    def m_no_uc_rw(b):
        _, e = first_entry(b)
        e.pop("unique_coverage", None)
        e.pop("redundant_with", None)

    def m_short_uc(b):
        _, e = first_entry(b)
        e.pop("redundant_with", None)
        e["unique_coverage"] = "太短"

    def m_orphan_rw(b):
        _, e = first_entry(b)
        e.pop("unique_coverage", None)
        e["redundant_with"] = "no-such-source-id"

    def m_both(b):
        _, e = first_entry(b)
        e["unique_coverage"] = "同时给了独特价值与冗余声明，语义冲突应当被拒"
        e["redundant_with"] = "no-such-source-id"

    def m_ld_str(b):
        b.setdefault("competitors", {}).setdefault("local_domestic", []).append("nodka")

    def m_idx_obj(b):
        b.setdefault("competitors", {}).setdefault("primary", []).append(
            {"id": "nodka", "name_zh": "x"})

    case("N1 去掉层级 inclusion_rationale", m_no_tier, "inclusion_rationale")
    case("N2 去掉条目 unique_coverage|redundant_with", m_no_uc_rw, "缺收录理由")
    case("N3 unique_coverage 过短", m_short_uc, "过短")
    case("N4 redundant_with 指向不存在 id", m_orphan_rw, "不存在")
    case("N5 uc 与 rw 同时存在", m_both, "同时存在")
    case("N6 local_domestic 填 id 字符串", m_ld_str, "id 字符串")
    def m_weight(b):
        b["source_pyramid"]["L2"]["weight"] = 99

    case("N7 primary 填对象", m_idx_obj, "要求 id 字符串")
    case("N9 权重偏离跨行业约定", m_weight, "跨行业约定")
    return out


def schema_negative(schema: dict, book: dict) -> list[tuple[str, bool, str]]:
    """schema 层负控：非法 enum 必须被拒（jsonschema 缺失时返回空 = 不判）。

    🛑 夹具必须**基于真书克隆**再单点变异，不得手搭骨架——2026-11-24 一手教训：
    手搭骨架缺 L2-L4 时先撞「'L2' is a required property」，报错信息看着"红了"，
    实际**没验到目标规则**（假绿）。⇒ 单点变异 + 断言报错关键词。
    """
    if not HAS_JSONSCHEMA:
        return []
    b = clone(book)
    lv, e = first_entry(b)
    e["tier"] = "not_a_tier"
    errs = [x for x in Draft202012Validator(schema).iter_errors(b)]
    hit = [x for x in errs if "not_a_tier" in x.message]
    msg = (hit[0].message[:110] if hit
           else f"（未命中目标规则；首条报错={errs[0].message[:80] if errs else '无'}）")
    return [("N8 schema 非法 tier 必须被拒", bool(hit), msg)]


def main() -> int:
    ap = argparse.ArgumentParser(description="sourcebook 契约自检（正控 + 负控）")
    ap.add_argument("--ref", default=None, help="references 目录（默认本脚本所在目录）")
    ap.add_argument("--json", action="store_true", help="机读输出")
    args = ap.parse_args()

    ref = Path(args.ref) if args.ref else Path(__file__).resolve().parent
    if not ref.is_dir():
        print(f"[ERROR] references 目录不可用: {ref}", file=sys.stderr)
        return 3
    books = [ref / b for b in BOOKS if (ref / b).is_file()]
    schema_fp = ref / "sourcebook.schema.json"
    if not books or not schema_fp.is_file():
        print(f"[ERROR] 缺 {BOOKS[0]} 或 sourcebook.schema.json: {ref}", file=sys.stderr)
        return 3

    schema = json.loads(schema_fp.read_text(encoding="utf-8"))
    result = {"ref": str(ref), "schema_checked": HAS_JSONSCHEMA,
              "positive": [], "negative": [], "ok": True}

    for fp in books:
        book = json.loads(fp.read_text(encoding="utf-8"))
        issues = validate_book(book)
        result["positive"].append({"file": fp.name, "issues": issues, "pass": not issues})
        if issues:
            result["ok"] = False
        # schema 正控
        if HAS_JSONSCHEMA:
            errs = list(Draft202012Validator(schema).iter_errors(book))
            result["positive"].append({
                "file": fp.name + " [schema]", "pass": not errs,
                "issues": [f"{'/'.join(map(str, e.absolute_path))}: {e.message}" for e in errs[:3]]})
            if errs:
                result["ok"] = False
        neg = negative_controls(book) + schema_negative(schema, book)
        for name, ok, msg in neg:
            result["negative"].append({"file": fp.name, "case": name, "pass": ok, "detail": msg})
            if not ok:
                result["ok"] = False

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"references : {ref}")
        print(f"schema     : {'已加载' if HAS_JSONSCHEMA else '未加载（jsonschema 缺失）→ SCHEMA SKIPPED（🛑 不得读作通过）'}")
        print("-" * 66)
        print("【正控】真数据必须通过")
        for r in result["positive"]:
            print(f"  {'PASS' if r['pass'] else 'FAIL'}  {r['file']:<40}"
                  + ("" if r["pass"] else f"  ← {r['issues'][:2]}"))
        print("【负控】注入缺陷必须被判据拒绝")
        for r in result["negative"]:
            print(f"  {'PASS' if r['pass'] else 'FAIL'}  {r['case']:<34} {r['detail'][:70]}")
        n_ok = sum(1 for r in result["negative"] if r["pass"])
        print("-" * 66)
        print(f"结论：{'全部通过' if result['ok'] else '有失败'} ｜ "
              f"正控 {sum(1 for r in result['positive'] if r['pass'])}/{len(result['positive'])} ｜ "
              f"负控 {n_ok}/{len(result['negative'])}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())