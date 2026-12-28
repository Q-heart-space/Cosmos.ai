#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# > **版本**：v1.1 | **类型**：🛠️ | **日期**：2026-11-17 | **状态**：活跃
# >   判「新增无声明」P1；人类 2026-11-16 裁定＝新增必须补头声明、不做全量 `--backfill-circuits`）。**行为零变更**。
# > **判据域**：指定目录的一级条目（子目录名 + .pdf/.pptx 文件名），不递归、不解析文件内容
# > **量具**：文件名正则提取（Ver.x.y.z、YYYY年M月、YYYYMMDD）+ 条目计数；对齐状态为空即「未对齐」，不推断
# > **窗口**：一级列表，不截断
"""用法：
  python roadmap_reader.py --roadmap <dir> [--profile maritime] [--json]
  python roadmap_reader.py --self-test
退出码：0=读取成功；1=目录不存在或无路线图文件；2=参数错误
"""
import io
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILE_DIRS = [os.path.join(HERE, 'profiles'),
                os.path.join(os.path.expanduser('~'), '.workbuddy', 'tools', 'profiles')]

VER = re.compile(r'Ver[\.\s]*([0-9]+(?:\.[0-9]+)+)', re.I)
YM = re.compile(r'(20\d{2})\s*年\s*(\d{1,2})\s*月')
YMD = re.compile(r'(20\d{2})(\d{2})(\d{2})')
SKIP_DIRS = {'old', 'old_files', '.ds_store'}


def scan(root):
    if not os.path.isdir(root):
        return None
    families, roadmap_files = [], []
    for name in sorted(os.listdir(root)):
        p = os.path.join(root, name)
        low = name.lower()
        if os.path.isdir(p):
            if low not in SKIP_DIRS and not low.startswith('.'):
                families.append(name)
            continue
        if low.endswith(('.pdf', '.pptx', '.xlsx')):
            ver = VER.search(name)
            ym = YM.search(name)
            ymd = YMD.search(name)
            roadmap_files.append({
                'file': name,
                'type': low.rsplit('.', 1)[-1],
                'version': ver.group(1) if ver else None,
                'year_month': ('%s-%02d' % (ym.group(1), int(ym.group(2)))) if ym else None,
                'date': ('%s-%s-%s' % ymd.groups()) if ymd else None,
            })
    return {'root': root, 'families': families, 'roadmap_files': roadmap_files}


def load_profile(name):
    for d in PROFILE_DIRS:
        p = os.path.join(d, name if name.endswith('.json') else name + '.json')
        if os.path.isfile(p):
            return json.load(io.open(p, encoding='utf-8')), p
    return None, name


def alignment_table(profile):
    reqs = profile.get('future_requirements') or []
    return [{'id': 'F%d' % (i + 1), 'requirement': r, 'roadmap_evidence': '', 'status': '未对齐'}
            for i, r in enumerate(reqs)]


def render(data, profile, as_json):
    out = dict(data)
    if profile:
        out['industry'] = profile.get('industry')
        out['alignment'] = alignment_table(profile)
    if as_json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return
    print('ROOT %s' % out['root'])
    print('产品族 (%d): %s' % (len(out['families']), ' / '.join(out['families']) or '-'))
    print('路线图文件 (%d):' % len(out['roadmap_files']))
    for f in out['roadmap_files']:
        print('  - %s | 版本 %s | 年月 %s | 日期 %s'
              % (f['file'], f['version'] or '?', f['year_month'] or '?', f['date'] or '?'))
    if profile:
        print('待对齐的未来要求（%s，%d 项）:' % (profile.get('industry'), len(out['alignment'])))
        for a in out['alignment']:
            print('  [%s] %s -> %s' % (a['id'], a['requirement'], a['status']))


def self_test():
    ok = True
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, 'APQ嵌入式工控机_一体机'))
        os.makedirs(os.path.join(d, 'old'))
        io.open(os.path.join(d, 'APQ Product Roadmap Ver.1.1.5 2025年11月A04-20251113.pdf'), 'w').close()
        r = scan(d)
        checks = [
            ('families=1', len(r['families']) == 1),
            ('skip_old', 'old' not in r['families']),
            ('file_found', len(r['roadmap_files']) == 1),
            ('version', r['roadmap_files'][0]['version'] == '1.1.5'),
            ('year_month', r['roadmap_files'][0]['year_month'] == '2025-11'),
            ('date', r['roadmap_files'][0]['date'] == '2025-11-13'),
        ]
        for name, cond in checks:
            print('  %-12s %s' % (name, 'ok' if cond else 'FAIL'))
            ok = ok and cond
    with tempfile.TemporaryDirectory() as d2:
        r2 = scan(d2)
        empty_red = (len(r2['roadmap_files']) == 0 and len(r2['families']) == 0)
        print('  %-12s %s' % ('empty_red', 'ok' if empty_red else 'FAIL'))
        ok = ok and empty_red
    missing = scan(os.path.join(tempfile.gettempdir(), '__no_such_dir_apq__'))
    print('  %-12s %s' % ('missing=None', 'ok' if missing is None else 'FAIL'))
    ok = ok and (missing is None)
    print('self-test: %s' % ('PASS' if ok else 'FAIL'))
    return 0 if ok else 1


def main(argv):
    a = argv[1:]
    if not a:
        print(__doc__)
        return 2
    if a[0] == '--self-test':
        return self_test()
    root, prof, as_json = None, None, False
    i = 0
    while i < len(a):
        if a[i] == '--roadmap' and i + 1 < len(a):
            root = a[i + 1]; i += 2
        elif a[i] == '--profile' and i + 1 < len(a):
            prof, src = load_profile(a[i + 1])
            if prof is None:
                print('PROFILE_NOT_FOUND %s' % src)
                return 2
            i += 2
        elif a[i] == '--json':
            as_json = True; i += 1
        else:
            print('unknown arg: %s' % a[i])
            return 2
    if not root:
        print('--roadmap <dir> 必填')
        return 2
    data = scan(root)
    if data is None:
        print('ROADMAP_DIR_NOT_FOUND %s' % root)
        return 1
    if not data['roadmap_files'] and not data['families']:
        print('ROADMAP_EMPTY %s（无产品族也无路线图文件）' % root)
        return 1
    render(data, prof, as_json)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))