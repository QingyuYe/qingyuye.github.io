---
title: WhispersBio｜外部软件调用模块
date: 2026-12-14
type: 工具函数
summary: 通过结构化参数生成和调用测序上游工具命令。
tags:
- WhispersBio
- R
- Python
- 函数文档
published: true
hide_sidebar: true
permalink: /tools/external/
tools_module: external
tools_language: Python
tools_version: 0.1.0
---

{% include whispersbio_module_nav.html %}
## 模块职责

通过结构化参数生成和调用测序上游工具命令。

本模块在Python包中提供接口，工具仍由调用者安装和运行。已对服务器现有Cell Ranger 9.0.1、DNBC4tools 2.1.3、HISAT2 2.1.0的本机帮助逐项核对。

默认`dry_run=True`返回`CommandPlan(argv,cwd,expected_outputs)`。`plan.command`用于阅读；`plan.run(dry_run=False)`才真实执行。实际执行使用参数列表、shell=False，日志可追加到文件；非零退出码抛出CalledProcessError。不会自动安装软件、连接SSH或提交Slurm。

Cell Ranger count明确传入create-bam与include-introns。FASTQ列表顺序保留，双端读段数量校验。DNBC4tools不传expectcells时沿用工具默认值，HISAT2输出为SAM。资源参数是调用参数，不代表任何固定机器配置。

```python
from whispersbio import cellranger_count
plan = cellranger_count("sample01", "reference", "fastqs", cores=8, memory_gb=32)
print(plan.command)
```

外部命令在默认模式下不检查远端文件是否存在；真实执行依赖所在主机的路径、软件和数据。DNBC4tools输出布局依版本决定，因此未硬编码expected_outputs。

参数依据：[Cell Ranger 9官方命令参考](https://www.10xgenomics.com/support/software/cell-ranger/9.0/resources/cr-command-line-arguments)，以及已安装DNBC4tools/HISAT2的--help。

## Python函数接口

### `cellranger_count`

`cellranger_count(run_id, transcriptome, fastqs, sample=None, cores=8, memory_gb=32, create_bam=True, include_introns=True, expect_cells=None, force_cells=None, output_dir=None, executable='cellranger', cwd=None, dry_run=True, log_file=None)`

Build/run Cell Ranger 9.x count. Explicitly includes required --create-bam.

No cell-number override is passed unless specified; expect_cells and force_cells
are mutually exclusive. expected_outputs are relative to cwd unless absolute.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `run_id` | `必填` | Cell Ranger运行ID，1–64位字母、数字、下划线或连字符。 |
| `transcriptome` | `必填` | Cell Ranger兼容参考目录。 |
| `fastqs` | `必填` | FASTQ目录或目录列表。 |
| `sample` | `None` | FASTQ文件名前缀筛选；None不传此选项。 |
| `cores` | `8` | Cell Ranger最大本地核数。 |
| `memory_gb` | `32` | 内存上限，GB。 |
| `create_bam` | `True` | 明确控制BAM生成；Cell Ranger 9要求传此参数。 |
| `include_introns` | `True` | 是否纳入内含子读段；DNBC禁用时转为--no_introns。 |
| `expect_cells` | `None` | 可选预期细胞数；与force_cells互斥。 |
| `force_cells` | `None` | 可选强制细胞数；Cell Ranger要求至少10，与expect_cells互斥。 |
| `output_dir` | `None` | 输出目录；Cell Ranger中对应--output-dir。 |
| `executable` | `'cellranger'` | 可执行文件名或完整路径；不固定服务器安装路径。 |
| `cwd` | `None` | 运行工作目录；真实执行时必须已存在。 |
| `dry_run` | `True` | True只返回命令计划；False才执行。 |
| `log_file` | `None` | 真实执行时可选日志文件，合并标准输出和错误并追加。 |

返回值与注意事项见该函数说明及下方模块约定。
### `cellranger_mkref`

`cellranger_mkref(genome, fasta, gtf, threads=8, memory_gb=32, executable='cellranger', cwd=None, dry_run=True, log_file=None)`

Build/run a single-genome Cell Ranger reference; FASTA and GTF are explicit inputs.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `genome` | `必填` | Cell Ranger参考名称，同运行ID字符约束。 |
| `fasta` | `必填` | 参考基因组FASTA文件。 |
| `gtf` | `必填` | 匹配的GTF注释文件。 |
| `threads` | `8` | 线程数，正整数。 |
| `memory_gb` | `32` | 内存上限，GB。 |
| `executable` | `'cellranger'` | 可执行文件名或完整路径；不固定服务器安装路径。 |
| `cwd` | `None` | 运行工作目录；真实执行时必须已存在。 |
| `dry_run` | `True` | True只返回命令计划；False才执行。 |
| `log_file` | `None` | 真实执行时可选日志文件，合并标准输出和错误并追加。 |

返回值与注意事项见该函数说明及下方模块约定。
### `dnbc_rna_run`

`dnbc_rna_run(name, cdna_r1, cdna_r2, oligo_r1, oligo_r2, genome_dir, outdir=None, threads=8, expect_cells=None, force_cells=None, include_introns=True, executable='dnbc4tools', cwd=None, dry_run=True, log_file=None)`

Build/run DNBC4tools 2.1.3 rna run; preserve ordered FASTQ lists in each library.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `name` | `必填` | DNBC4tools样本名称。 |
| `cdna_r1` | `必填` | cDNA R1 FASTQ或有序列表。 |
| `cdna_r2` | `必填` | cDNA R2 FASTQ或有序列表，与cDNA R1数量对应。 |
| `oligo_r1` | `必填` | oligo R1 FASTQ或有序列表。 |
| `oligo_r2` | `必填` | oligo R2 FASTQ或有序列表，与oligo R1数量对应。 |
| `genome_dir` | `必填` | DNBC4tools参考目录，传给--genomeDir。 |
| `outdir` | `None` | DNBC4tools输出目录；None不传--outdir，沿用工具当前工作目录默认值。 |
| `threads` | `8` | 线程数，正整数。 |
| `expect_cells` | `None` | 可选预期细胞数；与force_cells互斥。 |
| `force_cells` | `None` | 可选强制细胞数；Cell Ranger要求至少10，与expect_cells互斥。 |
| `include_introns` | `True` | 是否纳入内含子读段；DNBC禁用时转为--no_introns。 |
| `executable` | `'dnbc4tools'` | 可执行文件名或完整路径；不固定服务器安装路径。 |
| `cwd` | `None` | 运行工作目录；真实执行时必须已存在。 |
| `dry_run` | `True` | True只返回命令计划；False才执行。 |
| `log_file` | `None` | 真实执行时可选日志文件，合并标准输出和错误并追加。 |

返回值与注意事项见该函数说明及下方模块约定。
### `hisat2_align`

`hisat2_align(index, reads1, sam, reads2=None, threads=8, strandness=None, dta=False, executable='hisat2', cwd=None, dry_run=True, log_file=None)`

Build/run HISAT2 2.1.0 alignment; writes SAM, without automatic BAM conversion.

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `index` | `必填` | HISAT2索引前缀，不含.1.ht2等后缀。 |
| `reads1` | `必填` | 单端读段，或双端第一端文件/列表。 |
| `sam` | `必填` | 输出SAM路径。 |
| `reads2` | `None` | 双端第二端文件/列表；None表示单端。 |
| `threads` | `8` | 线程数，正整数。 |
| `strandness` | `None` | 单端F/R，双端FR/RF；None使用工具默认。 |
| `dta` | `False` | 是否添加HISAT2 --dta选项。 |
| `executable` | `'hisat2'` | 可执行文件名或完整路径；不固定服务器安装路径。 |
| `cwd` | `None` | 运行工作目录；真实执行时必须已存在。 |
| `dry_run` | `True` | True只返回命令计划；False才执行。 |
| `log_file` | `None` | 真实执行时可选日志文件，合并标准输出和错误并追加。 |

返回值与注意事项见该函数说明及下方模块约定。

{% include whispersbio_module_nav.html %}
