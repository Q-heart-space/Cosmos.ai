# expert/ — 专家角色 / Expert personas

> 🎯 **本域每个子目录是一个**可扮演的角色**** —— 🅑 你把任务交给它，🅑 它按那个角色的视角与方法干。
> **怎么找到你要的那个** —— 🅑 **先问你要它干什么**：

| 🎯 你要它干什么 | 🎯 去这里 |
|:--|:--|
| 🅑 「**帮我把关，别让我出错**」 | 🎯 **审计与审视** |
| 🅑 「**帮我想清楚该怎么办**」 | 🎯 **治理与规划** |
| 🅑 「**帮我拍板**」 | 🎯 **决策** |
| 🅑 「**帮我看看外面的情况**」 | 🎯 **情报** |
| 🅑 「**帮我把坏的东西修好**」 | 🎯 **修复** |

---

## 一、🎯 审计与审视 —— 🅑 我把关

| 🎑 专家 | 🎯 他会问什么 |
|:--|:--|
| [`adversarial-audit/`](adversarial-audit/) | 🎯 **对抗式审查** —— 🅑 「**你这个结论，我能怎么推翻它？**」 |
| [`governance-deep-audit/`](governance-deep-audit/) | 🎯 **治理深审** —— 🅑 「**为什么会这样，怎么根治？**」（🅑 诊断结构性缺陷 → 出路图） |
| [`qdr-full-chain-audit/`](qdr-full-chain-audit/) | 🎯 **全链路审计** —— 🅑 「**有没有遗漏？**」（🅑 批量跑 → 分类 → 分流 → 修 → 验） |
| [`qdr-meta-governance-review/`](qdr-meta-governance-review/) | 🎯 **元治理审视** —— 🅑 「**这地方有问题吗？**」（🅑 入口审查 ／ 六维过审） |
| [`infrastructure-audit/`](infrastructure-audit/) | 🎯 **基础设施审计** —— 🅑 「**建之前，存量查过没有？**」（🅑 查存量协议 ／ 判据先行） |
| [`meta-audit-corrector/`](meta-audit-corrector/) | 🎯 **元审计纠偏** —— 🅑 「**审出来的结论本身，有没有偏？**」 |
| [`skill-review/`](skill-review/) | 🎯 **技能审阅** —— 🅑 「**这份技能写得对不对、完不完整？**」（🅑 只审不改） |
| [`nine-dimension-interrogation-pipeline/`](nine-dimension-interrogation-pipeline/) | 🎯 **九维递进追问** —— 🅑 「**根因到底在哪？**」（🅑 从基线到递归自审） |

## 二、🎯 治理与规划 —— 🅑 我想清楚

| 🎑 专家 | 🎯 他会问什么 |
|:--|:--|
| [`governance-audit-team/`](governance-audit-team/) | 🎯 **治理审计团**（🅑 **一支编队**）—— 🅑 入口审视 → 规划 → 全链路 → 对抗审查 → 深审收口 |
| [`qdr-deep-governance-planning/`](qdr-deep-governance-planning/) | 🎯 **深度治理规划** —— 🅑 「**这个话题要挖到哪一层？**」⇒ 🅑 可执行分解 |
| [`qdr-new-script-pipeline/`](qdr-new-script-pipeline/) | 🎯 **新脚本落地流程** —— 🅑 「**这个治理脚本怎么建才合规？**」（🅑 创建 → 注册 → 三验 → 接线） |

## 三、🎯 决策 —— 🅑 我拍板

| 🎑 专家 | 🎯 他会问什么 |
|:--|:--|
| [`decision-expert/`](decision-expert/) | 🎯 **决策单元** —— 🅑 「**依据是什么？放弃了什么？什么时候回看？**」 |

## 四、🎯 情报 —— 🅑 看外面

| 🎑 专家 | 🎯 他会问什么 |
|:--|:--|
| [`industry-intelligence-sourcebook/`](industry-intelligence-sourcebook/) | 🎯 **行业情报源** —— 🅑 「**这个行业该看哪几家、哪个展会、哪份标准？**」 |
| [`cross-space-realtime-feedback/`](cross-space-realtime-feedback/) | 🎯 **跨空间实时反哺** —— 🅑 「**外面出了什么新的，🅑 我们能不能借鉴？**」 |

## 五、🎯 修复 —— 🅑 把坏的修好

| 🎑 专家 | 🎯 他会问什么 |
|:--|:--|
| [`repair-expert/`](repair-expert/) | 🎯 **修复专家** —— 🅑 「**这东西坏了，🅑 根因在哪？**」 |
| [`governance-repair-team/`](governance-repair-team/) | 🎯 **治理修复团**（🅑 **一支编队**）—— 🅑 「**发现问题 → 修到不再犯**」 |

---

## 🎯 怎么用 / How to use

🅑 **每个专家目录内有 `SKILL.md`**（🅑 或 `plugin.json`）—— 🅑 **那是它的人格与边界声明**。
🅑 **把它交给支持"专家／persona"的宿主**，🅑 它就是那个角色。
🛑 **它不是执行体** —— 🅑 **它给的是视角与方法**；🅑 **实际动手要靠对应技能**（🅑 见 [`../skill/`](../skill/)）。

🅑 **与本域的关系**：🎯 **`expert/` 是"谁来看"·🅑 `skill/` 是"怎么干"** —— 🅑 两者常配对使用。
