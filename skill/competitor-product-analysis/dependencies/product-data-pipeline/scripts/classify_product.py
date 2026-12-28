# > **版本**：v2.0 | **类型**：🛠️ | **日期**：2026-11-09 | **状态**：活跃
# > **生命周期**：tool
# >   规则源在 `product-data-pipeline/references/category_mapping.md` ⇒ 属**业务域**，
# >   原标 `core-governance` 系模板填错；且原实现**重复了库逻辑**，已改为薄 wrapper）
# > **用途**：命令行入口——**唯一权威实现是 `apq_pipeline.classify_product`**（库），
# >   本件只做参数解析与格式化，🛑 **不重复定义任何归类规则**。
# > **依赖**：`apq_pipeline`（同技能包·`from apq_pipeline import classify_product`）
# > **变更**：v1.1→v2.0 🆕 2026-11-09（第一原理订正）：①原 209 行**自带简化归类逻辑**，
# >   与库 `apq_pipeline.classify_product` **不一致**（实测 6 型号 4 一致 / 2 不一致：`APQ-T05 V1.2`
# >   与 `TPC6000-X` 被 CLI 判成「其他」而库判「嵌入式工控机」/「定制品(军工TPC)」）⇒ **第二真相源**；
# >   ②改为**薄 wrapper**：只 import 库、只做参数与格式化；③范围由 `core-governance` 订正为 `business`。
# classify_product.py — 阿普奇产品品类归类 CLI（薄 wrapper·v2.0）
"""CLI：型号 → 8 大品类归类（唯一权威＝`apq_pipeline.classify_product`）。

用法：
  python classify_product.py --model IPC400-Q670
  python classify_product.py --json --model "E7S-EM"
  python classify_product.py --batch '[{"model":"IPC200-H81"}]'
"""
import argparse
import io
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
# 🛑 幂等守卫：二次包裹会丢弃前一个 TextIOWrapper ⇒ 之后 print 抛 ValueError。
if not (isinstance(sys.stdout, io.TextIOWrapper)
        and (sys.stdout.encoding or "").lower().replace("-", "") == "utf8"):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# 🛑 唯一权威＝同技能包的 `apq_pipeline`。技能目录＝本文件上两级。
_SKILL = Path(__file__).resolve().parents[1]
for _p in (str(_SKILL),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    from apq_pipeline import classify_product as _lib_classify
except Exception as _e:  # noqa: BLE001
    print("🛑 无法 import 权威实现 apq_pipeline.classify_product：%s" % _e, file=sys.stderr)
    print("   🛑 本件**不回落**自带规则（那会造成第二真相源）；请先修复 apq_pipeline 包。", file=sys.stderr)
    raise SystemExit(3)


def classify(model: str):
    """返回 (category, series, model)；🛑 逻辑全部来自库，本函数只做形状适配。"""
    return tuple(_lib_classify(model, model))


def main() -> int:
    ap = argparse.ArgumentParser(description="阿普奇产品品类归类（薄 CLI·权威=apq_pipeline）")
    ap.add_argument("--model", default="")
    ap.add_argument("--batch", default="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    items = []
    if a.batch:
        try:
            items = [x.get("model", "") for x in json.loads(a.batch) if x.get("model")]
        except Exception as e:
            print("🛑 --batch 需 JSON 数组：%s" % e, file=sys.stderr)
            return 3
    elif a.model:
        items = [a.model]
    else:
        print("🛑 需 --model 或 --batch", file=sys.stderr)
        return 3

    out = []
    for m in items:
        try:
            cat, series, model = classify(m)
        except Exception as e:  # noqa: BLE001
            cat, series, model = "其他", "", m
            print("⚠️ %s 归类失败（按其他）：%s" % (m, e), file=sys.stderr)
        out.append({"model": model, "series": series, "category": cat})

    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        for x in out:
            print("%-24s → %-16s (%s)" % (x["model"], x["category"], x["series"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())