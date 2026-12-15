---
layout: post
title: 把生信分析环境整理成可复用的Conda YAML
date: '2026-12-15'
type: 生信实践
summary: 按分析任务维护18份Conda环境定义，记录Conda、Pip与R包版本，并提供创建方法和轻量下载。
tags:
- Conda
- 环境管理
- 生信工具
- 分析复现
published: true
hide_sidebar: true
permalink: /conda-environment-catalog/
---

我把日常分析使用的环境按任务整理成18份Conda环境定义，覆盖单细胞预处理、表达分析、染色质可及性、轨迹、富集、序列基序及机器学习。每份YAML记录Conda与Pip依赖；R包版本表补充R内安装或升级的实际版本。

这次资源采用文本定义发布，全部定义与说明打包后约 **87.6 KB**。安装时，Conda和Pip按照定义从软件源获取依赖。[运行环境资源页](/resources/environments/)提供单环境下载、预览和完整定义包。

## 按分析任务选择环境

环境名称保留原有标识，说明与版本来自实际导出的包信息。`zc_seuratv4_1`中实际安装的是Seurat 4.3.0；`tools_monocle2`是当前保留的R基础依赖环境；`zc_SCENIC`当前保留R/Python基础依赖。选择时以表中的软件清单为准。

| 环境 | 作用 | 主要版本 | 下载 |
| --- | --- | --- | --- |
| `cellbender` | 液滴背景RNA去除 | CellBender 0.3.2；PyTorch 1.13.1 | [YAML](/assets/resources/environments/2026-12-15/cellbender.environment.yml) |
| `sc_CellDTAnalysis` | Seurat、Scanpy及调控与轨迹工具 | Seurat 4.3.0.1；Scanpy 1.10.3；pySCENIC 0.12.1 | [YAML](/assets/resources/environments/2026-12-15/sc_CellDTAnalysis.environment.yml) |
| `tools_Enrichanalysis` | 基因集富集分析 | clusterProfiler 4.2.0 | [YAML](/assets/resources/environments/2026-12-15/tools_Enrichanalysis.environment.yml) |
| `tools_Maestro` | MAESTRO与单细胞多组学处理 | MAESTRO 1.5.0；Seurat 4.1.1；Signac 1.1.1 | [YAML](/assets/resources/environments/2026-12-15/tools_Maestro.environment.yml) |
| `tools_meme` | 序列基序分析 | MEME 5.5.8 | [YAML](/assets/resources/environments/2026-12-15/tools_meme.environment.yml) |
| `tools_monocle2` | 历史R基础环境 | R 4.3.1；未检出monocle包 | [YAML](/assets/resources/environments/2026-12-15/tools_monocle2.environment.yml) |
| `tools_sceasy` | Seurat/AnnData对象转换 | sceasy 0.0.7；Seurat 5.3.0 | [YAML](/assets/resources/environments/2026-12-15/tools_sceasy.environment.yml) |
| `zc_BulkRNAseq` | Bulk RNA-seq差异表达分析 | DESeq2 1.38.0 | [YAML](/assets/resources/environments/2026-12-15/zc_BulkRNAseq.environment.yml) |
| `zc_OrthoFinder` | 同源基因与基因家族分析 | OrthoFinder 3.1.5 | [YAML](/assets/resources/environments/2026-12-15/zc_OrthoFinder.environment.yml) |
| `zc_SCENIC` | 调控分析的R/Python基础依赖 | R 4.5.3；未检出SCENIC或pySCENIC主程序 | [YAML](/assets/resources/environments/2026-12-15/zc_SCENIC.environment.yml) |
| `zc_protein_prep` | 蛋白预处理脚本的Python基础依赖 | Python 3.9.23 | [YAML](/assets/resources/environments/2026-12-15/zc_protein_prep.environment.yml) |
| `zc_pytorch_3_11` | CPU版PyTorch计算 | PyTorch 2.6.0+cpu | [YAML](/assets/resources/environments/2026-12-15/zc_pytorch_3_11.environment.yml) |
| `zc_scATAC` | 单细胞ATAC分析 | Signac 1.8.0；Seurat 4.3.0 | [YAML](/assets/resources/environments/2026-12-15/zc_scATAC.environment.yml) |
| `zc_scanpy` | 单细胞表达与RNA velocity | Scanpy 1.11.2；scVelo 0.2.5 | [YAML](/assets/resources/environments/2026-12-15/zc_scanpy.environment.yml) |
| `zc_sccustomize` | 单细胞对象整理与绘图 | scCustomize 3.2.0；Seurat 5.3.0 | [YAML](/assets/resources/environments/2026-12-15/zc_sccustomize.environment.yml) |
| `zc_scmonocle2` | Monocle 2轨迹分析 | monocle 2.26.0；Seurat 5.1.0 | [YAML](/assets/resources/environments/2026-12-15/zc_scmonocle2.environment.yml) |
| `zc_scmonocle3` | Monocle 3轨迹分析 | monocle3 1.4.26；Seurat 5.5.0 | [YAML](/assets/resources/environments/2026-12-15/zc_scmonocle3.environment.yml) |
| `zc_seuratv4_1` | Seurat 4系列分析 | 实际Seurat 4.3.0；SeuratObject 4.1.3 | [YAML](/assets/resources/environments/2026-12-15/zc_seuratv4_1.environment.yml) |

## 从YAML创建一个环境

下载需要的环境定义，在文件所在目录执行：

```bash
# 用新名称创建，避免与已有分析环境重名。
conda env create -f zc_scanpy.environment.yml -n scanpy_rebuild
conda activate scanpy_rebuild
python -c 'import scanpy; print(scanpy.__version__)'
```

也可以直接指定环境执行程序，便于脚本调用：

```bash
conda run -n scanpy_rebuild python analysis.py
conda run -n seurat_rebuild Rscript analysis.R
```

上面的第二条调用示例对应已创建的`seurat_rebuild`环境。18份定义均来自Linux x86_64环境，适合在同平台重建；Windows可以使用WSL2的Linux终端。创建过程中需要连接Conda与Pip软件源。Conda官方提供的[`conda env create -f`](https://docs.conda.io/projects/conda/en/stable/commands/env/create.html)支持读取YAML并通过`-n`指定新环境名称。

## YAML与R版本表分别记录什么

YAML包含环境名称、软件频道和依赖列表。导出时移除了构建号、本机`prefix`、源码目录以及环境变量；频道采用公开的标准名称。Pip的本地源码引用转换为已安装包的名称与版本，CPU版PyTorch同时保留对应的软件源选项。

R内通过`install.packages()`、Bioconductor或GitHub安装的包，可能在Conda之外升级。因此，带有R的环境另外提供`R_packages.tsv`，记录包名、实际版本与来源类别。创建环境后，可按所用分析脚本检查对应R包：

```bash
conda run -n seurat_rebuild Rscript -e 'packageVersion("Seurat")'
conda run -n seurat_rebuild Rscript -e 'sessionInfo()'
```

R版本表用于补充核对R内另行安装或升级的依赖；这些版本表随YAML一起保存。研究脚本的输入数据、参考索引和工具参数继续由对应项目管理。

## 以后如何更新

安装或升级了分析依赖后，重新导出对应环境，并更新资源清单：

```bash
# 导出当前Conda/Pip依赖，随后移除末尾的本机prefix再发布。
conda env export -n my_analysis --no-builds > my_analysis.environment.yml

# 在R中记录当前可见库的实际包版本。
Rscript -e 'x <- installed.packages(); write.table(x[, c("Package", "Version")], "my_analysis.R_packages.tsv", sep="\t", row.names=FALSE, quote=FALSE)'
```

如果需要一份只记录手动指定依赖的精简定义，可使用`conda env export -n my_analysis --from-history`。这一模式记录的范围与完整导出不同，适合维护项目的直接依赖；具体选项见[Conda导出文档](https://docs.conda.io/projects/conda/en/stable/commands/env/export.html)。

## 下载与校验

- [全部环境定义与版本表](/assets/resources/environments/conda-environment-definitions-2026-12-15.zip)
- [环境目录JSON](/assets/resources/environments/2026-12-15/environment-catalog.json)
- [SHA256清单](/assets/resources/environments/2026-12-15/SHA256SUMS.txt)

解压完整定义包后，在该目录执行：

```bash
sha256sum -c SHA256SUMS.txt
```

这次整理同时检查了已有18个环境归档的SHA256、gzip CRC与tar结构，均通过。本次定义已完成语法、路径及清单校验；在新机器上创建后，可以按上面的命令检查所需工具版本。
