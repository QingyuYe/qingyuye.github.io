在配置sceasy和MAESTRO环境时，我遇到过这样的情况：Conda已经列出了完整安装计划，但后续频道下载中断，而对应软件包的网页下载路径仍可访问。于是我把清单中的包名、版本、build、频道和平台提取出来，生成具体文件链接，批量下载后再逐个安装。

这套流程在原记录中称为“强制下载法”。本文根据《sceasy安装（含通用强制安装办法）》与《Maestro下载_强制下载法》整理，保留2025年记录中的思路及v1.1修订，并将代码封装进 **whispersbio-bash 0.3.0**。

导航：[流程与文件](#workflow) · [获取安装计划](#plan) · [下载与校验](#download) · [本地安装](#install) · [MAESTRO与sceasy验证](#validation) · [完整代码](#code)

<a id="workflow"></a>
## 从安装清单到本地包

```text
完整Conda安装计划 → 解析精确包标识 → 构建两种格式的候选URL
       → 下载并检查归档 → 优先安装R/Python → 安装其余包 → 运行软件验证
```

| 步骤 | 输入 | 输出 | Bash函数 |
| --- | --- | --- | --- |
| 解析计划 | path.txt | urls.tsv | wb_conda_plan_urls |
| 下载归档 | urls.tsv | Download/与失败报告 | wb_conda_download_plan |
| 检查文件 | Download/ | SHA256清单 | wb_conda_verify_archives |
| 本地安装 | 新环境和包目录 | 已安装环境与日志 | wb_conda_install_local |

完整参数、输入输出和调用示例见[环境下载与本地安装模块](/tools/bash/environments/)。资源区另提供[独立代码完整包](/assets/resources/software/conda-force-install-1.0.0.zip)，保留同一套函数实现。

<a id="plan"></a>
## 1．保存一次完整的安装计划

以MAESTRO历史版本为例，先创建一个新环境，让Conda解析目标软件的依赖：

```bash
conda create -n maestro_rebuild --no-default-packages -y
conda install -n maestro_rebuild -c liulab-dfci maestro=1.5.0 --dry-run --show-channel-urls
```

将输出中的软件包条目保存为`path.txt`。每行包含显示名称与完整包标识，格式如下：

```text
_libgcc_mutex  conda-forge/linux-64::_libgcc_mutex-0.1-conda_forge
curl          pkgs/main/linux-64::curl-8.15.0-h14366f7_0
```

上面两行用于演示格式，实际安装保存整份依赖计划。显示列可能将长名称截断为`binutils_impl_lin~`，解析时使用第二列中的完整包名。频道、平台、版本和build都来自同一份计划。

安装Bash函数库后生成结构化下载清单：

```bash
curl -fLO https://qingyuye.github.io/assets/resources/whispersbio-bash-0.3.0.tar.gz
tar -xzf whispersbio-bash-0.3.0.tar.gz
source whispersbio-bash-0.3.0/lib/whispersbio.sh
wb_conda_plan_urls path.txt urls.tsv
```

`urls.tsv`保留包名、版本、build、频道、平台及`.conda`、`.tar.bz2`两个候选链接。计划函数直接生成文件；同名输出已存在时会停止，便于保留原清单。

## 2．区分普通频道与defaults实际子频道

原版从网页链接下载，v1.1补充了defaults路径，并修正带连字符包名的识别。

| 计划中的频道 | 下载路径形式 |
| --- | --- |
| conda-forge、bioconda、liulab-dfci、r等命名频道 | `https://anaconda.org/频道/包名/版本/download/平台/文件名` |
| pkgs/main、pkgs/r、pkgs/msys2 | `https://repo.anaconda.com/子频道/平台/文件名` |

例如`atk-1.0-2.36.0-h3371d22_4`中的包名是`atk-1.0`，版本为`2.36.0`，build为`h3371d22_4`。解析时从末尾分出版本和build，保留包名中的连字符。

原稿曾遇到“File is not a zip file”，下载结果实际为HTML页面。后续修订把`pkgs/main`等条目映射到正确仓库路径。判断这类错误要看最终文件内容和链接来源，不能仅根据文件扩展名推断需要额外令牌。

<a id="download"></a>
## 3．下载后检查真实归档

先预览候选命令，再执行下载：

```bash
wb_conda_download_plan urls.tsv Download 3
wb_conda_download_plan --execute urls.tsv Download 3
```

每个包先尝试`.conda`，成功后检查ZIP及必需成员；如果下载失败或归档不正确，再尝试`.tar.bz2`并检查包内`info/index.json`。已有有效包可复用；下载中断的`.part`保留用于续传。已有错误归档会保留为`.invalid.PID`，避免混入安装文件。

任务较长时使用包的CLI入口在后台运行：

```bash
nohup bash whispersbio-bash-0.3.0/bin/whispersbio-bash conda-download --execute urls.tsv Download 3 > download.log 2>&1 &
tail -f download.log
```

本次失败结果保存在`Download/failed_downloads.PID.tsv`。一个包的两个候选均失败时，流程记录条目并继续，其最终返回值为非零。下载完成后，核对日志及失败清单，再生成归档校验表：

```bash
wb_conda_verify_archives Download package-sha256.txt
(cd Download && sha256sum -c ../package-sha256.txt)
```

归档检查识别格式错误，SHA256记录本地文件的字节，供转移前后核对。两者与后续软件运行检查分别保留。

<a id="install"></a>
## 4．按R、Python、其余包的顺序安装

原v1.1安装脚本优先处理`r-base-*`和`python-*`。新接口保留这个顺序，将目标环境变为显式参数，并过滤普通文本、失败报告和未完成文件：

```bash
# 先预览顺序，再执行。
wb_conda_install_local maestro_rebuild Download
wb_conda_install_local --execute maestro_rebuild Download
```

也可以后台执行安装：

```bash
nohup bash whispersbio-bash-0.3.0/bin/whispersbio-bash conda-install-local --execute maestro_rebuild Download > install.log 2>&1 &
tail -f install.log
```

执行前会检查全部待安装归档，再确认目标环境存在。相同包有两个归档格式时优先`.conda`；出现多个版本或build时，先整理成同一套计划。某个安装失败会标记`INSTALL_FAILED`，最终返回非零。

底层命令是`conda install --offline --use-local --yes --name 环境名 本地包文件`。Conda对显式包文件的安装采用无需自动补齐依赖的方式，因此原始清单要包含整套依赖；基础解释器优先安装后，仍需验证目标软件。[Conda安装文档](https://docs.conda.io/projects/conda/en/stable/commands/install.html)说明了显式文件安装和`--use-local`的行为。

<a id="validation"></a>
## 5．MAESTRO与sceasy的历史验证记录

### MAESTRO

原记录采用MAESTRO 1.5.0、Python 3.8.12和R 4.0.5。在完成本地安装后，先运行：

```bash
conda run -n maestro_rebuild MAESTRO -h
```

原记录遇到PyTables/NumPy导入问题，调整`tables==3.7.0`与`numpy==1.21`后恢复。复现这套历史环境时，可在同名新环境中按记录处理，并重新检查入口：

```bash
conda run -n maestro_rebuild python -m pip install "tables==3.7.0" "numpy==1.21"
conda run -n maestro_rebuild MAESTRO -h
```

MAESTRO的[相关议题#166](https://github.com/liulab-dfci/MAESTRO/issues/166)也记录了从PyTables导入时出现`typeDict`错误的情况。上述版本组合来自原稿中的具体修复记录，使用时与对应Python及MAESTRO版本一起保存。

### sceasy

sceasy环境的检查包括R包、reticulate解释器以及实际对象转换。激活准备好的`sceasy_rebuild`环境，进入R后执行：

```r
library(sceasy)
library(reticulate)
use_python(Sys.which("python"), required=TRUE)
py_config()
py_module_available("anndata")
sceasy::convertFormat("example.h5ad", from="anndata", to="seurat", outFile="example.rds")
obj <- readRDS("example.rds")
class(obj)
dim(obj)
```

原稿以实际h5ad转为rds完成验证。本文使用通用文件名；执行时选择自己的测试数据，并将转换记录与软件包清单一起保存。

## 6．保留版本与方法记录

```bash
conda list -n maestro_rebuild --export > conda-packages.txt
conda run -n maestro_rebuild python -m pip freeze > pip-packages.txt
conda run -n maestro_rebuild Rscript -e 'sessionInfo()' > R-session.txt
```

建议保留原始计划、结构化URL清单、下载与安装日志、归档校验表，以及软件运行结果。本次Bash代码经过隔离的模拟下载/安装测试，覆盖频道路径、长包名、HTML错误、格式回退、安装顺序与失败状态；另以真实小包核对了conda-forge网页链接。

<a id="code"></a>
## 代码与手册

- [环境下载与本地安装：四个函数的完整参数](/tools/bash/environments/)
- [Bash包0.3.0：安装与使用](/tools/bash/)
- [独立代码完整包](/assets/resources/software/conda-force-install-1.0.0.zip)
- [独立CLI脚本](/assets/resources/software/conda-force-install-1.0.0/conda-force.sh)
- [完整流程函数](/assets/resources/software/conda-force-install-1.0.0/conda.sh)
- [输入格式示例](/assets/resources/software/conda-force-install-1.0.0/path.example.txt)
- [本文Markdown](/assets/resources/documents/conda-force-download-guide.md)
