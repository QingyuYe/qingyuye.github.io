---
title: WhispersBio｜富集计算模块
date: 2026-12-14
type: 工具函数
summary: 在R中执行GO和KEGG过度代表分析，并记录输入与背景映射。
tags:
- WhispersBio
- R
- Python
- 函数文档
published: true
hide_sidebar: true
permalink: /tools/enrichment/
tools_module: enrichment
tools_language: R
tools_version: 0.1.0
---

{% include whispersbio_module_nav.html %}
## 模块职责

在R中执行GO和KEGG过度代表分析，并记录输入与背景映射。

`enrich_go()`和`enrich_kegg()`返回clusterProfiler的`enrichResult`，底层无结果时可返回NULL。`run_enrichment()`返回`mapping`、`universe_mapping`、`GO`、`KEGG`。基因和背景使用一致的来源标识；一对多映射保留在审计表，送入计算的Entrez ID去重。

默认收集较完整结果：`pvalue_cutoff=1`、`qvalue_cutoff=1`，BH校正，基因集大小10–500；展示阈值由结果整理模块单独控制。实际可检验范围仍受底层引擎的注释和缺失q值处理影响。默认GO ontology为ALL，KEGG输入格式为ncbi-geneid。

```r
result <- WhispersBioR::run_enrichment(genes, db, organism="hsa", universe=tested_genes)
```

GO使用已安装OrgDb；KEGG根据clusterProfiler配置访问相应资源。未设置代理、账号或服务器固定路径。旧脚本中的`Speciesname`未定义及AnnotationHub查询结果选择不明确，在新接口中改为显式参数。

## R函数接口

### `enrich_go`

`enrich_go(genes, org_db, key_type = "ENTREZID", universe = NULL, ontology = "ALL", pvalue_cutoff = 1, qvalue_cutoff = 1, p_adjust_method = "BH", min_size = 10L, max_size = 500L, readable = TRUE)`

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `genes` | `必填` | 基因标识向量；应与key_type/from_type一致。 |
| `org_db` | `必填` | 已安装OrgDb包名，或已经加载的OrgDb对象。 |
| `key_type` | `"ENTREZID"` | 输入基因及背景所用的标识类型；GO为OrgDb键，KEGG为其支持的标识格式。 |
| `universe` | `NULL` | 实际可测试基因背景；必须与输入标识类型一致。NULL使用底层注释背景。 |
| `ontology` | `"ALL"` | GO类别：ALL、BP、CC或MF。 |
| `pvalue_cutoff` | `1` | 传给富集引擎的P值阈值。 |
| `qvalue_cutoff` | `1` | 传给富集引擎的q值阈值。 |
| `p_adjust_method` | `"BH"` | 传给富集引擎的多重检验校正方法。 |
| `min_size` | `10L` | 纳入检验的基因集合大小下限。 |
| `max_size` | `500L` | 纳入检验的基因集合大小上限。 |
| `readable` | `TRUE` | GO结果是否转换为可读基因符号。 |

### `enrich_kegg`

`enrich_kegg(genes, organism, key_type = "ncbi-geneid", universe = NULL, pvalue_cutoff = 1, qvalue_cutoff = 1, p_adjust_method = "BH", min_size = 10L, max_size = 500L)`

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `genes` | `必填` | 基因标识向量；应与key_type/from_type一致。 |
| `organism` | `必填` | KEGG物种代码；例如hsa、mmu、mcc。 |
| `key_type` | `"ncbi-geneid"` | 输入基因及背景所用的标识类型；GO为OrgDb键，KEGG为其支持的标识格式。 |
| `universe` | `NULL` | 实际可测试基因背景；必须与输入标识类型一致。NULL使用底层注释背景。 |
| `pvalue_cutoff` | `1` | 传给富集引擎的P值阈值。 |
| `qvalue_cutoff` | `1` | 传给富集引擎的q值阈值。 |
| `p_adjust_method` | `"BH"` | 传给富集引擎的多重检验校正方法。 |
| `min_size` | `10L` | 纳入检验的基因集合大小下限。 |
| `max_size` | `500L` | 纳入检验的基因集合大小上限。 |

### `run_enrichment`

`run_enrichment(genes, org_db, organism = NULL, from_type = "SYMBOL", universe = NULL, run_go = TRUE, run_kegg = TRUE, ...)`

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `genes` | `必填` | 基因标识向量；应与key_type/from_type一致。 |
| `org_db` | `必填` | 已安装OrgDb包名，或已经加载的OrgDb对象。 |
| `organism` | `NULL` | KEGG物种代码；例如hsa、mmu、mcc。 |
| `from_type` | `"SYMBOL"` | 来源注释标识类型，例如SYMBOL、ENSEMBL或ENTREZID。 |
| `universe` | `NULL` | 实际可测试基因背景；必须与输入标识类型一致。NULL使用底层注释背景。 |
| `run_go` | `TRUE` | 是否执行GO。 |
| `run_kegg` | `TRUE` | 是否执行KEGG。 |
| `...` | `必填` | 传递到下层富集函数的公共参数；具体见函数说明。 |

{% include whispersbio_module_nav.html %}
