---
layout: page
title: "WhispersBio｜工具与函数导航"
permalink: /tools/
hide_sidebar: true
description: "WhispersBioR与whispersbio的安装、快速使用及功能模块索引。"
---

<div class="tools-intro">
  <span class="type-badge">v0.1.0 · R &amp; Python</span>
  <p>将日常生信分析中的可复用操作整理为独立函数。按功能选择模块，查看参数、返回值和示例，再组合到自己的分析中。</p>
  <div class="tools-quick-links"><a href="#modules">查找功能</a><a href="#install-r">安装R包</a><a href="#install-python">安装Python包</a><a href="{{ '/resources/#whispersbio' | relative_url }}">资源下载</a></div>
</div>

<a id="modules"></a>

## 按功能查找模块

<div class="tools-module-grid">
{% for module in site.data.whispersbio.modules %}
  <a class="tools-module-card" href="{{ module.url | relative_url }}"><span class="software-card-meta">{{ module.language | escape }}</span><h3>{{ module.title | escape }}</h3><p>{{ module.summary | escape }}</p><span class="tools-card-more">函数、参数与示例 →</span></a>
{% endfor %}
</div>

## 两个包如何分工

| 软件包 | 主要功能 | 返回结果 |
| --- | --- | --- |
| `WhispersBioR` | 注释数据库、ID映射、GO/KEGG计算、结果过滤、ggplot与批处理 | data.frame、enrichResult、ggplot或具名结果列表 |
| `whispersbio` | GTF解析、表格映射、分类绘图、目录批处理、上游软件调用 | DataFrame、映射审计对象、图形结果或命令计划 |

两个包可独立安装，通过CSV/TSV交换结果。模块说明分别列出每个函数的默认值、输入要求、返回结构和使用示例。

<a id="install-r"></a>

## 安装WhispersBioR

需要R 4.1或更新版本。先准备当前分析需要的依赖，再安装本页提供的R源码包。

```r
if (!requireNamespace("BiocManager", quietly=TRUE)) install.packages("BiocManager")
BiocManager::install(c("AnnotationDbi", "clusterProfiler", "org.Hs.eg.db"))
install.packages("ggplot2")
install.packages("https://qingyuye.github.io/assets/resources/WhispersBioR_0.1.0.tar.gz", repos=NULL, type="source")
library(WhispersBioR)
packageVersion("WhispersBioR")
```

`org.Hs.eg.db`用于下方人类基因示例，实际分析按物种选择对应OrgDb。使用AH编号加载注释时，另安装`AnnotationHub`。KEGG分析需要访问其数据服务；本地GO分析使用已安装的注释数据库。

也可以先在[资源区]({{ '/resources/#whispersbio' | relative_url }})下载，再运行：

```r
install.packages("WhispersBioR_0.1.0.tar.gz", repos=NULL, type="source")
```

### 第一个R示例：明确映射来源与目标

```r
library(WhispersBioR)
db <- load_orgdb(package="org.Hs.eg.db")
ids <- map_gene_ids(c("TP53", "BRCA1", "EGFR"), db, from_type="SYMBOL", to_type="ENTREZID")
ids
```

继续做富集时，使用与输入基因一致类型的可测试背景，具体见[富集计算模块]({{ '/tools/enrichment/' | relative_url }})。通过`?map_gene_ids`或`?enrich_go`可在R中阅读帮助。

<a id="install-python"></a>

## 安装whispersbio

需要Python 3.10或更新版本。安装命令会同时处理pandas、NumPy和Matplotlib依赖。

```bash
python -m pip install "https://qingyuye.github.io/assets/resources/whispersbio-0.1.0-py3-none-any.whl"
python -c "import whispersbio; print(whispersbio.__version__)"
```

下载到本地后，也可以运行：

```bash
python -m pip install whispersbio-0.1.0-py3-none-any.whl
```

### 第一个Python示例：转换并检查基因名称

```python
import pandas as pd
from whispersbio import map_gene_names
expression = pd.DataFrame({"gene": ["g1", "g2"], "sample1": [5, 8]})
mapping = pd.DataFrame({"gene_id": ["g1", "g2"], "gene_name": ["GENE_A", "GENE_B"]})
result = map_gene_names(expression, "gene", mapping)
print(result.data)
print(result.unmapped)
```

`result.data`是转换后的表；`result.unmapped`记录未匹配项，`result.duplicates`记录同名目标基因。GTF、分类绘图和批处理可分别进入对应模块使用。

<a id="external-tools"></a>

## 外部软件如何调用

Cell Ranger、DNBC4tools和HISAT2由调用接口生成参数。应将Python包安装在工具所在的环境，或把生成的命令用于相应机器；安装Python包本身不会安装这些工具。

```python
from whispersbio import cellranger_count
plan = cellranger_count("sample01", "reference", "fastqs", cores=8, memory_gb=32)
print(plan.command)
```

默认返回`CommandPlan`，可先查看命令和工作目录。确认输入及运行环境后，调用`plan.run(dry_run=False, log_file="sample01.log")`执行。此接口不自动连接SSH或提交Slurm；完整参数见[外部软件调用模块]({{ '/tools/external/' | relative_url }})。

## 统计与绘图约定

- 新接口默认按`p.adjust≤0.05`筛选，原始P与q值过滤可单独启用；旧函数入口保留原来的阈值，模块文档中分别列出。
- 新绘图统一使用Arial regular、6pt，Python样式设置仅在局部生效。服务器导图时需准备Arial字体；没有图形界面的环境可设置`MPLBACKEND=Agg`。
- 参考基因组、原始测序文件及实际可测试背景由调用者提供，不随软件包分发。

## 版本与验证

当前版本为0.1.0：R包有9个导出函数，Python有17个函数入口（含旧名称兼容入口）。R包安装、注释映射、GO离线测试和`R CMD check`通过；Python安装包验证及12项离线测试通过。外部接口根据Cell Ranger 9.0.1、DNBC4tools 2.1.3和HISAT2 2.1.0的实际帮助参数核对；真实测序任务及联网KEGG计算尚未作为本版验证任务运行。

<a id="downloads"></a>

## 下载与版本校验

{% include software_downloads.html %}

软件包也统一收录在[RESOURCES资源页]({{ '/resources/#whispersbio' | relative_url }})。
