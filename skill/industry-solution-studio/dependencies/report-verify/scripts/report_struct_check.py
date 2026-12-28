#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# > **版本**：v2.1 | **类型**：🛠️ | **日期**：2026-11-17 | **状态**：活跃
# >   判「新增无声明」P1；人类 2026-11-16 裁定＝新增必须补头声明、不做全量 `--backfill-circuits`）。**行为零变更**。
# > **判据域**：指定 .md 全文；行业差异由 `--profile` 提供的 JSON 决定，脚本不内置任何行业
# > **量具**：竖线计数比对、代码围栏配对计数、profile 定义集包含判定
# > **窗口**：全文，不截断
"""行业无关用法：
  python report_struct_check.py <file.md> [...]                     # 仅通用检查（表格/Mermaid）
  python report_struct_check.py --profile maritime <file.md> [...]   # 增加场景编号引用检查
  python report_struct_check.py --profile ./x.json <file.md>
  python report_struct_check.py --list-profiles
  python report_struct_check.py --self-test
profile 查找顺序：绝对/相对路径 → 同目录 profiles/<name>.json → ~/.your-project/tools/profiles/<name>.json
退出码：0=通过；1=发现问题；2=参数或 profile 不可解析
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILE_DIRS = [os.path.join(HERE, 'profiles'),
                os.path.join(os.path.expanduser('~'), '.workbuddy', 'tools', 'profiles')]


def load_profile(name):
    cands = [name, os.path.join(HERE, name)]
    for d in PROFILE_DIRS:
        cands.append(os.path.join(d, name if name.endswith('.json') else name + '.json'))
    for c in cands:
        if os.path.isfile(c):
            try:
                return json.load(io.open(c, encoding='utf-8')), c
            except Exception as e:
                print('PROFILE_PARSE_FAIL %s (%s)' % (c, e))
                return None, c
    return None, name


def list_profiles():
    seen = []
    for d in PROFILE_DIRS:
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                p = os.path.join(d, f)
                if f.endswith('.json') and p not in seen:
                    seen.append(p)
    for p in seen:
        print(p)
    if not seen:
        print('(no profile found in %s)' % ', '.join(PROFILE_DIRS))


def check_tables(lines):
    bad, i = [], 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith('|') and s.endswith('|') and i + 1 < len(lines):
            if re.match(r'^\|[\s:\-|]+\|$', lines[i + 1].strip()):
                cols = s.count('|') - 1
                j = i + 2
                while j < len(lines) and lines[j].strip().startswith('|'):
                    cur = lines[j].strip().count('|') - 1
                    if cur != cols:
                        bad.append('L%d 表格列数 %d，表头 %d' % (j + 1, cur, cols))
                    j += 1
                i = j
                continue
        i += 1
    return bad


def check_mermaid(lines):
    bad, inside, start, body = [], False, 0, 0
    for idx, ln in enumerate(lines, 1):
        t = ln.strip()
        if t.startswith('```'):
            if not inside and t.lower().startswith('```mermaid'):
                inside, start, body = True, idx, 0
            elif inside:
                if body == 0:
                    bad.append('L%d Mermaid 块为空' % start)
                inside = False
            continue
        if inside and t:
            body += 1
    if inside:
        bad.append('L%d Mermaid 块未闭合' % start)
    return bad


def check_scene_ids(lines, profile, quiet=False):
    """定义集用宽模式在附录内提取；引用用上下文模式在附录外提取。两侧不同模式，避免型号代码误判。"""
    pattern = profile.get('scene_id_pattern')
    heading = profile.get('appendix_heading')
    if not pattern or not heading:
        return []
    rx_def = re.compile(pattern)
    cls = ''.join(profile.get('classes', {}).keys()) or 'A-Z'
    ctx = profile.get('scene_id_context') or []
    rxs_ref = [re.compile(c) for c in ctx]
    defined, in_app = set(), False
    for ln in lines:
        if ln.startswith(heading):
            in_app = True
        elif in_app and ln.startswith('## '):
            in_app = False
        if in_app:
            for m in rx_def.finditer(ln):
                defined.add(m.group(0))
    if not defined:
        if not quiet:
            print('  WARN 附录「%s」内未找到场景编号定义（本项不判定，非通过）' % heading)
        return []
    in_app, missing = False, []
    for idx, ln in enumerate(lines, 1):
        if ln.startswith(heading):
            in_app = True
        elif in_app and ln.startswith('## '):
            in_app = False
        if in_app:
            continue
        for r in rxs_ref:
            for m in r.finditer(ln):
                if m.group(0) not in defined:
                    missing.append('L%d 场景编号 %s 未在「%s」定义' % (idx, m.group(0), heading))
    return missing


def run(text, profile, quiet=False):
    lines = text.split('\n')
    hits = check_tables(lines) + check_mermaid(lines)
    if profile:
        hits += check_scene_ids(lines, profile, quiet)
    return hits


SELF_BAD = """# t
| a | b |
|:--|:--|
| 1 | 2 | 3 |
```mermaid
flowchart LR
A --> B
"""
SELF_GOOD = """# t
| a | b |
|:--|:--|
| 1 | 2 |
```mermaid
flowchart LR
A --> B
```
## 附录 F
C1 已定义
"""
SELF_PROFILE = {"appendix_heading": "## 附录 F", "scene_id_pattern": r"(?<![A-Za-z0-9])([A-H])(\d)(?![0-9])"}


def self_test():
    bad = run(SELF_BAD, SELF_PROFILE, quiet=True)
    good = run(SELF_GOOD, SELF_PROFILE, quiet=True)
    red = any('表格列数' in h for h in bad) and any('未闭合' in h for h in bad)
    green = len(good) == 0
    print('self-test: bad_hits=%d good_hits=%d red_ok=%s green_ok=%s' % (len(bad), len(good), red, green))
    for h in bad:
        print('   sample_bad ->', h)
    return 0 if (red and green) else 1


def main(argv):
    args = argv[1:]
    if not args:
        print(__doc__)
        return 2
    if args[0] == '--self-test':
        return self_test()
    if args[0] == '--list-profiles':
        list_profiles()
        return 0
    profile = None
    if args[0] == '--profile':
        if len(args) < 3:
            print('--profile 需要 <name|path> 与至少一个 md 文件')
            return 2
        profile, src = load_profile(args[1])
        if profile is None:
            print('PROFILE_NOT_FOUND %s' % src)
            return 2
        print('profile: %s' % src)
        args = args[2:]
    total = 0
    for p in args:
        try:
            text = io.open(p, encoding='utf-8').read()
        except Exception as e:
            print('SKIP %s (%s)' % (p, e))
            total += 1
            continue
        hits = run(text, profile)
        name = p.replace('\\', '/').split('/')[-1]
        if hits:
            print('FAIL %s (%d)' % (name, len(hits)))
            for h in hits[:12]:
                print('  ', h)
            total += len(hits)
        else:
            print('PASS %s' % name)
    return 0 if total == 0 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))