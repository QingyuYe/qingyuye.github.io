---
title: WhispersBio｜基因标识转换模块
date: 2026-12-14
type: 工具函数
summary: 处理Ensembl、Symbol、Entrez等标识及映射歧义，保留可审计结果。
tags:
- WhispersBio
- R
- Python
- 函数文档
published: true
hide_sidebar: true
permalink: /tools/mapping/
tools_module: mapping
tools_language: R · Python
tools_version: 0.1.0
---

{% include whispersbio_module_nav.html %}
## 模块职责

处理Ensembl、Symbol、Entrez等标识及映射歧义，保留可审计结果。

Python的`map_gene_names()`返回`MappingResult`，包含`data`、`mapping`、`unmapped`、`duplicates`四个表。重复目标基因可以保留、取首行或按显式数值列总和选代表行，不直接修改输入。来源ID一对多默认报错，可显式选择first。旧入口返回转换后DataFrame。

R的`load_orgdb()`返回明确选定的OrgDb；`map_gene_ids()`返回来源/目标两列表，保留一对多映射，无匹配时目标为NA。AnnotationHub必须明确选择资源编号。

```python
from whispersbio import map_gene_names
converted = map_gene_names(expression, "gene", mapping, duplicates="max_sum", value_columns=["sample1", "sample2"])
```

```r
db <- WhispersBioR::load_orgdb("org.Hs.eg.db")
ids <- WhispersBioR::map_gene_ids(c("TP53", "BRCA1"), db)
```

表达矩阵不能默认因同名基因直接求和或删行；应根据来源ID关系明确指定处理方式。

## Python函数接口

### `map_gene_names`

`map_gene_names(data, column, mapping, source='gene_id', target='gene_name', duplicates='keep', unmapped='keep', value_columns=None, mapping_policy='error')`

Map one data column without modifying the input.

duplicates: keep/first/max_sum; unmapped: keep/drop/error.
mapping_policy: error/first for one source mapping to multiple targets.
max_sum selects by explicit numeric value_columns, or all numeric columns.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `data` | `必填` | 输入DataFrame；函数内部复制，不修改原对象。 |
| `column` | `必填` | 输入数据中待转换的基因列。 |
| `mapping` | `必填` | 映射表DataFrame或CSV路径。 |
| `source` | `'gene_id'` | 映射表中的来源标识列。 |
| `target` | `'gene_name'` | 映射表中的目标标识列。 |
| `duplicates` | `'keep'` | 转换后同名基因处理：keep、first或max_sum。 |
| `unmapped` | `'keep'` | 无映射处理：keep、drop或error。 |
| `value_columns` | `None` | max_sum选择保留行时使用的数值列；建议显式指定表达量列。 |
| `mapping_policy` | `'error'` | 来源ID一对多时采用error或显式first。 |

返回值与注意事项见该函数说明及下方模块约定。
### `GeneName_Trans`

`GeneName_Trans(df, oldName, map_df, Genefrom='gene_id', Geneto='gene_name', Delete_duplicates=False, outname=None, dup_outname=None)`

Legacy mapping returns a DataFrame; duplicate mappings use the first match explicitly.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `df` | `必填` | 输入DataFrame。 |
| `oldName` | `必填` | 旧入口的待转换基因列。 |
| `map_df` | `必填` | 旧入口的映射表或CSV路径。 |
| `Genefrom` | `'gene_id'` | 映射来源列。 |
| `Geneto` | `'gene_name'` | 映射目标列。 |
| `Delete_duplicates` | `False` | 是否按数值总和选取同名基因代表行。 |
| `outname` | `None` | 可选转换数据CSV路径或文件名前缀。 |
| `dup_outname` | `None` | 可选重复基因明细CSV路径。 |

返回值与注意事项见该函数说明及下方模块约定。
## R函数接口

### `load_orgdb`

`load_orgdb(package = NULL, hub_id = NULL)`

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `package` | `NULL` | 明确指定的已安装OrgDb包名。 |
| `hub_id` | `NULL` | 一个明确的AnnotationHub资源编号，例如AH加数字；与package二选一。 |

### `map_gene_ids`

`map_gene_ids(genes, org_db, from_type = "SYMBOL", to_type = "ENTREZID", drop_unmapped = FALSE)`

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `genes` | `必填` | 基因标识向量；应与key_type/from_type一致。 |
| `org_db` | `必填` | 已安装OrgDb包名，或已经加载的OrgDb对象。 |
| `from_type` | `"SYMBOL"` | 来源注释标识类型，例如SYMBOL、ENSEMBL或ENTREZID。 |
| `to_type` | `"ENTREZID"` | 目标注释标识类型；保留一对多映射。 |
| `drop_unmapped` | `FALSE` | 是否移除目标ID为NA的行。 |

{% include whispersbio_module_nav.html %}
