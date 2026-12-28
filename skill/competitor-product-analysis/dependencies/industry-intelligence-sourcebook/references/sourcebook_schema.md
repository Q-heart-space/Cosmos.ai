# Industry Intelligence Sourcebook - Schema Reference

This file defines the canonical data structure shared by all industry sourcebook JSON files. Every `{industry}_sourcebook.json` must follow this schema.

## Top-level Fields

| Field | Type | Required | Description |
|:--|:--|:--|:--|
| `industry` | string | yes | Industry identifier, lowercase (e.g., "ipc", "maritime") |
| `industry_zh` | string | yes | Industry name in Chinese |
| `version` | string | yes | Semantic version of this sourcebook |
| `last_updated` | string | yes | ISO date of last update |
| `source_pyramid` | object | yes | 4-layer source hierarchy (L1-L4) |
| `competitors` | object | yes | Competitor companies grouped by priority |
| `exhibition_calendar` | array | yes | Annual exhibition schedule |
| `search_whitelist` | object | yes | Domain whitelists for 3 search tracks |
| `query_templates` | object | yes | Search query templates |
| `cross_validation` | object | yes | Cross-validation rules and mappings |
| `scoring` | object | yes | 6-dimension scoring rubric |

## source_pyramid

```
{
  "L1": {
    "weight": 3,
    "description": "一手源：厂商官方/行业标准组织/政府机构",
    "entries": [
      {
        "id": "unique-id",
        "name_zh": "中文名",
        "name_en": "English Name",
        "type": "competitor | standards_org | government | exhibition",
        "tier": "global_top | regional_top | niche",    // only for competitors
      "domain": "example.com",
      "domains": ["example.com", "example.com.cn"],  // 🆕 all regional domains for search
      "homepage": "https://www.example.com",
        "core_expos": ["expo-id-1", "expo-id-2"],       // only for competitors
        "cross_verify_required": true | false
      }
    ]
  }
}
```

## competitors

```
{
  "primary": ["list of competitor ids that are direct APQ rivals"],
  "secondary": ["list of competitor ids for broader monitoring"],
  "watch": ["list of competitor ids as emerging/new entrants"],
  "expo_trackers": {
    "advantech": {
      "verified_expos": ["embedded-world", "computex"],
      "excluded_expos": {"hannover-messe": "偏整线方案，IPC新品少", "automate": "与COMPUTEX重复"}
    }
  }
}
```

## exhibition_calendar

```
[
  {
    "id": "embedded-world",
    "name": "embedded world",
    "name_zh": "德国嵌入式工业展",
    "location": "Nuremberg, Germany",
    "month": 3,
    "priority": "P0 | P1",
    "region": "DE | CN | US",
    "domain": "embedded-world.de",
    "competitor_participation": ["advantech", "nodka", "jwi"],
    "reverse_scan_value": "IPC厂商年度新品发布主场"
  }
]
```

## search_whitelist

```
{
  "news_domestic": [list of trusted domestic domains for Chinese news search],
  "news_international": [list of trusted international domains for English news search],
  "competitor": [list of competitor official domains for competitor intelligence search]
}
```

## query_templates

```
{
  "news_cn": {
    "query": "template with {year} {month} placeholders",
    "keyword_groups": ["group1", "group2"]
  },
  "news_intl": { "query": "...", "keyword_groups": [...] },
  "competitor_scan": { "query": "...", "keyword_groups": [...] },
  "expo_season": {
    "embedded-world": "template for embedded world season",
    "hannover-messe": "...",
    "ciif": "..."
  }
}
```

## cross_validation

```
{
  "min_independent_sources": 2,
  "verification_levels": {
    "confirmed": { "icon": "✅", "description": "≥2 independent domains" },
    "single_l1": { "icon": "⚠️", "description": "Only L1 source" },
    "single_l2_l3": { "icon": "🔍", "description": "Single L2/L3 source" },
    "unverifiable": { "icon": "❌", "description": "L4 only, no other source" }
  },
  "cn_to_intl_mapping": {
    "中文厂商/术语": "English equivalent for cross-search"
  },
  "intl_to_cn_mapping": {
    "English term": "中文对应"
  }
}
```

## scoring

```
{
  "dimensions": [
    {
      "name": "timeliness",
      "name_zh": "时效性",
      "weight": 2,
      "rubric": [
        {"score": 10, "condition": "当天"},
        {"score": 9, "condition": "1天前"},
        {"score": 7, "condition": "3天前"},
        {"score": 5, "condition": "5天前"},
        {"score": 3, "condition": "≥7天"}
      ]
    }
  ],
  "max_score": 94,
  "threshold": 45,
  "cross_verify_bonus": 2
}
```

## P0 Verification Fields (v1.1.0 · 2026-07-02)

Added to every L1/L2 source entry per professional market intelligence review:

### verification
```json
{
  "verification": {
    "last_verified": "2026-07-02",
    "verified_by": "manual | auto",
    "status": "active | suspicious | deprecated",
    "credentials": ["ICP备案号", "官方认证账号"],
    "notes": "P0 upgrade 2026-07-02"
  }
}
```
Tracks source credibility: when last checked, by whom, and current trust status.

### parent_entity
```json
"parent_entity": "AspenCore"
```
Actual controlling entity. E.g. EE Times + EE Times China both belong to AspenCore → not independent. Used to prevent counting sibling domains as separate sources.

### content_type
```json
"content_type": "official_announcement"
```
Enum: `official_announcement | product_page | investor_relation | standards_document | policy_document | independent_reporting | consulting_report | press_aggregation | general_media | exhibition_listing | social_media`

Drives noise filtering and differentiates press releases from independent journalism.

### aliases
```json
"aliases": ["ADLINK Technology", "凌华科技"]
```
Name variants for entity resolution and cross-language search.

### ttl
```json
{
  "ttl": {
    "valid_until": "permanent",
    "update_frequency": "daily"
  }
}
```
Per-source collection cadence. Frequency: daily (L1 competitors), weekly (standards/media), event_driven (exhibitions).

### compliance
```json
{
  "compliance": {
    "allow_scrape": true,
    "api_available": false,
    "rate_limit": "10/min",
    "robots_txt_compliant": true,
    "data_retention_days": 90,
    "requires_auth": false,
    "jurisdiction": "DE"
  }
}
```
Legal/operational boundary for data collection from this source.

## Programmatic Validation

The canonical JSON Schema for programmatic validation is at `references/sourcebook.schema.json` (proper JSON Schema Draft 2020-12 format). Run validation with:

```bash
python validate_sourcebooks.py
```

## 收录理由字段（v1.1 · 2026-11-24）

对抗式审计 P1：「列了 67 个源，但没有一处写清**为什么是这些**；换人维护只能照抄，无法判断某源该不该删、该不该加。」

### source_tier.inclusion_rationale（必填 · string · ≥20 字）
该**层**为何被收录——这一层整体提供哪些别的层无法提供的采信等级。权重不是装饰，理由必须写清。

### source_entry.unique_coverage / redundant_with（二选一必填 · anyOf）
| 字段 | 语义 | 何时用 |
|:--|:--|:--|
| `unique_coverage` | 这个源提供别的源**拿不到**什么（≥8 字；写事实：原始公告/标准文本/某区域视角，不写形容词） | 不可替代 |
| `redundant_with` | 可被另一条目替代但保留作备份，值为**对方 id** | 承认冗余 |

🛑 **不要求每条都写「独特价值」**：很多源本来就是冗余备份，强迫写独特价值只会产出假话。
🛑 `redundant_with` 必须是本文件内**真实存在**的 id，且语义上确属同集团/同内容/仅域名不同——**按 `parent_entity` 相同就判冗余是错的**（例：EtherCAT 协会的 parent_entity 挂在 Beckhoff Automation，但它与倍福官网并不互为替代；该错误在 ai_agent 的 `mhs` 上实际发生过一次，已纠正）。

### competitors.local_domestic 形态（易错点）
`primary` / `secondary` / `watch` = **id 索引**（字符串数组）；`local_domestic` = **内联档案**（对象数组，至少含 `id` / `name_zh`）。
往 `local_domestic` 里填 id 字符串会在此处失败；要引用已有条目请把 id 放进 `primary` 等索引键。

### 码表（v1.1.1 补齐）
- `tier`：`global_top | regional_top | niche | primary | secondary | watch | official_media | vertical_media`
- `content_type`：原 11 值外补 `analysis_opinion`
- `verification.verified_by`：`manual | auto | web-primary-source-search | manual+local-evidence`

### 披露字段
`_rationale_policy` + `rationale_curated`：说明当前有多少处是人工业务判断、哪些条目已改写。🛑 全部改写完成后才删。

判据：`python validate_sourcebooks.py --contract v1.1 --require-schema` 必须 **exit 0**（缺 jsonschema 时 exit 3，🛑 不得降级冒充通过）。

## 层级权重（跨行业约定 · v1.2）

| 层 | 权重 | 含义 |
|:--|:--|:--|
| L1 | 3 | 一手源（厂商官方/标准组织/政府） |
| L2 | 2.5 | 准官方（协会/展会/技术联盟） |
| L3 | 2 | 可信二手（行业垂直媒体） |
| L4 | 1 | 补充参考（泛科技/门户/聚合） |

🛑 三本书必须**同一套权重**——不同行业的"采信等级"是同一件事，不是行业变量。
🛑 改权重须**独立裁决**（不在数据回填/文案修订范围）；`references/sourcebook_contract_selftest.py`
的 ⓪ 判据会每轮复算，漂移即红。
判例（2026-11-24）：`ai_agent_sourcebook.json` 长期为 3/2/1/0（L4 权重 0 = 收录但永不参与取舍），
因当时**没有任何判据比对权重** ⇒ 漂移无人发现。补齐判据后一并校正为 3/2.5/2/1。