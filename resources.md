---
layout: page
title: 文件资源
hide_sidebar: true
resource_index: true
permalink: /resources/
---

<p>收录软件安装包、文档、数据表、脚本、配置、图像和环境归档。按文件类型提供预览、浏览或下载；压缩环境下载后在本地恢复使用。</p>
<h2 id="whispersbio">软件安装包</h2>
{% include software_downloads.html %}
<h2 id="files">全部文件</h2>
<p>此列表自动收录资源目录及其子目录中的全部类型文件。相同路径更新文件后，下载入口保持不变。</p>
<div class="wb-table-wrap"><table><thead><tr><th>文件／相对路径</th><th>类型</th><th>打开方式</th></tr></thead><tbody>
{% assign resource_files = site.static_files | sort: "path" %}
{% for file in resource_files %}
{% assign prefix = file.path | slice: 0, 18 %}
{% if prefix == "/assets/resources/" %}
{% assign ext = file.extname | downcase %}
{% assign url = file.path | relative_url %}
<tr><td>{{ file.path | remove_first: "/assets/resources/" | escape }}</td><td>{{ ext | default: "文件" | escape }}</td><td><div class="wb-resource-actions">
{% if ext == ".pdf" %}<a href="{{ url }}" target="_blank" rel="noopener">预览PDF</a>
{% elsif ext == ".docx" or ext == ".doc" or ext == ".xlsx" or ext == ".pptx" %}{% assign full_url = site.url | append: url | url_encode %}<a href="https://view.officeapps.live.com/op/view.aspx?src={{ full_url }}" target="_blank" rel="noopener">Office在线查看</a>
{% elsif ext == ".png" or ext == ".jpg" or ext == ".jpeg" or ext == ".webp" or ext == ".gif" or ext == ".svg" %}<a href="{{ url }}" target="_blank" rel="noopener">查看图像</a>
{% elsif ext == ".txt" or ext == ".md" or ext == ".csv" or ext == ".tsv" or ext == ".json" or ext == ".yaml" or ext == ".yml" or ext == ".toml" or ext == ".ini" or ext == ".cfg" or ext == ".conf" or ext == ".r" or ext == ".py" or ext == ".sh" or ext == ".bash" or ext == ".gtf" or ext == ".gff" or ext == ".bed" %}<button type="button" data-resource-preview="{{ url }}">文本预览</button>
{% elsif ext == ".mp4" or ext == ".webm" or ext == ".mp3" or ext == ".wav" or ext == ".ogg" %}<a href="{{ url }}" target="_blank" rel="noopener">播放</a>
{% else %}<span>下载后使用</span>{% endif %}
<a href="{{ url }}" download>下载文件</a></div></td></tr>
{% endif %}
{% endfor %}
</tbody></table></div>
<pre id="resource-preview" class="wb-resource-preview" hidden aria-live="polite"></pre>
