#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# > **版本**：v1.1 | **类型**：🛠️ | **日期**：2026-12-28 | **状态**：活跃
# > **用途**：规则迭代闭环去重三问的 Q1/Q2 辅助：关键词重合度排序 + 最大 R/P 号 + 建议
# > **依赖**：stdlib | **判据域**：references/rules.md + 候选文本 | **量具**：关键词重合度/编号最大值 | **窗口**：全文
# > **来源**：整合自业务空间行业推演 _tools/rule_intake.py
# > **变更**：v1.0→v1.1（2026-12-28）补 Q博士 标准头；行为未改
"""rule_intake.py —— 规则入口：检查候选规则是否已存在（去重三问的 Q1/Q2 自动化）

用法:
  python rule_intake.py "候选规则的判断内容"
  python rule_intake.py --file 候选.md

输出:
  ① 语义相似度最高的 3 条现有规则（关键词重合度）
  ② 编号最大 R / P（用于新增编号）
  ③ 建议：已覆盖 / 可能冲突 / 新增
"""
import sys, io, re, os

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIDE = os.path.join(_ROOT, 'references', 'rules.md')
if not os.path.exists(GUIDE):  # 兼容旧布局（_prompts/）
    GUIDE = os.path.join(_ROOT, '_prompts', 'industry_solution_prompt_guide.md')

def load():
    t = io.open(GUIDE, encoding='utf-8').read()
    rules = {}
    for m in re.finditer(r'^\| \*\*R(\d+)\*\* \| (.+?) \|$', t, re.M):
        rules[int(m.group(1))] = m.group(2).strip()
    probs = [int(x) for x in re.findall(r'^\| \*\*P(\d+)\*\* \|', t, re.M)]
    return rules, max(probs) if probs else 0

def toks(s):
    # 中文按 2-gram，英文/数字按词
    s = re.sub(r'[^\w\u4e00-\u9fff]', '', s)
    cn = [s[i:i+2] for i in range(len(s)-1)]
    return set(cn)

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 1
    if sys.argv[1] == '--file':
        cand = io.open(sys.argv[2], encoding='utf-8').read()
    else:
        cand = sys.argv[1]

    rules, maxp = load()
    ct = toks(cand)
    scored = []
    for rid, txt in rules.items():
        rt = toks(txt)
        if not rt: continue
        jac = len(ct & rt) / max(len(ct | rt), 1)
        scored.append((jac, rid, txt))
    scored.sort(reverse=True)

    print(f'\n候选: {cand[:60]}...' if len(cand) > 60 else f'\n候选: {cand}')
    print(f'\n【现有规则数】{len(rules)}  【P 最大编号】P{maxp}')
    print('\n【相似度 Top3】')
    for jac, rid, txt in scored[:3]:
        print(f'  {jac:.0%}  R{rid}: {txt[:70]}')
    top = scored[0][0] if scored else 0
    # 关键实体命中（补充判断）
    ENT = ['市场规模','CAGR','口径','来源','证书','船级社','竞品','分层','客户','趋势','截止',
           '表格','编号','检查','场景','标注','豁免','推导','证据']
    hits = [e for e in ENT if e in cand]
    print(f'\n【候选命中实体】{hits if hits else "无"}')
    print('\n【建议】')
    if top >= 0.25:
        print(f'  ⚠️ 可能已覆盖（相似度 {top:.0%}）→ 走 Q1：不新增，在 R{scored[0][1]} 后追加判例')
    elif top >= 0.12:
        print(f'  🟡 部分重叠（相似度 {top:.0%}）→ 人工判断是否冲突（Q2），或作为 R{scored[0][1]} 的补充说明')
    else:
        print(f'  ✅ 低重合（最高 {top:.0%}）→ 可新增 R{len(rules)+1}（或接最大编号），同时加检查项')
    return 0

if __name__ == '__main__':
    sys.exit(main())
