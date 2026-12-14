---
layout: page
title: WhispersBioR · R使用手册
permalink: /tools/r/
hide_sidebar: true
tools_index: true
---

<nav class="wb-package-nav" aria-label="软件包导航"><a href="/tools/">总览</a><a href="/tools/r/">R · WhispersBioR</a><a href="/tools/python/">Python · whispersbio</a><a href="/tools/bash/">Bash · whispersbio-bash</a><a href="/resources/">文件资源</a></nav><p>注释映射、富集计算与单细胞分析辅助函数。按任务选择模块，再按处理顺序组合函数。</p><div class="wb-table-wrap"><table><thead><tr><th>当前版本</th><th>原生接口</th><th>扩展函数变体</th><th>任务模块</th></tr></thead><tbody><tr><td>0.2.0</td><td>12</td><td>298</td><td>8</td></tr></tbody></table></div><nav class="wb-package-nav"><a href="#changelog">更新日志</a><a href="#installation">安装方法</a><a href="#examples">使用示例</a><a href="#modules">全部模块</a></nav><h2 id="changelog">更新日志</h2><div class="wb-table-wrap"><table><thead><tr><th>版本</th><th>日期</th><th>更新内容</th></tr></thead><tbody><tr><td>0.2.0</td><td>2026-12-14</td><td>新增按任务归并的298个函数变体；增加函数查询、详情和精确版本加载；保留原生GO/KEGG接口。</td></tr><tr><td>0.1.0</td><td>2026-12-14</td><td>建立注释映射、富集计算、结果处理和批量分析接口。</td></tr></tbody></table></div><a href="/tools/r/changelog/">查看独立更新日志</a><h2 id="installation">安装方法</h2><pre><code class="language-r"># R &gt;= 4.1
install.packages(c(&quot;jsonlite&quot;, &quot;ggplot2&quot;))
if (!requireNamespace(&quot;BiocManager&quot;, quietly=TRUE)) install.packages(&quot;BiocManager&quot;)
BiocManager::install(c(&quot;AnnotationDbi&quot;, &quot;clusterProfiler&quot;, &quot;org.Hs.eg.db&quot;))
install.packages(&quot;https://qingyuye.github.io/assets/resources/WhispersBioR_0.2.0.tar.gz&quot;, repos=NULL, type=&quot;source&quot;)
library(WhispersBioR)
packageVersion(&quot;WhispersBioR&quot;)
</code></pre><a href="/assets/resources/WhispersBioR_0.2.0.tar.gz">下载 WhispersBioR_0.2.0.tar.gz</a><p>OrgDb应按研究物种选择；扩展函数的Seurat、CellChat等依赖按所用模块准备。</p><h2 id="examples">使用示例</h2><pre><code class="language-r">library(WhispersBioR)
db &lt;- load_orgdb(&quot;org.Hs.eg.db&quot;)
ids &lt;- map_gene_ids(c(&quot;TP53&quot;, &quot;BRCA1&quot;), db)
write.csv(ids, &quot;gene_ids.csv&quot;, row.names=FALSE)
</code></pre><h3>查询并选择扩展函数</h3><pre><code class="language-r">library(WhispersBioR)
fns &lt;- list_functions(&quot;trajectory&quot;, keyword=&quot;bin_pseudotime_matrix&quot;)
info &lt;- function_info(fns$id[1])
fn &lt;- get_function(fns$id[1])
fn(matrix(1:8, nrow=2), n_bins=2)</code></pre><h2 id="modules">全部模块</h2><div class="wb-table-wrap"><table><thead><tr><th>任务模块</th><th>作用</th><th>语言与入口</th></tr></thead><tbody><tr><td>基因组信息提取与注释</td><td>从基因组注释提取信息、整理标识映射，衔接表达矩阵与下游统计。</td><td><a href="/tools/r/genome/">R（7）</a></td></tr><tr><td>富集分析</td><td>围绕基因列表和背景集合，完成富集计算、筛选、分类展示和批量导出。</td><td><a href="/tools/r/enrichment/">R（80）</a></td></tr><tr><td>单细胞数据处理</td><td>围绕单细胞对象，处理输入、质量检查、细胞注释和结果提取。</td><td><a href="/tools/r/singlecell/">R（25）</a></td></tr><tr><td>发育轨迹分析</td><td>沿发育轨迹整理细胞与基因信号，进行拟时序分箱和阶段比较。</td><td><a href="/tools/r/trajectory/">R（27）</a></td></tr><tr><td>细胞通讯与调控</td><td>提取和展示细胞通讯、转录调控网络、调控子及模拟扰动结果。</td><td><a href="/tools/r/networks/">R（66）</a></td></tr><tr><td>通用绘图与数据整理</td><td>整理通用数据结构并绘图，作为多个分析任务的辅助函数。</td><td><a href="/tools/r/visualization/">R（80）</a></td></tr><tr><td>上游计算与任务管理</td><td>构建上游软件命令，组织环境运行、任务提交及文件校验。</td><td><a href="/tools/r/upstream/">R（22）</a></td></tr><tr><td>函数目录与版本选择</td><td>查询扩展函数、查看完整参数，按稳定ID选定一个实现并加载调用。</td><td><a href="/tools/r/catalog/">R（3）</a></td></tr></tbody></table></div>
