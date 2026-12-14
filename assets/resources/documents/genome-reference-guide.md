# 多物种参考基因组资源的构建与文件说明

这套`All_Genome`资源把原始参考序列、基因注释、注释派生表和多种软件的参考索引集中管理。组织顺序以“物种→组装/注释版本→分析工具”为主，同一份序列可以衍生出HISAT2、STAR、Cell Ranger、DNBC4tools或FusionMap使用的参考。

本文依据2026年12月15日的目录盘点、文件头、构建配置和已有脚本整理。当前共有**198个实体文件，逻辑大小142.34 GB（约132.57 GiB）**；这一数值是文件大小相加，不是去重后的物理占用。全文使用相对路径，便于之后迁移到云盘。

导航：[资源组成](#overview) · [构建流程](#build) · [完整文件树](#tree) · [逐文件含义](#file-guide) · [下载与后续更新](#download)

<a id="overview"></a>

## 一、目录中保存了什么

| 一级目录 | 文件数 | 逻辑大小 |
| --- | ---: | ---: |
| Homo_sapiens | 56 | 56.55 GB |
| Macaca_mulatta | 51 | 58.92 GB |
| Mus_musculus | 34 | 22.75 GB |
| Mycoplasma_hyorhinis | 28 | 0.03 GB |
| Zokor | 2 | 2.71 GB |
| rRNA | 27 | 1.38 GB |

人类参考分成两个分支：`GRCh38.p14`以Ensembl release 116为注释来源，用于HISAT2及FusionMap；`GRCh38_gencode`采用GENCODE v44，其`reference.json`记录生成器为**MobiVision v3.0**。后者虽然具有`fasta/genes/star`结构，仍按实际生成器单独记录。

恒河猴参考以**Mmul_10、Ensembl release 105**为起点，经过命名统一与注释筛选，分别形成Cell Ranger和DNBC4tools分支。Cell Ranger元数据记录版本为**cellranger-9.0.1**，自定义参考版本为**1.0.0**。

小鼠主分支为**GRCm39、Ensembl release 115**。其中`FusionDataBase`保存的是另一套历史参考：构建脚本明确使用**release 105 GTF**及软屏蔽的主组装FASTA。因此，父目录的`.115`不代表该FusionMap子参考也使用release 115。

其余三类资源分别服务于鼢鼠基因组注释、猪鼻支原体比对，以及rRNA识别/过滤。它们与哺乳动物表达定量的参考分开使用。

## 二、从基础文件到软件参考

FASTA保存序列，GTF/GFF描述基因、转录本和外显子等特征。构建参考的关键是让两者对应同一组装、同一套染色体名称，再按目标软件生成索引。

```text
原始FASTA + 原始GTF/GFF
        │
        ├─ 命名/格式统一 → 过滤注释 → 软件专用参考
        │                         ├─ Cell Ranger参考包
        │                         ├─ DNBC4tools STAR参考
        │                         ├─ HISAT2分片索引
        │                         └─ FusionMap/OmicSoft参考库
        └─ 提取gene记录 → ID映射、线粒体名单和CSV注释表
```

<a id="build"></a>

## 三、恒河猴参考：统一命名、过滤注释，再按工具构建

### 1. 统一FASTA和GTF的染色体名称

现有脚本对FASTA标题先保留序列ID，并将纯数字染色体、X、Y改成`chr`前缀，`MT`改为`chrM`；其他scaffold名称保留。GTF第一列采用同样的映射。FASTA的序列行不在这一步改写，主要变化发生在标题。

| 原始名称 | 修改后名称 |
| --- | --- |
| `1`、`2`等 | `chr1`、`chr2`等 |
| `X`、`Y` | `chrX`、`chrY` |
| `MT` | `chrM` |
| 非上述形式的scaffold | 保留原名 |

输出为`*.modified.fa`和`*.modified.gtf`。目录中另存的`*_with_chr.gtf`也是命名派生文件；正式构建配置指向`modified.filtered.gtf`。

### 2. 按gene_biotype筛选GTF

构建脚本使用`cellranger mkgtf`保留下列17类`gene_biotype`，输出`Macaca_mulatta.Mmul_10.105.modified.filtered.gtf`：

```text
protein_coding, lncRNA, antisense,
IG_LV_gene, IG_V_gene, IG_V_pseudogene, IG_D_gene,
IG_J_gene, IG_J_pseudogene, IG_C_gene, IG_C_pseudogene,
TR_V_gene, TR_V_pseudogene, TR_D_gene,
TR_J_gene, TR_J_pseudogene, TR_C_gene
```

该列表来自现有脚本，代表本套参考的实际筛选方案。Cell Ranger的参考构建以匹配的FASTA和GTF为输入，参考包结构可与[官方自定义参考说明](https://www.10xgenomics.com/support/cn/software/cell-ranger/latest/tutorials/cr-tutorial-mr)对照。

### 3. 分别构建Cell Ranger与DNBC4tools参考

下面的相对路径命令还原已有脚本的关键调用，便于理解输入和输出；本文整理时没有重新生成这些大型索引。

```bash
# 在对应平台分支内使用处理后的输入
cellranger mkref --genome=Macaca_mulatta_Mmul_10_dna_toplevel --fasta=Macaca_mulatta.Mmul_10.dna.toplevel.modified.fa --genes=Macaca_mulatta.Mmul_10.105.modified.filtered.gtf --ref-version=1.0.0 --output-dir=refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0

dnbc4tools rna mkref --species=Macaca_mulatta --fasta=Macaca_mulatta.Mmul_10.dna.toplevel.modified.fa --ingtf=Macaca_mulatta.Mmul_10.105.modified.filtered.gtf --genomeDir=refdata-Macaca_mulatta_Mmul_10_dna_toplevel --chrM auto
```

Cell Ranger分支包含`fasta/`、`genes/`、`star/`和`reference.json`；DNBC4tools分支将STAR文件直接放在参考目录，另用`ref.json`和`mtgene.list`保存配置。DNBC4tools的参数用途见[官方参考构建参数](https://mgi-tech-bioinformatics.github.io/DNBelab_C_Series_HT_scRNA-analysis-software/Document/site/en/doc/parameter/scRNA.html)，历史2.1.3代码对应其[version2.0分支](https://github.com/MGI-tech-bioinformatics/DNBelab_C_Series_HT_scRNA-analysis-software/tree/version2.0)。

现有STAR参数的比较如下；这些是产物中的记录，不是服务器硬件描述：

| 参考分支 | versionGenome | genomeSAsparseD | sjdbOverhang | genomeSAindexNbases | genomeChrBinNbits |
| --- | --- | ---: | ---: | ---: | ---: |
| 人类GENCODE/MobiVision | 2.7.1a | 3 | 100 | 14 | 18 |
| 恒河猴Cell Ranger | 2.7.1a | 3 | 100 | 14 | 18 |
| 恒河猴DNBC4tools | 2.7.1a | 1 | 99 | 14 | 18 |

`versionGenome`是STAR参考格式记录；它不等同于外层软件的版本。不同分支即使采用相同组装和注释，也应按各自工具选择整套参考。STAR的基因组、后缀数组和剪接位点数据库参数可查阅[官方手册](https://github.com/alexdobin/STAR/blob/master/extras/doc-latex/STARmanual.tex)。

### 4. 导出线粒体名单与ID映射

脚本从修改并筛选后的GTF中选取`chrM`上的`gene`记录，提取`gene_name`，保存为`Macaca_mulatta.Mt.gene.txt`；DNBC参考中的`mtgene.list`承担同类用途。

`EnsembleID_geneName.txt`从原始GTF提取`gene_id`和`gene_name`；名称缺失时回填ID。这里的`EnsembleID`沿用现有文件名。`fromGTFget/gtf_full_features.csv`则保存gene级注释表，供映射、统计和下游对象注释使用。

## 四、人类和小鼠：HISAT2与FusionMap分支

### HISAT2索引

人类`GRCh38.p14/hisat2index`与小鼠`GRCm39.115/hisat2index`都保存了`genome.exon`、`genome.ss`、构建日志以及8个`.ht2`分片。日志显示对应FASTA输入和注释感知的图索引构建过程。

下面给出与这些输入/输出相对应的**重建示例**；线程数是示例设置，不作为历史构建参数：

```bash
hisat2_extract_splice_sites.py genes.gtf > genome.ss
hisat2_extract_exons.py genes.gtf > genome.exon
hisat2-build -p 8 --ss genome.ss --exon genome.exon genome.fa reference
# 比对时使用前缀reference，而不是reference.1.ht2
```

8个分片共同组成参考；`--ss`和`--exon`接收注释派生信息。文件前缀和构建参数的含义见[HISAT2官方手册](https://daehwankimlab.github.io/hisat2/manual/index.html)。

### 人类FusionMap/OmicSoft参考

`build_FusionMap_GRCh38_R116.sh`保存了一条较完整的构建链：解压Ensembl 116 GTF；分别提取FASTA/GTF的contig集合；计算GTF中缺失于FASTA的contig；按实际FASTA筛选兼容GTF；生成OmicScript；调用OShell构建参考库及基因模型。

盘点时`gtf_not_in_fasta.txt`为0字节。`build_GRCh38_R116.oscript`设置如下：

```text
BuildReferenceLibrary:
  Reference = Human.GRCh38p14
  cDNA = False; ReverseComplement = False
  Build64BitIndex = True; Build32BitIndex = False
  Species = Human; NcbiBuild = GRCh38.p14

BuildGeneModel:
  Reference = Human.GRCh38p14; GeneModel = Ensembl.R116
  AppendChr = False
  BuildGeneLevelAnnotation = True
  BuildTranscriptLevelAnnotation = True
```

日志记录了两个构建过程完成，并保存基因组库、基因模型及注释产物；其中另有一条转录本CDS阅读框提示。`ReferenceLibrary`内的`.dreflib1/.gindex1`、基因模型相关的`.dreflib2/.tindex1/.gmodel2`以及`Annotation`中的`.annotation3`属于同一软件参考体系。命名与组织方式可对照[QIAGEN的参考与基因模型说明](https://qiagen.my.salesforce-sites.com/KnowledgeBase/KnowledgeNavigatorPage?categoryName=BioX&id=kA46N0000008OqZSAU)。

### 小鼠历史FusionMap参考

此分支的两个脚本分别构建基因组参考和基因模型，输入文件是`Mus_musculus.GRCm39.dna_sm.primary_assembly.fa`与`Mus_musculus.GRCm39.105.gtf`。目录中的融合黑名单、基因家族和旁系同源名单也保留了各自日期。使用时应把这一历史分支作为整体，与外层release 115的HISAT2参考分别记录。

## 五、其他物种与rRNA资源

### 鼢鼠

`Zokor`目前保存`zokor.genome.v2.1.fasta`及`zokor.genome.v2.1.gff.to.gtf.addGeneName.gtf`。GTF示例中可见EVM注释来源，部分`gene_name`与`gene_id`相同，表示字段回填，并不代表已转换成另一物种的标准Symbol。当前目录未保存独立的软件索引分支。

### 猪鼻支原体

FASTA和GFF对应`GCF_000383515.1_ASM38351v1`；Bowtie 1、Bowtie 2和HISAT2分别保存独立索引。现有构建脚本直接以基因组FASTA生成Bowtie索引，前缀分别为`MycopHyor`和`Myco`：

```bash
bowtie-build GCF_000383515.1_ASM38351v1_genomic.fa MycopHyor
bowtie2-build GCF_000383515.1_ASM38351v1_genomic.fa Myco
# HISAT2重建示例；现有目录包含该前缀的8个索引分片
hisat2-build GCF_000383515.1_ASM38351v1_genomic.fa MycopHyor
```

这类参考可用于识别特定微生物的比对信号；它不替代宿主参考。Bowtie索引前缀和分片的使用方式见[官方手册](https://bowtie-bio.sourceforge.net/manual.shtml)。

### rRNA

`rRNA/SortMeRNA`并列保存8个RFAM/SILVA子库和一个联合`rRNA.fasta`；8个子库总大小为76,005,166字节，与联合文件相同。子库覆盖5S、5.8S及古菌/细菌/真核的主要rRNA类型，其命名和历史分发组成可与[SortMeRNA 2.1数据库目录](https://sources.debian.org/src/sortmerna/2.1-3/rRNA_databases)对照。

目录还保存Bowtie 1和HISAT2索引，用于基于rRNA序列的比对筛选。`id90/id95/id98`属于子库文件名中的聚类版本标记，不是本次测序比对的相似度阈值。

## 六、常见文件如何理解

| 文件类别 | 作用 | 使用单位 |
| --- | --- | --- |
| FASTA与GTF/GFF | 原始序列和注释，或经过明确转换的输入 | 按同一组装及命名配套 |
| `Genome/SA/SAindex`及配套tab/txt | STAR参考的核心索引与注释关系 | 按完整参考目录使用 |
| `*.1.ht2`至`*.8.ht2` | HISAT2索引分片 | 使用不带后缀的共同前缀 |
| `*.ebwt`与`*.bt2` | Bowtie 1与Bowtie 2各自索引分片 | 按所属工具和共同前缀使用 |
| `.fai` | FASTA随机访问索引 | 与对应FASTA配套 |
| `reference.json/ref.json/genomeParameters.txt` | 来源、版本、参数和输入关联 | 追溯当前产物 |
| `.gmodel2/.dreflib*/.gindex1/.tindex1/.annotation3` | OmicSoft/FusionMap专用参考及注释 | 按该软件参考体系使用 |
| 基因名单、映射表和CSV | 注释派生信息，方便下游分析 | 检查ID类型与生成来源 |
| 脚本、日志及完成事件 | 构建证据和过程记录 | 用于复现与维护 |

<a id="tree"></a>

## 七、完整文件树

下树列出全部198个实体文件。空的运行作业、锁和临时目录不展开，其中的内部执行环境标识不进入公开文件树；它们不是参考计算的输入文件。

```text
All_Genome/
├── Homo_sapiens/
│   ├── GRCh38.p14/
│   │   ├── FusionDataBase/
│   │   │   ├── Annotation/
│   │   │   │   ├── Human.GRCh38p14_Ensembl.R116.Genes.annotation3
│   │   │   │   └── Human.GRCh38p14_Ensembl.R116.annotation3
│   │   │   ├── Build/
│   │   │   │   ├── Homo_sapiens.GRCh38.116.gtf
│   │   │   │   ├── Homo_sapiens.GRCh38.116.primary_assembly.gtf
│   │   │   │   ├── build_GRCh38_R116.log
│   │   │   │   ├── build_GRCh38_R116.oscript
│   │   │   │   ├── fasta_contigs.txt
│   │   │   │   ├── gtf_contigs.txt
│   │   │   │   └── gtf_not_in_fasta.txt
│   │   │   ├── Fusion/
│   │   │   ├── GenomeBrowser/
│   │   │   │   └── GeneModels/
│   │   │   ├── GenomeIndex/
│   │   │   └── ReferenceLibrary/
│   │   │       ├── Human.GRCh38p14.dreflib1
│   │   │       ├── Human.GRCh38p14.dreflib1.mmf2
│   │   │       ├── Human.GRCh38p14.gindex1
│   │   │       ├── Human.GRCh38p14_Ensembl.R116_Fusion.dreflib2
│   │   │       ├── Human.GRCh38p14_Ensembl.R116_Fusion.dreflib2.mmf2
│   │   │       ├── Human.GRCh38p14_Ensembl.R116_Fusion.tindex1
│   │   │       └── Human.GRCh38p14_GeneModels/
│   │   │           ├── Ensembl.R116.gmodel2
│   │   │           ├── Human.GRCh38p14_Ensembl.R116.dreflib2
│   │   │           ├── Human.GRCh38p14_Ensembl.R116.dreflib2.mmf2
│   │   │           └── Human.GRCh38p14_Ensembl.R116.tindex1
│   │   ├── Homo_sapiens.GRCh38.116.gtf
│   │   ├── Homo_sapiens.GRCh38.116.gtf.gz
│   │   ├── Homo_sapiens.GRCh38.dna.primary_assembly.fa
│   │   ├── fromGTFget/
│   │   │   ├── getcode.ipynb
│   │   │   └── gtf_full_features.csv
│   │   ├── hisat2index/
│   │   │   ├── GRCh38.1.ht2
│   │   │   ├── GRCh38.2.ht2
│   │   │   ├── GRCh38.3.ht2
│   │   │   ├── GRCh38.4.ht2
│   │   │   ├── GRCh38.5.ht2
│   │   │   ├── GRCh38.6.ht2
│   │   │   ├── GRCh38.7.ht2
│   │   │   ├── GRCh38.8.ht2
│   │   │   ├── genome.exon
│   │   │   ├── genome.ss
│   │   │   └── hisat2_build.log
│   │   └── oshelltofusionmap/
│   │       └── build_FusionMap_GRCh38_R116.sh
│   └── GRCh38_gencode/
│       ├── fasta/
│       │   ├── genome.fa
│       │   └── genome.fa.fai
│       ├── genes/
│       │   └── genes.gtf
│       ├── reference.json
│       └── star/
│           ├── Genome
│           ├── Log.out
│           ├── SA
│           ├── SAindex
│           ├── chrLength.txt
│           ├── chrName.txt
│           ├── chrNameLength.txt
│           ├── chrStart.txt
│           ├── exonGeTrInfo.tab
│           ├── exonInfo.tab
│           ├── geneInfo.tab
│           ├── genomeParameters.txt
│           ├── sjdbInfo.txt
│           ├── sjdbList.fromGTF.out.tab
│           ├── sjdbList.out.tab
│           └── transcriptInfo.tab
├── Macaca_mulatta/
│   └── Macaca_mulatta.Mmul_10.dna.toplevel/
│       ├── Cellranger/
│       │   ├── EnsembleID_geneName.txt
│       │   ├── Macaca_mulatta.Mmul_10.105.modified.filtered.gtf
│       │   ├── Macaca_mulatta.Mmul_10.105.modified.gtf
│       │   ├── Macaca_mulatta.Mmul_10.dna.toplevel.modified.fa
│       │   ├── Macaca_mulatta.Mt.gene.txt
│       │   └── refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/
│       │       ├── extras/
│       │       │   └── telemetry/
│       │       │       └── mkref_success_2025-09-23T15_26_46Z1179398607.json
│       │       ├── fasta/
│       │       │   ├── genome.fa
│       │       │   └── genome.fa.fai
│       │       ├── genes/
│       │       │   └── genes.gtf.gz
│       │       ├── reference.json
│       │       └── star/
│       │           ├── Genome
│       │           ├── SA
│       │           ├── SAindex
│       │           ├── chrLength.txt
│       │           ├── chrName.txt
│       │           ├── chrNameLength.txt
│       │           ├── chrStart.txt
│       │           ├── exonGeTrInfo.tab
│       │           ├── exonInfo.tab
│       │           ├── geneInfo.tab
│       │           ├── genomeParameters.txt
│       │           ├── sjdbInfo.txt
│       │           ├── sjdbList.fromGTF.out.tab
│       │           ├── sjdbList.out.tab
│       │           └── transcriptInfo.tab
│       ├── Huada/
│       │   ├── EnsembleID_geneName.txt
│       │   ├── Macaca_mulatta.Mmul_10.105.modified.filtered.gtf
│       │   ├── Macaca_mulatta.Mmul_10.105.modified.gtf
│       │   ├── Macaca_mulatta.Mmul_10.dna.toplevel.modified.fa
│       │   ├── Macaca_mulatta.Mt.gene.txt
│       │   └── refdata-Macaca_mulatta_Mmul_10_dna_toplevel/
│       │       ├── Genome
│       │       ├── SA
│       │       ├── SAindex
│       │       ├── chrLength.txt
│       │       ├── chrName.txt
│       │       ├── chrNameLength.txt
│       │       ├── chrStart.txt
│       │       ├── exonGeTrInfo.tab
│       │       ├── exonInfo.tab
│       │       ├── geneInfo.tab
│       │       ├── genomeParameters.txt
│       │       ├── mtgene.list
│       │       ├── ref.json
│       │       ├── sjdbInfo.txt
│       │       ├── sjdbList.fromGTF.out.tab
│       │       ├── sjdbList.out.tab
│       │       └── transcriptInfo.tab
│       ├── Macaca_mulatta.Mmul_10.105.gtf
│       ├── Macaca_mulatta.Mmul_10.105_with_chr.gtf
│       ├── Macaca_mulatta.Mmul_10.dna.toplevel.fa
│       └── fromGTFget/
│           └── gtf_full_features.csv
├── Mus_musculus/
│   └── GRCm39.115/
│       ├── FusionDataBase/
│       │   ├── Fusion/
│       │   │   ├── FusionGeneBlackList20140722.txt
│       │   │   ├── FusionGeneFamilyList20131217.txt
│       │   │   └── FusionGeneParalogueList20131217.txt
│       │   ├── GenomeBrowser/
│       │   │   └── GeneModels/
│       │   ├── GenomeIndex/
│       │   ├── Mus_musculus.GRCm39.105.gtf
│       │   ├── Mus_musculus.GRCm39.dna_sm.primary_assembly.fa
│       │   ├── ReferenceLibrary/
│       │   │   ├── Mouse.dreflib1
│       │   │   ├── Mouse.dreflib1.mmf2
│       │   │   ├── Mouse.gindex1
│       │   │   ├── Mouse_GeneModels/
│       │   │   │   ├── MouseGeneModel.gmodel2
│       │   │   │   ├── Mouse_MouseGeneModel.dreflib2
│       │   │   │   ├── Mouse_MouseGeneModel.dreflib2.mmf2
│       │   │   │   └── Mouse_MouseGeneModel.tindex1
│       │   │   ├── Mouse_MouseGeneModel_Fusion.dreflib2
│       │   │   ├── Mouse_MouseGeneModel_Fusion.dreflib2.mmf2
│       │   │   └── Mouse_MouseGeneModel_Fusion.tindex1
│       │   ├── run.geneModel.sh
│       │   └── run.reference.library.sh
│       ├── Mus_musculus.GRCm39.115.gtf
│       ├── Mus_musculus.GRCm39.115.gtf.gz
│       ├── Mus_musculus.GRCm39.dna.toplevel.fa
│       ├── Mus_musculus.GRCm39.dna.toplevel.fa.fai
│       ├── fromGTFget/
│       │   ├── getcode.ipynb
│       │   └── gtf_full_features.csv
│       └── hisat2index/
│           ├── GRCm39.1.ht2
│           ├── GRCm39.2.ht2
│           ├── GRCm39.3.ht2
│           ├── GRCm39.4.ht2
│           ├── GRCm39.5.ht2
│           ├── GRCm39.6.ht2
│           ├── GRCm39.7.ht2
│           ├── GRCm39.8.ht2
│           ├── genome.exon
│           ├── genome.ss
│           └── hisat2_build.log
├── Mycoplasma_hyorhinis/
│   ├── GCF_000383515.1_ASM38351v1_genomic.fa
│   ├── GCF_000383515.1_ASM38351v1_genomic.gff
│   ├── bowtie2Index/
│   │   ├── GCF_000383515.1_ASM38351v1_genomic.fa
│   │   ├── Myco.1.bt2
│   │   ├── Myco.2.bt2
│   │   ├── Myco.3.bt2
│   │   ├── Myco.4.bt2
│   │   ├── Myco.rev.1.bt2
│   │   ├── Myco.rev.2.bt2
│   │   ├── build.sh
│   │   └── log.txt
│   ├── bowtieIndex/
│   │   ├── Build.index.sh
│   │   ├── GCF_000383515.1_ASM38351v1_genomic.fa
│   │   ├── MycopHyor.1.ebwt
│   │   ├── MycopHyor.2.ebwt
│   │   ├── MycopHyor.3.ebwt
│   │   ├── MycopHyor.4.ebwt
│   │   ├── MycopHyor.rev.1.ebwt
│   │   └── MycopHyor.rev.2.ebwt
│   └── hisat2Index/
│       ├── GCF_000383515.1_ASM38351v1_genomic.fa
│       ├── MycopHyor.1.ht2
│       ├── MycopHyor.2.ht2
│       ├── MycopHyor.3.ht2
│       ├── MycopHyor.4.ht2
│       ├── MycopHyor.5.ht2
│       ├── MycopHyor.6.ht2
│       ├── MycopHyor.7.ht2
│       └── MycopHyor.8.ht2
├── Zokor/
│   ├── zokor.genome.v2.1.fasta
│   └── zokor.genome.v2.1.gff.to.gtf.addGeneName.gtf
└── rRNA/
    └── SortMeRNA/
        ├── bowtie/
        │   ├── Build.index.sh
        │   ├── rRNA.1.ebwt
        │   ├── rRNA.2.ebwt
        │   ├── rRNA.3.ebwt
        │   ├── rRNA.4.ebwt
        │   ├── rRNA.fasta
        │   ├── rRNA.rev.1.ebwt
        │   └── rRNA.rev.2.ebwt
        ├── hisat2index/
        │   ├── build_index.sh
        │   ├── rRNA.fasta
        │   ├── rRNAGenome.1.ht2
        │   ├── rRNAGenome.2.ht2
        │   ├── rRNAGenome.3.ht2
        │   ├── rRNAGenome.4.ht2
        │   ├── rRNAGenome.5.ht2
        │   ├── rRNAGenome.6.ht2
        │   ├── rRNAGenome.7.ht2
        │   └── rRNAGenome.8.ht2
        ├── rRNA.fasta
        ├── rfam-5.8s-database-id98.fasta
        ├── rfam-5s-database-id98.fasta
        ├── silva-arc-16s-id95.fasta
        ├── silva-arc-23s-id98.fasta
        ├── silva-bac-16s-id90.fasta
        ├── silva-bac-23s-id98.fasta
        ├── silva-euk-18s-id95.fasta
        └── silva-euk-28s-id98.fasta

```

<a id="file-guide"></a>

## 八、逐文件含义

下表逐项说明实体文件。重复索引分片仍分别列出，方便之后按云盘文件夹核对。

### Homo_sapiens

| 相对路径 | 大小 | 类别与含义 |
| --- | ---: | --- |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/Annotation/Human.GRCh38p14_Ensembl.R116.Genes.annotation3` | 17,096,573 B | OmicSoft注释库：编译后的注释数据库；Genes命名为基因级注释，其余文件对应构建日志中的转录本级注释。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/Annotation/Human.GRCh38p14_Ensembl.R116.annotation3` | 157,538,168 B | OmicSoft注释库：编译后的注释数据库；Genes命名为基因级注释，其余文件对应构建日志中的转录本级注释。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/Build/Homo_sapiens.GRCh38.116.gtf` | 4,659,761,880 B | 原始GTF：对应组装与Ensembl发布版本的注释；gz为压缩副本，Build中的同名GTF为构建工作副本。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/Build/Homo_sapiens.GRCh38.116.primary_assembly.gtf` | 4,659,761,880 B | FASTA兼容GTF：按FASTA中存在的contig筛选出的Ensembl 116注释，供人类FusionMap基因模型使用。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/Build/build_GRCh38_R116.log` | 4,836 B | 构建日志：记录工具命令、参数和构建进度；用于追溯现有参考来源。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/Build/build_GRCh38_R116.oscript` | 658 B | OmicSoft构建脚本：调用BuildReferenceLibrary和BuildGeneModel，记录参考名称、基因模型及构建参数。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/Build/fasta_contigs.txt` | 1,923 B | 参考兼容性记录：从FASTA标题提取并排序去重的contig名称。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/Build/gtf_contigs.txt` | 559 B | 参考兼容性记录：从GTF第一列提取并排序去重的contig名称。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/Build/gtf_not_in_fasta.txt` | 0 B | 参考兼容性记录：GTF中存在而FASTA中没有的contig差集；本次盘点该文件为0字节。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/ReferenceLibrary/Human.GRCh38p14.dreflib1` | 1,162,414,982 B | OmicSoft基因组库：OmicSoft/FusionMap的基因组参考序列库；mmf2为其伴随缓存文件。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/ReferenceLibrary/Human.GRCh38p14.dreflib1.mmf2` | 1,162,408,704 B | OmicSoft基因组库：OmicSoft/FusionMap的基因组参考序列库；mmf2为其伴随缓存文件。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/ReferenceLibrary/Human.GRCh38p14.gindex1` | 5,005,224,801 B | OmicSoft基因组索引：与dreflib1配套的基因组搜索索引，由BuildReferenceLibrary生成。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/ReferenceLibrary/Human.GRCh38p14_Ensembl.R116_Fusion.dreflib2` | 574,378,666 B | OmicSoft基因模型库：与基因模型关联的参考序列库；Fusion后缀对应融合检测分支，mmf2为伴随缓存。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/ReferenceLibrary/Human.GRCh38p14_Ensembl.R116_Fusion.dreflib2.mmf2` | 549,808,632 B | OmicSoft基因模型库：与基因模型关联的参考序列库；Fusion后缀对应融合检测分支，mmf2为伴随缓存。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/ReferenceLibrary/Human.GRCh38p14_Ensembl.R116_Fusion.tindex1` | 2,991,214,049 B | OmicSoft转录本索引：与基因模型参考库配套的转录本搜索索引。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/ReferenceLibrary/Human.GRCh38p14_GeneModels/Ensembl.R116.gmodel2` | 126,620,678 B | OmicSoft基因模型：编译后的基因/转录本模型，供该OmicSoft/FusionMap参考使用。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/ReferenceLibrary/Human.GRCh38p14_GeneModels/Human.GRCh38p14_Ensembl.R116.dreflib2` | 578,793,593 B | OmicSoft基因模型库：与基因模型关联的参考序列库；Fusion后缀对应融合检测分支，mmf2为伴随缓存。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/ReferenceLibrary/Human.GRCh38p14_GeneModels/Human.GRCh38p14_Ensembl.R116.dreflib2.mmf2` | 549,808,632 B | OmicSoft基因模型库：与基因模型关联的参考序列库；Fusion后缀对应融合检测分支，mmf2为伴随缓存。 |
| `Homo_sapiens/GRCh38.p14/FusionDataBase/ReferenceLibrary/Human.GRCh38p14_GeneModels/Human.GRCh38p14_Ensembl.R116.tindex1` | 2,991,214,049 B | OmicSoft转录本索引：与基因模型参考库配套的转录本搜索索引。 |
| `Homo_sapiens/GRCh38.p14/Homo_sapiens.GRCh38.116.gtf` | 4,659,761,880 B | 原始GTF：对应组装与Ensembl发布版本的注释；gz为压缩副本，Build中的同名GTF为构建工作副本。 |
| `Homo_sapiens/GRCh38.p14/Homo_sapiens.GRCh38.116.gtf.gz` | 141,121,632 B | 原始GTF：对应组装与Ensembl发布版本的注释；gz为压缩副本，Build中的同名GTF为构建工作副本。 |
| `Homo_sapiens/GRCh38.p14/Homo_sapiens.GRCh38.dna.primary_assembly.fa` | 3,151,425,851 B | 参考FASTA：对应物种和组装版本的原始参考序列；primary_assembly或toplevel由文件名标明。 |
| `Homo_sapiens/GRCh38.p14/fromGTFget/getcode.ipynb` | 5,670 B | 注释提取代码：记录读取GTF、选取gene记录并导出注释表的Notebook。 |
| `Homo_sapiens/GRCh38.p14/fromGTFget/gtf_full_features.csv` | 2,226,697 B | 注释派生表：fromGTFget导出的gene级CSV；脚本选择seqid、gene_id、feature_type、gene_name，便于映射和统计。 |
| `Homo_sapiens/GRCh38.p14/hisat2index/GRCh38.1.ht2` | 1,829,592,433 B | HISAT2索引：HISAT2参考索引的分片1；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Homo_sapiens/GRCh38.p14/hisat2index/GRCh38.2.ht2` | 741,384,568 B | HISAT2索引：HISAT2参考索引的分片2；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Homo_sapiens/GRCh38.p14/hisat2index/GRCh38.3.ht2` | 11,384 B | HISAT2索引：HISAT2参考索引的分片3；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Homo_sapiens/GRCh38.p14/hisat2index/GRCh38.4.ht2` | 737,156,939 B | HISAT2索引：HISAT2参考索引的分片4；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Homo_sapiens/GRCh38.p14/hisat2index/GRCh38.5.ht2` | 1,861,073,111 B | HISAT2索引：HISAT2参考索引的分片5；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Homo_sapiens/GRCh38.p14/hisat2index/GRCh38.6.ht2` | 751,356,652 B | HISAT2索引：HISAT2参考索引的分片6；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Homo_sapiens/GRCh38.p14/hisat2index/GRCh38.7.ht2` | 22,152,432 B | HISAT2索引：HISAT2参考索引的分片7；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Homo_sapiens/GRCh38.p14/hisat2index/GRCh38.8.ht2` | 4,141,329 B | HISAT2索引：HISAT2参考索引的分片8；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Homo_sapiens/GRCh38.p14/hisat2index/genome.exon` | 9,362,529 B | HISAT2注释输入：由GTF提取的外显子信息，作为注释感知索引构建的输入。 |
| `Homo_sapiens/GRCh38.p14/hisat2index/genome.ss` | 15,967,962 B | HISAT2注释输入：由GTF提取的剪接位点信息，作为--ss构建输入。 |
| `Homo_sapiens/GRCh38.p14/hisat2index/hisat2_build.log` | 16,261 B | 构建日志：记录工具命令、参数和构建进度；用于追溯现有参考来源。 |
| `Homo_sapiens/GRCh38.p14/oshelltofusionmap/build_FusionMap_GRCh38_R116.sh` | 5,830 B | 构建脚本：人类FusionMap参考总流程：解压GTF、检查contig、筛选兼容注释、生成OmicScript并调用OShell。 |
| `Homo_sapiens/GRCh38_gencode/fasta/genome.fa` | 3,151,417,447 B | 封装参考FASTA：已纳入该工具参考包的最终FASTA；与此包的GTF和STAR索引配套。 |
| `Homo_sapiens/GRCh38_gencode/fasta/genome.fa.fai` | 6,482 B | FASTA索引：FASTA随机访问索引，记录每条序列长度、文件偏移及行宽；与对应FASTA一起保存。 |
| `Homo_sapiens/GRCh38_gencode/genes/genes.gtf` | 876,077,365 B | 封装参考GTF：该参考包实际使用的注释；恒河猴来自修改并筛选的Ensembl 105，人类GENCODE分支来自v44。 |
| `Homo_sapiens/GRCh38_gencode/reference.json` | 447 B | 参考包元数据：参考包生成器、输入FASTA/GTF、参考版本、线程/内存设置及历史哈希。字段名以原文件为准。 |
| `Homo_sapiens/GRCh38_gencode/star/Genome` | 3,195,483,425 B | STAR索引与元数据：STAR编码后的参考序列主体；由原始FASTA建立。 |
| `Homo_sapiens/GRCh38_gencode/star/Log.out` | 22,938 B | 构建日志：记录工具命令、参数和构建进度；用于追溯现有参考来源。 |
| `Homo_sapiens/GRCh38_gencode/star/SA` | 8,577,420,270 B | STAR索引与元数据：STAR后缀数组，支持序列匹配；与同目录的Genome和SAindex配套。 |
| `Homo_sapiens/GRCh38_gencode/star/SAindex` | 1,565,873,619 B | STAR索引与元数据：STAR后缀数组的前缀查找结构，用于加速索引定位。 |
| `Homo_sapiens/GRCh38_gencode/star/chrLength.txt` | 1,200 B | STAR索引与元数据：与chrName.txt顺序对应的染色体/contig长度。 |
| `Homo_sapiens/GRCh38_gencode/star/chrName.txt` | 1,997 B | STAR索引与元数据：索引内染色体/contig名称列表，反映实际使用的序列命名。 |
| `Homo_sapiens/GRCh38_gencode/star/chrNameLength.txt` | 3,197 B | STAR索引与元数据：名称和长度的对照表，便于检查参考序列。 |
| `Homo_sapiens/GRCh38_gencode/star/chrStart.txt` | 2,132 B | STAR索引与元数据：各染色体/contig在STAR拼接坐标空间中的起始位置。 |
| `Homo_sapiens/GRCh38_gencode/star/exonGeTrInfo.tab` | 28,008,992 B | STAR索引与元数据：外显子与基因、转录本的关联信息。 |
| `Homo_sapiens/GRCh38_gencode/star/exonInfo.tab` | 12,310,862 B | STAR索引与元数据：外显子的内部坐标/归属信息。 |
| `Homo_sapiens/GRCh38_gencode/star/geneInfo.tab` | 1,438,008 B | STAR索引与元数据：由注释生成的基因信息内部表。 |
| `Homo_sapiens/GRCh38_gencode/star/genomeParameters.txt` | 718 B | STAR索引与元数据：构建STAR索引时保存的参数、软件格式版本及输入来源。 |
| `Homo_sapiens/GRCh38_gencode/star/sjdbInfo.txt` | 8,319,893 B | STAR索引与元数据：注释剪接位点数据库的内部信息。 |
| `Homo_sapiens/GRCh38_gencode/star/sjdbList.fromGTF.out.tab` | 8,970,150 B | STAR索引与元数据：从GTF注释提取的剪接位点及其关联信息。 |
| `Homo_sapiens/GRCh38_gencode/star/sjdbList.out.tab` | 7,350,492 B | STAR索引与元数据：用于索引构建的剪接位点列表。 |
| `Homo_sapiens/GRCh38_gencode/star/transcriptInfo.tab` | 6,016,100 B | STAR索引与元数据：由注释生成的转录本信息内部表。 |

### Macaca_mulatta

| 相对路径 | 大小 | 类别与含义 |
| --- | ---: | --- |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/EnsembleID_geneName.txt` | 1,061,523 B | 基因ID映射：从原始GTF的gene记录提取ID与gene_name两列；缺少名称时用ID回填。文件名沿用原始拼写。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/Macaca_mulatta.Mmul_10.105.modified.filtered.gtf` | 523,182,289 B | 筛选GTF：染色体命名统一后，经cellranger mkgtf按17类gene_biotype保留的注释。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/Macaca_mulatta.Mmul_10.105.modified.gtf` | 531,993,623 B | 命名统一GTF：染色体名称与chr风格FASTA对应；modified文件的处理规则由脚本查实，with_chr为同类命名衍生文件。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/Macaca_mulatta.Mmul_10.dna.toplevel.modified.fa` | 3,020,945,703 B | 命名统一后的FASTA：构建脚本统一FASTA标题与染色体命名后的序列文件；数字/X/Y加chr，MT改为chrM。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/Macaca_mulatta.Mt.gene.txt` | 59 B | 线粒体基因列表：从chrM注释提取的线粒体gene_name，用于线粒体表达比例等质量控制。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/extras/telemetry/mkref_success_2025-09-23T15_26_46Z1179398607.json` | 425 B | 构建完成记录：Cell Ranger生成的mkref完成事件元数据，不参与比对或定量。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/fasta/genome.fa` | 3,020,945,703 B | 封装参考FASTA：已纳入该工具参考包的最终FASTA；与此包的GTF和STAR索引配套。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/fasta/genome.fa.fai` | 111,127 B | FASTA索引：FASTA随机访问索引，记录每条序列长度、文件偏移及行宽；与对应FASTA一起保存。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/genes/genes.gtf.gz` | 19,964,273 B | 封装参考GTF：该参考包实际使用的注释；恒河猴来自修改并筛选的Ensembl 105，人类GENCODE分支来自v44。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/reference.json` | 481 B | 参考包元数据：参考包生成器、输入FASTA/GTF、参考版本、线程/内存设置及历史哈希。字段名以原文件为准。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/Genome` | 3,678,702,042 B | STAR索引与元数据：STAR编码后的参考序列主体；由原始FASTA建立。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/SA` | 8,449,016,457 B | STAR索引与元数据：STAR后缀数组，支持序列匹配；与同目录的Genome和SAindex配套。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/SAindex` | 1,565,873,619 B | STAR索引与元数据：STAR后缀数组的前缀查找结构，用于加速索引定位。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/chrLength.txt` | 17,344 B | STAR索引与元数据：与chrName.txt顺序对应的染色体/contig长度。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/chrName.txt` | 43,834 B | STAR索引与元数据：索引内染色体/contig名称列表，反映实际使用的序列命名。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/chrNameLength.txt` | 61,178 B | STAR索引与元数据：名称和长度的对照表，便于检查参考序列。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/chrStart.txt` | 32,326 B | STAR索引与元数据：各染色体/contig在STAR拼接坐标空间中的起始位置。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/exonGeTrInfo.tab` | 20,543,397 B | STAR索引与元数据：外显子与基因、转录本的关联信息。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/exonInfo.tab` | 9,251,505 B | STAR索引与元数据：外显子的内部坐标/归属信息。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/geneInfo.tab` | 1,156,920 B | STAR索引与元数据：由注释生成的基因信息内部表。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/genomeParameters.txt` | 1,827 B | STAR索引与元数据：构建STAR索引时保存的参数、软件格式版本及输入来源。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/sjdbInfo.txt` | 6,613,633 B | STAR索引与元数据：注释剪接位点数据库的内部信息。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/sjdbList.fromGTF.out.tab` | 7,095,656 B | STAR索引与元数据：从GTF注释提取的剪接位点及其关联信息。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/sjdbList.out.tab` | 5,830,181 B | STAR索引与元数据：用于索引构建的剪接位点列表。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Cellranger/refdata-Macaca_mulatta.Mmul_10.dna.toplevel-1.0.0/star/transcriptInfo.tab` | 3,748,722 B | STAR索引与元数据：由注释生成的转录本信息内部表。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/EnsembleID_geneName.txt` | 1,061,523 B | 基因ID映射：从原始GTF的gene记录提取ID与gene_name两列；缺少名称时用ID回填。文件名沿用原始拼写。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/Macaca_mulatta.Mmul_10.105.modified.filtered.gtf` | 523,182,289 B | 筛选GTF：染色体命名统一后，经cellranger mkgtf按17类gene_biotype保留的注释。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/Macaca_mulatta.Mmul_10.105.modified.gtf` | 531,993,623 B | 命名统一GTF：染色体名称与chr风格FASTA对应；modified文件的处理规则由脚本查实，with_chr为同类命名衍生文件。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/Macaca_mulatta.Mmul_10.dna.toplevel.modified.fa` | 3,020,945,703 B | 命名统一后的FASTA：构建脚本统一FASTA标题与染色体命名后的序列文件；数字/X/Y加chr，MT改为chrM。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/Macaca_mulatta.Mt.gene.txt` | 59 B | 线粒体基因列表：从chrM注释提取的线粒体gene_name，用于线粒体表达比例等质量控制。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/Genome` | 3,678,250,438 B | STAR索引与元数据：STAR编码后的参考序列主体；由原始FASTA建立。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/SA` | 24,598,200,845 B | STAR索引与元数据：STAR后缀数组，支持序列匹配；与同目录的Genome和SAindex配套。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/SAindex` | 1,565,873,619 B | STAR索引与元数据：STAR后缀数组的前缀查找结构，用于加速索引定位。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/chrLength.txt` | 17,344 B | STAR索引与元数据：与chrName.txt顺序对应的染色体/contig长度。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/chrName.txt` | 43,834 B | STAR索引与元数据：索引内染色体/contig名称列表，反映实际使用的序列命名。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/chrNameLength.txt` | 61,178 B | STAR索引与元数据：名称和长度的对照表，便于检查参考序列。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/chrStart.txt` | 32,326 B | STAR索引与元数据：各染色体/contig在STAR拼接坐标空间中的起始位置。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/exonGeTrInfo.tab` | 20,543,397 B | STAR索引与元数据：外显子与基因、转录本的关联信息。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/exonInfo.tab` | 9,251,505 B | STAR索引与元数据：外显子的内部坐标/归属信息。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/geneInfo.tab` | 1,156,920 B | STAR索引与元数据：由注释生成的基因信息内部表。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/genomeParameters.txt` | 1,394 B | STAR索引与元数据：构建STAR索引时保存的参数、软件格式版本及输入来源。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/mtgene.list` | 59 B | 线粒体基因列表：从chrM注释提取的线粒体gene_name，用于线粒体表达比例等质量控制。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/ref.json` | 719 B | DNBC参考元数据：DNBC4tools使用的物种、FASTA、GTF、索引目录及线粒体相关配置。公开说明使用相对路径。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/sjdbInfo.txt` | 6,613,632 B | STAR索引与元数据：注释剪接位点数据库的内部信息。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/sjdbList.fromGTF.out.tab` | 7,095,656 B | STAR索引与元数据：从GTF注释提取的剪接位点及其关联信息。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/sjdbList.out.tab` | 5,830,181 B | STAR索引与元数据：用于索引构建的剪接位点列表。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Huada/refdata-Macaca_mulatta_Mmul_10_dna_toplevel/transcriptInfo.tab` | 3,748,722 B | STAR索引与元数据：由注释生成的转录本信息内部表。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Macaca_mulatta.Mmul_10.105.gtf` | 527,719,634 B | 原始GTF：对应组装与Ensembl发布版本的注释；gz为压缩副本，Build中的同名GTF为构建工作副本。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Macaca_mulatta.Mmul_10.105_with_chr.gtf` | 531,993,767 B | 命名统一GTF：染色体名称与chr风格FASTA对应；modified文件的处理规则由脚本查实，with_chr为同类命名衍生文件。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/Macaca_mulatta.Mmul_10.dna.toplevel.fa` | 3,021,121,685 B | 参考FASTA：对应物种和组装版本的原始参考序列；primary_assembly或toplevel由文件名标明。 |
| `Macaca_mulatta/Macaca_mulatta.Mmul_10.dna.toplevel/fromGTFget/gtf_full_features.csv` | 1,125,021 B | 注释派生表：fromGTFget导出的gene级CSV；脚本选择seqid、gene_id、feature_type、gene_name，便于映射和统计。 |

### Mus_musculus

| 相对路径 | 大小 | 类别与含义 |
| --- | ---: | --- |
| `Mus_musculus/GRCm39.115/FusionDataBase/Fusion/FusionGeneBlackList20140722.txt` | 239,521 B | FusionMap配套名单：融合结果筛选使用的历史黑名单；日期保留在文件名中。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/Fusion/FusionGeneFamilyList20131217.txt` | 147,540 B | FusionMap配套名单：历史基因家族对照，用于融合结果解释或筛选。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/Fusion/FusionGeneParalogueList20131217.txt` | 592,208 B | FusionMap配套名单：历史旁系同源基因对照，用于融合结果解释或筛选。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/Mus_musculus.GRCm39.105.gtf` | 858,193,862 B | 历史GTF：小鼠Ensembl release 105注释，用于此FusionMap历史分支；不是外层目录的release 115。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/Mus_musculus.GRCm39.dna_sm.primary_assembly.fa` | 2,773,696,866 B | 软屏蔽参考FASTA：软屏蔽的主组装序列，作为该FusionMap历史参考的输入；独立于外层目录的新版注释。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/ReferenceLibrary/Mouse.dreflib1` | 1,023,086,062 B | OmicSoft基因组库：OmicSoft/FusionMap的基因组参考序列库；mmf2为其伴随缓存文件。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/ReferenceLibrary/Mouse.dreflib1.mmf2` | 1,023,084,144 B | OmicSoft基因组库：OmicSoft/FusionMap的基因组参考序列库；mmf2为其伴随缓存文件。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/ReferenceLibrary/Mouse.gindex1` | 4,613,231,585 B | OmicSoft基因组索引：与dreflib1配套的基因组搜索索引，由BuildReferenceLibrary生成。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/ReferenceLibrary/Mouse_GeneModels/MouseGeneModel.gmodel2` | 26,064,557 B | OmicSoft基因模型：编译后的基因/转录本模型，供该OmicSoft/FusionMap参考使用。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/ReferenceLibrary/Mouse_GeneModels/Mouse_MouseGeneModel.dreflib2` | 99,233,139 B | OmicSoft基因模型库：与基因模型关联的参考序列库；Fusion后缀对应融合检测分支，mmf2为伴随缓存。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/ReferenceLibrary/Mouse_GeneModels/Mouse_MouseGeneModel.dreflib2.mmf2` | 92,507,256 B | OmicSoft基因模型库：与基因模型关联的参考序列库；Fusion后缀对应融合检测分支，mmf2为伴随缓存。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/ReferenceLibrary/Mouse_GeneModels/Mouse_MouseGeneModel.tindex1` | 1,394,434,345 B | OmicSoft转录本索引：与基因模型参考库配套的转录本搜索索引。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/ReferenceLibrary/Mouse_MouseGeneModel_Fusion.dreflib2` | 98,347,206 B | OmicSoft基因模型库：与基因模型关联的参考序列库；Fusion后缀对应融合检测分支，mmf2为伴随缓存。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/ReferenceLibrary/Mouse_MouseGeneModel_Fusion.dreflib2.mmf2` | 92,507,256 B | OmicSoft基因模型库：与基因模型关联的参考序列库；Fusion后缀对应融合检测分支，mmf2为伴随缓存。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/ReferenceLibrary/Mouse_MouseGeneModel_Fusion.tindex1` | 1,394,434,345 B | OmicSoft转录本索引：与基因模型参考库配套的转录本搜索索引。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/run.geneModel.sh` | 322 B | 历史构建脚本：小鼠FusionMap基因模型构建命令；输入为release 105 GTF，历史绝对路径不写入公开文档。 |
| `Mus_musculus/GRCm39.115/FusionDataBase/run.reference.library.sh` | 327 B | 历史构建脚本：小鼠FusionMap基因组参考库构建命令；输入软屏蔽FASTA。 |
| `Mus_musculus/GRCm39.115/Mus_musculus.GRCm39.115.gtf` | 1,126,734,772 B | 原始GTF：对应组装与Ensembl发布版本的注释；gz为压缩副本，Build中的同名GTF为构建工作副本。 |
| `Mus_musculus/GRCm39.115/Mus_musculus.GRCm39.115.gtf.gz` | 41,681,142 B | 原始GTF：对应组装与Ensembl发布版本的注释；gz为压缩副本，Build中的同名GTF为构建工作副本。 |
| `Mus_musculus/GRCm39.115/Mus_musculus.GRCm39.dna.toplevel.fa` | 2,773,696,683 B | 参考FASTA：对应物种和组装版本的原始参考序列；primary_assembly或toplevel由文件名标明。 |
| `Mus_musculus/GRCm39.115/Mus_musculus.GRCm39.dna.toplevel.fa.fai` | 1,967 B | FASTA索引：FASTA随机访问索引，记录每条序列长度、文件偏移及行宽；与对应FASTA一起保存。 |
| `Mus_musculus/GRCm39.115/fromGTFget/getcode.ipynb` | 5,965 B | 注释提取代码：记录读取GTF、选取gene记录并导出注释表的Notebook。 |
| `Mus_musculus/GRCm39.115/fromGTFget/gtf_full_features.csv` | 2,679,589 B | 注释派生表：fromGTFget导出的gene级CSV；脚本选择seqid、gene_id、feature_type、gene_name，便于映射和统计。 |
| `Mus_musculus/GRCm39.115/hisat2index/GRCm39.1.ht2` | 1,643,142,505 B | HISAT2索引：HISAT2参考索引的分片1；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mus_musculus/GRCm39.115/hisat2index/GRCm39.2.ht2` | 665,718,780 B | HISAT2索引：HISAT2参考索引的分片2；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mus_musculus/GRCm39.115/hisat2index/GRCm39.3.ht2` | 3,374 B | HISAT2索引：HISAT2参考索引的分片3；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mus_musculus/GRCm39.115/hisat2index/GRCm39.4.ht2` | 663,655,446 B | HISAT2索引：HISAT2参考索引的分片4；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mus_musculus/GRCm39.115/hisat2index/GRCm39.5.ht2` | 1,627,145,169 B | HISAT2索引：HISAT2参考索引的分片5；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mus_musculus/GRCm39.115/hisat2index/GRCm39.6.ht2` | 676,249,400 B | HISAT2索引：HISAT2参考索引的分片6；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mus_musculus/GRCm39.115/hisat2index/GRCm39.7.ht2` | 15,405,572 B | HISAT2索引：HISAT2参考索引的分片7；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mus_musculus/GRCm39.115/hisat2index/GRCm39.8.ht2` | 3,026,050 B | HISAT2索引：HISAT2参考索引的分片8；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mus_musculus/GRCm39.115/hisat2index/genome.exon` | 8,194,523 B | HISAT2注释输入：由GTF提取的外显子信息，作为注释感知索引构建的输入。 |
| `Mus_musculus/GRCm39.115/hisat2index/genome.ss` | 9,462,656 B | HISAT2注释输入：由GTF提取的剪接位点信息，作为--ss构建输入。 |
| `Mus_musculus/GRCm39.115/hisat2index/hisat2_build.log` | 13,873 B | 构建日志：记录工具命令、参数和构建进度；用于追溯现有参考来源。 |

### Mycoplasma_hyorhinis

| 相对路径 | 大小 | 类别与含义 |
| --- | ---: | --- |
| `Mycoplasma_hyorhinis/GCF_000383515.1_ASM38351v1_genomic.fa` | 819,401 B | 参考FASTA：猪鼻支原体ASM38351v1序列；索引子目录中的同名文件是对应构建输入副本。 |
| `Mycoplasma_hyorhinis/GCF_000383515.1_ASM38351v1_genomic.gff` | 404,907 B | 原始GFF：猪鼻支原体ASM38351v1的基因组特征注释，与同名FASTA配套。 |
| `Mycoplasma_hyorhinis/bowtie2Index/GCF_000383515.1_ASM38351v1_genomic.fa` | 819,401 B | 参考FASTA：猪鼻支原体ASM38351v1序列；索引子目录中的同名文件是对应构建输入副本。 |
| `Mycoplasma_hyorhinis/bowtie2Index/Myco.1.bt2` | 4,465,728 B | Bowtie 2索引：Bowtie 2参考索引的分片1；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/bowtie2Index/Myco.2.bt2` | 201,068 B | Bowtie 2索引：Bowtie 2参考索引的分片2；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/bowtie2Index/Myco.3.bt2` | 242 B | Bowtie 2索引：Bowtie 2参考索引的分片3；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/bowtie2Index/Myco.4.bt2` | 201,061 B | Bowtie 2索引：Bowtie 2参考索引的分片4；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/bowtie2Index/Myco.rev.1.bt2` | 4,465,728 B | Bowtie 2索引：Bowtie 2参考索引的反向部分1；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/bowtie2Index/Myco.rev.2.bt2` | 201,068 B | Bowtie 2索引：Bowtie 2参考索引的反向部分2；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/bowtie2Index/build.sh` | 57 B | 构建脚本：保存该目录的Bowtie/Bowtie 2/HISAT2索引命令；按同目录实际索引前缀使用。 |
| `Mycoplasma_hyorhinis/bowtie2Index/log.txt` | 5,359 B | 构建日志：记录工具命令、参数和构建进度；用于追溯现有参考来源。 |
| `Mycoplasma_hyorhinis/bowtieIndex/Build.index.sh` | 61 B | 构建脚本：保存该目录的Bowtie/Bowtie 2/HISAT2索引命令；按同目录实际索引前缀使用。 |
| `Mycoplasma_hyorhinis/bowtieIndex/GCF_000383515.1_ASM38351v1_genomic.fa` | 819,401 B | 参考FASTA：猪鼻支原体ASM38351v1序列；索引子目录中的同名文件是对应构建输入副本。 |
| `Mycoplasma_hyorhinis/bowtieIndex/MycopHyor.1.ebwt` | 4,427,520 B | Bowtie 1索引：Bowtie 1参考索引的分片1；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/bowtieIndex/MycopHyor.2.ebwt` | 100,536 B | Bowtie 1索引：Bowtie 1参考索引的分片2；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/bowtieIndex/MycopHyor.3.ebwt` | 242 B | Bowtie 1索引：Bowtie 1参考索引的分片3；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/bowtieIndex/MycopHyor.4.ebwt` | 201,061 B | Bowtie 1索引：Bowtie 1参考索引的分片4；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/bowtieIndex/MycopHyor.rev.1.ebwt` | 4,427,520 B | Bowtie 1索引：Bowtie 1参考索引的反向部分1；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/bowtieIndex/MycopHyor.rev.2.ebwt` | 100,536 B | Bowtie 1索引：Bowtie 1参考索引的反向部分2；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/hisat2Index/GCF_000383515.1_ASM38351v1_genomic.fa` | 819,401 B | 参考FASTA：猪鼻支原体ASM38351v1序列；索引子目录中的同名文件是对应构建输入副本。 |
| `Mycoplasma_hyorhinis/hisat2Index/MycopHyor.1.ht2` | 4,465,748 B | HISAT2索引：HISAT2参考索引的分片1；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/hisat2Index/MycopHyor.2.ht2` | 201,068 B | HISAT2索引：HISAT2参考索引的分片2；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/hisat2Index/MycopHyor.3.ht2` | 242 B | HISAT2索引：HISAT2参考索引的分片3；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/hisat2Index/MycopHyor.4.ht2` | 201,061 B | HISAT2索引：HISAT2参考索引的分片4；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/hisat2Index/MycopHyor.5.ht2` | 463,433 B | HISAT2索引：HISAT2参考索引的分片5；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/hisat2Index/MycopHyor.6.ht2` | 202,122 B | HISAT2索引：HISAT2参考索引的分片6；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/hisat2Index/MycopHyor.7.ht2` | 12 B | HISAT2索引：HISAT2参考索引的分片7；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `Mycoplasma_hyorhinis/hisat2Index/MycopHyor.8.ht2` | 8 B | HISAT2索引：HISAT2参考索引的分片8；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |

### Zokor

| 相对路径 | 大小 | 类别与含义 |
| --- | ---: | --- |
| `Zokor/zokor.genome.v2.1.fasta` | 2,569,555,762 B | 参考FASTA：鼢鼠v2.1组装序列，使用Scaffold命名，与同目录转换后的GTF配套。 |
| `Zokor/zokor.genome.v2.1.gff.to.gtf.addGeneName.gtf` | 140,965,287 B | 派生GTF：由GFF转换并补充gene_name字段的GTF；已观察到gene_name回填为gene_id的记录。 |

### rRNA

| 相对路径 | 大小 | 类别与含义 |
| --- | ---: | --- |
| `rRNA/SortMeRNA/bowtie/Build.index.sh` | 29 B | 构建脚本：保存该目录的Bowtie/Bowtie 2/HISAT2索引命令；按同目录实际索引前缀使用。 |
| `rRNA/SortMeRNA/bowtie/rRNA.1.ebwt` | 30,594,648 B | Bowtie 1索引：Bowtie 1参考索引的分片1；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/bowtie/rRNA.2.ebwt` | 8,575,040 B | Bowtie 1索引：Bowtie 1参考索引的分片2；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/bowtie/rRNA.3.ebwt` | 1,019,735 B | Bowtie 1索引：Bowtie 1参考索引的分片3；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/bowtie/rRNA.4.ebwt` | 17,150,071 B | Bowtie 1索引：Bowtie 1参考索引的分片4；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/bowtie/rRNA.fasta` | 76,005,166 B | 联合rRNA序列：联合rRNA参考；目录中8个RFAM/SILVA子库的总字节数与此文件相同，供rRNA识别及比对。 |
| `rRNA/SortMeRNA/bowtie/rRNA.rev.1.ebwt` | 30,594,648 B | Bowtie 1索引：Bowtie 1参考索引的反向部分1；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/bowtie/rRNA.rev.2.ebwt` | 8,575,040 B | Bowtie 1索引：Bowtie 1参考索引的反向部分2；共6个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/hisat2index/build_index.sh` | 441 B | 构建脚本：保存该目录的Bowtie/Bowtie 2/HISAT2索引命令；按同目录实际索引前缀使用。 |
| `rRNA/SortMeRNA/hisat2index/rRNA.fasta` | 76,005,166 B | 联合rRNA序列：联合rRNA参考；目录中8个RFAM/SILVA子库的总字节数与此文件相同，供rRNA识别及比对。 |
| `rRNA/SortMeRNA/hisat2index/rRNAGenome.1.ht2` | 33,861,356 B | HISAT2索引：HISAT2参考索引的分片1；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/hisat2index/rRNAGenome.2.ht2` | 17,150,076 B | HISAT2索引：HISAT2参考索引的分片2；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/hisat2index/rRNAGenome.3.ht2` | 1,019,735 B | HISAT2索引：HISAT2参考索引的分片3；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/hisat2index/rRNAGenome.4.ht2` | 17,150,071 B | HISAT2索引：HISAT2参考索引的分片4；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/hisat2index/rRNAGenome.5.ht2` | 895,796,249 B | HISAT2索引：HISAT2参考索引的分片5；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/hisat2index/rRNAGenome.6.ht2` | 17,268,120 B | HISAT2索引：HISAT2参考索引的分片6；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/hisat2index/rRNAGenome.7.ht2` | 12 B | HISAT2索引：HISAT2参考索引的分片7；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/hisat2index/rRNAGenome.8.ht2` | 8 B | HISAT2索引：HISAT2参考索引的分片8；共8个配套分片，调用时提供文件名前缀，不单独读取此文件。 |
| `rRNA/SortMeRNA/rRNA.fasta` | 76,005,166 B | 联合rRNA序列：联合rRNA参考；目录中8个RFAM/SILVA子库的总字节数与此文件相同，供rRNA识别及比对。 |
| `rRNA/SortMeRNA/rfam-5.8s-database-id98.fasta` | 2,280,449 B | rRNA子库：RFAM 5.8S rRNA子库，文件名标注id98聚类版本。 |
| `rRNA/SortMeRNA/rfam-5s-database-id98.fasta` | 8,525,326 B | rRNA子库：RFAM 5S rRNA子库，文件名标注id98聚类版本。 |
| `rRNA/SortMeRNA/silva-arc-16s-id95.fasta` | 3,893,959 B | rRNA子库：SILVA古菌16S rRNA子库，id95。 |
| `rRNA/SortMeRNA/silva-arc-23s-id98.fasta` | 752,022 B | rRNA子库：SILVA古菌23S rRNA子库，id98。 |
| `rRNA/SortMeRNA/silva-bac-16s-id90.fasta` | 19,437,013 B | rRNA子库：SILVA细菌16S rRNA子库，id90。 |
| `rRNA/SortMeRNA/silva-bac-23s-id98.fasta` | 12,911,743 B | rRNA子库：SILVA细菌23S rRNA子库，id98。 |
| `rRNA/SortMeRNA/silva-euk-18s-id95.fasta` | 13,259,584 B | rRNA子库：SILVA真核18S rRNA子库，id95。 |
| `rRNA/SortMeRNA/silva-euk-28s-id98.fasta` | 14,945,070 B | rRNA子库：SILVA真核28S rRNA子库，id98。 |

<a id="download"></a>

## 九、下载与后续更新

当前提供本篇Markdown、完整文件树和逐文件清单下载，原始序列与索引暂不上传网站。云盘准备完成后，会在[数据与参考配置资源区](/resources/data/)补充下载地址，并保持本文链接稳定。

- [下载本文Markdown](/assets/resources/documents/genome-reference-guide.md)
- [下载完整文件树](/assets/resources/data/all-genome/All_Genome-tree.txt)
- [下载逐文件CSV清单](/assets/resources/data/all-genome/All_Genome-files.csv)
- [下载JSON清单](/assets/resources/data/all-genome/All_Genome-files.json)

后续每次更新记录物种、组装、注释来源、构建软件及版本、变更内容和文件校验信息。`reference.json`中的哈希为历史构建元数据，本次没有重新读取全部大型文件计算校验和；正式分发时再随云盘版本提供完整校验清单。
