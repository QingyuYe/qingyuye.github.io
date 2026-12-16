# Conda包直链下载与本地安装 · 1.0.0

这份独立代码与whispersbio-bash 0.3.0的环境模块使用同一实现。依赖Bash 4+、GNU coreutils、wget、unzip和tar；安装时需要Conda。保留三个sh文件在同一文件夹。

```bash
bash conda-force.sh plan path.txt urls.tsv
bash conda-force.sh download urls.tsv Download 3
bash conda-force.sh download --execute urls.tsv Download 3
bash conda-force.sh verify Download package-sha256.txt
conda create -n analysis_rebuild --no-default-packages -y
bash conda-force.sh install analysis_rebuild Download
bash conda-force.sh install --execute analysis_rebuild Download
```

path.example.txt仅演示计划格式。实际安装使用一次完整依赖解析生成的计划，包名、版本、build和平台须对应同一套环境。下载与安装默认只预览；计划和校验操作直接写指定清单。完整方法和参数见 https://qingyuye.github.io/conda-force-download/ 与 https://qingyuye.github.io/tools/bash/environments/ 。

文件作用：conda-force.sh为入口；common.sh为预览/参数辅助；conda.sh为四个流程函数；path.example.txt为输入示例；SHA256SUMS.txt为代码文件校验值。解压后可执行sha256sum -c SHA256SUMS.txt。

Copyright (c) 2026 Chi Zhou. All rights reserved.
