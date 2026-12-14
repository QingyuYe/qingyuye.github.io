---
title: WhispersBio｜富集分类绘图模块
date: 2026-12-14
type: 工具函数
summary: 将GO本体或KEGG分类转换为返回图形对象的独立可视化函数。
tags:
- WhispersBio
- R
- Python
- 函数文档
published: true
hide_sidebar: true
permalink: /tools/plotting/
tools_module: plotting
tools_language: R · Python
tools_version: 0.1.0
---

{% include whispersbio_module_nav.html %}
## 模块职责

将GO本体或KEGG分类转换为返回图形对象的独立可视化函数。

Python新接口返回`PlotResult`：`filtered`、`selected`、`figures`、`files`。默认不写文件，提供outdir才导出选中表及PDF/PNG。GO按BP/CC/MF，KEGG按category/subcategory；可额外返回合并图。使用完图形后可由调用方关闭。

R返回ggplot对象，由调用方决定保存路径与尺寸。全部新绘图使用Arial regular、6pt；Python在局部rc_context中设置样式，不修改会话全局风格。运行环境需提供Arial字体。

score绘制为-log10，0概率以浮点最小正值截断，保证有限坐标；缺失score不显示。空筛选返回空Python图集合，R绘图函数明确报出无条目。

```python
from whispersbio import plot_kegg_categories
figures = plot_kegg_categories(results, category="category", n_pathways=8, outdir="figures")
```

旧入口保留`pcut=0.05,padjcut=1,qcut=1,credence="pvalue"`。与新接口默认校正P筛选不同，调用时应明确选择口径。

## Python函数接口

### `plot_go_categories`

`plot_go_categories(table, n_pathways=10, score='p.adjust', pvalue=None, padj=0.05, qvalue=None, outdir=None)`

Return separate GO BP/CC/MF plots and selected tables.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `table` | `必填` | DataFrame或CSV/TSV结果文件；文本文件自动识别逗号或制表符。 |
| `n_pathways` | `10` | 每类最多展示的通路数量。 |
| `score` | `'p.adjust'` | 排序及-log10绘图的统计列；pvalue、p.adjust或qvalue等概率列。 |
| `pvalue` | `None` | 原始P筛选上限；None/NULL不启用。 |
| `padj` | `0.05` | p.adjust筛选上限；None/NULL不启用。 |
| `qvalue` | `None` | qvalue筛选上限；None/NULL不启用；启用时缺失q值不通过。 |
| `outdir` | `None` | 可选输出目录；None/NULL时保留内存结果。 |

返回值与注意事项见该函数说明及下方模块约定。
### `plot_kegg_categories`

`plot_kegg_categories(table, category='category', categories=None, n_categories=5, n_pathways=10, score='p.adjust', pvalue=None, padj=0.05, qvalue=None, outdir=None, combined=True)`

Return KEGG category plots and selected tables; write files only if outdir is given.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `table` | `必填` | DataFrame或CSV/TSV结果文件；文本文件自动识别逗号或制表符。 |
| `category` | `'category'` | KEGG分类列：category或subcategory。 |
| `categories` | `None` | 指定分类名称或列表；None时按频数选前n_categories个。 |
| `n_categories` | `5` | 自动选择的分类数量。 |
| `n_pathways` | `10` | 每类最多展示的通路数量。 |
| `score` | `'p.adjust'` | 排序及-log10绘图的统计列；pvalue、p.adjust或qvalue等概率列。 |
| `pvalue` | `None` | 原始P筛选上限；None/NULL不启用。 |
| `padj` | `0.05` | p.adjust筛选上限；None/NULL不启用。 |
| `qvalue` | `None` | qvalue筛选上限；None/NULL不启用；启用时缺失q值不通过。 |
| `outdir` | `None` | 可选输出目录；None/NULL时保留内存结果。 |
| `combined` | `True` | 是否额外生成KEGG分类合并图。 |

返回值与注意事项见该函数说明及下方模块约定。
### `process_GO_category`

`process_GO_category(GOfile, pcut=0.05, padjcut=1, qcut=1, n_pathway=10, credence='pvalue', outdir='GO_barplot')`

Legacy GO parameters; now returns PlotResult.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `GOfile` | `必填` | GO结果文件。 |
| `pcut` | `0.05` | 旧接口原始P阈值。 |
| `padjcut` | `1` | 旧接口校正P阈值。 |
| `qcut` | `1` | 旧接口q值阈值。 |
| `n_pathway` | `10` | 旧接口每类通路数。 |
| `credence` | `'pvalue'` | 旧接口的排序和-log10绘图统计列。 |
| `outdir` | `'GO_barplot'` | 可选输出目录；None/NULL时保留内存结果。 |

返回值与注意事项见该函数说明及下方模块约定。
### `process_KEGG_category`

`process_KEGG_category(KEGGfile, pcut=0.05, padjcut=1, qcut=1, cat='category', specified=None, n_cat=5, n_pathway=10, credence='pvalue', outdir='KEGG_barplot_by_category')`

Legacy KEGG parameters; now returns PlotResult as well as writing files.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `KEGGfile` | `必填` | KEGG结果文件。 |
| `pcut` | `0.05` | 旧接口原始P阈值。 |
| `padjcut` | `1` | 旧接口校正P阈值。 |
| `qcut` | `1` | 旧接口q值阈值。 |
| `cat` | `'category'` | 旧接口KEGG分类列。 |
| `specified` | `None` | 旧接口指定分类。 |
| `n_cat` | `5` | 旧接口自动分类数。 |
| `n_pathway` | `10` | 旧接口每类通路数。 |
| `credence` | `'pvalue'` | 旧接口的排序和-log10绘图统计列。 |
| `outdir` | `'KEGG_barplot_by_category'` | 可选输出目录；None/NULL时保留内存结果。 |

返回值与注意事项见该函数说明及下方模块约定。
## R函数接口

### `plot_enrichment`

`plot_enrichment(result, score = "p.adjust", top = 10L, pvalue = NULL, padj = 0.05, qvalue = NULL)`

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `result` | `必填` | 已有结果表或clusterProfiler对象。 |
| `score` | `"p.adjust"` | 排序及-log10绘图的统计列；pvalue、p.adjust或qvalue等概率列。 |
| `top` | `10L` | R图中最多展示的条目数。 |
| `pvalue` | `NULL` | 原始P筛选上限；None/NULL不启用。 |
| `padj` | `0.05` | p.adjust筛选上限；None/NULL不启用。 |
| `qvalue` | `NULL` | qvalue筛选上限；None/NULL不启用；启用时缺失q值不通过。 |

{% include whispersbio_module_nav.html %}
