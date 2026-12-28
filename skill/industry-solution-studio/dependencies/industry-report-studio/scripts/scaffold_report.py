# > **版本**：v2.1.0 | **类型**：🛠️ 生成器 | **日期**：2026-11-03 | **状态**：活跃
# > **子模块**：industry-report-studio
# > **用途**：从参数生成符合「五篇体系」方法论的标准 Markdown 行业研究报告骨架（跨行业通用）
# > **依赖**：标准库 argparse / datetime / os / sys（无第三方依赖）
# > **变更**：v2.0.0——🛑 重大定位修正：产品=常量(工控机/IPC)·行业=变量；新增 --product 双层注入
# >           v2.1.0——生态治理补全：每节注入「本节数据需求/事实-推断-建议」占位（借鉴 deer-flow 两阶段框架）；
# >                    frontmatter 合规修复 + 注册表同步；零新增依赖
# >   （附录A产品常量层 + 附录P行业变量层）；标题产品锚定「{产品}在{行业}的应用研究报告」；
# >   v1.1.0 新增 --profile 领域配置包；v1.0.0 初版五篇体系骨架
"""
industry-report-studio · 「{产品}在{行业}的应用研究报告」脚手架生成器 v2.1.0

🛑 产品是常量（当前=工控机/IPC），行业是变量。不产泛行业报告。
双层参数化：--product(产品常量层) × --profile(行业变量层)。
方法论源自阿普奇海事工控机研究报告（V1.0→V19.1，39 个版本实战沉淀），
产品维度（形态/规格/竞品池/认证结构）跨行业复用。

用法:
    # 🛑 标准：工控机在半导体的应用报告（双层注入）
    python scaffold_report.py --industry "半导体" --subject "<品牌名>" \
        --product ipc --profile semiconductor --output semi_ipc.md

    # 兼容旧用法：海事预设
    python scaffold_report.py --preset maritime --subject "<品牌名>" --output report.md

生成的骨架包含:
    · 文件元数据块（编号含产品/版本/日期/密级/编制）+ 产品锚定标题
    · 版本修订记录（表 0-1，含 V1.0 基线行）
    · 五篇产品锚定结构（H2=篇，H3=章，H4=节，每篇导语带产品主语）
    · 版本命名规则 + 下游校验/构建编排提示
    · 附录 A（产品常量层）+ 附录 P（行业变量层）
"""
import argparse
import datetime
import os
import sys

# ---------------------------------------------------------------------------
# 五篇体系框架（参数化，跨行业通用）
# 结构: [(篇标题, 篇导语, [(章标题, [节占位...]), ...]), ...]
# ---------------------------------------------------------------------------
FRAMEWORK = [
    ("第一篇 赛道全景（市场规模与趋势）",
     "回答「赛道有多大」。提供市场规模、增长驱动、政策标准与行业趋势的宏观锚点，"
     "为竞争格局分析提供基准。",
     [
        ("一、市场规模与增长驱动", [
            "1.1 总体市场规模与细分口径（注明数据来源层级 L0/L1/L2）",
            "1.2 历史增速与未来 CAGR（双源交叉验证，标注口径）",
            "1.3 增长驱动因素拆解（政策 / 技术 / 需求侧）",
        ]),
        ("二、政策、标准与认证环境", [
            "2.1 行业监管框架与强制标准清单",
            "2.2 认证体系分层（入场券 / 区域准入 / 竞争壁垒）",
            "2.3 政策红利与合规风险地图",
        ]),
        ("三、行业趋势与技术演进", [
            "3.1 需求侧趋势（客户痛点迁移方向）",
            "3.2 供给侧趋势（技术代际更迭）",
            "3.3 趋势对主体的机会 / 威胁矩阵",
        ]),
     ]),
    ("第二篇 竞争格局（谁在做、做得怎样）",
     "定义「对手标准」。竞品总览表 + 逐家详析 + 差距矩阵，"
     "编排顺序：国外 → 中国台湾 → 中国大陆。",
     [
        ("一、竞品总览表", [
            "1.1 竞品清单与分类（地域 / 定位 / 认证状态）",
            "1.2 关键能力对比矩阵（核心参数横评）",
            "1.3 市场份额与体量估算（注明来源）",
        ]),
        ("二、逐家详析", [
            "2.1 国外标杆竞品（含参考链接 + 产品实物图）",
            "2.2 中国台湾竞品（含参考链接 + 产品实物图）",
            "2.3 中国大陆竞品（含参考链接 + 产品实物图）",
        ]),
        ("三、差距矩阵与对标基准", [
            "3.1 双基准线设定（高端基准 + 基础基准）",
            "3.2 分层对标结论（不同竞争维度分开评估）",
            "3.3 主体差异化定位机会",
        ]),
     ]),
    ("第三篇 客户全景（客户是谁）",
     "验证「真实需求」。客户深度分析 + 质量数据 + 交叉诊断，"
     "证明需求侧与供给侧的真实连接。",
     [
        ("一、客户深度分析", [
            "1.1 已成交客户画像（公司 / 产品 / 战略洞察）",
            "1.2 客户分层与攻入策略（金字塔 / 路线图）",
            "1.3 客户需求演进与未满足痛点",
        ]),
        ("二、质量数据与客诉", [
            "2.1 质量记录聚合（来源：客诉系统 / 工单）",
            "2.2 故障模式与根因分布",
            "2.3 质量闭环对产品规划的反馈",
        ]),
        ("三、交叉诊断", [
            "3.1 多源数据交叉验证（CRM / 客诉 / 笔记）",
            "3.2 需求—供给匹配度诊断",
            "3.3 客户侧战略结论",
        ]),
     ]),
    ("第四篇 产品对标（产品怎么对标）",
     "回答「差距在哪」。产品矩阵 + 品类对标 + 质量全景 + 痛点分析，"
     "用型号-规格表-小结三段式。",
     [
        ("一、产品矩阵与品类对标", [
            "1.1 主体产品矩阵（型号 / 规格 / 定位）",
            "1.2 品类对标（与竞品逐型号对战）",
            "1.3 规格完整性审计（≥12 项规格项 / 表）",
        ]),
        ("二、质量全景", [
            "2.1 质量数据汇总与趋势",
            "2.2 认证差距分析（逐项根因 / 措施 / 费用 / 风险）",
            "2.3 现有平台适配性总结",
        ]),
        ("三、核心痛点分析", [
            "3.1 行业六大核心痛点（通用模板）",
            "3.2 竞品解决方案对比",
            "3.3 主体痛点解决路线图",
        ]),
     ]),
    ("第五篇 战略路线（下一步做什么）",
     "给出「行动路线」。认证路径 + 改造方案 + 市场开拓 + 展会策略，"
     "对齐前三篇的结论。",
     [
        ("一、认证与合规路径", [
            "1.1 认证获取综合建议（时序 / 决策 / 预算）",
            "1.2 三级认证分层路线图（T1/T2/T3）",
            "1.3 合规风险缓解",
        ]),
        ("二、产品改造方案", [
            "2.1 标准品阶梯定义（基础 / 高级 / 平台）",
            "2.2 平台化与双轨运营策略",
            "2.3 代际迭代路线图",
        ]),
        ("三、市场开拓与展会策略", [
            "3.1 国内客户金字塔攻入策略",
            "3.2 海外市场进入路径（认证先行 / 直销 / 代理）",
            "3.3 行业展会获客与品牌策略",
        ]),
     ]),
]


# 🆕 去写死（v2.2.1）：产品/行业显示名不再硬编码在代码里，
# 改为从配置包读取声明式元数据（形如 <!-- product_label: 工控机/IPC -->）。
# 新增产品/行业只需新增 profile 文件并写元数据，不改本脚本。
def _skill_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _profile_meta(subdir, name, key, default=""):
    """从配置包读取单行元数据；支持纯文本 `key: value` 或 HTML 注释 `<!-- key: value -->`。
    遍历全文，找不到返回 default —— 数据驱动，非硬编码映射。"""
    p = os.path.join(_skill_root(), "references", subdir, name + ".md")
    if not os.path.isfile(p):
        return default
    with open(p, encoding="utf-8") as f:
        for line in f:
            t = line.strip()
            if t.startswith("<!--"):
                t = t[4:].strip()
            if t.startswith(key + ":"):
                v = t.split(":", 1)[1].strip().rstrip("->").strip()
                if v:
                    return v
    return default


def product_label(product_key):
    if not product_key:
        return "产品"
    return _profile_meta("product_profiles", product_key, "product_label", product_key)


def industry_label(profile_name):
    return _profile_meta("industry_profiles", profile_name, "industry_label", profile_name)


def build_frontmatter(args, today, file_id):
    # 🛑 标题产品锚定：「{产品}在{行业}的应用研究报告」，不写泛行业报告
    title = "{product}在{industry}的应用研究报告".format(
        product=product_label(args.product), industry=args.industry)
    return (
        "# {subject}{title}\n\n"
        "---\n\n"
        "**文件编号:** {file_id}\n\n"
        "**版本:** v1.0 🆕 初始脚手架（基于 industry-report-studio·产品锚定五篇体系生成）\n\n"
        "> 🛑 本报告主语 = **{product}**；行业 = 变量。产品常量层见附录 A，行业变量层见附录 P。\n\n"
        "**日期:** {today}\n\n"
        "**密级:** {secret}\n\n"
        "**编制:** {author}\n\n"
        "---\n"
    ).format(subject=args.subject, title=title,
             product=product_label(args.product),
             file_id=file_id, today=today, secret=args.secret, author=args.author)


def build_version_log(today):
    return (
        '<a id="version-log"></a>\n'
        "## 📝 版本修订记录\n\n"
        "> 本记录追溯本报告从第 V1.0 至最新版本的所有主要修订内容，便于版本追溯与变更管理。\n\n"
        "**表 0-1 数据表**\n\n"
        "| 版本 | 日期 | 主要修订内容 | 影响章节 | 修订类型 |\n"
        "|:--|:--|:--|:--|:--|\n"
        "| **V1.0** | {today} | 初始脚手架：搭建五篇结构框架"
        "（赛道→竞争→客户→产品→行动），填充占位说明 | 全文 | 新增 |\n"
    ).format(today=today)


def build_toc():
    links = []
    for pian, _, _ in FRAMEWORK:
        anchor = "#" + pian.replace(" ", "-")
        links.append("- [{pian}]({anchor})".format(pian=pian, anchor=anchor))
    return (
        "## 📑 目录\n\n"
        "> 正文完成后运行 report-verify（或目录锚点脚本）补全自动目录；"
        "下方为五篇占位。\n\n" + "\n".join(links) + "\n"
    )


def build_body(product="ipc"):
    out = []
    prod = product_label(product)
    for pian, intro, chapters in FRAMEWORK:
        out.append("## " + pian)
        out.append("")
        # 🛑 产品锚定：每篇导语强制带产品主语，不写泛行业
        out.append("> 🛑 本篇主语 = **{prod} 在本行业的应用**；".format(prod=prod)
                   + intro)
        out.append("")
        for zhang, sections in chapters:
            out.append("### " + zhang)
            out.append("")
            for sec in sections:
                out.append("#### " + sec)
                out.append("")
                out.append("> ✍️ 待填充：在此处写入分析内容，并标注数据来源层级"
                           "（A=官网/年报 B=行业报告 C=媒体 D=推测）。")
                out.append("")
                # 🆕 v2.1.0：借鉴 deer-flow consulting-analysis 两阶段框架 Phase 1
                # 每节强制声明「本节需要什么数据」，缺失时明写 Data not available，禁止臆造数字。
                out.append("> 📋 **本节数据需求**：指标/口径/时间窗 = ____；"
                           "来源层级 A/B/C/D = ____；最低独立源数 = 2；"
                           "单位/币种/年份/口径须归一化。"
                           "数据缺失时写 `⚠️ Data not available`，禁止估算或模拟填充。")
                out.append("")
                out.append("> 🧭 **事实 / 推断 / 建议**：本节结论须三段分写，"
                           "每个逻辑跳跃显式写假设（TAM/SAM/SOM 自下而上校验见 data_validation.md §六）。")
                out.append("")
    return "\n".join(out)


def load_profile(profile_name, skill_root, subdir):
    """加载配置包，返回 (配置正文, 是否命中)。
    subdir: 'product_profiles' | 'industry_profiles'。找不到 → (空, False)，诚实降级不臆造。"""
    if not profile_name:
        return "", False
    p = os.path.join(skill_root, "references", subdir, profile_name + ".md")
    if not os.path.isfile(p):
        return "", False
    with open(p, encoding="utf-8") as f:
        return f.read(), True


def build_degrade_banner(warnings):
    """🆕 v2.2.1 降级横幅：必须写进**产出文件本身**。

    实证缺陷（2026-11-04）：原实现只在 `--output` 分支把降级提示打到终端一行摘要里，
    ①不加 `--output` 时提示完全丢失；②提示不进文件 ⇒ 文件被传递/被后续 AI 读取时，
    「这是空壳」这一事实随之丢失 ⇒ 空壳被当成品交付（与 v1.x「专属要素命中全 0」同族）。
    ⇒ 修法：横幅进正文，任何人拿到文件都能看见。
    """
    lines = [
        "> ## 🛑 本骨架已降级：配置包缺失，内容不完整\n",
        "> \n",
        "> 下列配置包未找到，本文件**只是通用骨架**，不含该行业／产品的专属要素：\n",
    ]
    for w in warnings:
        lines.append("> - {}\n".format(w.replace("⚠️ ", "")))
    lines.extend([
        "> \n",
        "> 🛑 **不得**把本骨架直接当报告交付或送校验门禁。正确顺序：\n",
        "> ① 按 `references/domain_adaptation.md` 四步法新建配置包"
        "（应用点位 → 客户 → 认证 → 数据源）；\n",
        "> ② 重跑 `scaffold_report.py --profile <新行业>`；③ 确认本横幅消失后再撰写。\n",
        "> \n",
        "> 📎 现有配置包：`references/industry_profiles/`"
        "（maritime·semiconductor）、`references/product_profiles/`（ipc）\n",
        "\n",
    ])
    return "".join(lines)


def build_profile_block(profile_body, profile_name, appendix_tag, kind):
    """把配置包正文注入骨架。appendix_tag: 'A'(产品常量) | 'P'(行业变量)。"""
    return (
        "## 📎 附录 {tag} · {kind}（{name}）\n\n"
        "> 撰写阶段必须按此填充，**不得只写通用占位**。"
        "数据填充遵循 `references/data_validation.md` 五步 SOP。\n\n"
        "{body}\n"
    ).format(tag=appendix_tag, kind=kind, name=profile_name, body=profile_body)


def build_version_rules():
    return (
        "## 🏷️ 版本命名规则\n\n"
        "- `Vx.0`：重大结构变更或新增篇章\n"
        "- `Vx.y`（y≥1）：内容补充、数据更新、修正优化\n"
        "- `Vx.y+`：同日内多次小幅迭代（不触发版本号进位）\n"
        "- 脱敏版命名：`v{n}.{m}_脱敏版_YYYYMMDD`（禁止用独立版本号）\n"
        "- 版本三统一：输出文件名 = 报告内标题版本 = `<title>` 标签版本\n"
    )


def build_next_steps():
    return (
        "## 🔧 下游编排提示（行业报告通用流水线）\n\n"
        "1. **撰写**：按五篇结构逐章填写 → 参考 `@write-report` 撰写方法论\n"
        "2. **迭代**：结构/数据变更 → `@report-iteration-steward` 预检 + 放置评估\n"
        "3. **内容校验**：定稿后 → `@report-content-coherence`（13 项内容自洽）\n"
        "4. **格式校验**：→ `@report-verify`（30 项格式门禁，海事类用 `--type maritime`）\n"
        "5. **PDF 构建**：→ `@report-pdf-builder` 或发版流水线 `@report-deliver`\n"
        "6. **脱敏**（如需外发）：→ `@report-desensitize`\n"
        "7. **数据管道**（如需多源数据）：→ `@product-data-pipeline`\n\n"
        "> 🛑 门禁铁律：coherence + verify 全部 PASS 后才可构建 PDF，禁止跳过。\n"
    )


def make_file_id(args, today):
    if args.file_id:
        return args.file_id
    yr = today[:4]
    ind = args.industry[:2]
    prod = (args.product or "ipc").upper()
    return "{prod}-{ind}-{yr}-V1.0".format(prod=prod, ind=ind, yr=yr)


def main():
    p = argparse.ArgumentParser(
        description="行业研究报告脚手架生成器（industry-report-studio）")
    p.add_argument("--industry", default="行业", help="行业名，如 海事工控机")
    p.add_argument("--subject", default="主体", help="研究主体（品牌/公司名）")
    p.add_argument("--author", default="小奇AI", help="编制人")
    p.add_argument("--secret", default="内部机密", help="密级")
    p.add_argument("--file-id", default="", help="自定义文件编号（缺省自动生成）")
    p.add_argument("--output", "-o", default="", help="输出 MD 路径（缺省打印到 stdout）")
    # 🆕 去写死（v2.2.1）：可用预设从 industry_profiles/ 目录自动发现，不再枚举 maritime。
    _ind_dir = os.path.join(_skill_root(), "references", "industry_profiles")
    _available = (sorted(f[:-3] for f in os.listdir(_ind_dir) if f.endswith(".md"))
                  if os.path.isdir(_ind_dir) else [])
    p.add_argument("--preset", default="", choices=[""] + _available,
                   help="快捷预设：等价于 --industry {配置包里的 industry_label} + --profile {name}；可用值自动发现，新增行业无需改代码")
    p.add_argument("--product", default="ipc",
                   help="产品配置包名（从 product_profiles/ 自动发现·默认 ipc）")
    p.add_argument("--profile", default="",
                   help="行业配置包名（从 industry_profiles/ 自动发现）")
    args = p.parse_args()

    # 🛑 兼容旧用法（泛化·去写死）：--preset {name} 等价于
    # --industry 配置包里的 industry_label + --profile {name}。
    # 行业显示名来自配置包元数据，不再硬编码 maritime→海事。
    if args.preset:
        if args.industry == "行业":
            args.industry = industry_label(args.preset)
        if not args.profile:
            args.profile = args.preset

    today = datetime.date.today().isoformat()
    file_id = make_file_id(args, today)
    skill_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    parts = [
        build_frontmatter(args, today, file_id),
        build_version_log(today),
        "---\n",
        build_toc(),
        "---\n",
        build_body(args.product),
        "---\n",
        build_version_rules(),
        "---\n",
        build_next_steps(),
    ]

    # 🛑 双层注入：附录 A = 产品常量层，附录 P = 行业变量层
    notes = []

    product_body, product_hit = load_profile(
        args.product, skill_root, "product_profiles")
    if product_hit:
        parts.append("---\n")
        parts.append(build_profile_block(
            product_body, args.product, "A", "产品常量层"))
        notes.append("产品层 {name} 已注入".format(name=args.product))
    else:
        notes.append("⚠️ 产品层 {name} 未找到，已降级".format(name=args.product))

    if args.profile:
        industry_body, industry_hit = load_profile(
            args.profile, skill_root, "industry_profiles")
        if industry_hit:
            parts.append("---\n")
            parts.append(build_profile_block(
                industry_body, args.profile, "P", "行业变量层"))
            notes.append("行业层 {name} 已注入".format(name=args.profile))
        else:
            notes.append("⚠️ 行业层 {name} 未找到，已降级为通用骨架".format(
                name=args.profile))
    else:
        notes.append("⚠️ 未指定 --profile，行业变量层缺失（不臆造）")

    profile_note = " | " + " / ".join(notes)

    # 🆕 v2.2.1 门禁：配置包缺失 ⇒ 降级横幅**写进产出文件本身**（防空壳被当成品交付）
    warnings = [n for n in notes if n.startswith("⚠️")]
    if warnings:
        parts.insert(1, build_degrade_banner(warnings))

    content = "\n".join(parts)

    if args.output:
        out_dir = os.path.dirname(os.path.abspath(args.output))
        if out_dir and not os.path.isdir(out_dir):
            os.makedirs(out_dir, exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(content)
        pian = content.count("\n## 第")
        zhang = content.count("\n### ")
        sec = content.count("\n#### ")
        print("[scaffold] 已生成 -> {path}".format(path=args.output))
        print("[scaffold] 文件编号: {fid} | 篇 {p} / 章 {z} / 节 {s}{note}".format(
            fid=file_id, p=pian, z=zhang, s=sec, note=profile_note))
        print("[scaffold] 字节数: {n}".format(n=len(content.encode("utf-8"))))
    else:
        # 🆕 v2.2.1：stdout 分支原先完全吞掉降级提示 ⇒ 补发 stderr（文件内横幅同时生效）
        if warnings:
            sys.stderr.write("[scaffold] " + profile_note.lstrip(" |") + "\n")
        sys.stdout.write(content)


if __name__ == "__main__":
    main()