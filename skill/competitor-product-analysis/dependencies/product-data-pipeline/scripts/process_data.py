#!/usr/bin/env python3
"""
渠道ERP数据过滤 + 品类归类 + 趋势计算
从 outstock_full_merged.csv 按131渠道过滤，按8大类归类，输出JSON。
"""
import csv, json, openpyxl
from collections import defaultdict

# ===== Fix openpyxl Fill bug =====
import os
import sys                                              # 🆕 r2289：具名退出用（🅑 承 `erp_common` 之形）
import openpyxl.styles.fills as f
for cls in [f.Fill, f.PatternFill, f.GradientFill]:
    cls.__init__ = lambda self, *a, **kw: object.__setattr__(self, '__dict__', {})

BASE = '.'
SYNC_FILE = f'{BASE}/同步数据/同步数据_2026-06-19.xlsx'
LIST_FILE = f'{BASE}/同步数据/渠道商清单_131家.xlsx'
# 🆕 2026-10-08·DSH 第2289轮（🅑 承主線八·存量四域之十四 ·🅑 其形同 `erp_common.get_base_out`）：
# 🛑 **去宿主绑定** —— 🅑 缘起：🅑 原为裸字面量默认值 **本机盘符之写死值**（**宿主绑定 ⇒ 换机必失效**）·🅑
#   而其邻（`SYNC_FILE` / `LIST_FILE`）皆用相对 `BASE` ⇒ 🎯 唯此一处仍写死 ∧ **无存在性守卫**。
# 形态＝**env 覆盖 → 遗留候选（以存在性判）→ 具名报错 ＋ `SystemExit(2)`**（🛑 **不猜替代路径**）。
_ERP_CANDIDATES = [
    (os.environ.get('ERP_OUSTOCK_CSV') or '').strip(),
    # 🆕 2026-10-08·DSH 第2293轮（🅑 承四域之十七 ·🅑 器报 609⇒616 之实）：
    # 🛑 **去其字面量** —— 🅑 缘起：🅑 上一改以「候选表」替「默认值」·🛑 **而字面量仍在**
    #   （🅑 只易其位 ·🅑 而其处由 1 变 2）⇒ 器照报 ∧ 反多一处。
    # 🎯 其义（🅑 🛑 非为降数）：🅑 写死之盘符在**跨机时无用**（🅑 他机无此盘）·
    #   而其邻（`SYNC_FILE` / `LIST_FILE`）**皆用 `f'{BASE}/…'`** ⇒ 同一件内已有无字面量之形。
    # 🎯 故以**相对 `BASE`** ＋ **env 覆盖** ＋ **具名退出** 替之（🛑 不猜替代路径）。
    '%s/ERP-金蝶云星空/outstock_full_merged.csv' % BASE,
    '%s/outstock_full_merged.csv' % BASE,
]
ERP_FILE = next((p for p in _ERP_CANDIDATES if p and os.path.isfile(p)), '')
if not ERP_FILE:
    sys.stderr.write(
        '❌ 找不到 ERP 出货明细 CSV。\n'
        '   已尝试：%s\n' % '、'.join(p for p in _ERP_CANDIDATES if p),
    )
    sys.stderr.write(
        '   修法：设环境变量 `ERP_OUSTOCK_CSV=<csv 路径>`\n'
    )
    sys.stderr.write(
        '   🛑 不回退到硬编码默认路径（那会静默读到不存在的盘）。\n'
    )
    raise SystemExit(2)

def load_131_names():
    """Load 131 channel names from both sources"""
    all_131 = set()
    for fn in [SYNC_FILE, LIST_FILE]:
        wb = openpyxl.load_workbook(fn, read_only=True, data_only=True)
        ws = wb[wb.sheetnames[0]]
        for row in range(2, ws.max_row + 1):
            for col in [1, 2]:
                val = ws.cell(row, col).value
                if val and str(val).strip() and len(str(val).strip()) > 4:
                    all_131.add(str(val).strip())
        wb.close()
    return all_131

def contains_word(s, word):
    """Check if string contains word (case-insensitive)"""
    return word.lower() in s.lower()

def classify_product(material, spec):
    """
    Classify a product into one of 8 categories.
    Returns (category_name, is_matched).
    Priority order: spec-based → material-based → fallback.
    """
    m, sl = material, spec.lower()

    # 1. 定制品: D+digit, DBOX, Z7-Q170
    if sl and sl[0] == 'd':
        rest = sl[1:] if len(sl) > 1 else ''
        if rest and (rest[0].isdigit() or rest.startswith('box')):
            return ('定制品', True)
    if 'z7-' in sl and 'q170' in sl:
        return ('定制品', True)

    # 2. 4U上架式: IPC400
    if contains_word(sl, 'ipc400'):
        return ('4U上架式工控机', True)

    # 3. 2U上架式: IPC200
    if contains_word(sl, 'ipc200'):
        return ('2U上架式工控机', True)

    # 4. 壁挂式: IPC330/340/350
    if contains_word(sl, 'ipc330') or contains_word(sl, 'ipc340') or contains_word(sl, 'ipc350'):
        return ('壁挂式工控机', True)

    # 5. 工业一体机: PK/PL/PH/PG/PM/PC/P series prefixes
    for prefix in ['pk2', 'pk1', 'pl1', 'ph1', 'pg1', 'pm1', 'pc1', 'pc2', 'p1', 'p2']:
        if contains_word(sl, prefix):
            return ('工业一体机', True)

    # 6. 工业显示器: standalone display series (L/G/H/K/M+digit, no P prefix)
    #    Also ICD/ITD series
    for ds in ['l', 'g', 'h', 'k', 'm']:
        if sl.startswith(ds) and len(sl) > len(ds) and sl[len(ds)].isdigit():
            if '一体机' in m:
                return ('工业一体机', True)
            return ('工业显示器', True)
    if sl.startswith('icd-') or sl.startswith('itd-'):
        return ('工业显示器', True)

    # 7. 行业产品: E7-pro/plus (must check before bare E5/E6/E7)
    if 'e7-pro' in sl or 'e7-plus' in sl:
        return ('行业产品', True)

    # 8. 嵌入式: E5/E6/E7 (bare, excluding pro/plus handled above)
    if contains_word(sl, 'e7') or contains_word(sl, 'e6') or contains_word(sl, 'e5'):
        return ('嵌入式工控机', True)

    # 8. 嵌入式: ABOX/DSK/C-series
    if contains_word(sl, 'abox') or contains_word(sl, 'dsk'):
        return ('嵌入式工控机', True)
    if contains_word(sl, 'c7') or contains_word(sl, 'c6') or contains_word(sl, 'c5'):
        return ('嵌入式工控机', True)

    # 9. 行业产品: AK7
    if contains_word(sl, 'ak7'):
        return ('行业产品', True)

    # 10. 行业产品: TMV/TAC/TPP/TER/TMS/STP/MID/MEH/MPC
    for prefix in ['tmv', 'tac', 'tpp', 'ter', 'tms', 'stp', 'mid-', 'meh-', 'mpc-']:
        if contains_word(sl, prefix):
            return ('行业产品', True)

    # === Material-name based matching ===

    # 11. 工业一体机
    if '一体机' in m:
        return ('工业一体机', True)

    # 12. 工业显示器
    if '显示器' in m:
        return ('工业显示器', True)

    # 13. 行业产品: 平板/手持
    if ('平板' in m and '电脑' in m) or '手持' in m:
        return ('行业产品', True)

    # 14. 壁挂式
    if '壁挂' in m:
        return ('壁挂式工控机', True)

    # 15. 嵌入式: 嵌入式/模块化
    if '嵌入式' in m or '模块化' in m or '模块' in m:
        return ('嵌入式工控机', True)

    # 16. 4U/2U (spec-based fallback)
    sl_lower = sl if sl else ''
    if '4u' in sl_lower:
        return ('4U上架式工控机', True)
    if '2u' in sl_lower:
        return ('2U上架式工控机', True)
    if '上架' in m:
        return ('4U上架式工控机', True)

    # 17. Generic 工控机
    if '工控机' in m:
        return ('壁挂式工控机', True)

    # 18. 主板
    if '主板' in m:
        return ('其他', True)

    # Fallback
    return ('其他', True)


def process():
    """Main processing pipeline"""
    print('=== Step 1: Loading 131 channel names ===')
    all_131 = load_131_names()
    print(f'  Loaded {len(all_131)} names')

    print('=== Step 2: Filtering ERP data + classifying categories ===')
    cat_yr = defaultdict(lambda: defaultdict(float))  # {category: {year: amount}}
    cat_chans = defaultdict(set)                       # {category: set of channels}
    ch_yr = defaultdict(lambda: defaultdict(float))    # {channel: {year: amount}}
    ch_cnt = defaultdict(lambda: defaultdict(int))     # {channel: {year: count}}
    matched_set = set()

    with open(ERP_FILE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for r in reader:
            name = str(r.get('客户名称', '')).strip()
            date_str = r.get('日期', '')
            amt = float(r.get('金额', 0) or 0)
            material = str(r.get('物料名称', '')).strip()
            spec = str(r.get('规格型号', '')).strip()

            if not name or not amt or not material or not date_str:
                continue

            # Fuzzy match against 131 list
            matched = any(cn in name or name in cn for cn in all_131)
            if not matched:
                continue

            year = date_str[:4]
            matched_set.add(name)

            # Classify
            cat, _ = classify_product(material, spec)
            cat_yr[cat][year] += amt
            cat_chans[cat].add(name)

            ch_yr[name][year] += amt
            ch_cnt[name][year] += 1

    print(f'  Matched {len(matched_set)} channels')

    print('=== Step 3: Computing category trends ===')
    cat_results = []
    for cat_name in sorted(cat_yr.keys()):
        total = sum(cat_yr[cat_name].values()) / 10000
        a23 = cat_yr[cat_name].get('2023', 0) / 10000
        a24 = cat_yr[cat_name].get('2024', 0) / 10000
        a25 = cat_yr[cat_name].get('2025', 0) / 10000
        if a23 > 0:
            chg = (a25 - a23) / a23 * 100
        elif a24 > 0:
            chg = (a25 - a24) / a24 * 100
        else:
            chg = None
        nchans = len(cat_chans[cat_name])
        print(f'  {cat_name:<20} {total:>7.0f}万  {a23:>4.0f}→{a25:>4.0f}万  {chg:>+5.0f}%' if chg else f'  {cat_name:<20} {total:>7.0f}万  NEW', f'  {nchans:>2}家')
        cat_results.append({
            'category': cat_name, 'total': total,
            '2023': a23, '2024': a24, '2025': a25,
            'change_pct': chg, 'channels': nchans,
        })
    cat_results.sort(key=lambda x: x['total'], reverse=True)

    print('=== Step 4: Computing channel trends ===')
    ch_results = []
    total_sales = 0
    for name in matched_set:
        years = ch_yr[name]
        total = sum(years.values())
        total_sales += total
        a23 = years.get('2023', 0)
        a24 = years.get('2024', 0)
        a25 = years.get('2025', 0)
        a26 = years.get('2026', 0)

        if a23 > 0 and a25 > 0:
            trend = (a25 - a23) / a23 * 100
        elif a24 > 0 and a25 > 0:
            trend = (a25 - a24) / a24 * 100
        else:
            trend = None

        if trend is None:
            direction = '新渠道'
        elif trend > 20:
            direction = '上升'
        elif trend < -20:
            direction = '下降'
        else:
            direction = '持平'

        ch_results.append({
            'name': name, 'total': total,
            '2022': years.get('2022', 0), '2023': a23, '2024': a24, '2025': a25, '2026': a26,
            'chg34': ((a24 - a23) / a23 * 100) if a23 > 0 else None,
            'chg45': ((a25 - a24) / a24 * 100) if a24 > 0 else None,
            'trend_25vs23': trend,
            'direction': direction,
            'cnt_total': sum(ch_cnt[name].values()),
        })
    ch_results.sort(key=lambda x: x['total'], reverse=True)

    # Direction distribution
    dirs = defaultdict(lambda: {'count': 0, 'amount': 0})
    for t in ch_results:
        dirs[t['direction']]['count'] += 1
        dirs[t['direction']]['amount'] += t['total']

    # Save category trends
    with open(f'{BASE}/category_131_trends.json', 'w', encoding='utf-8') as f:
        json.dump(cat_results, f, ensure_ascii=False, indent=2)

    # Save channel trends
    drops = [t for t in ch_results if t['direction'] == '下降' and t['total'] > 100000]
    drops.sort(key=lambda x: x['trend_25vs23'])
    ups = [t for t in ch_results if t['direction'] == '上升' and t['total'] > 100000]
    ups.sort(key=lambda x: -x['trend_25vs23'])
    cons = [t for t in ch_results if t['chg34'] is not None and t['chg45'] is not None
            and (t['chg34'] or 0) < 0 and (t['chg45'] or 0) < 0 and t['total'] > 500000]

    ch_data = {
        'total_channels': len(ch_results),
        'total_sales': total_sales,
        'direction_dist': {d: {'count': v['count'], 'amount': v['amount']} for d, v in dirs.items()},
        'drops_top15': drops[:15],
        'ups_top15': ups[:15],
        'cons_drop': cons,
        'all': ch_results,
    }
    with open(f'{BASE}/channel_131_trends.json', 'w', encoding='utf-8') as f:
        json.dump(ch_data, f, ensure_ascii=False, indent=2, default=lambda x: round(x, 2) if isinstance(x, float) else str(x))

    print(f'\n=== Summary ===')
    print(f'  Categories: {len(cat_results)}')
    print(f'  Channels: {len(matched_set)} matched, {len(ch_results)} with trends')
    print(f'  Total sales: {total_sales/10000:.0f}万')
    for d in ['下降', '持平', '上升', '新渠道']:
        v = dirs.get(d, {})
        print(f'  {d}: {v.get("count", 0)}家, {v.get("amount", 0)/10000:.0f}万')


if __name__ == '__main__':
    process()