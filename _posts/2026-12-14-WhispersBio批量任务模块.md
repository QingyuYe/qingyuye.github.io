---
title: WhispersBio｜批量任务模块
date: 2026-12-14
type: 工具函数
summary: 按具名基因集合或结果文件批量调用模块函数，保留每项状态和输出位置。
tags:
- WhispersBio
- R
- Python
- 函数文档
published: true
hide_sidebar: true
permalink: /tools/batch/
tools_module: batch
tools_language: R · Python
tools_version: 0.1.0
---

{% include whispersbio_module_nav.html %}
## 模块职责

按具名基因集合或结果文件批量调用模块函数，保留每项状态和输出位置。

R接收具名基因列表，返回每项的status/result/error。Python扫描输入目录一级，按不同后缀识别GO/KEGG结果，分别写入每个任务下的GO和KEGG目录，并返回批处理清单DataFrame、写出batch_manifest.csv。

默认遇错终止；启用continue_on_error后记录失败并继续。Python批处理在保存后关闭图形；共用参数与KEGG专用分类选项分开传递。

```python
from whispersbio import batch_plot_enrichment
manifest = batch_plot_enrichment("results", "plots", continue_on_error=True, kegg_options={"n_categories": 4})
```

旧批处理入口的自导入与固定sys.path已移除，改为包内相对导入。

## Python函数接口

### `batch_plot_enrichment`

`batch_plot_enrichment(input_dir, output_dir, go_suffix='.All.GO.list.txt', kegg_suffix='.All.KEGG.list.to.symbl.txt', continue_on_error=False, kegg_options=None, **kwargs)`

Plot matching files nonrecursively; GO/KEGG use separate output folders.

Common plot keyword arguments: n_pathways, score, pvalue, padj, qvalue.
Errors raise by default; continue_on_error=True records failures in the manifest.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `input_dir` | `必填` | 扫描目录，只扫描当前一级。 |
| `output_dir` | `必填` | 输出目录；Cell Ranger中对应--output-dir。 |
| `go_suffix` | `'.All.GO.list.txt'` | 识别GO文件的后缀。 |
| `kegg_suffix` | `'.All.KEGG.list.to.symbl.txt'` | 识别KEGG文件的后缀，须与GO后缀不同。 |
| `continue_on_error` | `False` | 遇错后是否继续，并保存失败记录。 |
| `kegg_options` | `None` | 仅传递给KEGG绘图的分类/合并图选项字典。 |
| `kwargs` | `必填` | 公共绘图参数：n_pathways、score、pvalue、padj、qvalue。 |

返回值与注意事项见该函数说明及下方模块约定。
### `from_foldfile_to_enrich_analysis`

`from_foldfile_to_enrich_analysis(indir, go_suffix='.All.GO.list.txt', kegg_suffix='.All.KEGG.list.to.symbl.txt', outdir='Enrich_Results', pcut=0.05, padjcut=1, qcut=1, n_cat=5, n_pathway=10, credence='pvalue', cat='category', specified=None)`

Legacy directory entry; forwards common and KEGG-specific selections separately.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `indir` | `必填` | 旧接口输入目录。 |
| `go_suffix` | `'.All.GO.list.txt'` | 识别GO文件的后缀。 |
| `kegg_suffix` | `'.All.KEGG.list.to.symbl.txt'` | 识别KEGG文件的后缀，须与GO后缀不同。 |
| `outdir` | `'Enrich_Results'` | 可选输出目录；None/NULL时保留内存结果。 |
| `pcut` | `0.05` | 旧接口原始P阈值。 |
| `padjcut` | `1` | 旧接口校正P阈值。 |
| `qcut` | `1` | 旧接口q值阈值。 |
| `n_cat` | `5` | 旧接口自动分类数。 |
| `n_pathway` | `10` | 旧接口每类通路数。 |
| `credence` | `'pvalue'` | 旧接口的排序和-log10绘图统计列。 |
| `cat` | `'category'` | 旧接口KEGG分类列。 |
| `specified` | `None` | 旧接口指定分类。 |

返回值与注意事项见该函数说明及下方模块约定。
## R函数接口

### `batch_enrichment`

`batch_enrichment(gene_sets, org_db, organism = NULL, from_type = "SYMBOL", universe = NULL, outdir = NULL, continue_on_error = FALSE, ...)`

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `gene_sets` | `必填` | 具有唯一名称的基因向量列表。 |
| `org_db` | `必填` | 已安装OrgDb包名，或已经加载的OrgDb对象。 |
| `organism` | `NULL` | KEGG物种代码；例如hsa、mmu、mcc。 |
| `from_type` | `"SYMBOL"` | 来源注释标识类型，例如SYMBOL、ENSEMBL或ENTREZID。 |
| `universe` | `NULL` | 实际可测试基因背景；必须与输入标识类型一致。NULL使用底层注释背景。 |
| `outdir` | `NULL` | 可选输出目录；None/NULL时保留内存结果。 |
| `continue_on_error` | `FALSE` | 遇错后是否继续，并保存失败记录。 |
| `...` | `必填` | 传递到下层富集函数的公共参数；具体见函数说明。 |

{% include whispersbio_module_nav.html %}
