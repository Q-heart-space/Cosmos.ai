#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# > **版本**：v2.1 | **类型**：🛠️ | **日期**：2026-12-28 | **状态**：活跃
# > **用途**：一键门禁——L1 内容审计（29 项）＋ L2 内容自洽（13 项·可选）＋ L3 格式校验（30 项·可选）＋ L4 结构（编号连续性）
# > **依赖**：scripts/content_audit.py；可选外部技能 report-content-coherence / report-verify（装了才跑，没装显式 SKIP 不阻断）
# > **判据域**：单份 Markdown 全文 | **量具**：子进程回执/正则/编号序列 | **窗口**：全文
# > **来源**：整合自业务空间行业推演 _tools/gate.py v1.0
# > **变更**：v1.0→v2.0（2026-12-28）①去本机硬编码路径改解析式 ②外部门禁缺失时 SKIP 不阻断 ③L4 适配 v3.5 十章 `## N 标题` 格式 ④新增 --self-test
# > **变更**：v2.0→v2.1（2026-12-28）①L2 不再在技能目录写临时文件（只读安装态会 PermissionError·实测复现）→ 改 `python -c` 直接执行；②全部子进程改用 argv 列表＋`PYTHONDONTWRITEBYTECODE=1`（不在只读技能目录/外部技能目录产生 __pycache__）
"""一键门禁 gate.py v2.1
用法：python gate.py <文档.md> | --self-test
输出：四层检查总账 + 放行判定；退出码 0 放行 / 1 阻断 / 2 用法错误
"""
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_ROOT = HERE.parent
AUDIT = HERE / 'content_audit.py'


def _clean_env():
    env = dict(os.environ)
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    return env


def run(cmd, cwd=None):
    try:
        r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True,
                           encoding='utf-8', errors='ignore', timeout=240, env=_clean_env())
        return r.stdout + r.stderr
    except Exception as e:  # noqa: BLE001
        return '[ERR] %s' % e


def run_argv(argv, cwd=None):
    try:
        r = subprocess.run(argv, cwd=cwd, capture_output=True, text=True,
                           encoding='utf-8', errors='ignore', timeout=240, env=_clean_env())
        return (r.stdout or '') + (r.stderr or '')
    except Exception as e:  # noqa: BLE001
        return '[ERR] %s' % e


def find_skills_dir():
    """返回含有外部门禁的宿主技能目录；找不到返回 None（解析式，不写死）。"""
    cands = []
    env = os.environ.get('QDR_SKILLS_DIR')
    if env:
        cands.append(Path(env))
    if SKILL_ROOT.parent.name.lower() == 'skills':
        cands.append(SKILL_ROOT.parent)
    cands.append(Path.home() / '.workbuddy' / 'skills')
    cands.append(Path.home() / '.dsh' / 'skills')
    for c in cands:
        if (c / 'report-content-coherence').is_dir() or (c / 'report-verify').is_dir():
            return c
    return None


def layer1_audit(path):
    out = run_argv([sys.executable, str(AUDIT), str(path)])
    m = re.search(r'结果: (\d+) PASS / (\d+) FAIL / (\d+) WARN', out)
    fails = re.findall(r'FAIL (A\d+) ([^\n]+)', out)
    return {'raw': out, 'pass': int(m.group(1)) if m else 0,
            'fail': int(m.group(2)) if m else -1,
            'warn': int(m.group(3)) if m else 0, 'fails': fails}


def layer2_coherence(path, skills_dir):
    if not skills_dir:
        return 0, 'SKIP（未找到 report-content-coherence）'
    ref = skills_dir / 'report-content-coherence' / 'references'
    if not (ref / 'coherence_check.py').exists():
        return 0, 'SKIP（未找到 coherence_check.py）'
    code = (
        "import sys, io, contextlib\n"
        "sys.path.insert(0, r'%s')\n"
        "import coherence_check as c\n"
        "buf = io.StringIO()\n"
        "with contextlib.redirect_stdout(buf):\n"
        "    c.check_coherence(sys.argv[1])\n"
        "out = buf.getvalue()\n"
        "lines = [l for l in out.split('\\n') if '结果:' in l]\n"
        "print(lines[0] if lines else out[-200:])\n" % str(ref)
    )
    # 不在技能目录写临时文件（只读安装态会 PermissionError）；用 -c 直接传代码
    out = run_argv([sys.executable, '-c', code, str(path)])
    m = re.search(r'(\d+)\s*FAIL', out)
    return (int(m.group(1)) if m else 0), out.strip()[:120]


def layer3_verify(path, skills_dir):
    if not skills_dir:
        return 'SKIP（未找到 report-verify）'
    vdir = skills_dir / 'report-verify'
    vp = vdir / '_report_validator.py'
    if not vp.exists():
        return 'SKIP（未找到 _report_validator.py）'
    out = run_argv([sys.executable, str(vp), '--md', str(path)], cwd=str(vdir))
    if '全部通过' in out:
        return '✅ 全部通过'
    if 'ERROR' in out:
        return '❌ 有 ERROR'
    return '? ' + out.strip()[-80:]


def layer4_structure(path):
    t = open(path, encoding='utf-8').read()
    errs = []
    chs = [int(x) for x in re.findall(r'^## (\d+)[ .、]', t, re.M)]
    if chs and chs != list(range(1, len(chs) + 1)):
        errs.append('章号: %s' % chs[:8])
    aps = re.findall(r'^## 附录 ([A-Z]) ', t, re.M)
    if aps and aps != [chr(65 + i) for i in range(len(aps))]:
        errs.append('附录字母: %s' % aps)
    refs = set(re.findall(r'附录 ([A-Z])', t))
    dead = refs - set(aps)
    if aps and dead:
        errs.append('死链: %s' % sorted(dead))
    return errs


def _self_test():
    out = run('"%s" "%s" --self-test' % (sys.executable, AUDIT))
    ok = ('PASS' in out) and ('FAIL' not in out)
    print('  [正控] content_audit --self-test:', 'PASS' if ok else 'FAIL')
    sd = find_skills_dir()
    print('  [信息] 外部技能目录:', str(sd) if sd else '未找到（外部门禁将 SKIP，不阻断）')
    print('  --self-test:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


def main():
    if len(sys.argv) < 2:
        print('用法: python gate.py <文档.md> | --self-test')
        return 2
    if '--self-test' in sys.argv:
        return _self_test()
    path = os.path.abspath(sys.argv[1])
    if not os.path.exists(path):
        print('文件不存在: %s' % path)
        return 2
    skills_dir = find_skills_dir()
    print('=' * 72)
    print('一键门禁 · %s' % os.path.basename(path))
    print('外部技能目录: %s' % (str(skills_dir) if skills_dir else '未找到（L2/L3 将 SKIP）'))
    print('=' * 72)

    r1 = layer1_audit(path)
    print('\n[L1] content_audit（29 项）: %d PASS / %d FAIL / %d WARN' % (r1['pass'], r1['fail'], r1['warn']))
    for code, msg in r1['fails']:
        print('     ❌ %s %s' % (code, msg[:60]))

    f2, msg2 = layer2_coherence(path, skills_dir)
    print('\n[L2] coherence（13 项·可选）: %s' % msg2)

    msg3 = layer3_verify(path, skills_dir)
    print('\n[L3] report-verify（30 项·可选）: %s' % msg3)

    r4 = layer4_structure(path)
    print('\n[L4] 结构审计: ' + ('✅ 通过' if not r4 else '❌ ' + ' | '.join(r4)))

    blocked = (r1['fail'] != 0) or (f2 > 0) or msg3.startswith('❌') or bool(r4)
    print('\n' + '=' * 72)
    print('🚫 不放行——先修上面的 ❌' if blocked else '✅ 放行')
    print('=' * 72)
    return 1 if blocked else 0


if __name__ == '__main__':
    sys.exit(main())
