# 生信分析环境定义 · 2026-12-15

共18份Linux x86_64 Conda环境定义，按分析任务分别维护。每个 `*.environment.yml` 记录Conda与Pip依赖；同名 `*.R_packages.tsv` 记录环境中R包的实际版本。

```bash
# 指定新名称创建，随后激活。
conda env create -f zc_scanpy.environment.yml -n scanpy_rebuild
conda activate scanpy_rebuild
python -c 'import scanpy; print(scanpy.__version__)'
```

YAML使用标准频道名并移除本机prefix、源码路径及环境变量。定义来自Linux环境，在Linux x86_64或Windows的Linux子系统中使用。安装时需要访问Conda/Pip软件源。

R内自行安装或升级的包由R版本表补充记录。创建后，可使用 `Rscript -e 'packageVersion("Seurat")'` 检查所需R包，再按对应分析脚本安装指定版本。`tools_monocle2` 当前记录的是R基础环境；`zc_SCENIC` 当前记录的是R/Python基础依赖，主程序安装情况见目录清单。

```bash
# 在解压后的定义目录中检查这些文本文件的完整性。
sha256sum -c SHA256SUMS.txt
```

完整说明：https://qingyuye.github.io/conda-environment-catalog/
