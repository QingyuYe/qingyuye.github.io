---
title: WhispersBio｜GTF注释解析模块
date: 2026-12-14
type: 工具函数
summary: 从GTF读取基因组注释，按特征筛选并展开属性，返回可复用表格。
tags:
- WhispersBio
- R
- Python
- 函数文档
published: true
hide_sidebar: true
permalink: /tools/gtf/
tools_module: gtf
tools_language: Python
tools_version: 0.1.0
---

{% include whispersbio_module_nav.html %}
## 模块职责

从GTF读取基因组注释，按特征筛选并展开属性，返回可复用表格。

新接口`read_gtf()`只返回DataFrame，不创建数据库或输出文件。支持普通及gzip GTF，保留原始记录，坐标保持GTF的1-based闭区间。重复属性键使用分号连接；属性列不得与固定列冲突。旧入口额外导出CSV。

```python
from whispersbio import read_gtf
genes = read_gtf("reference.gtf.gz", feature_type="gene")
```

原函数基于gffutils创建并删除固定名称SQLite数据库；新版直接逐行解析，不再推断或合并具有相同ID的记录。因此记录数按输入行计算。

## Python函数接口

### `read_gtf`

`read_gtf(path, feature_type='all', include_attributes=True, columns=None)`

Read plain/gzipped GTF into a DataFrame; retain 1-based inclusive coordinates.

Attributes are expanded into columns; repeated keys are joined with semicolons.
Input rows are retained, without inferring or merging gene/transcript records.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `path` | `必填` | 输入或输出文件路径；支持Path对象。 |
| `feature_type` | `'all'` | GTF特征类型；all保留所有记录，gene/transcript/exon等按第三列筛选。 |
| `include_attributes` | `True` | 是否将GTF属性展开为独立列。 |
| `columns` | `None` | 要保留的列；未知列报错。 |

返回值与注意事项见该函数说明及下方模块约定。
### `fromGTF_to_dataframe`

`fromGTF_to_dataframe(GTF_path, result_path='.', feature_type='all', include_attributes=True, col=None)`

Legacy GTF export; no longer creates or deletes a fixed SQLite file.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `GTF_path` | `必填` | 旧入口的GTF输入路径。 |
| `result_path` | `'.'` | 旧入口的导出目录，写出gtf_full_features.csv。 |
| `feature_type` | `'all'` | GTF特征类型；all保留所有记录，gene/transcript/exon等按第三列筛选。 |
| `include_attributes` | `True` | 是否将GTF属性展开为独立列。 |
| `col` | `None` | 旧入口的保留列；无效列警告并忽略。 |

返回值与注意事项见该函数说明及下方模块约定。

{% include whispersbio_module_nav.html %}
