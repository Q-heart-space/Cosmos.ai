#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# > **版本**：v1.2 | **类型**：🛠️ | **日期**：2026-12-28 | **状态**：活跃
# > **用途**：行业解决方案内容审计——把规则库 R1-R177 中可机械化的 29 项变成断言，配置驱动（references/configs/industries/*.yaml + lexicon.yaml）
# > **依赖**：stdlib + PyYAML（必需：缺 yaml 时 A30 显式 FAIL，不静默放行）
# > **判据域**：单份 Markdown 全文 | **量具**：正则/计数/表列数/YAML 配置 | **窗口**：全文
# > **来源**：整合自业务空间行业推演 content_audit 脚本 v1.0（2026-11-26）
# > **变更**：v1.0→v1.1（2026-12-28）①标准化头 ②默认行业识别改「detect 配置优先，文件名兜底」（原逻辑把激光误判 semiconductor）③新增 --self-test 双向负控（配置识别正控/负控）｜v1.1→v1.2（2026-12-28）④缺 PyYAML/配置未加载时 A30 显式 FAIL 并提示（原 `if not lex: return []` 静默 PASS）⑤--self-test 增配置完整性断言
"""content_audit.py —— 行业解决方案内容审计器 v1.2
把规则库 R1-R177 里可机械化的 29 项变成断言，每次改完自动跑。
用法: python content_audit.py <file.md> [--industry <id>] [--edition internal|external] [--self-test]
退出码: 0 全通过 / 1 有 FAIL
"""
import sys, re, io, os, json


# ===== 行业配置驱动（v2.0·2026-11-26）=====
# 设计：新行业只需在 configs/industries/ 加一个 yaml，无需改本文件
import os as _os
_INDUSTRY_CACHE = None
_SKILL_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_GOV_CANDS = [_os.path.join(_SKILL_ROOT, 'references', 'configs'),
              _os.path.join(_SKILL_ROOT, 'references', '_governance'),
              _os.path.join(_SKILL_ROOT, '_governance')]
_INDUSTRY_DIR = next((_os.path.join(g, 'industries') for g in _GOV_CANDS
                      if _os.path.isdir(_os.path.join(g, 'industries'))),
                     _os.path.join(_GOV_CANDS[0], 'industries'))

def _load_industries():
    global _INDUSTRY_CACHE
    if _INDUSTRY_CACHE is not None: return _INDUSTRY_CACHE
    _INDUSTRY_CACHE = {}
    try:
        import yaml
        if _os.path.isdir(_INDUSTRY_DIR):
            for fn in _os.listdir(_INDUSTRY_DIR):
                if not fn.endswith('.yaml') or fn.startswith('_'): continue
                try:
                    with open(_os.path.join(_INDUSTRY_DIR, fn), encoding='utf-8') as f:
                        cfg = yaml.safe_load(f)
                    if cfg and cfg.get('id'): _INDUSTRY_CACHE[cfg['id']] = cfg
                except Exception:
                    pass
    except ImportError:
        pass
    return _INDUSTRY_CACHE


_LEXICON_CACHE = None
def _load_lexicon():
    """读 configs/lexicon.yaml → (lexicon dict, families dict)"""
    global _LEXICON_CACHE
    if _LEXICON_CACHE is not None: return _LEXICON_CACHE
    lex, fams = {}, {}
    try:
        import yaml
        fp = _os.path.join(_os.path.dirname(_INDUSTRY_DIR), 'lexicon.yaml')
        if _os.path.exists(fp):
            with open(fp, encoding='utf-8') as f:
                d = yaml.safe_load(f) or {}
            lex = d.get('lexicon', {}) or {}
            fams = d.get('families', {}) or {}
    except Exception:
        pass
    _LEXICON_CACHE = (lex, fams)
    return _LEXICON_CACHE

def _count_word(text, w):
    if not w: return 0
    if re.fullmatch(r'[A-Za-z0-9 \-]+', w):
        return len(re.findall(r'\b' + re.escape(w) + r'\b', text))
    return text.count(w)

def _detect_industry(text):
    """按 detect 字段识别文档属哪个行业，返回 (id, cfg) 或 (None, None)"""
    for iid, cfg in _load_industries().items():
        for marker in cfg.get('detect', []):
            if marker and marker in text:
                return iid, cfg
    return None, None

CHECKS = []

def check(cid, name):
    def deco(fn):
        CHECKS.append((cid, name, fn)); return fn
    return deco

@check("A1", "表格列数一致（表头/分隔行/数据行）")
def _(t, ctx):
    errs, lines = [], t.split('\n')
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith('|') and i+1 < len(lines) and re.match(r'^\|[\s:|-]+\|$', lines[i+1].strip()):
            hdr = len(lines[i].strip().strip('|').split('|'))
            sep = len(lines[i+1].strip().strip('|').split('|'))
            if hdr != sep:
                errs.append(f"行{i+1}: 表头{hdr}列 vs 分隔{sep}列")
            j = i+2
            while j < len(lines) and lines[j].strip().startswith('|'):
                n = len(lines[j].strip().strip('|').split('|'))
                if n != hdr:
                    errs.append(f"行{j+1}: 数据{n}列 vs 表头{hdr}列")
                j += 1
            i = j
        else:
            i += 1
    return errs

@check("A2", "表号唯一")
def _(t, ctx):
    ids = re.findall(r'^\*\*表 ([0-9A-Z]+-\d+[a-z]?)', t, re.M)
    dup = {x for x in ids if ids.count(x) > 1}
    return [f"重复表号: {sorted(dup)}"] if dup else []

@check("A3", "表号连续（同章内）")
def _(t, ctx):
    errs = []
    cur = 'head'; seq = {}
    for ln in t.split('\n'):
        m = re.match(r'^## (第.篇|附录 [A-Z])', ln)
        if m: cur = m.group(1)
        m2 = re.match(r'^\*\*表 ([0-9A-Z]+)-(\d+)', ln)
        if m2:
            seq.setdefault(cur, set()).add(int(m2.group(2)))
    for ch, nums in seq.items():
        s = sorted(nums)
        gaps = [n for i2, n in enumerate(s) if i2 > 0 and n != s[i2-1]+1]
        if gaps: errs.append(f"{ch}: 序号跳跃 {gaps}")
    return errs

@check("A4", "跨行业术语污染")
def _(t, ctx):
    # R40 判据精修（2026-11-25）：标注为「跨行业对照/类比」的小节按方法复用豁免
    if '跨行业对照' in t or '跨行业类比' in t:
        t = re.sub(r'\*\*S\.6\.3 海事行业类比[\s\S]*?(?=\n\*\*S\.6\.4|\Z)', '', t)
        t = re.sub(r'## 附录 V 竞品与供应链分层[\s\S]*?(?=\Z)', '', t)
    if ctx['industry'] == 'maritime':
        bad = ['SEMI S2','SEMI F47','SEMI E187','晶圆','洁净室','FOPLP','SECS/GEM','AOI']
    else:
        bad = ['ECDIS','IEC 60945','IACS E10','压载水','NMEA 0183','罗经','船电波形']
    hits = [b for b in bad if b in t]
    return [f"出现外行业术语: {hits}"] if hits else []

@check("A5", "对外版内部信息泄露")
def _(t, ctx):
    if ctx['edition'] != 'external': return []
    bad = ['海兰信','途索','侍誊','中船航海','泓浒','硕芯源','圣芯','陈南维','林小丹','黄亚文','游靖伦','陈奕豪','卫瓴','ERP','丢单','下滑']
    hits = [b for b in bad if b in t]
    return [f"对外版含内部信息: {hits}"] if hits else []

@check("A6", "引导符+小数（断链）")
def _(t, ctx):
    hits = re.findall(r'[→>]\s*\d+\.\d+', t)
    return [f"引导符后接小数: {hits[:5]}"] if hits else []

@check("A7", "术语一致性：一体机 vs Panel PC")
def _(t, ctx):
    if 'Panel PC' not in t or '一体机' not in t:
        return []
    # 统计「裸用」Panel PC（附近无「一体机」对照说明的不算合法）
    import re as _re
    bare = 0
    for m in _re.finditer(r'Panel PC', t):
        seg = t[max(0, m.start()-40):m.start()+60]
        if '一体机' not in seg and 'Panel PC（' not in seg and '**Panel PC**' not in seg:
            bare += 1
    if bare > 2:
        return [f"Panel PC 裸用 {bare} 处（未与「一体机」对照）"]
    return []

@check("A8", "温度单位格式：数字~数字 是否带℃")
def _(t, ctx):
    errs = []
    # 允许的温区写法：-20~60℃ / -25~55℃ 等；检查 -X~Y 后紧跟单位缺失但上下文是温度
    for m in re.finditer(r'(-?\d[\d.]*)~(-?\d[\d.]*)(?!\s*℃)(?!\s*[%VGHz])(?![\d.])', t):
        s = t[max(0,m.start()-8):m.start()]
        if any(k in s for k in ['温','℃','热']):
            errs.append(f"疑似温度缺℃: {m.group(0)}")
    return errs[:5]

@check("A9", "电压写法统一")
def _(t, ctx):
    bad = []
    if re.search(r'\b9-36', t): bad.append('9-36（应为 9~36）')
    if re.search(r'\b18-60', t): bad.append('18-60（应为 18~60）')
    return [f"电压写法: {bad}"] if bad else []

@check("A10", "TOC 与正文标题一致")
def _(t, ctx):
    try:
        i = t.index('## 📑 目录')
    except ValueError:
        return ["缺少 TOC"]
    j = t.index('\n---', i)
    toc_block = t[i:j]
    toc_items = set(re.findall(r'\]\(#([^)]+)\)', toc_block))
    body = t[:i] + t[j+4:]   # 全文去除 TOC 块（开篇在 TOC 之前）
    heads_raw = set(re.findall(r'^#{2,4}\s+(.+?)\s*$', body, re.M))
    # A10 判据精修（2026-11-25）：TOC 用 slug 锚点，比对前需把标题也转 slug
    def _slug(s):
        s = re.sub(r'\*\*|__|`', '', s.strip()).lower()
        s = re.sub(r'[（）()：:，,。.、；;！!？?「」『』“”"\'’‘《》<>|/\\+·@#$%^&*=\[\]{}]', '', s)
        s = re.sub(r'\s+', '-', s)
        return re.sub(r'-{2,}', '-', s).strip('-')
    heads = {_slug(h) for h in heads_raw}
    if '📑 目录' in heads_raw: heads.add('📑-目录')
    missing = [h for h in list(heads)[:999] if h not in toc_items and h != '📑-目录']
    extra = [x for x in toc_items if x not in heads and x != '📑-目录']
    out = []
    if missing: out.append(f"正文有标题但TOC缺: {missing[:3]}")
    if extra: out.append(f"TOC有但正文无: {extra[:3]}")
    return out

@check("A11", "场景表证据列是否存在（不绑定附录字母）")
def _(t, ctx):
    # 找全文第一张「场景」表头的表（可能在任意附录）
    hdr = [l for l in t.split('\n') if re.match(r'^\|\s*场景\s*\|', l)]
    if not hdr: return []
    h = hdr[0]
    need = ['触发条件','现状','影响因素','证据','优先级','改进']
    miss = [x for x in need if x not in h]
    # 只在该表确实是「场景全表」时才要求维度（避免误报）
    return [f"场景表缺维度: {miss}"] if len(miss) >= 4 else []

@check("A12", "附录编号唯一")
def _(t, ctx):
    apps = re.findall(r'^## 附录 ([A-Z])', t, re.M)
    dup = {x for x in apps if apps.count(x) > 1}
    return [f"重复附录: {sorted(dup)}"] if dup else []

@check("A13", "来源标注：对外版关键数字须有出处或口径（表级也算）")
def _(t, ctx):
    if ctx['edition'] != 'external': return []
    KEY = ['来源','官网','MSRP','估算','二手','抓取','口径','Consulting','Research',
           'Intelligence','报告','中商','SEMI','见附录','Mordor','Dataintelo',
           'MarketDataPoint','产业世界','IndexBox','Grand View','PW','同上']
    lines = t.split('\n')
    errs = []
    for i, ln in enumerate(lines):
        hit = bool(re.search(r'\d[\d,.]*\s*亿美?元', ln)) or bool(re.search(r'\d+\.\d+%', ln))
        if not hit or not ln.strip().startswith('|'):
            continue
        if any(k in ln for k in KEY):
            continue
        # 表级来源：向上 8 行 / 向下 3 行内是否有来源词（含表标题与表下注）
        ctxtxt = '\n'.join(lines[max(0,i-8):i+4])
        if any(k in ctxtxt for k in KEY):
            continue
        errs.append(f"行{i+1} 疑似裸数字: {ln[:56]}")
    return errs[:3]


@check("A15", "竞品表须含来源与验证等级列（R7/R20）")
def _(t, ctx):
    errs = []
    for i, ln in enumerate(t.split('\n')):
        if ln.startswith('| 厂商 |') or ln.startswith('| 竞品 |'):
            if not any(k in ln for k in ['落位', '对标', '对比', '份额', '能力']):
                continue
            ctxt = '\n'.join(t.split('\n')[i:i+14])
            if not any(k in ctxt for k in ['来源', '时点', '抓取', '官网', '二手', '等级']):
                errs.append(f"行{i+1} 竞品表缺来源说明: {ln[:50]}")
    return errs[:2]

@check("A16", "趋势表须标截止日与比较口径（R36）")
def _(t, ctx):
    errs = []
    lines = t.split('\n')
    for i, ln in enumerate(lines):
        if ('年度' in ln or '趋势' in ln) and ln.startswith('**表'):
            ctxt = '\n'.join(lines[i:i+12])
            _rows = [x for x in ctxt.split('\n') if x.startswith('|') and x.count('|') >= 3]
            is_data = any(re.search(r'20\d\d|%|亿美元|万元', r) for r in _rows[1:])
            if is_data and '截止' not in ctxt and '同期' not in ctxt and '定性' not in ctxt:
                errs.append(f"行{i+1} 趋势表缺「截止日/同期口径」: {ln[:40]}")
    return errs[:2]

@check("A17", "市场规模须五要素齐全（R39）")
def _(t, ctx):
    errs = []
    for i, ln in enumerate(t.split('\n')):
        if re.search(r'\d+[\.\d]*\s*亿美?元', ln) and ('CAGR' in ln or '%' in ln):
            _up = '\n'.join(t.split('\n')[max(0,i-10):i+2])
            has_org = any(k in _up for k in ['Mordor','GVR','Grand View','Intel','中商','SEMI','IndexBox',
                                             'Dataintelo','MarketDataPoint','DataInsights','PW','Research',
                                             '二手','口径不一','多家','口径'])
            has_year = bool(re.search(r'20\d\d', ln))
            if not (has_org and has_year):
                errs.append(f"行{i+1} 市场规模缺机构或年份: {ln[:50]}")
    return errs[:2]

@check("A18", "价差倍数须有报价依据（R43）")
def _(t, ctx):
    errs = []
    for i, ln in enumerate(t.split('\n')):
        if re.search(r'(高|便宜|低)\s*\d+[-~]?\d*\s*倍', ln):
            if not any(k in ln for k in ['MSRP','报价','官网','官方','$','元']):
                errs.append(f"行{i+1} 价差倍数无报价依据: {ln[:50]}")
    return errs[:2]

@check("A19", "配置建议须落档位（R17）")
def _(t, ctx):
    errs = []
    for i, ln in enumerate(t.split('\n')):
        if ('档位' in ln or '配置档' in ln) and ln.startswith('|'):
            if not re.search(r'[A-E]\s*档|档位', ln):
                errs.append(f"行{i+1} 配置表未见档位列: {ln[:45]}")
    return errs[:2]

@check("A20", "标准品与定制不得混写（R3）")
def _(t, ctx):
    errs = []
    for i, ln in enumerate(t.split('\n')):
        m = re.search(r'(\d+)\s*路串口', ln)
        if m and int(m.group(1)) > 8 and not any(k in ln for k in ['扩展', '定制', '按项目', '可扩', '最高']):
            errs.append(f"行{i+1} 大数量串口未说明扩展/定制: {ln[:45]}")
    return errs[:2]

@check("A21", "客户章节须同时有累计与年度表（R33）")
def _(t, ctx):
    if ctx['edition'] != 'internal': return []
    if '第四篇' not in t and '客户基础' not in t: return []
    has_cum = '累计' in t
    has_year = '年度' in t
    if has_cum and not has_year:
        return ["有累计但缺年度趋势表（R33）"]
    if has_year and not has_cum:
        return ["有年度但缺累计表（R33）"]
    return []

@check("A22", "边缘/非主力场景须标注边界（R2）")
def _(t, ctx):
    if '附录 I' not in t: return []
    i = t.find('附录 I 场景全景')
    seg = t[i:i+6000]
    errs = []
    for kw in ['渔船', '客舱', '娱乐']:
        if kw in seg:
            ctxt = seg[max(0, seg.find(kw)-60):seg.find(kw)+60]
            if not any(x in ctxt for x in ['另一赛道','边缘','不纳入','仅','非主力']):
                errs.append(f"「{kw}」出现但未标边界")
    return errs[:2]

@check("A23", "台账覆盖率不足 60%（R47）")
def _(t, ctx):
    # R47 判据精修（2026-11-25）：附录 T/U 为客户明细表，逐客户金额不逐条入台账，按"明细表声明"豁免
    t_audit = t
    if '台账说明' in t and '客户明细表' in t or '客户清单明细' in t:
        import re as _re
        t_audit = _re.sub(r'## 附录 [TU][\s\S]*?(?=\Z)', '', t)
    m = re.findall(r'\| \*\*S\d+[^|]*\| (\d+) \|', t_audit)
    if not m: return []
    covered = sum(int(x) for x in m)
    total = len(re.findall(r'\d[\d,.]*\s*(?:亿美元|亿元|万元|%|℃|V|W|GB|路|台|单)', t_audit))
    if total and covered / total < 0.6:
        return [f"族级覆盖 {covered} / 全文 {total} = {covered/total*100:.0f}%（低于 60%）"]
    return []


@check("A24", "波浪号删除线风险（R114）")
def _(t, ctx):
    """半角 ~ / 全角 ～ / ~~ 在正文会被渲染成删除线或格式异常"""
    lines=t.split('\n'); in_code=False; bad=[]
    for i,l in enumerate(lines,1):
        if l.strip().startswith('```'): in_code=not in_code; continue
        if in_code: continue
        n=len(re.findall(r'(?<!~)~(?!~)', l)) + l.count('～') + l.count('~~')
        if n>0: bad.append((i,n,l[:40]))
    if bad:
        return [f"行{i} 含 {n} 个波浪号（~ / ～ / ~~）: {s}" for i,n,s in bad[:5]]
    return []

@check("A25", "附录须有索引表（R113）")
def _(t, ctx):
    if '## 附录 A' not in t: return []
    if '📎 附录索引' not in t: return ["有附录但缺「📎 附录索引」表"]
    apps=len(re.findall(r'^## 附录 [A-Z]', t, re.M))
    idx=t[t.index('📎 附录索引'):t.index('## 附录 A')]
    rows=len(re.findall(r'^\| \*\*[A-Z] ', idx, re.M))
    if rows<apps: return [f"索引表 {rows} 行 < 实际 {apps} 个附录"]
    return []


@check("A26", "全链路一致性（12 项合并）")
def _(t, ctx):
    errs=[]
    # 章节编号连续
    chs=[int(x) for x in re.findall(r'^### (\d+) ', t, re.M)]
    if chs and chs!=list(range(1,len(chs)+1)): errs.append(f"章节编号不连续: {chs[:6]}")
    # H4 跟随 H3
    cur=None; bad=[]; in_code=False
    for ln in t.split('\n'):
        if ln.strip().startswith('```'): in_code=not in_code; continue
        if in_code: continue
        m3=re.match(r'^### (\d+) ', ln); m4=re.match(r'^#### (\d+)\.(\d+) ', ln)
        if m3: cur=m3.group(1)
        elif m4 and cur and m4.group(1)!=cur: bad.append(ln[:24])
    if bad: errs.append(f"H4 未跟随 H3: {bad[:2]}")
    # 附录字母连续
    aps=re.findall(r'^## 附录 ([A-Z]) ', t, re.M)
    if aps and aps!=[chr(65+i) for i in range(len(aps))]: errs.append(f"附录字母不连续: {aps}")
    # 附录内小节跟随
    badsub=[]
    for m in re.finditer(r'^## 附录 ([A-Z]) ', t, re.M):
        L=m.group(1); s=m.start(); nx=t.find('\n## ', m.end()); seg=t[s:nx if nx>0 else len(t)]
        for a,b in re.findall(r'^#{3,4} ([A-Z])\.(\d+) ', seg, re.M):
            if a!=L: badsub.append(f'{a}.{b}')
    if badsub: errs.append(f"附录内小节字母错: {badsub[:3]}")
    # 表号唯一
    from collections import Counter
    nums=re.findall(r'^\*\*表 ([A-Z])-(\d+)', t, re.M)
    c=Counter(f'{a}-{b}' for a,b in nums); dup=[k for k,v in c.items() if v>1]
    if dup: errs.append(f"表号重复: {dup[:3]}")
    # 术语表 / 附录索引
    _iid, _cfg = _detect_industry(t)
    _req = (_cfg or {}).get('required', {}) or {}
    _gl = _req.get('glossary', '## 术语与缩写')
    _ai = _req.get('appendix_index', '📎 附录索引')
    _min_apx = _req.get('min_appendix', 0)
    if '## 附录 A' in t and _gl not in t: errs.append("有附录但缺术语表")
    if '## 附录 A' in t and _ai not in t: errs.append("缺附录索引")
    if _min_apx:
        _n = len(re.findall(r'^## 附录 [A-Z] ', t, re.M))
        if _n and _n < _min_apx: errs.append(f"附录数 {_n} < 配置要求 {_min_apx}")
    # 伪标题
    if re.search(r'^#{3,4} [A-Z]\.\d+ >', t, re.M): errs.append("有伪标题（标题内含 >）")
    return errs


@check("A27", "附录引用无死链")
def _(t, ctx):
    aps = set(re.findall(r'^## 附录 ([A-Z]) ', t, re.M))
    if not aps: return []
    refs = set(re.findall(r'附录 ([A-Z])', t))
    dead = sorted(refs - aps)
    return [f"引用不存在的附录: {dead}"] if dead else []

@check("A28", "无过程语言残留（R110/R118）")
def _(t, ctx):
    KW = ['此前', '修正后', '本轮补', '我查', '我用的', '审计发现', '今天改', '刚才', '改写为', '原写',
          '我以为', '我判断', '上一轮', '三处修正', '两处修正', '结论修正', '对我方判断', '这条推翻', '本方案原']
    hits = []
    lines = t.split('\n')
    in_code = False
    for i, l in enumerate(lines, 1):
        if l.strip().startswith('```'): in_code = not in_code; continue
        if in_code: continue
        for kw in KW:
            if kw in l:
                hits.append((i, kw, l.strip()[:36])); break
    return [f"行{i} 「{kw}」: {s}" for i, kw, s in hits[:6]]

@check("A29", "同一实体多个金额须标口径")
def _(t, ctx):
    """同一客户名后跟的「X 万」如果出现 2 个以上不同值，且附近无「口径」说明，报警"""
    names = re.findall(r'\*\*([\u4e00-\u9fa5（）()]{2,12})\*\*', t)
    from collections import defaultdict
    amt = defaultdict(set)
    for nm in set(names):
        for m in re.finditer(re.escape(nm) + r'[^\n|]{0,20}?(\d{2,4}(?:\.\d)?)\s*万', t):
            amt[nm].add(m.group(1))
    bad = {k: sorted(v) for k, v in amt.items() if len(v) > 1}
    if not bad: return []
    # 有「口径说明」则不报
    if '口径差异' in t or '口径说明' in t:
        return []
    return [f"{k} 出现多个金额 {v}" for k, v in list(bad.items())[:4]]

@check("A30", "行业交叉严查（R121·词库+族驱动）")
def _(t, ctx):
    inds = _load_industries(); lex, fams = _load_lexicon()
    if not inds or not lex:
        return ["配置未加载（缺 PyYAML 或 references/configs 不全）→ A30 未执行；请 pip install pyyaml 后重跑"]
    iid, cfg = _detect_industry(t)
    if not cfg: return []
    my_fam = cfg.get('family')
    same = set()
    if my_fam and my_fam in fams:
        same = set(fams[my_fam].get('members', []) or [])
    same.add(iid)
    # 排除"六条跨行业共性"段（抽象共性允许）
    seg = t
    i = seg.find('六条跨行业共性')
    if i > 0:
        j = seg.find('\n---', i)
        seg = seg[:i] + seg[j:] if j > 0 else seg[:i]
    bad = {}
    for other_id, words in lex.items():
        if other_id in same: continue
        for w in (words or {}).get('strong', []) or []:
            c = _count_word(seg, w)
            if c: bad[f'{other_id}:{w}'] = c
    return [f"含族外行业专属词: {bad}"] if bad else []

WARN_ONLY = {'A11', 'A13', 'A16', 'A17'}


def run(path, industry, edition):
    t = io.open(path, encoding='utf-8').read()
    ctx = {'industry': industry, 'edition': edition}
    exempt = set()
    _p = t.find('audit-exempt:')
    if _p >= 0:
        _end = t.find('-->', _p)
        _seg = t[_p + 13:_end] if _end > _p else t[_p + 13:_p + 80]
        exempt = {x.strip().upper() for x in _seg.replace(' ', '').split(',') if x.strip()}
    fails, warns = [], []
    for cid, name, fn in CHECKS:
        if cid in exempt:
            continue
        try:
            errs = fn(t, ctx)
        except Exception as e:
            errs = ['检查器异常: %s' % e]
        if errs:
            (warns if cid in WARN_ONLY else fails).append((cid, name, errs))
    print('')
    print('=== %s [%s/%s] ===' % (os.path.basename(path), industry, edition))
    for cid, name, errs in fails:
        print('  FAIL %s %s' % (cid, name))
        for e in errs[:4]:
            print('      - %s' % e)
    for cid, name, errs in warns:
        print('  WARN %s %s（需人工确认）' % (cid, name))
        for e in errs[:3]:
            print('      - %s' % e)
    checked = len([c for c in CHECKS if c[0] not in exempt])
    if exempt:
        print('  已豁免（文件头声明）：%s' % sorted(exempt))
    print('  结果: %d PASS / %d FAIL / %d WARN / 共 %d 项'
          % (checked - len(fails) - len(warns), len(fails), len(warns), checked))
    print('  覆盖边界：本检查只覆盖形式问题（编号/脱敏/格式/术语/TOC）。')
    print('     不覆盖：数字真实性、论证逻辑、市场判断、客户是否接受。PASS 不等于可发布。')
    return 1 if fails else 0


def _self_test():
    """双向负控：①配置识别正控（每份配置的 detect 词命中自身 id）②负控（无标记文本 → None）。"""
    tests = [
        ('semiconductor', '阿普奇 IPC 半导体行业解决方案'),
        ('maritime', '阿普奇 IPC 海事行业解决方案'),
        ('laser', '阿普奇 IPC 激光行业解决方案'),
    ]
    ok = True
    for want, sample in tests:
        got, _cfg = _detect_industry(sample)
        mark = 'PASS' if got == want else 'FAIL'
        if got != want: ok = False
        print(f'  [正控] {mark} 期望 {want} 实得 {got}')
    got, _cfg = _detect_industry('这是一段与三个行业都无关的普通说明文字。')
    mark = 'PASS' if got is None else 'FAIL'
    if got is not None: ok = False
    print(f'  [负控] {mark} 期望 None 实得 {got}')
    _inds = _load_industries(); _lex, _fams = _load_lexicon()
    if len(_inds) < 3 or not _lex:
        ok = False
        print(f'  [配置] FAIL 配置未加载（industries={len(_inds)} lexicon={len(_lex)}）→ 缺 PyYAML 或 references/configs 不全')
    else:
        print(f'  [配置] PASS industries={len(_inds)} lexicon={len(_lex)}')
    print('  --self-test:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__' and '--pair' not in sys.argv:
    if '--self-test' in sys.argv:
        sys.exit(_self_test())
    path = sys.argv[1]
    # v1.1：detect 配置优先，文件名兜底（修复激光被默认归为 semiconductor）
    try:
        ind, _c = _detect_industry(io.open(path, encoding='utf-8').read())
    except Exception:
        ind = None
    if not ind:
        ind = 'maritime' if '海事' in path else ('laser' if '激光' in path else 'semiconductor')
    ed = 'external' if '对外版' in path else 'internal'
    for i, a in enumerate(sys.argv):
        if a == '--industry':
            ind = sys.argv[i + 1]
        if a == '--edition':
            ed = sys.argv[i + 1]
    sys.exit(run(path, ind, ed))


def symmetry(f1, f2):
    import re
    def outline(p):
        t = io.open(p, encoding='utf-8').read()
        pian = re.findall(r'^## (第.篇)[^\n]*', t, re.M)
        apps = re.findall(r'^## 附录 ([A-Z])', t, re.M)
        return set(pian), set(apps), t

    p1, a1, t1 = outline(f1)
    p2, a2, t2 = outline(f2)
    print(f"\n=== 结构对称检查 ===")
    print(f"  A: {os.path.basename(f1)}")
    print(f"  B: {os.path.basename(f2)}")
    ok = True
    if p1 != p2:
        ok = False
        print(f"  ❌ 篇结构不一致: 仅A={sorted(p1-p2)} 仅B={sorted(p2-p1)}")
    else:
        print(f"  ✅ 篇结构一致（{len(p1)} 篇）")
    if a1 != a2:
        ok = False
        print(f"  ❌ 附录不一致: 仅A={sorted(a1-a2)} 仅B={sorted(a2-a1)}")
    else:
        print(f"  ✅ 附录一致（{len(a1)} 个：{''.join(sorted(a1))}）")
    # 关键节存在性（增强：数量接近≠语义对应）
    KEYS = [('标准门槛', '1.7 标准硬门槛'), ('场景全景', '附录 I 场景全景'),
            ('取证攻坚', '附录 J'), ('数据台账', '附录 H 数据来源')]
    print("  关键节存在性:")
    for label, kw in KEYS:
        a_has, b_has = kw in t1, kw in t2
        mark = '✅' if (a_has and b_has) else ('❌' if not (a_has and b_has) else '⚠️')
        if mark != '✅': ok = False
        print(f"    {mark} {label}: A={'有' if a_has else '无'} B={'有' if b_has else '无'}")
    # 跨版一致性：内部版附录应 ⊇ 对外版附录（A14b）
    import glob as _g
    def apps_of(f):
        return set(re.findall(r'^## 附录 ([A-Z])', io.open(f, encoding='utf-8').read(), re.M))
    if '内部版' in f1:
        outs = [x for x in _g.glob(os.path.dirname(f1)+'/*对外版*.md')]
        if outs:
            a_out = apps_of(outs[0])
            miss = a_out - apps_of(f1)
            if miss:
                ok = False
                print(f"  ❌ 跨版缺失: 内部版缺附录 {sorted(miss)}（对外版有）")
            else:
                print(f"  ✅ 跨版一致: 内部版覆盖对外版全部附录")
    # 章级：每篇下的 ### 数量（容差 ±2）
    def sec_count(t):
        return len(re.findall(r'^### ', t, re.M))
    c1, c2 = sec_count(t1), sec_count(t2)
    if abs(c1-c2) > 6:
        print(f"  ⚠️ 三級标题数差异较大: A={c1} B={c2}")
    else:
        print(f"  ✅ 三級标题数接近（A={c1} B={c2}）")
    return 0 if ok else 1

if __name__ == '__main__' and '--pair' in sys.argv:
    i = sys.argv.index('--pair')
    sys.exit(symmetry(sys.argv[i+1], sys.argv[i+2]))
