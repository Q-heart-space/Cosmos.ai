---
name: report-desensitize
description: |
  报告脱敏通用技能——将内部完整版报告转化为对外分享的脱敏版。
  触发词：脱敏、去敏、对外版、外部版、分享版、clean version。
  支持任意报告类型，自动识别敏感内容并分级脱敏。
space_scope: universal
reuse_depth: agnostic
scope_axis: business
usage_class: 业务类
trust_level: auto
version: 1.0.0-ext
agent_created: true
depends: []
suggests:
  - report-deliver
  - industry-report-studio
triggers:
  - 脱敏
  - 去敏
  - 对外版
  - 外部版
  - 分享版
  - clean version
contract: "@contract:skill scripts:scan_sensitive.py"
circuit: ⑦自审
deprecated: false
updated_at: 2026-08-13
---

circuit: ⑦自审

# 报告脱敏

> 保留战略结论，清除内部数据。详见 `references/sensitive-rules.md`

## 触发词

脱敏 / 去敏 / 对外版 / 外部版 / 分享版 / clean version / 可对外 / 脱敏处理

## 分级速查

| 级别 | 处理 | 典型项 |
|:--|:--|:--|
| 🔴 P0 | 必须删除 | 内部财务数据、ERP产线数字、博弈底牌、版本记录、内部客户名 |
| 🟡 P1 | 必须脱敏 | 供板价/成本、薪资/人数、客户精确数 → 替换为定性描述 |
| 🟢 P2 | 需要软化 | 博弈措辞→商务表述、负面评价→中性评价 |
| ⚪ P3 | 需要标注 | 需确认的数据 → 加 `⚠️【需XX确认】` |

## 执行流程

```
0. 预扫描 → python references/scan_sensitive.py 报告.md → 贴输出
1. 确定目标 → 给谁看？对方知道什么？
2. P0删除 → P1脱敏 → P2软化 → P3标注
3. 结构调整 → 删节重编号 → 修交叉引用 → 更新标题
4. 输出验证 → coherence(13项) + verify(30项) 均PASS
5. 构建 → build_html + build_pdf（一次完成，禁止反复重建）
```

## 典型删除项

执行摘要、引言背景分析、版本修订记录、▓层注释、结论、附录A/B、参考文献

## 典型保留项

市场分析、竞品对比、产品定位框架、合作模式蓝图

## 禁止行为

| ❌ | ✅ |
|:--|:--|
| 只脱敏数字不软化措辞 | 博弈语言同样致命 |
| 脱敏后不做交叉引用修复 | 断链引用会被发现 |
| 封面标注"脱敏版" | 只标"内部讨论稿" |
| 脱敏不彻底多次返工 | P0/P1/P2一次扫描到位 |
## 🛑 
## 盲区与自审（反模式#45）

- 盲区声明：脱敏靠规则匹配(关键词/正则)，语义敏感但无关键词的信息漏检；过度脱敏致内容失真
- 自审：report-desensitize 的方法边界若在实战中失效，登记反模式门禁映射表 + 更新本段落