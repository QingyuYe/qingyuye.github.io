---
layout: page
title: whispersbio-bash · Bash使用手册
permalink: /tools/bash/
hide_sidebar: true
tools_index: true
---

<nav class="wb-package-nav" aria-label="软件包导航"><a href="/tools/">总览</a><a href="/tools/r/">R · WhispersBioR</a><a href="/tools/python/">Python · whispersbio</a><a href="/tools/bash/">Bash · whispersbio-bash</a><a href="/resources/">文件资源</a></nav><p>上游软件调用、Conda运行、Slurm提交及文件校验。按任务选择模块，再按处理顺序组合函数。</p><div class="wb-table-wrap"><table><thead><tr><th>当前版本</th><th>原生接口</th><th>扩展函数变体</th><th>任务模块</th></tr></thead><tbody><tr><td>0.2.0</td><td>10</td><td>0</td><td>1</td></tr></tbody></table></div><nav class="wb-package-nav"><a href="#changelog">更新日志</a><a href="#installation">安装方法</a><a href="#examples">使用示例</a><a href="#modules">全部模块</a></nav><h2 id="changelog">更新日志</h2><div class="wb-table-wrap"><table><thead><tr><th>版本</th><th>日期</th><th>更新内容</th></tr></thead><tbody><tr><td>0.2.0</td><td>2026-12-14</td><td>首次提供Bash包：Cell Ranger、DNBC4tools、CellBender、HISAT2、Conda、Slurm及校验清单。</td></tr></tbody></table></div><a href="/tools/bash/changelog/">查看独立更新日志</a><h2 id="installation">安装方法</h2><pre><code class="language-bash"># Bash &gt;= 4；需要GNU coreutils
curl -fLO https://qingyuye.github.io/assets/resources/whispersbio-bash-0.2.0.tar.gz
tar -xzf whispersbio-bash-0.2.0.tar.gz
source whispersbio-bash-0.2.0/lib/whispersbio.sh
bash whispersbio-bash-0.2.0/bin/whispersbio-bash version
</code></pre><a href="/assets/resources/whispersbio-bash-0.2.0.tar.gz">下载 whispersbio-bash-0.2.0.tar.gz</a><p>外部软件需单独安装；默认打印命令，加--execute后启动。SHA256清单函数按参数直接读写清单。</p><h2 id="examples">使用示例</h2><pre><code class="language-bash">source whispersbio-bash-0.2.0/lib/whispersbio.sh
wb_cellranger_count sample01 reference fastqs 8 32
wb_conda_run analysis python --version
wb_sha256_manifest inputs checksums.sha256
</code></pre><h2 id="modules">全部模块</h2><div class="wb-table-wrap"><table><thead><tr><th>任务模块</th><th>作用</th><th>语言与入口</th></tr></thead><tbody><tr><td>上游计算与任务管理</td><td>构建上游软件命令，组织环境运行、任务提交及文件校验。</td><td><a href="/tools/bash/upstream/">Bash（10）</a></td></tr></tbody></table></div>
