# 产品品类映射规则（🆕 2026-11-09 组织参数化·**模板**）

> 🛑 **本模板不含任何组织的产品线/系列/型号**。
> 真实规则在 **`business:<域>/<组织>/skills/product-data-pipeline/category_mapping.md`**。
>
> **使用约束**：`apq_pipeline.classify_product()` 优先读组织规则表
> （`business:<域>/<组织>/skills/product-data-pipeline/product_categories.json`）；
> 🛑 无配置 ⇒ **原内置逻辑继续使用**（兼容存量项目），并在返回里标注来源。
> 新组织接入应提供自己的 `product_categories.json`，**不得沿用任何他人的型号体系**。

---

## 规则结构（按此填写）

| 字段 | 说明 |
|:--|:--|
| `categories` | 品类 → 匹配规则的**有序**列表（顺序即优先级） |
| `accessories` | 配件品类（优先于整机判定） |
| `series_extract` | 系列前缀提取正则（可选·覆盖默认） |
| `neutral_category` | 无法归类时的返回值（默认 `"未分类"`） |

## 🛑 禁止写入

- 任何**他组织**的产品型号/系列（它们属各自组织的业务资产）
- 任何客户名/订单号/内部编号