# 技能链编排详解（Orchestration）

> industry-report-studio 是"流程引擎 + 编排入口"，本身不实现撰写/校验/构建，
> 而是把任务路由到现有 apq-* 叶技能。本文件定义门禁时序与依赖，避免绕过。

## 全链路时序（硬门禁）

```
scaffold (本技能)
   ↓
write-report          撰写：逐章填充五篇骨架
   ↓ (结构/数据变更时)
report-iteration-steward   预检 + 内容放置评估 + 模块完整性断言
   ↓ (内容定稿后)
report-content-coherence  13 项内容自洽   🛑 必须 PASS
   ↓
report-verify     30 项格式校验    🛑 必须 PASS
   ↓
report-pdf-builder 或 report-deliver   构建/发版
   ├─ 通用行业报告：report-pdf-builder（单步构建）
   └─ 海事/APQ 品牌报告：report-deliver（preflight→coherence→verify→构建→推送 全流程）
   ↓ (可选)
report-desensitize    脱敏外发
product-data-pipeline     多源数据接入（数据密集型报告）
```

## 门禁铁律

| 门禁 | 规则 | 违反后果 |
|:--|:--|:--|
| coherence→verify 顺序 | 先内容 13 项，后格式 30 项 | verify 不通过=禁止构建 |
| 双 PASS 才构建 | 任一 FAIL 即阻断 | 强行构建=严重违规 |
| 海事报告走 deliver | 禁止直调 build 脚本 | 绕过门禁=违规 |
| 版本三统一 | 文件名=标题=`<title>` | 不一致=发版阻断 |

## 依赖清单（与 SKILL.md frontmatter 对齐）

| 技能 | 角色 | 是否必需 |
|:--|:--|:--|
| write-report | 撰写方法论 | 必需 |
| report-iteration-steward | 迭代预检/放置评估 | 必需（变更时） |
| report-content-coherence | 13 项内容自洽 | 必需（门禁） |
| report-verify | 30 项格式校验 | 必需（门禁） |
| report-pdf-builder | 单步 PDF 构建 | 必需（通用构建） |
| report-deliver | 发版流水线 | 必需（海事/APQ） |
| product-data-pipeline | 多源数据管道 | 可选（数据密集） |
| report-desensitize | 脱敏 | 可选（外发时） |

## 排错

| 症状 | 排查 |
|:--|:--|
| coherence 报错 TOC 不一致 | 删/改章节后先跑 coherence_check.py 修 TOC |
| verify 30 项不通过 | 看 FAIL 清单逐项修，禁全局正则替换编号 |
| 构建后 PDF<1MB | 缺页/图片，回查 scaffold 骨架完整性 |
| 门禁被跳过 | 检测未主动触发→立即重跑对应技能 |

## 🆕 生态契约（v2.1.0·2026-11-03 关联扫描补齐）

> 关系全图见 `references/ecosystem_map.md`（关系 SSOT）。本节只放**编排层必须执行**的部分。

### 上游 / 下游边界

| 方向 | 技能 | 契约 |
|:--|:--|:--|
| 上游 | `your project task router` (`route.py`) | 把用户话术路由到本技能；**不修改 route.py**，只重建 `skill_routes.json` 数据面 |
| 本层 | `industry-report-studio` | 只产产品锚定骨架 + 双层 profile 注入，不写正文、不做校验 |
| 下游（生产链） | `write-report` → `report-iteration-steward` → `report-content-coherence` → `report-verify` → `report-pdf-builder` / `report-deliver` | 硬门禁时序，见 §全链路时序 |
| 下游（数据/证据链） | `product-data-pipeline` · `critical-absorption-check` · `证据校验器` · `competitor-product-analysis` | 见 `data_validation.md` 五步 SOP |
| 语义同源（非调用） | `daily-report` · `product-data-pipeline` · `industry-intelligence-sourcebook` · `product-marketing-copy` / `platform-content-copy` · `fae-knowledge-base` | **共用产品/行业本体**，改动须交叉检查，禁止各建第二套行业注册表 |

### 注册表同步（改 SKILL.md 后必跑·阻断级）

```bash
# 1) 合规自检：须 P1=0（缺 task_type / layer 越白名单 / 触发词漂移会报 P1）
python /d/Workbuddy/Q博士/scripts/技能注册表同步器 --check \
    --scope user --skills-dir "__HOME__/$HOST_ROOT/skills"

# 2) 全量重建 4 个派生产物（🛑 派生产物禁手改）
python /d/Workbuddy/Q博士/scripts/技能注册表同步器 \
    --scope user --skills-dir "__HOME__/$HOST_ROOT/skills"
#   重建：your project rules file 技能段 / asset_registry.json / skill_routes.json / 分层表

# 3) 复跑 --audit 确认 P1 清零
```

> 🛑 `skill_routes.json` / `FILE_MANIFEST.md` / `asset_registry.json` 都是 **SSOT=SKILL.md frontmatter 的派生产物**。
> 手工改这些 json = 重建即覆盖 + 违反项目 MEMORY「派生产物禁手改」铁律。

### 与 daily-report 的去重约定

`daily-report` 描述自称「行业适配层按行业注册表选择信源、指标和分析维度，IPC/工控是首个适配包」，
与本技能「产品常量层 × 行业变量层」**同源但不同粒度**：

| | `daily-report` | `industry-report-studio` |
|:--|:--|:--|
| 时间粒度 | 日 / 周 / 月报 | 一次性深度研究报告 |
| 行业注册表用途 | 选信源 + 指标 + 分析维度 | 选应用点位 + 客户 + 认证 + 数据源 |
| 产品本体 | 复用 | **定义并持有**（`product_profiles/ipc.md`） |

约定：**行业注册表语义变更须双向对齐**；本技能不接管日报，日报不重写产品 profile。


## 🆕 报告技能族完整调用链（v1.1 · 2026-11-03 关联整改后）

> 🛑 全部经 **双向 `suggests` 软关联**（不是 `depends` 硬依赖）；任一技能缺失不阻断主链，只降级提示。
> 关联契约 SSOT 见 `references/skill_positioning_map.md` §七。

```
用户话术
  ↓ your project task router（词面路由）
industry-report-studio           产品锚定骨架 + 附录 A/P（Step 0）
  ↓ suggests
write-report                     P3 逐章撰写 + L1/L2 审稿 + Patch 修订（收敛回「写」）
  ├─report-iteration-steward    迭代预检 / Step 1.5 内容放置评估 / 版本三统一
  ├─product-data-pipeline           多源数据接入（8 大品类·型号命名 SSOT）
  ├─证据校验器   claim ↔ receipt 证据链
  ├─critical-absorption-check   外部情报五层吸收门禁
  ├─competitor-product-analysis 竞品规格 / 信源分级 / spec-cache
  └─industry-intelligence-sourcebook  机构级信源清单（知识型）
  ↓ 定稿
report-content-coherence            13 项内容自洽 🛑 PASS
  ↓
report-verify                30 项格式校验 🛑 PASS
  ↓
report-deliver（海事/APQ 强制）  preflight→coherence→verify→build→wecom-push
  ├─report-pdf-builder               单步构建（仅通用报告）
  └─report-desensitize            脱敏外发
  ↓
your project dashboard builder / daily-report（可选·不同粒度，非本链下游）
```

**规则（A类） 内容-格式分离**：coherence（内容）与 verify（格式）顺序不可颠倒，且互不越界。
**铁律**：海事/APQ 品牌报告禁止直调 build 脚本，必须走 `report-deliver` 全流程。

### 关联整改对门禁的影响

- `depends: []` 后，技能**不再因某个下游缺失而死锁**；软关联由 `suggests` 声明，运行时按可用性降级。
- 幽灵技能 `apq-format-verify` 已从 `write-report` 的 description 与依赖中清除，统一为 `report-verify`。
- `report-verify` 的 triggers 里保留 `apq-format-verify` 作为**旧名别名**（历史兼容，不是技能引用），不改。