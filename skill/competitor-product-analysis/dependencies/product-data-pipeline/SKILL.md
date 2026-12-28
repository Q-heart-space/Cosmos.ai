---
name: product-data-pipeline
version: 2.3.0-ext
depends: []
suggests:
  - write-report
  - industry-report-studio
  - competitor-product-analysis
  - 证据校验器
  - erp-after-sales-dashboard
  - weiling-query
triggers:
  - 数据清洗
  - 品类归类
  - 品类归并
  - ERP数据处理
  - 渠道过滤
  - 售后分析
contract: "@contract:skill scripts:validate_v3.py,pull_wl_full_companies.py"
circuit: ④知识
description: >
  产品数据清洗与品类归类通用流水线（**规则由组织配置提供**·🆕 2026-11-09 组织参数化）。
  🛑 品类规则源＝`business:<域>/<组织>/skills/product-data-pipeline/category_mapping.md`（本体只留 template）。
  将 ERP/简道云/卫瓴 等多系统数据按分析主体名单过滤，
  按 material_lookup 获取型号 → classify_product 归类为7大品类，输出年度趋势 JSON。
  🆕 v2.3.0：发现FCAUSEOFFAILUREREMARKS(故障原因.备注·99%填充率)为最佳故障数据源；
  新增K3字段审计方法论(P0:HTML提取→P1:元数据→P2:推测→P3:API探测)；
  定制品新增军工TPC(TPC6000/RTPC系列)；PANEL2000→工业显示器。
  已有：智能型号截断、品类归并映射、组件→整机反推、52字段完整清单。
  ⚠️ 品类归类、型号命名、截断规则、故障填坑规则、字段审计均以此技能为唯一权威来源。
  触发词：数据清洗、品类归类、品类归并、ERP数据处理、渠道过滤、售后分析、
  产品分类、命名规则、型号截断、配置码剔除、组件反推、型号归一化、
  故障现象填坑、故障类别映射、误判排除、字段审计、K3字段提取。
agent_created: true
space_scope: desensitize
reuse_depth: org-bound
scope_axis: business
usage_class: 业务类
trust_level: auto
deprecated: false
updated_at: 2026-08-13
---

# 产品数据流水线

> 🆕 **2026-11-09 组织参数化声明**：本文正文**示例**中的产品型号/产品线代号（`APQ-T05`/`APQ-HIK`/`ABOX`/`APQJ` 等）
> **均来自原组织**，仅作**格式示例**，不代表本技能默认行为。
> **真实品类规则由组织配置提供**：`business:<域>/<组织>/skills/product-data-pipeline/category_mapping.md`。
> 🛑 无组织配置时 `classify_product()` 回落内置逻辑；对**非原组织**型号会归「未分类」——那是**未判定**，不是「无此品类」。
> 🅑 `apq_pipeline` 是 **Python 包名**（import 名·与技能目录名正交）；`APQ_WAREHOUSE` 是**历史 env 名**（代码级）——两者不随改名。


> 📄 **共享规则**：`@erp-after-sales-dashboard/references/shared_rules.md`（本地优先、拉取策略、增量安全、跨系统匹配）
> 📦 **代码层**：`apq_pipeline/__init__.py` — 所有函数可通过 `from apq_pipeline import ...` 复用
> 📂 **仓库根**：纯品类归类可脱离数据仓库运行；`load_channel_list()`／`DataRegistry()` 访问数据前需将 `QDR_DATA_DIR`、`APQ_WAREHOUSE` 或 `CHANNEL_WAREHOUSE` 指向已存在目录，或显式传 `warehouse`。未找到目录会报错，不创建旧机器的默认路径。正负控见 `tests/test_warehouse_resolution.py`。
> 📖 **命名规则手册**：**`business:<域>/<组织>/skills/product-data-pipeline/category_mapping.md`**（🆕 2026-11-09 组织参数化；本体只留 `references/category_mapping.template.md` 模板） — 7 套编码体系完整文档（含 v2.0 行业产品/定制品新增）
> 📋 **规则定义集**：`references/v2_rules.md` — CATEGORY_REMAP / KEEP_SEGS / 单品映射完整定义
> 🔧 **售后故障模块**：`references/module_aftersales.md` — FCAUSEOFFAILUREREMARKS(99%填充率)优先、52字段清单、字段审计方法论、根因复盘
>
> 🛑🛑 **v2.3.0 变更（2026-09-29·跨空间修复）**：**删除 `COMPANY_ALIAS` 中一条跨法人主体合并**
> （『无锡心之力自动化有限公司』→『无锡通云泰自动化有限公司』）。两者**统一社会信用代码不同**
> （`91320206MADE0LYA9R` vs `91320206MA1NQQE95J`）⇒ 是两家独立公司；渠道政策与签约看的是
> **抬头主体**，不同抬头即不同公司。该合并导致归一化键碰撞 ⇒ 下游「精确名优先」消解时
> **整家渠道数据被静默丢弃**（渠道管理空间实测 CH-0102 的 22 行外汇消失）。
> 现立**准入规则**：别名只允许「同一法人主体的不同写法」，且须附**相同 USCC** 佐证；
> **不同 USCC 一律禁止合并**。守护测试：`tests/test_normalize_company.py`（5 项·无 pytest 也可直跑）。

## 触发条件

| 用户说 | 触发 |
|:--|:--|
| "数据清洗" / "品类归类" / "品类归并" / "过滤129渠道" | 名单过滤 + 品类归类 + 品类归并 |
| "产品分类" / "这是什么品类" | `classify_product()` |
| "型号系列" / "提取系列" | `extract_series()` |
| "型号截断" / "剔除配置码" / "型号太长" / "截断型号" | `smart_truncate_model_name()` → 智能BOM配置码检测 |
| "型号归一化" / "统一型号名称" | `normalize_model_name()` → 完整归一化管线 |
| "组件反推" / "这个组件是什么整机" / "子件属于哪个产品" | `component_to_product()` |
| "加载渠道名单" | `load_channel_list()` |
| "ERP趋势分析" | 趋势计算 → JSON |
| "含税校准" / "金额口径" / "FAllAmount含税吗" | `verify_tax_calibration()` |
| "故障现象填坑" / "故障现象补充" / "现象为空" / "工控机异常" | `fill_fault_phenomenon()` → 三路径填坑 |
| "故障类别映射" / "类别→现象" / "误判排除" | `FAULT_CATEGORY_TO_PHENOMENON` 映射表查询 |
| "故障分析" / "售后故障" / "故障数据清洗" | `@references/module_aftersales.md`（完整规则） |

## 核心函数（代码层）

```python
from apq_pipeline import (
    classify_product, extract_series, load_channel_list, DataRegistry,
    normalize_model_name, smart_truncate_model_name, fix_model_typo,
    normalize_company, normalize_brackets, get_weiling_credit_code,
    apply_category_remap, component_to_product,
    fill_fault_phenomenon, FAULT_CATEGORY_TO_PHENOMENON,  # 🆕 故障填坑
)

# 品类归类
classify_product("<型号>")     # → ('<品类>', '<系列>', '<型号>')
classify_product("AK7170C6")          # → ('行业产品', 'AK7170C6', 'AK7170C6')

# 系列提取
extract_series("IPC400-Q170")         # → 'IPC400'

# 型号智能截断（BOM配置码识别）
smart_truncate_model_name("P17RF-700-DAAA3D8D-NNAAAAND-AA")  # → 'P17RF-700'
smart_truncate_model_name("E7L-4G8NJAA-AADDAANN")             # → 'E7L'
smart_truncate_model_name("PL215CQ-E7S-EM-Q170/C236-B-BDWBEAAHW")  # → 'PL215CQ-E7S-EM-Q170/C236'

# 型号归一化（等同 smart_truncate + 补连字符 + 去品类前缀）
normalize_model_name("P17RF700")       # → 'P17RF-700'

# 数据质量修正
fix_model_typo("M15.6R")              # → 'M156R'

# 品类归并
apply_category_remap("模块化工控机")    # → '嵌入式工控机'

# AK 后缀处理
strip_ak_suffix("AK5-CNTJAAGSH")     # → 'AK5'

# 组件→整机反推
component_to_product("M-MK-N21C78")   # → ('壁挂式工控机', 'IPC330D-H81L5')

# 渠道名单
channels = load_channel_list()         # → [{name, tier, contact, ...}]

# 金额含税转换
to_tax_included(10000, 'outstock_amount')  # → 11300.00

# 含税口径校准
verify_tax_calibration(so_df, os_df)   # → {verdict: '已含税', ...}

# 🆕 故障现象填坑（三路径：类别映射 → 修复措施 → SN交叉）
fill_fault_phenomenon(df)              # 返回填坑后的 DataFrame
FAULT_CATEGORY_TO_PHENOMENON['硬件故障-主板']  # → ('不开机', 'high')
```

## 品类归类决策规则

> 🛑 `classify_product()` 在 `apq_pipeline/__init__.py` 中实现，以下仅列决策顺序。

### 7大品类优先级（严格按序·v2.0）

1. **配件检测（P0）** — 存储/音频/通信/电源 → 必须在显示器/一体机匹配前
2. **定制品** — D+数字 / DBOX-Q170X / Z7-Q170 / 3D-slam / SPMH / SLAM / 客户尾缀定制（-ZYHY/-NM/-MSM/-HLX/-CDRC）
3. **4U上架式工控机** — IPC400 / IPC350 / 4U（词边界）
4. **2U上架式工控机** — IPC200
5. **壁挂式工控机** — IPC330/340/370
6. **工业一体机** — P前缀（含PK/PL/PH/PG/PM/PC/P+数字+RF/RQ） / GPC / TPC7000 / Fanless PanelPC / 电容/触摸
7. **行业产品** — AK全系列 / E7-pro/E7-plus / TMV/TAC/TPP/TER/TMS/STP / 机器人控制器
8. **工业显示器** — L/G/H/K/M+数字（无P无D） / PANEL2000 / ICD/ITD / 面板厂商
9. **嵌入式工控机** — `<组织产品线前缀>`（🆕 已迁至 category_mapping.md）
10. **主板类** — `<组织主板品牌/芯片组>`（🆕 已迁至 category_mapping.md）
11. **其他** — 以上均不匹配 → 人工判定

### 关键区分（v2.0 更新）

- AK全系列（AK4/AK5/AK6/AK7 等）→ 行业产品（AK弹匣式控制器，独立7段编码）, 非嵌入式工控机
- TAC/TER/TMV/TMS/TPP 系列 → 行业产品（多客户标准品）
- ⚠️ TPC6000/RTPC7000/RTPC8000 → 定制品(军工TPC)（成都天奥单客户项目定制，非标准品）；TPC7000 → 工业一体机（多客户工业平板）
- CMC 海事/船舶系列 → **定制品**（项目定制，非标准品）
- D215CQ-WWT 医疗显示器 → **定制品**（单客户定制）
- E7/E5/E6（裸编号）→ 嵌入式工控机；E7-pro/E7-plus → 行业产品
- **IPC370** → 壁挂式工控机（非4U上架式）
- P前缀 → 工业一体机（含 PK/PL/PH/PG/PM/PC 和 **P17RF/P15RF/P10RF/P151RQ** 等 P+数字+RF/RQ 系列）
- L/G/H/K/M+数字（无P无D）→ 工业显示器（注意客户尾缀优先于显示器判定）
- D系列 定制品（D125CQ/D08R/D17RF/D215CL/D24CQ/D27CQ/D101CQ/DBOX/DSTP/PWD等）+ 客户尾缀识别（-ZYHY/-NM/-MSM/-HLX/-CDRC/-JP-X86/-8RS485）
- APQ-HIK → 嵌入式工控机（E5S/E6/E7S平台, 海康定制）, 非独立品类
- CMC-ICPU/示教器/**SPMH**/**SLAM**/3D-slam/DBOX-Q170X/CPP系列(博世力士乐)/P-XZK(客户定制)/CMC-DU(海事船舶) 等特种行业代号 → 定制品
- TPC7000系列 平板 → 工业一体机
- TMS/TYY/TMV/TAC/TPP/TER/STP → 行业产品
- E6E/E5E 等 → 嵌入式工控机（E6系列变种）
- 配件优先：MSATA/SSD/DDR/M.2 → 外设/配件(存储)；ATX电源/适配器 → 外设/配件(电源)；网卡/显卡 → 外设/配件(通信)；主板套件 → **外设/配件(主板)**
- **「模块化工控机」不存在** → 统一归入嵌入式工控机
- 🛑 **4U必须词边界** `\b4U\b`：防止 P17RF-E7S-DAAA**4U**8N 被误判为4U上架式
- 🛑 **P前缀优先于4U**：P17RF/P15RF开头→工业一体机, 不被4U误判
- 🛑 **型号格式规范化**：P17RF700 → P17RF-700（自动补连字符）
- 🛑 **物料名回落段**：'平板'→工业一体机 / '控制器'→行业产品 / '主板'→配件(主板)
- 🛑 **组件→整机反推优先**：物料名含"控制器/主板/面板"→必须反查BOM或维修记录确定整机类型

## 型号穿透策略（反查到整机）

🛑 **禁止将组件当整机型号输出**。售后维修中更换的主板/内存/SSD/面板，必须反查到所属整机。

### 三级穿透优先级

| 优先级 | 来源 | 覆盖率 | 示例 |
|:--|:--|:--|:--|
| **P0** | `bd_material_map` (物料编码→[品类, 规格型号]) | ~14% | `225293 → 工业一体机: P156CQ-E5-...` |
| **P1** | `material_names.json` (物料编码→"品类 型号") | **100%** | `1469698 → 工业一体机 P15RF-E5` |
| **P2** | `F_yuio_Text1` 型号字段 | ~6% | 兜底 |
| **P3** | 仅品类 | 处理剩余 | 无型号，仅标注品类 |

### MN值解析规则

`material_names.json` 值格式为 `"品类前缀 型号"`，需分离后分别处理：
- `"工业一体机 P15RF-E5"` → category="工业一体机", model="P15RF-E5"
- `"主板 APQJ-Q170"` → 组件→父件→整机型号（BOM穿透）, 不直接输出"主板"

### 品类归一化（输出时必须执行·v2.0）

> 🛑 **见上方「品类归并映射」章节**，包含了 `CATEGORY_REMAP` 和 `SINGLE_PRODUCT_REMAP` 完整映射表。最终仅输出 **7大品类**：工业一体机、嵌入式工控机、工业显示器、4U上架式工控机、壁挂式工控机、行业产品、定制品。所有子类/非标准名必须在此归一化。

### 故障现象合并（输出时必须执行，在品类归类/型号分类**之前**）

> 🛑 必须用**关键词子串匹配**，不能只做精确匹配。售后维修故障现象字段含长句（如"死机，进行主板更换重工"、"无法开机，需更换电源"），精确匹配 `replace()` 会漏掉含标点/附加描述的记录。

```python
# 关键词子串匹配（按优先级排序，避免重叠冲突）
FAULT_KEYWORDS = [
    ('触摸失灵', '触摸异常'), ('触摸无反应', '触摸异常'),
    ('触摸不准', '触摸异常'), ('触摸偏移', '触摸异常'),
    ('花屏', '显示异常'), ('白屏', '显示异常'),
    ('黑屏', '显示异常'), ('无显示', '显示异常'),
    ('蓝屏', '蓝屏/死机'), ('死机', '蓝屏/死机'),
    ('无法开机', '不开机'), ('不能开机', '不开机'),
    ('开不了机', '不开机'), ('启动不了', '不开机'),
    ('不能启动', '不开机'),
    ('无法联网', '网络异常'), ('网口不通', '网络异常'),
    ('无法识别', '设备识别异常'),
]

def merge_fault_phenomenon(s):
    s = str(s).strip()
    if not s or s in ('', '/', '、', '未知', '无', 'nan', 'None'):
        return '未知'
    for kw, merged in FAULT_KEYWORDS:
        if kw in s:
            return merged
    return s

df['FFAULTPHENOMENON'] = df['FFAULTPHENOMENON'].apply(merge_fault_phenomenon)
```

> 🛑 **TOP N 过滤**：取 TOP 时排除 `count < 2` 的低频项，避免"1次"进入 TOP8。

## 🆕 故障现象填坑（v1.1·双表单结构修正）

> 📄 **完整规则**：`references/module_aftersales.md` — K3 双表单结构(通知单+记录单)、维修措施清洗、分析口径

### 核心修正（2026-07-08 用户发现）

K3 售后维修有**两张独立表单**：
- **维修通知单**（客户报修入口）→ `fault_phenomenon` — 客户不告知 → 24.9% 为空，**天然不可靠**
- **维修记录单**（检修完成后填写）→ `repair_measure` — 含检修结论 + 标准测试模板，**高可靠**

### 新策略：不做假填充，用维修措施做分析基准

| 数据源 | 可靠性 | 用途 |
|:--|:--|:--|
| `fault_category`（故障类别） | 高（强制下拉） | 故障大类分析 |
| `repair_measure`（清洗后） | 高（检修结论） | **故障根因分析（推荐）** |
| `fault_phenomenon`（故障现象） | 低（通知单） | 辅助参考 |

### 调用方式

```python
from apq_pipeline import fill_fault_phenomenon, clean_repair_measure

# 清洗维修措施（去除BurnInTest模板，提取故障描述）
clean_repair_measure('更换主板；整机在50℃环境温度运行BurnInTest...')  # → '主板故障'
clean_repair_measure('因产品死机，需要更换主板进行重工')                # → '产品死机'

# 填坑（双模式）
df = fill_fault_phenomenon(df, prefer_measure=True)   # 推荐：优先用记录单维修措施
df = fill_fault_phenomenon(df, prefer_measure=False)  # 兼容：优先用通知单故障现象

## 型号获取（material_lookup）

> 见上方型号穿透策略，material_lookup 已整合到 P0-P3 优先级链中。

## 型号归一化（智能截断·BOM配置码识别）

🛑 型号 KPI 统计必须先归一化再聚合。不同规格的同型号应合并为一个统计项。

### 核心原则

**截断到第一个 BOM 配置码段**，而非机械数段数。BOM 配置码是 APQ 内部编码，出现在基础型号之后，由大写字母+数字组成，不属于客户可识别的产品型号。

### 判别规则（`is_config_seg(seg)`）

| 检查 | 判定 | 示例 |
|:--|:--|:--|
| 在白名单 `KEEP_SEGS` 中 | ❌ 非配置码（保留） | `E5`, `700`, `EM` |
| 含 `/`（芯片组组合） | ❌ 非配置码（保留） | `Q170/C236` |
| 单大写字母 | ✅ 配置码（截断点） | `B`（版本标记） |
| 全 `[A-Z0-9]`，长度 ≥ 5，不在白名单 | ✅ 配置码 | `DAAA3D4G`, `0B41E0A` |
| 其他 | ❌ 非配置码 | 含特殊字符、短标识 |

### 白名单（KEEP_SEGS — 已知型号标识段）

```python
KEEP_SEGS = {
    # 代次/版本
    'E5','E6','E7S','E5S','E5E','E6E','E7L','E5M','E8','C5','700',
    # 短标识
    'EM','8G','4S',
    # 芯片组/平台
    'Q170','H81','H81L2','H81L4','H81L5','H110L5','Q37A','Q47A','Q670',
    'Q370A','Q470','J19','RK3588','A5','245','8G0NN','8G0WF','L104T','IPC',
    'H31C','H31CL5','H31CL2','H610SA3',
}
```

### 截断示例

```
P19RF-700-DAAA3D4G-NNAAAAAD-AANNNNNC-CBNNNNNN     → P19RF-700
P17R-E5-0B41E0A-A226NB-AAC-NNN4S                   → P17R-E5
PL215CQ-E7S-EM-Q170/C236-B-BDWBEAAHW-ATGAWBAYX    → PL215CQ-E7S-EM-Q170/C236
E7L-4G8NJAA-AADDAANN-NNNNNBCB-NNNNNNNN             → E7L
E7L-Q170/C236-B-AHLAXUBFZ-BDUBDYAKJ-APLAQAAPN     → E7L-Q170/C236
IPC330D-H81L5-B-APDAJRAHF-ASEAAKBDU               → IPC330D-H81L5
M191RF-DYWDHZEDX-DLLDZSELA-DSVEIYEMY              → M191RF
ABOX-700-3D4GNNDD-AANDAANN-NNCNNCDB                → ABOX-700
APQ-HIK-E6                                         → APQ-HIK-E6 (已完整)
```

### 调用方式

```python
normalize_model_name("P17RF-700-DAAA3D8D-NNAAAAND-AA")  # → 'P17RF-700'
normalize_model_name("P17RF700")                          # → 'P17RF-700'
normalize_model_name("工业一体机 P17RF-700")               # → 'P17RF-700'
normalize_model_name("E7L-4G8NJAA-AADDAANN")             # → 'E7L'
```

### 数据质量修正（截断前预处理）

在智能截断前，修复已知的录入错误：

```python
import re

def fix_model_typo(model_str):
    '''修正已知型号录入错误'''
    # M15.6R → M156R (面板尺寸中的小数点误录)
    model_str = re.sub(r'\b([A-Z])(\d+)\.(\d+)([A-Z])', r'\1\2\3\4', model_str)
    # 逗号分隔的描述文本：只取逗号前部分
    if ',' in model_str and not '/' in model_str:
        model_str = model_str.split(',')[0]
    return model_str
```

## 品类归并映射（输出时必须执行）

🛑 **7大品类体系**：工业一体机、嵌入式工控机、工业显示器、4U上架式工控机、壁挂式工控机、行业产品、定制品。所有非标准品类名必须映射到此体系。

### 行业产品 vs 定制品区分（v2.0 核心规则）

> 🛑 **行业产品 = 标准品（多客户、无客户代号后缀）；定制品 = 围绕单一客户定制。**

| 判断标准 | 行业产品 | 定制品 |
|:--|:--|:--|
| 客户范围 | 多客户采购 | 单一客户/项目 |
| 型号特征 | 编码规则内标准变体(A2/B2/B4/-2A/-1E) | 含客户代号(-DZ/-SZHX/-HLX/-ZYHY)或项目代号(CPP/P-XZK) |
| 物料名 | 品类+标准型号 | 可能带项目描述("博世力士乐") |

```python
CATEGORY_REMAP = {
    # === 归并入嵌入式工控机 ===
    '模块化工控机': '嵌入式工控机',         # E/ABOX/C系列模块化形态
    '工控机': '嵌入式工控机',               # 泛指工控机(DBOX-Q170X 除外→定制品)
    '工业计算机': '嵌入式工控机',           # APQ-HIK / APQ-ABOX700
    'E7L主机半成品': '嵌入式工控机',
    '迷你主机': '嵌入式工控机',             # GTR5/X2/SER3 迷你PC

    # === 归并入行业产品 ===
    '边缘人工智能控制器': '行业产品',        # TMV-2000-NX
    'GPU边缘计算控制器': '行业产品',         # E7-PLUS
    '机器人控制器': '行业产品',             # TAC-7010
    '三防平板': '行业产品',                 # APQ-011 标准品
    '视觉控制器': '行业产品',               # TMV-6000 标准品(P-XZK子集→定制品单列)
    '模块化控制器': '定制品',               # M-MK 定制控制器（组件→整机反推）

    # === 归并入定制品 ===
    '3D-slam': '定制品',                   # DBOX控制器(特殊应用)
    '4U模块化控制器': '定制品',             # M-MK-C4
    '海事计算机': '定制品',                # CMC-CPU(项目定制)
    '石油管道检测工控机': '定制品',         # DBOX-Q170
    'P-XZK': '定制品',                     # XZK客户定制项目(含嵌入式/4U/视觉等多种形态)
    '船舶级显示器': '定制品',              # CMC-DU系列(项目定制)
    '医疗显示器': '定制品',                # D215CQ-WWT(单客户定制)

    # === 归并入工业一体机 ===
    'Fanless': '工业一体机',               # Fanless PanelPC
    '上架式工业一体机': '工业一体机',
    '超薄一体机': '工业一体机',
    '触摸一体机': '工业一体机',

    # === 归并入外设/配件 ===
    '2U上架式机箱': '外设/配件',

    # === 显示器类 ===
    '显示器': '工业显示器',
    '显示器组件': '工业显示器',
    '显示终端': '工业显示器',
    '工业级显示器': '工业显示器',
    '工业显示屏': '工业显示器',

    # === 存储/电源/组件类 ===
    'MSATA': '外设/配件',
    'M.2': '外设/配件',
    "2.5\"SSD固态硬盘": '外设/配件',
    "2.5\"HDD机械硬盘": '外设/配件',
    "3.5\"\"HDD机械硬盘": '外设/配件',
    'SODIMM笔记本内存': '外设/配件',
    'ATX电源': '外设/配件',
    '电源模块': '外设/配件',
    '适配器': '外设/配件',
    '高压板': '外设/配件',
    '主板套件': '外设/配件',
    '半成品': '外设/配件',
    '附件半成品': '外设/配件',
    '平板/显示附件半成品': '外设/配件',

    # === 格式修正 ===
    '嵌入式工控机2024-5-20': '嵌入式工控机',   # 去掉日期后缀
    '阿普奇工业级平板电脑': '工业一体机',       # 统一不用此说法

    # === 与 apq_pipeline CAT_MERGE 保持一致 ===
    '工业一体机(触摸)': '工业一体机',
    '工业显示器(面板)': '工业显示器',
    '嵌入式工控机(主板)': '嵌入式工控机',
}

# 特殊单品修正（按型号匹配，优先级高于品类）
SINGLE_PRODUCT_REMAP = {
    'IPC370-B560LA': '壁挂式工控机',       # IPC370系列→壁挂式
    'DBOX-Q170X': '定制品',                # 定制控制器
    'DBOX-Q170X-CS': '定制品',             # 定制控制器
    'CPP15.1': '定制品',                   # 博世力士乐定制面板
    'CPP21.2': '定制品',                   # 博世力士乐定制面板
    'CPP21.4': '定制品',                   # 博世力士乐定制面板
    'CPP10.2': '定制品',                   # 博世力士乐定制面板
    'CPP15.2': '定制品',                   # 博世力士乐定制面板
}
```

### 分类补充规则

| 产品 | 当前分类 | 正确分类 | 判定依据 |
|:--|:--|:--|:--|
| AK系列全部 | 嵌入式工控机 | **行业产品** | product-data-pipeline v2.0: AK独立7段编码, 机器人/视觉/AI主控 |
| IPC370 | 4U上架式 | **壁挂式工控机** | IPC370系列属壁挂形态 |
| APQ-HIK | 模块化工控机 | **嵌入式工控机** | E5S/E6/E7S平台, 海康定制嵌入式BOX |
| M-MK | 模块化控制器 | **组件→整机反推** | 半成品控制器模组, BOM子件 |
| DBOX-Q170(DZKJ/BZL/X/特种) | 工控机 | **定制品** | 客户定制控制器 |
| 3D-slam 控制器 | 工具软件 | **定制品** | DBOX-Q170平台定制 |
| 船舶级显示器(CMC-DU/D-HLX) | 显示器类 | **定制品** | 海事/船舶项目定制 |
| 医疗显示器(D215CQ-WWT) | 显示器类 | **定制品** | 单客户定制 |
| CPP系列 | 工业一体机 | **定制品** | 博世力士乐定制面板 |
| P-XZK全系 | 多归类 | **定制品** | 客户定制(含嵌入式/4U/视觉) |

### 定制品 · 按标准品形态分类

> 🛑 定制品 = 单客户/项目定制，但底层平台仍属标准品形态。按形态可归入6类：

| 形态 | 系列 | 型号示例 | 客户/场景 |
|:--|:--|:--|:--|
| **一体机/平板定制** | CPP(博世)/P系列/D系列 | CPP21.2ADA, P12RF-E5M, PL170RQ, CMC-ICPU, D17RF-DZ | 博世力士乐/微尔/舍弗勒/中船 |
| **嵌入式定制** | E7QS/E7QS-HLX/C5/P-XZK | E7QS, E7QS-HLX, C5, P-XZK-N1C7 | 海兰信/伊派克/鑫嘉祥/XZK |
| **显示器定制** | CMC-DU/D-HLX/D215CQ-WWT | CMC-DU-APQ-27, D24G-HLX, D215CQ-WWT | 中船/海兰信/途索/侍誊/医疗 |
| **4U上架式定制** | IPC400/M-MK-C4 | IPC400-H81, M-MK-C4 | 杭州阿普奇/矽瞻 |
| **控制器定制** | DBOX-Q170/M-MK | DBOX-Q170X/DZKJ/BZL, M-MK-N21C78 | 博智林/创智辰/矽瞻/电子科大 |
| **计算机定制** | CMC-CPU | CMC-CPU-APQ-A | 中船航海 |

## 组件→整机反推（半成品/子件反查）

🛑 **物料名含"控制器""主板""面板"等组件描述时，禁止直接作为独立品类输出。** 必须通过 BOM 或维修记录反查到所属整机。

### 反推优先级

| 优先级 | 方法 | 说明 |
|:--|:--|:--|
| P0 | BOM 父件查询 | `eng_bom` 表查 `child→parent` 关系 |
| P1 | 售后维修交叉验证 | 同物料码+同SN 的最后一次整机维修记录 |
| P2 | 品类关键词兜底 | 物料名含'主板'→嵌入式工控机; '面板'→工业显示器 |

### M-MK 案例

```
M-MK-N21C78-03S-P1 (模块化控制器) — BOM缓存未覆盖
→ 交叉验证售后记录: 同SN维修的整机为「壁挂式工控机 IPC330D-H81L5」
→ 反推结果: 壁挂式工控机

M-MK-C4-N11H31C (4U模块化控制器)
→ 交叉验证售后记录: 同SN维修的整机为「工业一体机 PK238CQ-E8」
→ 反推结果: 工业一体机
```

> 本地 BOM 缓存未覆盖时，优先使用售后维修表同 SN 的最高频整机类型。

## 🆕 行业产品型号归一化（2026-07-03 新增 / 2026-07-08 v2.0 扩展）

### 行业产品系列映射（标准品 → 行业产品）

| 子系列 | 核心型号 | 说明 |
|:--|:--|:--|
| **AK 弹匣式控制器** | AK1/AK4/AK5/AK5097/AK6/AK7/AK6245/AK7110/AK7170 | 机器人主控/视觉/AI, 7段编码独立体系 |
| **TAC 机器人控制器** | TAC-3000/3010/6000/7010/7020 | 机器人控制BOX |
| **TER 具身智能** | TER30J/X/A5/B3/C3 | 具身智能/ARM+NVIDIA |
| **TMV 边缘AI** | TMV-2000-NX, TMV-6000 | 边缘AI控制器 |
| **TMS MES终端** | TMS-156A/X/A2 | MES产线终端 |
| **TPP 手持平板** | TPP-101CQ | 手持工业平板 |
| **TPC7000 工业平板** | TPC7000-7150-BS/6121/7190/L104T 等 93 型号 | 工业平板（多客户标准品） |
| **定制品(军工TPC)** | TPC6000-170TAS/TCKZ, RTPC7000-B104/B104A, RTPC8000-121HT/A170 | 军工定制·成都天奥单客户 |
| **APQ-011 三防平板** | APQ-011 | 自研三防平板终端 |

### 行业产品 vs 定制品 分界规则

> 🛑 **行业产品 = 多客户标准品；定制品 = 单一客户/项目定制。不含客户代号后缀为标准品。**

```python
# 标准品 → 行业产品
INDUSTRY_STANDARD = ['AK', 'TAC', 'TER', 'TMV', 'TMS', 'TPP', 'APQ-011']

# 含客户代号/项目代号 → 定制品
CUSTOM_INDICATORS = ['-DZ', '-SZHX', '-HLX', '-ZYHY', '-CDRC', '-NM', '-MSM',
                     'CPP', 'P-XZK', 'M-MK', 'CMC', 'D215CQ-WWT']
```

### AK 型号后缀规则

- **标准后缀**（保留下）：`-2A`, `-1E`, `-DZ`(部分), `-9A`
- **人工后缀**（剔除）：`-CNTJAAGSH`, `-CSGDBA`, `-SZHX`(SZHX型号) — 销售员自定义编码
- **裸编码**（AK5097/AK7170无A2/B2/B4）：BOM反查无结果时保持原样

### ⚠️ 注意：AK型号中 `-DZ` 后缀含义需区分

- `AK5097B2-DZ` = 定制型号（-DZ=定制），归入**定制品**
- 其他 AK 无定制后缀 → 行业产品

> ⚠️ **来源**：IPC v5.3 机器人产品分析经历了 5 轮迭代修正，根因是初始 regex 边界过严、系列与子型号关系未梳理、组合产品未识别。典型教训：AK4 分析时因 `\bAK4\b` 边界过严漏掉 `AK4100A6` 等变体，导致 AK4 421 台、AK6 749 台未被发现。

### 核心规则

| 规则 | 示例 | 反例 |
|:--|:--|:--|
| **系列前缀匹配用前缀而非词边界** | `AK4` → `AK4.*`（匹配 AK4100A6, AK4100A8, AK4-...） | ❌ 仅 `\bAK4\b` 会漏掉变体 |
| **系列名与子型号名分离** | `TAC6000` 是系列，实际型号为 `TAC-6010` | ❌ 将 TAC-6010 单列为不同系列 |
| **组合产品必须识别为单一整机** | `DBOX-AK46B` = AK4(NVIDIA) + AK6(X86) 双控盒 | ❌ 将 DBOX-AK46B 单列为"另一个型号" |
| **定制盒/套件不归入整机统计** | `DBOX-AORL`, `DBOX-30XJ` 是定制套件 | ❌ 与整机 TAC/AK 混算 |
| **渠道与终端在统计前分流** | 用 `load_channel_list()` 先区分 131 家渠道商 | ❌ 将渠道采购与终端采购混在一起 |

### 行业产品系列映射表（必须维护）

```python
INDUSTRY_SERIES = {
    'AK4':  ['AK4', 'AK4100', 'AK4100A6', 'AK4100A8'],           # 弹匣·NVIDIA
    'AK6':  ['AK6', 'AK6100', 'AK6-DBOX'],                        # 弹匣·X86
    'AK7':  ['AK7'],                                              # 弹匣·视觉/边缘 AI
    'TAC3000': ['TAC3000', 'TAC-3000-PRO'],                       # 机器人控制器·高端
    'TAC6000': ['TAC6000', 'TAC-6010'],                           # 机器人 BOX（高之仙）
    'TAC7000': ['TAC7000', 'TAC-7010', 'TAC-7020'],               # 机器人控制器·最大单品
    'TER30': ['TER30X', 'TER30R', 'TER30J'],                      # 具身智能/ARM+NVIDIA
    'TER40': ['TER40J'],                                          # 具身智能新一代
    'E7-pro': ['E7-pro'],                                         # IPC 方向主控
    'DBOX': ['DBOX-AORL', 'DBOX-30XJ', 'DBOX-AK46B'],             # 定制套件→定制品
}

# 判断逻辑：
# 1. 先清洗型号字符串（去空格、统一连字符、大写）
# 2. 按最长匹配原则命中系列名（避免 AK4 被 AK6 误吞）
# 3. 组合产品标记为 COMBO:DBOX-AK46B，不重复计入 AK4/AK6
# 4. DBOX 套件标记为 KIT，单独统计
```

### 组合产品识别规则

| 型号 | 含义 | 统计处理 |
|:--|:--|:--|
| `DBOX-AK46B` | AK4 + AK6 双控盒（一单两品） | 标记为 `COMBO:DBOX-AK46B`，不单独计入 AK4 或 AK6 整机 |
| `DBOX-AORL` | 定制套件 | 标记为 `KIT:DBOX-AORL` |
| `DBOX-30XJ` | 定制套件 | 标记为 `KIT:DBOX-30XJ` |

### 渠道 vs 终端分流

```python
from apq_pipeline import load_channel_list

channels = set(load_channel_list())  # 131 家渠道名单

def classify_buyer_type(name, channel_list):
    if name in channel_list:
        return 'channel'
    return 'terminal'

# 统计口径：
# - 渠道采购 = 代理商备货/压货，不反映真实终端需求
# - 终端采购 = 真实场景验证，优先级更高
# - 同一型号在渠道/终端两个口径必须分开列示
```

### 新增函数建议（待实现）

```python
from apq_pipeline import normalize_industry_model

normalize_industry_model("AK4100A6")       # → ('AK4', 'industry', 'controller')
normalize_industry_model("TAC-6010")       # → ('TAC6000', 'industry', 'robot_box')
normalize_industry_model("DBOX-AK46B")     # → ('DBOX-AK46B', 'combo', 'dual_controller')
normalize_industry_model("DBOX-AORL")      # → ('DBOX-AORL', 'kit', 'custom_kit')
```

### 与机器人产品分析的调用关系

机器人产品分析（如 IPC v5.3 §4）必须按以下顺序调用：
1. `normalize_model_name()` → 去除规格尾缀
2. `normalize_industry_model()` → 识别系列/组合/套件
3. `classify_buyer_type()` → 渠道/终端分流
4. 聚合 KPI（数量、金额、客户数）

### 禁止事项

1. ❌ 用 `\bAK4\b` 等词边界精确匹配行业产品型号——漏掉变体
2. ❌ 将组合产品 `DBOX-AK46B` 拆成 AK4 + AK6 两台整机重复计算
3. ❌ 将 DBOX 定制套件与整机混算——会虚增整机出货量
4. ❌ 不区分渠道采购与终端采购——会误判真实市场需求
5. ❌ 不维护系列映射表——不同批次型号命名可能不同，导致历史数据断层

## 公司名称标准化（2026-06-25 增强）

```python
from apq_pipeline import normalize_company, get_weiling_credit_code

# 名称标准化：括号统一 + 去空格 + ALIAS 映射 + 自引用过滤
normalize_company('无锡心之力自动化有限公司')          # → '无锡心之力自动化有限公司'
#   🛑 2026-09-29 起**不再**并入「无锡通云泰」：两家 USCC 不同＝两家独立主体（见下方 COMPANY_ALIAS 准入规则）
normalize_company('成都阿普奇电子', channel_name='成都阿普奇')  # → None (自引用占位符)

# 卫瓴统一社会信用代码查询（全局复用）
get_weiling_credit_code('YapYwx7c0VKu...')  # → '91410000614914114G' or None
```

**自引用过滤规则**：ERP 销售订单「终端客户」字段中，部分渠道商会填写自己公司名（不透露真实终端）。`normalize_company(channel_name=...)` 可自动过滤此类占位符。

**括号标准化**：ERP/CRM/腾讯文档括号格式不一致（全角「（）」vs 半角「()」）是常见匹配失败根因。`normalize_brackets()` 统一转为半角，**任何渠道名称匹配前必须先调用此函数**。

```python
normalize_brackets('楷灿科技（深圳）有限公司')   # → '楷灿科技(深圳)有限公司'
normalize_brackets('贝利弗(天津)科技有限公司')   # → '贝利弗(天津)科技有限公司' (已是半角)
```

**🆕 城市别名匹配（2026-06-27）**：ERP 客户名可能缺"市"后缀（如"深圳世朗" vs "深圳市世朗"），26 组城市对双向匹配。`normalize_company()` 和 `get_channel_row_map()` 均已内置此逻辑。

| 含"市" | 不含"市" |
|:--|:--|
| 深圳市/无锡市/广州市/苏州市/杭州市/成都市/南京市/武汉市/西安市/长沙市/济南市/青岛市/厦门市/东莞市/宁波市/合肥市/石家庄市/天津市/重庆市/沈阳市/昆明市/贵阳市/南宁市/哈尔滨市/长春市/郑州市 | 深圳/无锡/广州/苏州/杭州/成都/南京/武汉/西安/长沙/济南/青岛/厦门/东莞/宁波/合肥/石家庄/天津/重庆/沈阳/昆明/贵阳/南宁/哈尔滨/长春/郑州 |

**🆕 COMPANY_ALIAS 映射表**：ERP 客户名 → 档案名的映射，`normalize_company()` 末尾自动应用。

🛑🛑 **准入规则（2026-09-29 立·跨空间修复）**：只允许「**同一法人主体**的不同写法」
（全角/半角、后缀增减、旧名→新名），且**必须能给出相同的统一社会信用代码作为证据**。
**不同 USCC 一律禁止合并** —— 渠道政策与签约看的是**抬头主体**，不同抬头即不同公司。

> 反例（已删除）：原表把『无锡心之力自动化有限公司』合并为『无锡通云泰自动化有限公司』，
> 但两者 USCC 不同（CH-0102=`91320206MADE0LYA9R` vs CH-0061=`91320206MA1NQQE95J`）
> ⇒ 合并后归一化键碰撞 ⇒ 下游「精确名优先」消解时**整家渠道被丢弃**
> （实测 CH-0102 的 22 行外汇静默消失）。

```python
COMPANY_ALIAS = {
    # 🛑 仅同主体写法变体；不同 USCC 禁入。新增须附 USCC 证据。
}

## 🆕 模糊搜索规则

用户输入不完整公司名（关键词/简称）时，**必须先模糊搜索列出候选，确认后再查询**：

```python
# 场景：用户说「查一下世朗的出货」
candidates = [c['name'] for c in channels if '世朗' in c['name']]
# → ['深圳市世朗科技有限公司']
# 确认后：query_erp('深圳市世朗科技有限公司')
```

候选 >1 列出选项；候选 =0 提示检查名称。

**credit_code 可信度规则**（详见 `@weiling-query` §2.7）：
- ≠空 → 工商校验的准确名称，匹配 conf ≥ 80
- =空 + 非党政 → 名称可能错误，conf ≤ 60
- =空 + 党政/事业 → 正常（无工商信用代码）

### 归一化规则
1. **去品类前缀**：`"工业一体机 P17RF-700"` → `"P17RF-700"`
2. **补连字符**：`P17RF700` → `P17RF-700`
3. **截断规格**：前2段为基底，`P17RF-700-DAAA3D8D-...` → `P17RF-700`

## 渠道关联公司合并

> 🛑 部分终端客户/关联公司的销售订单与售后数据实际上归属某一渠道商，须在129渠道匹配前完成公司名映射合并。

```python
CHANNEL_MERGE = {
    '深圳市瑞意博医疗设备有限公司': '深圳四乾科技有限公司',
    '广州三拓识别技术有限公司': '深圳四乾科技有限公司',
}
# 销售订单
df_so['_raw_channel'] = df_so['FCustId.FName'].str.strip().replace(CHANNEL_MERGE)
df_so['channel'] = df_so['_raw_channel'].apply(normalize_company)
# 售后维修
df_as['_raw_channel'] = df_as['FCUSTOMER.FNAME'].str.strip().replace(CHANNEL_MERGE)
df_as['customer'] = df_as['_raw_channel'].apply(normalize_company)
```

## 渠道名单

数据源：权威 → `https://docs.qq.com/sheet/DQVRmbVVCWE5KcE5z`（腾讯文档·**131家独立公司**，含税价税合计），本地副本 → `全局数据仓库/Sync-企微表格/渠道档案_最新.xlsx`
缓存：`全局数据仓库/Shared-派生数据/channel_list.json`（7天有效期）

> 🛑 **2026-06-22 根因澄清**：`channel_list.json` 实际为 **131 行**，不是 129。差异源于 2 行"合并主体"（A/B 形式，例如"天津奥菱/天津雪升"），按 `/` 拆分后实为 4 个独立公司。**131 - 2 = 129 独立公司**（2026-06-26 更新：新增无锡研升+杭州萃石 → 131 独立公司）。
> - `load_channel_list()` / `get_131_channels()` 返回 131 行（含合并主体行）
> - `get_131_independent_channels()` 返回 131 个独立公司名称（2026-06-26 更新：含无锡研升+杭州萃石）

## 终端客户跨系统匹配（2026-06-25 确立·4层级）

> 🛑 **核心原则**：卫瓴SCRM终端名称为权威（有信用代码校验），ERP终端名可能简写/拼写差异，需经归一化后匹配。

### 4层级匹配体系

| 层级 | 状态 | 数据源 | 含义 |
|:--|:--|:--|:--|
| L1 | ✅ bound | 渠道SCRM shangyoukh | 终端已绑定到此渠道 |
| L2 | 🔗 scan_global | 全局131渠道扫描 | 终端在SCRM建档但未绑定此渠道 |
| L3 | 🆕 wl_matched | 卫瓴全量23,227家 | 终端在SCRM建档但未在任何渠道shangyoukh中 |
| L4 | ⚠️ erp_only | - | 终端不在SCRM中，需手动建档 |

### 索引构建（按优先级）

```python
# L1+L2: 从 weiling_channel_scan.json 构建（1,628家）
scrm_per_channel = {}    # channel → set of normalized names
scrm_global_index = {}   # normalized → SCRM full name (union of all channels)

# L3: 从 weiling_full_companies.json 构建（23,227家）
wl_full_index = load_wl_full_index()  # normalized → WL full name
```

### 使用脚本

- `fill_erp_fields.py` — 主脚本，计算ERP终端数+SCRM终端数+产品系列+TOP10，含4层级匹配状态
- `pull_wl_full_companies.py` — 拉取卫瓴全量23,227家企业列表（游标分页~40s）
- 输出: `erp_fields_output.json` — 每渠道含 `term_bound/term_scan_global/term_wl_matched/term_erp_only`

## 金额含税口径校准（2026-06-22 确立）

> 🛑 **结论**：FAllAmount = 价税合计（已含税），无需 × 1.13。验证：919家客户中 **661家(72%)** 比例在 0.9-1.1 区间

| 数据源 | 字段名 | 含税状态 | 转换 |
|:--|:--|:--|:--|
| SAL_OUTSTOCK | `价税合计` | ✅ 含税 | 主基准，直接使用 |
| SAL_OUTSTOCK | `金额` | ❌ 未税 | `× 1.13` 转为含税 |
| SAL_SALEORDER | `FAllAmount` | ✅ 含税 | M2 终端客户模块专用（因有 Text6/7/8） |

### 全局函数（`apq_pipeline` 已内置）

```python
from apq_pipeline import (
    to_tax_included,           # 金额转含税
    verify_tax_calibration,    # 校准验证
    TAX_FIELD_MAPPING,         # 字段映射表
    TAX_RATE                   # 1.13
)

# 1. 金额转换
to_tax_included(10000, 'outstock_amount')       # → 11300.00 (未税转含税)
to_tax_included(10000, 'outstock_price_tax')    # → 10000.00 (已是含税)
to_tax_included(10000, 'saleorder_FAllAmount')  # → 10000.00 (已是含税)

# 2. 校准验证（每次数据更新后跑一次）
# 🛑 数据经 DataRegistry 从「全局数据仓库」取——不要读项目根裸相对路径
#    （2026-09-21·S6.3：原为 pd.read_csv('saleorder_raw.csv')，制造跨空间隐式依赖）
import pandas as pd
from apq_pipeline import DataRegistry
reg = DataRegistry()
so_path, _ = reg.get_latest('ERP-金蝶云星空', 'saleorder_api')
os_path, _ = reg.get_latest('ERP-金蝶云星空', 'outstock')
so = pd.read_csv(so_path, encoding='utf-8-sig')
os_ = pd.read_csv(os_path, encoding='utf-8-sig')
result = verify_tax_calibration(so, os_, output_path='tax_check.json')
# → {verdict: '已含税', ratio_distribution: {...}, details: [...]}
```

### 校准判定标准

```
比例 = 出库价税合计 ÷ 订单FAllAmount
  0.9-1.1 区间客户 > 1.13 区间客户 × 2  → ✅ FAllAmount = 价税合计（已含税）
  1.1-1.3 区间客户 > 1.0 区间客户 × 2  → ⚠️ FAllAmount = 未税（需 × 1.13）
  其他                                    → 🔴 需排查
```

## 注意事项

1. 品类归类、型号截断、品类归并规则**只在此技能**中定义和修改（v2.0确立·唯一权威来源）
2. 其他技能/项目通过 `from apq_pipeline import ...` 复用，禁止复制粘贴规则
3. 🛑 V2/V3/V4 品类分类规则变更后，历史年度趋势数据须用最新规则重新生成，禁止新旧分类混比
4. 关联公司合并映射（CHANNEL_MERGE）应用于所有数据源（销售+售后），在 `normalize_company` 之前执行
5. V4 建材库存储位置：`../Data-全局数据仓库/`（全局数据仓库），渠道名单权威版见腾讯文档
6. 🆕 型号截断规则修改后，material_names.json、compact JSON、看板 HTML 均需重新生成

## 🛑 腾讯文档渠道表操作规则（2026-06-22 确立）

> **事故**: set_range_value 批量写入括号修正时，误将 苏州鸿研腾→诺达佳（天津）、苏州鼎能→贝利弗（天津）、长沙铭控→阿普奇（山东）三个公司名称覆盖。

| # | 规则 |
|:--|:--|
| 1 | **公司名称修正走「本地CSV重导入」路径**，禁止直接 `set_range_value` 改公司名称列 |
| 2 | 批量 `set_range_value` 写入前必须先 `get_cell_data` 读出→比对确认行索引一致性 |
| 3 | 任何写入后必须在 3+ 不连续行抽样交叉验证（名称、ERP金额） |
| 4 | 验证不通过 → 立即删除当前文档 → 重新导入本地 CSV |

## 🛑 V5 数据源切换后自检清单（2026-06-22 复盘确立）

> ⚠️ **来源**：V5 构建过程中 5 处 P1 遗漏（Header KPI 数据源标签未同步、税务声明表 4 处错误、Module 6 版本号硬编码）。
> **根因**：修改 `process_v3_data.py` 数据源头时，未对 `build_v3.py` 做全量关联 grep。

| # | 检查项 | 命令 | 通过标准 |
|:--|:--|:--|:--|
| 1 | **旧字段名残留** | `grep -rn 'FAllAmount' process_v3_data.py build_v3.py \| grep -v 'M2\|终端客户\|Text6'` | 仅 M2 终端客户模块保留 |
| 2 | **旧数据源标签** | `grep -rn 'SALEORDER' build_v3.py \| grep -v '辅数据源\|M2\|data-source.*saleorder\|数据源表'` | 仅 M2+数据溯源保留 |
| 3 | **旧渠道数 131** | `grep -rn '\b131\b' build_v3.py \| grep -v 'kpi_total_raw\|原始'` | 0 条结果 |
| 4 | **模板变量定义顺序** | `python -c "import ast; ast.parse(open('build_v3.py').read())"` | 无 SyntaxError |
| 5 | **构建后 HTML 校验** | `validate_v3.py` 14 项全绿 + `grep -c '📋 M1' 报告.html` > 0 | 交叉验证卡片含 M1-M5 引用 |

**执行时机**：每次 `process_v3_data.py` 数据源变更后、`build_v3.py` 构建前。

## 🛑 数据分析前置校验（2026-06-22 V5 复盘确立·"先验再改"）

> ⚠️ **来源**：V5 构建和腾讯文档渠道档案任务中，多次因口径未确认导致返工：
>   - FAllAmount 含税状态写了 4 版验证脚本（v1→v4）
>   - 渠道档案金额从订单→出库→含税重算了 3 次
>   - 数据截断 30%（分块太粗），全部重拉

### 必验 6 维度

任何涉及「订单/出库/财务」相关的数据分析，开始前必须调用 `validate_analysis_context()` 确认以下维度已明确：

| # | 维度 | 选项 | 默认（未明说时） |
|:--|:--|:--|:--|
| 1 | **数据源** | 销售订单 / 销售出库 / 回款 / 采购订单 / 售后 | ⚠️ 必须明确 |
| 2 | **含税状态** | 含税(价税合计) / 未税(金额) / 价税分离 | ⚠️ 必须明确 |
| 3 | **币种** | 人民币 / 美元 / 多币种 | 人民币 |
| 4 | **计量单位** | 元 / 万元 / 原币 | ⚠️ 必须明确 |
| 5 | **日期口径** | 订单日 / 出库日 / 审核日 / 创建日 | 与主数据源一致 |
| 6 | **统计口径** | 全量 / 已审核 / 2024+ | 已审核 |

```python
from apq_pipeline import validate_analysis_context

# 开始分析前，先确认上下文
ctx = validate_analysis_context()
if not ctx['all_confirmed']:
    # 显示未确认的维度 → 等用户确认后再开始
    print(ctx['summary'])  # → "⚠️ 未确认的维度: 含税状态, 数据源, ..."

# 确认后传入
ctx = validate_analysis_context({
    'source_type': '销售出库(SAL_OUTSTOCK)',
    'tax_status': '含税(价税合计/FAllAmount)',
    'currency': '人民币(CNY)',
    'unit': '元',
    'date_field': '出库日期(日期)',
    'aggregation': '2024+'
})
# ctx['all_confirmed'] == True → 可以开始分析
```

### "先验再改"四层防线

> 🛑 **铁律**：做任何修改/构建/写入/分析前，必须先做对应的前置校验。

| 层级 | 场景 | 校验工具 | 验证通过 |
|:--|:--|:--|:--|
| **A. 改代码前** | 修改 `process_v3_data.py` / `build_v3.py` | `verify_v5_consistency()` | 5/5 |
| **B. 构建前** | `build_v3.py` 生成 HTML | `validate_v3.py` 14 项 | 全绿 |
| **C. 分析前** | 任何数据分析任务 | `validate_analysis_context()` | 6 维全确认 |
| **D. 写入前** | 向腾讯文档写入 | `get_cell_data` 读回 → 比对 | 值一致 |

## V4 分类迁移清单

升级 `classify_product` 规则后，以下文件必须用新规则重新生成：

| 文件 | 生成脚本 | 关键注意事项 |
|:--|:--|:--|
| `category_129_trends.json` | 用新 classify_product 聚合 DF[year, category].amount | 排除"其他"（口径不同）+ 2023<5万的品类（百分比不可靠） |
| `channel_129_trends.json` | 同上，按 channel×year | V2 用旧规则，升级后也需重跑 |
| `v3_data.json` (→V4) | `process_v3_data.py` | 自动加载最新 JSON，但需确认单位（元→万元） |
4. 关联公司合并映射（CHANNEL_MERGE）应用于所有数据源（销售+售后），在 `normalize_company` 之前执行
3. 修改 `classify_product` 只需改 `apq_pipeline/__init__.py`，SKILL.md 不需要同步更新（决策规则不变时）
4. 命名规则详情见 **`business:<域>/<组织>/skills/product-data-pipeline/category_mapping.md`**（🆕 2026-11-09 组织参数化；本体只留 `references/category_mapping.template.md` 模板）

---

## 🆕 数据源权威层级标注语法（2026-07-03 新增·规则（AB类）配套）

> ⚠️ **来源**：IPC v5.3 复盘发现多个 P0 数据冲突——既往报告结论被当作已验证事实继承，未与官方源头交叉验证。
> 配合规则（AB类）（数据源权威性层级 L0-L3），定义 Markdown 报告中数据来源的标注语法。

### 标注规范

任何引用数据点的段落下方，必须使用以下 HTML 注释标注来源：

```markdown
<!-- source_level: L0 | source_name: Intel ARK | source_url: https://ark.intel.com/... | access_date: 2026-06-15 -->
```

### 层级定义

| 层级 | 含义 | 示例来源 |
|:--|:--|:--|
| **L0** | 官方一手资料 | 原厂 datasheet、认证页（UL/CE/FCC）、产品规格书原文 |
| **L1** | 内部一手数据 | ERP 出库记录、简道云售后工单、卫瓴 CRM、实验室测试数据 |
| **L2** | 二手汇总 | 既往报告、行业研报、第三方媒体汇总、Gartner/MarketsandMarkets |
| **L3** | 推理/常识 | 行业常识、推断、未经验证的假设 |

### 冲突裁决规则

当同一数据点存在多个来源标注时：
- **L0 > L1 > L2 > L3**（高权威覆盖低权威）
- **同层级中，access_date 最新的优先**（L0 可能过时）
- **发现 L0 vs L2 冲突 → 阻断，等人工裁决**
- **data_source_audit.py 自动扫描冲突**

### 使用示例

```markdown
研华 UNO-348 采用 Intel 第 12 代 Core i7 处理器。
<!-- source_level: L0 | source_name: Advantech UNO-348 Product Page | source_url: https://www.advantech.com/... | access_date: 2026-06-20 -->

该型号在中国市场的年出货量约 5000 台。
<!-- source_level: L2 | source_name: 2025年工业电脑市场白皮书 | source_url: N/A | access_date: 2025-12-01 -->
```


## 🛑 > 来源：模式库条目50 技能自同步标准（P4-2·2026-07-06 叶层扩展）。改了本技能 → 必须逐项自查，否则文本规则不可信（参见溯源复盘教训："改了 steward 忘记走三技能联动"）。

| 修改了什么 | 必须检查 | 检查方法 |
|:--|:--|:--|
| **内容/流程** | frontmatter `description` 是否仍准确反映当前能力？ | 重读 description，对比实际触发词覆盖（数据清洗/品类归类/ERP数据处理/渠道过滤/产品分类）与依赖引用（@erp-after-sales-dashboard @weiling-query） |
| **触发词** | 是否新增/删除任务类型？路由是否覆盖？ | 对比注册表 §一 全量技能，确认本技能触发词无冲突/无遗漏 |
| **版本号** | 内容/流程变更 → 必须 bump 版本号；description 版本号须与 frontmatter `version` 一致（当前 2.3.0-ext） | 主版本+1=能力新增/规则变更，次版本+1=描述/路由调整 |
| **@引用** | @erp-after-sales-dashboard @weiling-query 的引用方法仍匹配？ | 读被引用技能的触发词表，确认本技能调用条件仍正确 |
| **references/** | references/category_mapping.md, references/v2_rules.md | 引用文件变更 → 检查本技能是否需要同步 |
| **cross-ref 消费方** | 谁消费本技能？ | `grep -rn "product-data-pipeline" ~/$HOST_ROOT/skills/*/SKILL.md` |

## 盲区与自审
- 本技能的已知盲区：品类归类/型号截断/归并规则全部基于历史型号与编码体系（CATEGORY_REMAP/KEEP_SEGS/SINGLE_PRODUCT_REMAP），未登记的新系列/新客户代号会落入"其他"或被误归类；依赖 `material_names.json`/`channel_list.json`/渠道名单等本地缓存文件，文件过期会导致型号穿透率下降或渠道名单失真；故障填坑只覆盖已映射的故障类别关键词，长句里未收录的表述可能漏归并。
- 自审方式：分类结果出现大量"其他"或"人工判定"，或某系列型号穿透率骤降时，检查是否为新系列/新客户代号未登记、本地缓存是否过期；每次修改规则后按「自同步约束」逐项核验是否所有消费方已重跑。