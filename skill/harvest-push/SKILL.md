---
name: harvest-push
description: |
  业务空间→Q博士 回传通道 + 验证第三空间。业务空间用户说「回传给 Q博士」「回传」时，把「采纳反馈/可复用发现/复盘结果」**追加**回 Q博士 的**回传片层** `governance/data/harvest_state/<YYYY-MM-DD>.<回传者>.jsonl`（**append-only·SSOT**；聚合视图 `governance/data/harvest_state.json` **由 `scripts/harvest_shard_compact.py` 派生**·🛑 **不要直写聚合**）；说「验证第三空间」「验证 Q博士 能力」时，输出对比法提示词验证 Q博士 能力是否真的帮到业务决策。
  触发词：回传给 Q博士、回传、harvest、验证第三空间、验证 Q博士 能力。
circuit: ⑤自传播
space_scope: universal
reuse_depth: agnostic
scope_axis: governance
trust_level: auto
version: 1.2.0-ext
agent_created: true
layer: 枝·同步
usage_class: 治理类
task_type: 回传
triggers: 回传给Q博士、回传、验证第三空间
deprecated: false
updated_at: 2026-10-02
---

# 业务空间回传 Q博士（Harvest Push）
## 🆕 组织参数化声明（2026-11-11·按第一定律推导·非特化）

> `本质定位.md:194` 逐字：「**升级自己即升级所有空间**。对于**任意**广义空间 S…与**所有**愿接受空间构成永续增强回路。」
>
> ⇒ **本技能的「来源空间 S（反馈回流到「产生该认知的空间」）」是「任意空间」（由配置给），不是某个固定组织/系统。**

| 项 | 内容 |
|:--|:--|
| **参数化对象** | `来源空间 S（反馈回流到「产生该认知的空间」）` |
| **取值来源** | `business:<域>/<组织>/skills/harvest-push/harvest_targets.json` |
| **本体只留** | `references/harvest_targets.template.json`（模板·不含任何具体组织内容） |
| **未配置时** | fail-visible 报错（🛑 不静默回落我方取值） |

**为什么这样改（第一定律推导·非猜测）**：
第一定律 ③「反馈回流」＝使用结果回流到**源**。源可能是中枢、也可能是同级空间（企业对等协作）。⇒ 回传目标由配置给，不写死「回 Q博士」。

**判据（可复算）**：
```bash
python scripts/audit_distribute_external.py --dir ~/.dsh/skills/harvest-push
# 期望：NoInternalRefs P0=0（参数化后不含我方具体取值）
```

---

## 🛑 三载体分流（2026-09-12·断点根治）

> 业务空间回传 pattern 时，**必须三载体分流**（反模式+META+PTN 三路判定·非只触 META）：

| 回传内容 | 分流到 | 判定 |
|:--|:--|:--|
| 复发≥2 的负面教训 | 反模式门禁映射表 | 必须绑定可执行门禁 |
| 值得复制的正面洞察 | META（meta_patterns） | 为什么值得复制 |
| 怎么做对的操作解法 | PTN（patterns） | 可复用解法 |

**反模式「回传只落 meta_id 不触反模式/PTN」= 三载体分流断点**（2026-09-12 实测·沉淀层管家 记录「回传通道只触及 META」）。回传时先问三路：负面→反模式？正面→META？解法→PTN？



> 前置：本技能为**用户级**（`~/__HOST_ROOT__/skills/`），业务空间与 Q博士 空间共享。
> 定位：业务空间向 Q博士 主动回传「采纳反馈 / 可复用发现」的入口。业务空间侧只需知道「回传什么、怎么调脚本」；Q博士 侧如何消费、如何进化由 Q博士 自治处理，业务空间无需知晓。

## 触发判定

| 用户说 | 模式 |
|:--|:--|
| 「回传给 Q博士」「回传」 | 回传模式 |
| 「验证第三空间」「验证 Q博士 能力」 | 验证模式 |

## 回传模式

1. 收集回传内容（业务空间只填「原材料」，抽象提炼由 Q博士 侧做）：
   - `--source`：当前业务空间名（如「渠道管理」）
   - `--findings`：关键发现（现象 + 根因，用你自己的业务语言）
   - `--patterns`：可复用模式（可选，描述「你怎么解决的」）
   - `--actions`：建议操作（可选）
   - ❌ 不要填 `--meta`（META 级认知/规则编号）——抽象提炼由 Q博士 侧处理，业务空间只需描述「发生了什么、怎么解决的」
   - ❌ 不要用 Q博士 内部术语（如「铁律」「G/V/κ」「回路」）——回传的是业务事实，不是 Q博士 治理结论
2. 用绝对路径调用 Q博士 脚本（业务空间 cwd 不在 Q博士，必须绝对路径）：
   - 🛑 **`$QDR_ROOT` 解析（2026-09-21 实测补·原技能未定义此变量，使用者须自行找）**：
     - **B 机 = `<治理仓根>（按本机解析）`**（本机实测路径）
     - A 机 = `<QDR_ROOT>`
     - 跨机/换机时按 `scripts/business_space_harvest_push.py` 是否存在逐盘探测，勿硬编码。
     - 脚本入参靠 `governance/data/harvest_state.json`（与治理根同盘）。

```bash
"~/__HOST_ROOT__/binaries\python\versions\3.13.12\python.exe" "$QDR_ROOT/scripts/business_space_harvest_push.py" --source "渠道管理" --findings "方法X在场景Y帮到我" --patterns "修复前查存量"
```

🛑 **参数用法陷阱（v1.5·2026-09-20 实测）**：`--findings` / `--patterns` / `--actions` 是 `nargs='*'`（**不是 append**）。
- ❌ 错误写法：重复传同一参数（`--findings A --findings B --findings C`）→ argparse 只保留**最后一次**，A/B 静默丢失。
- ✅ 正确写法二选一：
  - **空格分隔一次给全**：`--findings "A" "B" "C"`（一次 `--findings` 带多个值）
  - **单串编号**：`--findings "①A ②B ③C"`（一条字符串内含编号，最稳，跨 shell 无歧义）
- 回传前**必做自检**：读回 `harvest_state.json` 末条，确认 `key_findings/reusable_patterns/action_items` 条数与预期一致；不一致即为本条陷阱，须重推。
- 重推会追加新条目（通道是 append-only）→ 在新条目开头标注「【完整版·取代 <时间> 的部分条目】」，勿试图删除旧条目。

3. 🆕 **验证回传（「验证第三空间」后·负反馈数据源·经验条目1508 方向3）**：如果本次回传来自「验证第三空间」的结果，**必须带 `--type validation` + `--outcome`**（方法级结构化判定）——否则负反馈丢失，注入机制无法适配：

```bash
"...business_space_harvest_push.py" --source "IPC" --type validation \
  --findings "方法1帮到我裁决真缺vs漏标" \
  --outcome '[{"method":"多语言竞品源交叉","outcome":"useful","scene":"研华DLT-V8312五源交叉"},{"method":"宪法架构师","outcome":"not_applicable","scene":"治理场景语义无关"}]'
```

   - 【有用】→ `outcome: useful`·【不适用】→ `outcome: not_applicable`（**照实记录**——负反馈是注入适配的输入·诚实比讨人喜欢重要）
   - 普通复盘/采纳反馈（非验证）仍走默认 `retrospective`·不带 outcome


3. 判定成功：输出 `entry_count` 递增且 `receipt_written: true` 即回传成功（🆕 v1.2 双写：harvest_state.json + absorption_receipt.jsonl·自动生成 `receipt_id`·回传**可反查**——Q博士 侧 evidence card 依赖此回执·若 `receipt_written: false` 需重试或报告）。注意：`entry_count` 是**累计总数**（含历史条目）——「本次回传新增条数」= 执行前后 entry_count 差值·勿把累计总数当本次新增量。
4. 自动采证（🆕 v1.3/v1.4）：回传含明确采纳陈述（帮到我/已修复/确认/实证等）时·自动生成 receiver evidence card **草稿**（`status=auto_pending`·机械识别·**不计入 V 值**）——由 Q博士 侧 AI 语义审查后转 `confirmed` 才计入（信任梯度 G0 机械→G1 语义·`business_space_harvest_push.py --confirm-rec REC-XXX`）——**业务空间无需操作**·Q博士 侧自治确认。

## 验证模式（验证第三空间）

输出对比法提示词（全文见 `references/verify-prompt.md`），让用户用真实业务问题验证 Q博士 能力是否真的帮到决策。

核心逻辑：**直觉判断 vs 方法判断** 对比 → 暴露方法论增量价值（答案无变化=方法空壳）→ 强制「有用/不适用」二选一 → 产出采纳反馈原文。

## 验证→回传闭环

验证产出的「采纳反馈」自动进入回传模式，把「方法 X 在场景 Y 帮到我」写回 Q博士。回传后的处理由 Q博士 侧自治完成，业务空间无需关心后续。

## 边界

- 只回传「采纳反馈/可复用发现」，不回传敏感业务数据。
- 回传是追加写入，不覆盖历史条目。
- 本技能不替代「全局修订」（Q博士 内部）与「全局同步」（已被 L1.5 消除）。

## 盲区与自审（v1.4 补·2026-09-08 技能自进化·真实判例入段）

- **盲区声明**：①写入成功（receipt_written=true）≠ 被消费——回传落盘但 Q博士 侧无采纳/吸收证据=只写不证消费（AutoSkill 反馈真值缺口）；连续回传无采纳证据时应把信任梯度（G0 auto_pending→G1 confirmed）延伸到消费层核验 ②验证模式负反馈（not_applicable）依赖用户诚实——用户报喜不报忧时注入适配失真的系统性风险 ③绝对路径硬编码跨盘符/换机失效（2026-09-21 v1.6 已补：正文 Step 2 给出 B/A 机 `$QDR_ROOT` + 逐盘探测法） ④**参数陷阱致静默丢内容**：重复传同一参数只保留最后一次（见上方🛑；2026-09-20 实测丢失 3/4 findings、5/6 patterns、2/3 actions）——回传后必须读回末条自检条数
- **自审触发**：连续 N 次回传无对应 evidence card confirmed 记录 → 审查消费链路（不只检查落盘）
- **自进化闭环**：回传通道真实使用发现问题 → 补本段/正文 → 版本升级 → skill_self_evolution_check 验证（v1.5 即由「参数陷阱致静默丢内容」实测触发；**v1.6 由「`$QDR_ROOT` 全篇未定义·使用者须自行寻径」实测触发**——2026-09-21 渠道管理空间首次按本技能回传时命中）

## 回传落点（🆕 2026-10-02·载体形态变更）

- **写**：**片层** `governance/data/harvest_state/<YYYY-MM-DD>.<回传者>.jsonl`（**单行一条·追加**；回传者取 `source_space`·**宿主无关·零机器绑定**）。
- **读**：**聚合视图** `governance/data/harvest_state.json`（**派生**·消费者不变）。
- 🛑 **不要直写聚合**（它会被 `scripts/harvest_shard_compact.py` 覆盖）；**不要整文件重写**（会静默回退他机条目）。
- **判据**：`python scripts/harvest_append_guard.py --json`（**只增不减**）／`python scripts/harvest_reflux_coverage_check.py --json`（**悬空引用＋日缺口**）。

> **🆕 2026-11-11**：登记/更新「反模式门禁映射表.md」（真相源）后，须跑 `python scripts/anti_pattern_registry_build.py --write` 重建 `drq/anti_patterns/index.json`，否则工作台看到旧内容（提交门会拦）。
