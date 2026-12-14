---
layout: page
title: whispersbio · Python使用手册
permalink: /tools/python/
hide_sidebar: true
tools_index: true
---

<nav class="wb-package-nav" aria-label="软件包导航"><a href="/tools/">总览</a><a href="/tools/r/">R · WhispersBioR</a><a href="/tools/python/">Python · whispersbio</a><a href="/tools/bash/">Bash · whispersbio-bash</a><a href="/resources/">文件资源</a></nav><p>注释表处理、表型统计、结果展示及上游接口。按任务选择模块，再按处理顺序组合函数。</p><div class="wb-table-wrap"><table><thead><tr><th>当前版本</th><th>原生接口</th><th>扩展函数变体</th><th>任务模块</th></tr></thead><tbody><tr><td>0.2.0</td><td>20</td><td>139</td><td>9</td></tr></tbody></table></div><nav class="wb-package-nav"><a href="#changelog">更新日志</a><a href="#installation">安装方法</a><a href="#examples">使用示例</a><a href="#modules">全部模块</a></nav><h2 id="changelog">更新日志</h2><div class="wb-table-wrap"><table><thead><tr><th>版本</th><th>日期</th><th>更新内容</th></tr></thead><tbody><tr><td>0.2.0</td><td>2026-12-14</td><td>新增139个函数变体和8个任务域；支持显式上下文、路径配置和同名版本选择。</td></tr><tr><td>0.1.0</td><td>2026-12-14</td><td>建立GTF解析、映射、结果绘图、目录批处理和上游调用接口。</td></tr></tbody></table></div><a href="/tools/python/changelog/">查看独立更新日志</a><h2 id="installation">安装方法</h2><pre><code class="language-python"># Python &gt;= 3.10
python -m pip install &quot;https://qingyuye.github.io/assets/resources/whispersbio-0.2.0-py3-none-any.whl&quot;
python -c &quot;import whispersbio; print(whispersbio.__version__)&quot;
</code></pre><a href="/assets/resources/whispersbio-0.2.0-py3-none-any.whl">下载 whispersbio-0.2.0-py3-none-any.whl</a><p>基础依赖为pandas、numpy和matplotlib；扩展函数的scipy、scanpy等依赖按具体函数准备。</p><h2 id="examples">使用示例</h2><pre><code class="language-python">import whispersbio as wb
genes = wb.read_gtf(&quot;reference_demo.gtf&quot;, feature_type=&quot;gene&quot;)
genes.to_csv(&quot;genes.csv&quot;, index=False)
</code></pre><h3>查询并选择扩展函数</h3><pre><code class="language-python">import whispersbio as wb
fns = wb.list_functions(&quot;statistics&quot;, keyword=&quot;hedges_g_change&quot;)
info = wb.function_info(fns[0][&quot;id&quot;])
fn = wb.get_function(fns[0][&quot;id&quot;])
print(fn([1, 2, 3], [3, 4, 5]))</code></pre><h2 id="modules">全部模块</h2><div class="wb-table-wrap"><table><thead><tr><th>任务模块</th><th>作用</th><th>语言与入口</th></tr></thead><tbody><tr><td>基因组信息提取与注释</td><td>从基因组注释提取信息、整理标识映射，衔接表达矩阵与下游统计。</td><td><a href="/tools/python/genome/">Python（6）</a></td></tr><tr><td>富集分析</td><td>围绕基因列表和背景集合，完成富集计算、筛选、分类展示和批量导出。</td><td><a href="/tools/python/enrichment/">Python（25）</a></td></tr><tr><td>单细胞数据处理</td><td>围绕单细胞对象，处理输入、质量检查、细胞注释和结果提取。</td><td><a href="/tools/python/singlecell/">Python（3）</a></td></tr><tr><td>统计与纵向表型</td><td>整理表型与纵向数据，执行分组比较、效应量、多重校正和结果展示。</td><td><a href="/tools/python/statistics/">Python（78）</a></td></tr><tr><td>发育轨迹分析</td><td>沿发育轨迹整理细胞与基因信号，进行拟时序分箱和阶段比较。</td><td><a href="/tools/python/trajectory/">Python（2）</a></td></tr><tr><td>细胞通讯与调控</td><td>提取和展示细胞通讯、转录调控网络、调控子及模拟扰动结果。</td><td><a href="/tools/python/networks/">Python（11）</a></td></tr><tr><td>通用绘图与数据整理</td><td>整理通用数据结构并绘图，作为多个分析任务的辅助函数。</td><td><a href="/tools/python/visualization/">Python（19）</a></td></tr><tr><td>上游计算与任务管理</td><td>构建上游软件命令，组织环境运行、任务提交及文件校验。</td><td><a href="/tools/python/upstream/">Python（12）</a></td></tr><tr><td>函数目录与版本选择</td><td>查询扩展函数、查看完整参数，按稳定ID选定一个实现并加载调用。</td><td><a href="/tools/python/catalog/">Python（3）</a></td></tr></tbody></table></div>
