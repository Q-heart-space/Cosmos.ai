#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# > **版本**：v1.1 | **类型**：🛠️ | **日期**：2026-12-28 | **状态**：活跃
# > **用途**：从内部决策版派生对外售前版：删内部章节 + 脱敏 + 重编号 + 重建 TOC（单源维护）
# > **依赖**：stdlib | **判据域**：单份 Markdown 全文 | **量具**：章节切分/字面替换 | **窗口**：全文
# > **来源**：整合自业务空间行业推演 _tools/derive_external.py
# > **变更**：v1.0→v1.1（2026-12-28）补 Q博士 标准头；行为未改
"""derive_external.py —— 从内部版派生对外版（单源维护方案）

用法:
  python derive_external.py <内部版.md> [--out 对外版.md]

做什么:
  1. 删除「客户基础」章节（含成交客户/年度趋势/销售归属）
  2. 插入「客户做法」章节（对外版专用，脱敏）
  3. 脱敏：客户名 / 销售名 / 内部系统名
  4. 输出对外版

为什么:
  两版实质差异只有 1 个章节（约 5-9%），日常维护两份必然不同步。
  正确做法：只维护内部完整版（Master），定稿时一键派生对外版。
"""
import sys, io, re, os

# 内部信息脱敏表（客户名/销售名/内部系统名）
MASK = [
    ('海兰信', '某导航集成商'), ('江苏海兰', '某导航集成商'),
    ('途索', '某集成商'), ('侍誊', '某集成商'), ('中船航海', '某航海设备商'),
    ('泓浒', '某检测设备商'), ('硕芯源', '某封测厂'), ('圣芯', '某封测厂'),
    ('粤升', '某设备商'), ('志橙', '某设备商'), ('热传道', '某设备商'),
    ('陈南维', '某销售'), ('林小丹', '某销售'), ('黄亚文', '某销售'),
    ('游靖伦', '某销售'), ('陈奕豪', '某销售'),
    ('公司 ERP', '公司交付记录'), ('ERP 出库', '交付记录'),
    ('卫瓴', '内部 CRM'),
    ('中科科美', '某真空设备商'), ('尚积', '某薄膜设备商'), ('西励', '某检测设备商'),
    ('芯米', '某封装设备商'), ('天数智芯', '某芯片公司'), ('江湾世纪', '某设备商'),
    ('汉虹', '某精密机械商'), ('普雷赛斯', '某设备商'), ('广川', '某设备商'),
    ('大族尚立', '某设备商'), ('振华港机', '某港机厂商'), ('中远海宁', '某航运公司'),
    ('易航海', '某航海电子商'), ('欧森', '某船舶电气商'), ('宏皓', '某海洋电子商'),
    ('亿海蓝', '某航运数据商'), ('维美德', '某自动化厂商'), ('麦伽伦', '某海洋科技商'),
    ('波粒航海', '某航海设备商'), ('汇舸', '某环保设备商'),
    ('ERP', '交付记录'), ('丢单', '项目未成'), ('客诉', '售后记录'),
]

# 需整章删除的章节（内部专用）
DROP_SECTIONS = ['客户基础', '主要成交客户', '客户全景与结构', '年度趋势（内部研判）',
                 '销售归属', '客户集中度', '客户池规模']



def _slug(text):
    s = re.sub(r'\*\*|__|`', '', text.strip()).lower()
    s = re.sub(r'[（）()：:，,。.、；;！!？?「」『』“”"\'’‘《》<>|/\\+·@#$%^&*=\[\]{}]', '', s)
    s = re.sub(r'\s+', '-', s)
    return re.sub(r'-{2,}', '-', s).strip('-')

def _renumber_and_toc(t):
    """删章节后：H3/H4 重编号 + 重建 TOC"""
    lines = t.split('\n'); out = []; cur = 0; sub = 0; in_code = False
    for ln in lines:
        if ln.strip().startswith('```'):
            in_code = not in_code; out.append(ln); continue
        if in_code:
            out.append(ln); continue
        m3 = re.match(r'^### (\d+)\s+(.+)$', ln)
        m4 = re.match(r'^#### (\d+)\.(\d+)\s+(.+)$', ln)
        if m3:
            cur += 1; sub = 0
            out.append(f'### {cur} {m3.group(2)}')
        elif m4 and cur:
            sub += 1
            out.append(f'#### {cur}.{sub} {m4.group(3)}')
        else:
            out.append(ln)
    t = '\n'.join(out)
    # 重建 TOC
    if '## 📑 目录' in t:
        i_toc = t.index('## 📑 目录')
        try:
            i_body = t.index('\n---\n\n## ', i_toc) + len('\n---\n\n')
        except ValueError:
            return t
        head, tail = t[:i_toc], t[i_body:]
        body = head + tail
        heads = []; in_code = False
        for ln in body.split('\n'):
            if ln.strip().startswith('```'):
                in_code = not in_code; continue
            if in_code: continue
            m = re.match(r'^(#{2,4})\s+(.+?)\s*$', ln)
            if m: heads.append((len(m.group(1)), m.group(2)))
        toc = ['- [📑 目录](#📑-目录)'] + [f'{"  "*(l-2)}- [{x}](#{_slug(x)})' for l, x in heads]
        t = head + '## 📑 目录\n\n' + '\n'.join(toc) + '\n\n---\n\n' + tail
    return t

def derive(src, out):
    t = io.open(src, encoding='utf-8').read()
    lines = t.split('\n')
    kept, skip_level = [], None
    removed = []
    for ln in lines:
        m = re.match(r'^(#{2,4})\s+(.+)$', ln)
        if m:
            level, title = len(m.group(1)), m.group(2)
            if any(k in title for k in DROP_SECTIONS):
                skip_level = level
                removed.append(title)
                continue
            if skip_level and level <= skip_level:
                skip_level = None
            elif skip_level:
                continue
        if skip_level:
            continue
        kept.append(ln)
    t = '\n'.join(kept)
    # 脱敏
    for a, b in MASK:
        t = t.replace(a, b)
    t = _renumber_and_toc(t)
    io.open(out, 'w', encoding='utf-8', newline='\n').write(t)
    print(f'派生完成: {os.path.basename(out)}')
    print(f'  删除章节 {len(removed)} 个: {removed[:6]}')
    print(f'  脱敏 {len(MASK)} 条规则')
    print(f'  体量 {len(t)/1024:.0f}KB（源 {len(io.open(src,encoding="utf-8").read())/1024:.0f}KB）')

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    src = sys.argv[1]
    out = sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else src.replace('内部版','对外版')
    derive(src, out)
