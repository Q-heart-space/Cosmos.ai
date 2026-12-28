# 售后故障模块 — 故障分析规则 v1.2

> 📅 2026-07-08 确立 v1.0 → v1.2
> 🆕 v1.2：发现 FCAUSEOFFAILUREREMARKS（故障原因.备注）— 99%填充率的最佳数据源

---

## 🛑 第一次：字段遗漏根因复盘（2026-07-08·必读）

### 事故描述

为找到截图中的"故障原因.备注"对应的 K3 FieldKey，**手动猜测了 40+ 个字段名**（FCAUSEMEMO/FCAUSEREMARK/FFIXDESC...），全部失败。最终通过用户提供的 K3 表单 HTML 导出文件提取到了正确答案：`FCAUSEOFFAILUREREMARKS`。

### 根因

| # | 错误 | 正确做法 |
|:--|:--|:--|
| 1 | **凭经验猜字段名**，而不是系统性地从已知数据提取 | 用 K3 表单导出 HTML → 提取所有 `F[A-Z_0-9]{5,50}` 正则 → 得到完整字段列表 |
| 2 | 没有优先审计已有的 HTML 导出文件 | 拿到文件后应该**先提取字段**，再根据字段名来反向查找 |
| 3 | 重复猜测相似字段名（FCAUSEMEMO/FCAUSEREMARK/...），而没有考虑完整拼写 | `FCAUSEOFFAILURE` + `REMARKS` = `FCAUSEOFFAILUREREMARKS`，不是简单的后缀拼接 |
| 4 | 用 ExecuteBillQuery 逐个试探字段，每次 1-2 秒，40 次 = 浪费 | 一次性从 HTML 提取，1 秒解决 |

### 固化规则

> 🛑 **铁律：K3 字段探测必须按以下顺序，禁止从步骤 3 开始。**

| 优先级 | 方法 | 工具 | 耗时 |
|:--|:--|:--|:--|
| **P0** | 从 K3 表单 HTML 导出提取 | `grep -oP 'F[A-Z_0-9]{5,50}'` | 1s |
| **P1** | 从 K3 API 元数据接口获取 | View/GetFormDataShow（如果支持） | 5s |
| **P2** | 用已知存在的字段名模式推测 | 从 P0 完整列表中找规律 | 10s |
| **P3** | 逐字段 API 探测 | ExecuteBillQuery 单字段尝试 | ❌ 不推荐 |

---

## 一、数据质量背景（v1.2 更新）

### 双表单结构

K3 售后维修系统包含两张独立表单，但**维修记录单（T_APQAS_SAL）已经合并了关键信息**：

```
维修流程卡（JJ开头·客户报修）        维修记录单（WX开头·检修结算）
┌─────────────────────┐           ┌──────────────────────────┐
│ FFAULTPHENOMENON    │ ──带过来→  │ FFAULTPHENOMENON ← 空值多  │
│ （故障现象·客户描述）  │           │                          │
└─────────────────────┘           │ FCAUSEOFFAILUREREMARKS    │
                                  │ ← 故障原因.备注·99%填充！  │
                                  │                          │
                                  │ FSOLUTIONS1 ← 维修措施     │
                                  │ FFAULTCATEGORY1 ← 故障类别 │
                                  │ FMAINTENANCE ← 流程卡号    │
                                  └──────────────────────────┘
```

### 数据源质量排名

| 优先级 | 字段 | FieldKey | 来源 | 填充率 | 内容示例 |
|:--|:--|:--|:--|:--|:--|
| 🥇 | 故障原因.备注 | `FCAUSEOFFAILUREREMARKS` | 记录单 | **99%** | "硬盘有坏道需要更换"、"上电无法开机，确认主板CPU故障" |
| 🥈 | 维修措施 | `FSOLUTIONS1` | 记录单 | 高 | "更换硬盘"、"更换主板芯片" |
| 🥉 | 故障类别 | `FFAULTCATEGORY1` | 记录单 | 100% | 硬件故障-主板/系统故障-系统 |
| 4 | 故障现象 | `FFAULTPHENOMENON` | 通知单 | ~75% | 大量"/"空值 |

---

## 二、完整字段清单（T_APQAS_SAL·52字段·2026-07-08）

> 来源：K3 HTML 导出文件 + API 验证。标记 ⭐ 为本次新增字段。

| 字段 | 中文名 | 分组 | 状态 |
|:--|:--|:--|:--|
| FBILLNO | 单据编号 | 标识 | ✅ |
| FDOCUMENTSTATUS | 单据状态 | 标识 | ✅ |
| FACCEPTANCE | 受理单号 | 标识 | ✅ |
| F_YUIO_DATE | 受理日期 | 日期 | ✅ |
| FAUDITDATE | 审核日期 | 日期 | ✅ |
| FCOMPLETIONDATE | 完工日期 | 日期 | ✅ |
| FCREATEDATE | 创建日期 | 日期 | ✅ |
| FRECEIPTDATE | 收货日期 | 日期 | ✅ |
| FDATEOFPRODUCTION | 出厂日期 | 日期 | ✅ |
| FLASTREPAIRDATE | 最近修理日期 | 日期 | ✅ |
| FCUSTOMER | 客户ID | 客户 | ✅ |
| FCUSTOMER.FNAME | 客户名称 | 客户 | ✅ |
| FBRANCH | 网点 | 客户 | ✅ |
| F_YUIO_TEXT1 | 型号 | 产品 | ✅ |
| F_YUIO_TEXT2 | 序列号 | 产品 | ✅ |
| F_YUIO_TEXT | 不良硬件厂商 | 产品 | ✅ |
| F_YUIO_TEXT3 | 领用材料SN | 产品 | ✅ |
| FSNNUMBER | SN号 | 产品 | ✅ |
| FMATERIALCODE | 物料编码 | 产品 | ✅ |
| FMATERIALNAME | 物料名称 | 产品 | ✅ |
| FCAUSEOFFAILURE | 故障原因(hex) | 故障 | ✅ |
| **FCAUSEOFFAILUREREMARKS** | **故障原因.备注** | **故障** | ⭐ |
| FFAULTCATEGORY1 | 故障类别 | 故障 | ✅ |
| FFAULTCATEGORY2 | 故障类别2 | 故障 | ✅ |
| FFAULTCATEGORY5 | 故障类别文本 | 故障 | ⭐ |
| FFAULTPHENOMENON | 故障现象 | 故障 | ✅ |
| FFAULTTYPE | 故障类型 | 故障 | ✅ |
| FFAULTTYPE3 | 故障类型3 | 故障 | ✅ |
| F_YUIO_ASSISTANT | 故障分类 | 故障 | ⭐ |
| FMAINTENANCEMODE | 维修方式 | 维修 | ✅ |
| FWARRANTY | 是否保修 | 维修 | ✅ |
| FWITHINTHEWARRANTYPERIOD | 保修期内 | 维修 | ✅ |
| FREPAIRMAN | 维修人 | 维修 | ✅ |
| FSOLUTIONS1 | 维修措施 | 维修 | ✅ |
| F_YUIO_SOLUTIONS1 | 技术定位 | 维修 | ⭐ |
| **FMAINTENANCE** | **维修流程卡号** | **维修** | ⭐ |
| FMAINTENANCECOST | 维修费 | 费用 | ✅ |
| FMATERIALAMOUNT | 材料金额 | 费用 | ✅ |
| FMATERIALPRICE | 材料单价 | 费用 | ⭐ |
| FTRAVELEXPENSES | 差旅费 | 费用 | ✅ |
| FREFORMFEE | 改制费 | 费用 | ✅ |
| FOTHEREXPENSES | 其他费 | 费用 | ✅ |
| FQTY | 数量 | 数量 | ✅ |
| FMAINTENANCEHOURS | 维修工时 | 数量 | ✅ |
| FINSPECTIONQUANTITY | 检验数量 | 数量 | ✅ |
| FSRCBILLNO1 | 源单编号 | 源单 | ✅ |
| **FSOURCEORDERNO** | **源单编号** | **源单** | ✅ |
| **FSOURCEORDERTYPE** | **源单类型** | **源单** | ⭐ |
| **FCLOSESTATUS** | **关闭状态** | **状态** | ⭐ |
| **FCANCELSTATUS** | **作废状态** | **状态** | ⭐ |
| **FREMARK** | **备注** | **其他** | ⭐ |
| **F_YUIO_CHECKBOX** | **是否赠送** | **其他** | ⭐ |

---

## 三、故障分析策略（v1.2·FCAUSEOFFAILUREREMARKS 优先）

> 🛑 分析故障根因时，统一以 `FCAUSEOFFAILUREREMARKS`（故障原因.备注）为**第一数据源**。

### 数据源优先级

| 优先级 | 数据源 | 何时用 | 可靠性 |
|:--|:--|:--|:--|
| **P0** | `FCAUSEOFFAILUREREMARKS` | 始终优先 | ⭐⭐⭐ 99%填充 |
| P1 | `FSOLUTIONS1`（维修措施） | P0 为空时 | ⭐⭐ |
| P2 | `FFAULTCATEGORY1`（故障类别） | 仅做分类 | ⭐⭐ |
| P3 | `FFAULTPHENOMENON`（故障现象） | 辅助参考 | ⭐ |

### 分析口径

```python
def get_analysis_phenomenon(row):
    """获取分析用故障描述，按优先级降级"""
    # P0: 故障原因.备注（99%填充率）
    remark = str(row.get('FCAUSEOFFAILUREREMARKS', '')).strip()
    if remark and remark not in ('', '/', '无', 'None'):
        return remark
    
    # P1: 维修措施
    measure = str(row.get('FSOLUTIONS1', '')).strip()
    if measure:
        return clean_repair_measure(measure)
    
    # P2: 故障现象（有值时）
    phen = str(row.get('FFAULTPHENOMENON', '')).strip()
    if phen and phen not in ('', '/', '无', '、'):
        return phen
    
    return '未确定'
```

---

## 四、填坑策略（修正后·FCAUSEOFFAILUREREMARKS 优先）

> ⚠️ 之前的 P0→P1→P2 策略在发现 FCAUSEOFFAILUREREMARKS 后需要修正。

```python
def fill_fault_phenomenon(df):
    """
    填坑策略（v1.2）：
    P0: FCAUSEOFFAILUREREMARKS → 直接用（99%填充，检修结论）
    P1: FSOLUTIONS1 清洗 → clean_repair_measure()
    P2: FFAULTCATEGORY1 → FAULT_CATEGORY_TO_PHENOMENON
    P3: same-SN 交叉引用
    """
    df = df.copy()
    
    EMPTY_VALS = {'', '/', '无', '、', 'None', 'nan'}
    
    # P0: 故障原因.备注（最高优先级）
    df['fault_phenomenon_filled'] = df.get('FCAUSEOFFAILUREREMARKS', df.get('fault_phenomenon', ''))
    
    # P1: 用维修措施清洗结果回填空值
    empty_mask = df['fault_phenomenon_filled'].apply(lambda x: str(x).strip() in EMPTY_VALS)
    for idx in df[empty_mask].index:
        cleaned = clean_repair_measure(str(df.at[idx, 'repair_measure']))
        if cleaned:
            df.at[idx, 'fault_phenomenon_filled'] = cleaned
    
    # P2: 故障类别映射（原有逻辑）
    # ...
    
    return df
```

---

## 五、K3 字段审计清单（新项目拉取时必读）

> 🛑 新项目/新表单拉取 K3 数据时，必须先用 HTML 导出文件提取完整字段列表。

### 提取命令

```bash
# 1. 从 K3 表单导出 HTML 文件
# 2. 提取所有 FieldKey
iconv -f UTF-16LE -t UTF-8 表单.html | grep -oP 'F[A-Z_0-9]{5,50}' | sort -u

# 3. 与 k3_api.py 字段列表对比 → 找出遗漏
```

### 当前 T_APQAS_SAL 字段完整清单已固定在本文档第二章

---

## 六、引用与依赖

| 依赖 | 说明 |
|:--|:--|
| `erp_unified.db: repairs` | 售后维修全量数据源 |
| `k3_api.py` | 字段定义（52字段·2026-07-08版本） |
| `apq_pipeline/__init__.py` | 填坑函数 `fill_fault_phenomenon()` |
| `rebuild_compact.py` | compact JSON 构建（需接入新字段） |
| `build_dashboard_v4.py` | 看板构建 |