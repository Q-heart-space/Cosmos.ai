#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""report-content-coherence 13项自动执行脚本 —— 强制运行，不可跳过
注：13项中部分（如#5修改影响追踪、#7竞品跨章一致性、#9数据口径自洽、
#10摘要正文同步、#12摘要分组对应）需要AI分析，脚本做自动检测+提示。

🆕 2026-07-03 修复 TOC 锚点假阳性：对锚点和标题做 unicode 归一化 + URL 编码解码，
消除因 Markdown 渲染器差异（空格→连字符、中文→URL编码）导致的误报。
"""
import re, sys, os
import json
import unicodedata
from urllib.parse import unquote


def _normalize_anchor(text: str) -> str:
    """归一化 Markdown 锚点，消除渲染器差异导致的假阳性。

    处理：URL解码 → 零宽字符剥离 → NFKC归一化 → 全角→半角 → 标点统一 → 小写

    🆕 2026-07-04 增强（2.0.2）：
    - NFKC 替代 NFC：将兼容字符（全角字母/数字）转为半角等效
    - 零宽字符剥离：U+200B/ZWNBS, U+200C/ZWNJ, U+200D/ZWJ, U+FEFF/BOM
    - 非断空格：U+00A0 → 普通空格
    - 遗漏标点：、""《》【】… 等中文标点全覆盖
    - 连字符统一：所有 Unicode 变体 → 半角连字符
    """
    # 0. URL 解码
    s = unquote(text)

    # 1. 零宽字符剥离（必须在归一化前，否则这些字符可能被保留）
    s = re.sub(r'[\u200b\u200c\u200d\ufeff]', '', s)

    # 2. NFKC 归一化（将全角字母/数字等兼容字符转为半角等效）
    s = unicodedata.normalize('NFKC', s)

    # 3. 全角转半角（NFKC 已处理大部分，此处补全角符号残余）
    s = s.translate(str.maketrans(
        '０１２３４５６７８９ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ'
        'ａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ',
        '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        'abcdefghijklmnopqrstuvwxyz'
    ))

    # 4. 小写
    s = s.lower()

    # 5. 空格→连字符（含全角空格、非断空格、制表符）
    s = re.sub(r'[\u00a0 \u3000\t]+', '-', s)

    # 6. Unicode 连字符变体统一为半角连字符
    s = re.sub(r'[\u2010\u2011\u2012\u2013\u2014\u2015\u2212\uff0d\u002d]+', '-', s)

    # 7. 中文标点→ASCII 等效
    s = re.sub(r'[，\uff0c]', ',', s)       # 逗号
    s = re.sub(r'[。\uff0e]', '.', s)       # 句号
    s = re.sub(r'[（\uff08]', '(', s)       # 左括号
    s = re.sub(r'[）\uff09]', ')', s)       # 右括号
    s = re.sub(r'[：\uff1a]', ':', s)       # 冒号
    s = re.sub(r'[？\uff1f]', '?', s)       # 问号
    s = re.sub(r'[！\uff01]', '!', s)       # 感叹号
    s = re.sub(r'[、]', ',', s)             # 顿号→逗号
    s = re.sub(r'[""\u201c\u201d]', '"', s) # 左右双引号
    s = re.sub(r'[''\u2018\u2019]', "'", s) # 左右单引号
    s = re.sub(r'[《》\u300a\u300b]', '', s) # 书名号→删除
    s = re.sub(r'[【】\u3010\u3011]', '', s) # 方头括号→删除
    s = re.sub(r'[\u2026\u2025]', '...', s)  # 省略号→...
    s = re.sub(r'[；\uff1b]', ';', s)        # 分号

    # 8. 剔除剩余非单词字符（保留 Unicode 字母/数字、连字符）
    s = re.sub(r'[^\w\-]', '', s)

    # 9. 压缩连续连字符
    s = re.sub(r'-{2,}', '-', s)

    # 10. 清理首尾连字符
    s = s.strip('-')

    return s


def _extract_headings(content: str) -> set:
    """提取所有标题的归一化锚点。"""
    headings = set()
    for m in re.finditer(r'^#{2,4}\s+(.+?)(?:\s*\{#[\w\-]+\})?\s*$', content, re.MULTILINE):
        heading_text = m.group(1).strip()
        headings.add(_normalize_anchor(heading_text))
    return headings


def _extract_toc_anchors(content: str) -> set:
    """提取 TOC 中引用的锚点（归一化后）。"""
    anchors = set()
    for m in re.finditer(r'\[.+?\]\(#(.+?)\)', content):
        anchors.add(_normalize_anchor(m.group(1)))
    return anchors


def check_coherence(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    lines = content.split('\n')

    results = {'pass': [], 'warn': [], 'fail': []}

    # === Class 1: Structure Integrity ===
    # 1. Legacy section number scan
    legacy = [f'L{i+1}:{l.strip()[:50]}' for i,l in enumerate(lines)
              if re.match(r'\*\*\d+\.\d+\.\d+ ', l)]
    if legacy: results['fail'].append(f'[#1] 遗留旧编号: {len(legacy)}处')
    else: results['pass'].append('[#1] 无遗留旧编号')

    # 2. TOC vs body heading mapping (2026-07-03 归一化锚点)
    heading_anchors = _extract_headings(content)
    toc_anchors = _extract_toc_anchors(content)
    missing_toc = heading_anchors - toc_anchors
    extra_toc = toc_anchors - heading_anchors
    if missing_toc: results['fail'].append(f'[#2] 正文标题无TOC: {sorted(missing_toc)[:10]}')
    if extra_toc: results['fail'].append(f'[#2] TOC无正文标题: {sorted(extra_toc)[:10]}')
    if not missing_toc and not extra_toc: results['pass'].append(f'[#2] TOC映射一致({len(toc_anchors)} links)')

    # 3. Appendix numbering continuity
    app_nums = [(m.group(1), int(m.group(2))) for m in re.finditer(r'### ([AB])\.(\d+) ', content)]
    for p in ['A','B']:
        nums = [n for a,n in app_nums if a==p]
        if nums and nums != sorted(nums): results['fail'].append(f'[#3] 附录{p}编号乱序:{nums}')
        if nums and sorted(nums) != list(range(1,len(nums)+1)): results['warn'].append(f'[#3] 附录{p}编号跳跃:{nums}')
    if not any('附录' in f for f in results['fail']): results['pass'].append('[#3] 附录编号正常')

    # 4. Cross-reference validity
    xrefs = [(m.group(0), m.group(1)) for m in re.finditer(r'[见→]\s*(\d+\.\d+(?:\.\d+)?)|第\s*(\d+\.\d+(?:\.\d+)?)\s*节', content)]
    broken = [(ref, num) for ref,num in xrefs if num and num not in heading_anchors]
    if broken: results['fail'].append(f'[#4] 断链引用: {len(broken)}处')
    else: results['pass'].append('[#4] 交叉引用完整')

    # === Class 2: Modification Impact ===
    # 6. Key number consistency
    # 🆕 2026-11-09 组织参数化：原 `key_nums` 硬编码阿普奇报告的具体数字
    #   （¥35万启动资金 / T10定价 / APQ下滑13.4% / ERP 15,496台 …）⇒ 改为读组织配置：
    #   business:<域>/<组织>/skills/report-content-coherence/config.json → desensitize.key_numbers
    #   🛑 无配置 ⇒ **跳过该项并具名**（不猜任何组织的敏感数字）。
    key_nums, key_src = _load_key_numbers()
    if not key_nums:
        results['warn'].append('[#6] 关键数字清单**未配置** ⇒ 本项未判定（非通过）'
                               '｜ 配置位置 business:<域>/<组织>/skills/report-content-coherence/config.json')
    else:
        found = {k: content.count(k) for k in key_nums if content.count(k) > 0}
        if found:
            results['warn'].append(f'[#6] 内部数字残留: {found}（来源 {key_src}）')
        else:
            results['pass'].append('[#6] 关键数字已脱敏')

    # === Class 3: Content-Title Consistency ===
    markers = len([l for l in lines if '▓' in l])
    if markers: results['warn'].append(f'[#8] ▓标记残留: {markers}处')

    # === Class 4: Summary/Conclusion Detection ===
    has_summary = '## 执行摘要' in content or '# 执行摘要' in content
    has_conclusion = '## 结论' in content
    if has_summary: results['warn'].append('[#12] 执行摘要存在——脱敏版应删除')
    if has_conclusion: results['warn'].append('[#12] 结论存在——脱敏版应删除')
    if not has_summary and not has_conclusion: results['pass'].append('[#12] 摘要/结论均已删除')

    # 13. Version history check
    v_remnants = sum(1 for v in ['v5.3','v5.2','v5.1','v5.0','v4.','v3.'] if f'**{v}' in content)
    if v_remnants: results['fail'].append(f'[#13] 版本记录残留: {v_remnants}项')
    else: results['pass'].append('[#13] 无版本记录残留')

    # Title-content match
    h2s = [(m.group(0), i) for i, m in enumerate(re.finditer(r'^## (.+)', content, re.MULTILINE))
           if m.start() < len(content)]
    ch_content = {h: content.split(h)[1].split('## ')[0] if '## ' in content.split(h)[1] else content.split(h)[1]
                  for h,_ in h2s[1:] if len(h2s)>1}
    h2_no_h3 = [(h[:60], not bool(re.search(r'^### ', c, re.MULTILINE))) for h,c in ch_content.items()]
    empty_ch = [h for h,empty in h2_no_h3 if empty]
    if empty_ch: results['warn'].append(f'[#13] 无子节的H2: {len(empty_ch)}个')
    else: results['pass'].append('[#13] 标题与内容匹配')

    # Print results
    print(f"\n{'='*50}")
    print("report-content-coherence 13项自动校验")
    print(f"{'='*50}\n")
    if results['fail']:
        print(f"FAIL ({len(results['fail'])}项):")
        for f in results['fail']: print(f"  {f}")
    if results['warn']:
        print(f"\nWARNING ({len(results['warn'])}项):")
        for w in results['warn']: print(f"  {w}")
    if results['pass']:
        print(f"\nPASS ({len(results['pass'])}项):")
        for p in results['pass']: print(f"  {p}")
    print(f"\n{'='*50}")
    print(f"结果: {len(results['pass'])} PASS, {len(results['warn'])} WARN, {len(results['fail'])} FAIL")
    return len(results['fail']) == 0

if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else '垦微_爱品科AIPC_类工控业务战略报告_v5.3_脱敏版.md'
    ok = check_coherence(path)
    sys.exit(0 if ok else 1)

# ═══════════════════════════════════════════════════════════════
#  组织配置加载（🆕 2026-11-09 组织参数化·解析式·零写死）
# ═══════════════════════════════════════════════════════════════
def _org_config_paths():
    """三级解析求组织配置候选：env QDR_BUSINESS_* > <config_dir>/qdr_env.json。"""
    import os as _o
    import json as _j
    here = _o.path.dirname(_o.path.abspath(__file__))
    decl = {}
    cur = here
    for _ in range(5):
        cur = _o.path.dirname(cur)
        if not cur or cur == _o.path.dirname(cur):
            break
        cand = _o.path.join(cur, "qdr_env.json")
        if _o.path.isfile(cand):
            try:
                with open(cand, encoding="utf-8-sig") as fh:
                    decl = _j.load(fh) or {}
            except Exception:
                decl = {}
            break
    root = (_o.environ.get("QDR_BUSINESS_ROOT") or "").strip() or str(decl.get("QDR_BUSINESS_ROOT") or "").strip()
    dom = (_o.environ.get("QDR_BUSINESS_DOMAIN") or "").strip() or str(decl.get("QDR_BUSINESS_DOMAIN") or "ipc").strip()
    cli = (_o.environ.get("QDR_BUSINESS_CLIENT") or "").strip() or str(decl.get("QDR_BUSINESS_CLIENT") or "").strip()
    out = []
    if root and cli:
        out.append(_o.path.join(root, dom, cli, "skills", "report-content-coherence", "config.json"))
        out.append(_o.path.join(root, dom, cli, "report-content-coherence", "config.json"))  # 旧形态
    return out


def _load_key_numbers():
    """返回 (dict, source)；🛑 无配置 ⇒ ({}, 'unconfigured')，调用方须按「未判定」处理。"""
    for p in _org_config_paths():
        if os.path.isfile(p):
            try:
                with open(p, encoding="utf-8-sig") as fh:
                    d = json.load(fh)
                kn = ((d.get("desensitize") or {}).get("key_numbers") or {})
                if kn:
                    return kn, "business:%s" % p
            except Exception as _e:  # 🛑 不静默吞：把原因带出来
                sys.stderr.write("[coherence] 读组织配置失败 %s: %s\n" % (p, _e))
                continue
    return {}, "unconfigured"