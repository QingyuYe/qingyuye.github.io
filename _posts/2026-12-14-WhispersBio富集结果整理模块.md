---
title: WhispersBio｜富集结果整理模块
date: 2026-12-14
type: 工具函数
summary: 读取现有结果表，区分原始P、校正P与q值，筛选并选取代表条目。
tags:
- WhispersBio
- R
- Python
- 函数文档
published: true
hide_sidebar: true
permalink: /tools/results/
tools_module: results
tools_language: R · Python
tools_version: 0.1.0
---

{% include whispersbio_module_nav.html %}
## 模块职责

读取现有结果表，区分原始P、校正P与q值，筛选并选取代表条目。

Python返回DataFrame，分类选择返回“分类名→DataFrame”字典；R返回data.frame，写出函数仅负责UTF-8 CSV。结果文件须含ID与Description，启用的统计阈值必须有对应列。

新接口默认`padj=0.05`，原始P和q值过滤关闭。None/NULL关闭该项；q值过滤启用时，缺失q值不通过。函数不会重算P值。分类先按条目频数选取，再按score升序选每类前n条。

```python
from whispersbio import filter_enrichment
selected = filter_enrichment(results, padj=0.05, qvalue=None)
```

Python文本表自动识别逗号/制表符，避免原始文件扩展名为txt但内容为CSV时误读。

## Python函数接口

### `read_enrichment`

`read_enrichment(table)`

Read a CSV/TSV or copy a DataFrame; require ID and Description columns.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `table` | `必填` | DataFrame或CSV/TSV结果文件；文本文件自动识别逗号或制表符。 |

返回值与注意事项见该函数说明及下方模块约定。
### `filter_enrichment`

`filter_enrichment(table, pvalue=None, padj=0.05, qvalue=None)`

Filter existing statistical columns; None disables that filter, without recomputing P values.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `table` | `必填` | DataFrame或CSV/TSV结果文件；文本文件自动识别逗号或制表符。 |
| `pvalue` | `None` | 原始P筛选上限；None/NULL不启用。 |
| `padj` | `0.05` | p.adjust筛选上限；None/NULL不启用。 |
| `qvalue` | `None` | qvalue筛选上限；None/NULL不启用；启用时缺失q值不通过。 |

返回值与注意事项见该函数说明及下方模块约定。
### `select_categories`

`select_categories(table, category='category', categories=None, n_categories=5, n_pathways=10, score='p.adjust')`

Select categories by frequency, then pathways by ascending statistical score.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `table` | `必填` | DataFrame或CSV/TSV结果文件；文本文件自动识别逗号或制表符。 |
| `category` | `'category'` | KEGG分类列：category或subcategory。 |
| `categories` | `None` | 指定分类名称或列表；None时按频数选前n_categories个。 |
| `n_categories` | `5` | 自动选择的分类数量。 |
| `n_pathways` | `10` | 每类最多展示的通路数量。 |
| `score` | `'p.adjust'` | 排序及-log10绘图的统计列；pvalue、p.adjust或qvalue等概率列。 |

返回值与注意事项见该函数说明及下方模块约定。
## R函数接口

### `filter_enrichment`

`filter_enrichment(result, pvalue = NULL, padj = 0.05, qvalue = NULL)`

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `result` | `必填` | 已有结果表或clusterProfiler对象。 |
| `pvalue` | `NULL` | 原始P筛选上限；None/NULL不启用。 |
| `padj` | `0.05` | p.adjust筛选上限；None/NULL不启用。 |
| `qvalue` | `NULL` | qvalue筛选上限；None/NULL不启用；启用时缺失q值不通过。 |

### `write_enrichment`

`write_enrichment(result, path)`

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `result` | `必填` | 已有结果表或clusterProfiler对象。 |
| `path` | `必填` | 输入或输出文件路径；支持Path对象。 |

{% include whispersbio_module_nav.html %}
