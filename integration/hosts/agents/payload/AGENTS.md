# Q博士 能力面（本文件由治理侧**派生生成**·🛑 指针式·勿手改）

> 这是公开包的入口快照；实际能力以安装后的 Q博士 MCP/桥接件和当期授权为准。

## 可用专家（10）

| 专家 | 说明 | 入口 |
|:--|:--|:--|
| **对抗式审查专家** | Adversarial audit expert: attacks conclusions produced by multi-agent runs, finds falsifiable counterexamples, and drives recursive closed-loop repair. | `adversarial-audit` |
| **跨空间实时反哺专家** | Q博士 跨空间实时反哺技能——**以「竞品分析」为核心角度**，向外实时监测 GitHub 趋势 Agent 项目 / Karpathy 仓库 / arXiv / WorkBuddy·Kimi·Claude·Codex 产品发布等外部公共空间，向内对 Q博士 自身对话 JSONL / analysis/*.md 做自反 | `cross-space-realtime-feedback` |
| **决策专家** | 决策专家（决策单元治理形态）——把「重大决策」从口头判断变成**可复算的决策资产**：按宪法自陈的三元组（决策依据＋替代方案评估＋验收标准）× 证据链 × 带宽匹配 × 授权链 × 收据链产出六件套，用**决策六问 ＋ A/B 回归**判合格、用**回测通道**扫存量裁决件、用决策OS三维矩阵定层级（T0–T5）。触发 | `decision-expert` |
| **治理审计团** | ExpertTeam of five registered governance experts with an explicit handoff chain; produces facts, divergences and options only — execution belongs to the orchest | `governance-audit-team` |
| **治理深审专家** | "Q博士 治理深审——诊断治理体系的结构性缺陷（如跨空间声明空/技能无法路由/master orchestrator 链路过长），输出根因→工程化落地路线图。与 qdr-meta-governance-review（入口审查）互补：入口审查回答「哪里有问题」，深审回答「为什么会这样+怎么修复」。 能力边界：诊断依赖关键 | `governance-deep-audit` |
| **行业情报分析师** | 行业情报源手册（知识型技能·无用户触发词·供自动化任务和跨项目复用）——提供经验证的竞品公司/展会/标准组织/官渠/媒体分层清单。支持IPC、海事、AI智能体等行业。 | `industry-intelligence-sourcebook` |
| **深度治理规划专家** | Deep governance planning expert: derives governance plans from first principles and decomposes them into executable steps. | `qdr-deep-governance-planning` |
| **全链路审计专家** | Full-chain audit expert: batch-runs checker groups across a workspace, classifies findings and drives global revision to closure. | `qdr-full-chain-audit` |
| **元治理审视专家** | Meta-governance review expert: the entry gate of the Q-Bot decision OS, reviewing major decisions across the six dimensions of the decision OS. | `qdr-meta-governance-review` |
| **修复专家** | RSI stewardship expert: continuously monitors fix-experience solidification via the three-carrier readiness criterion, judges each incremental fix, and backflow | `repair-expert` |

## 使用

1. 由宿主按 `AGENTS.md` 自动加载；或把本文件置于宿主配置根。
2. 能力调用需由使用者配置 Q博士 MCP 或桥接件；本文件仅提供专家入口名。
3. 本文件由公开宿主包构建流程派生；升级时使用新版公开包，勿手改。
