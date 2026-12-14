---
layout: page
title: "Resources"
hide_sidebar: true
permalink: /resources/
---

<a id="whispersbio"></a>

## 软件与工具

WhispersBio提供R和Python两个安装包。首次使用可先阅读[工具与函数导航]({{ '/tools/' | relative_url }})，选择需要的功能模块，再按环境安装。

{% include software_downloads.html %}

## 文档资料

{% assign resource_files = site.static_files | sort: "path" | reverse %}
<ul>
{% for file in resource_files %}
  {% assign asset_path = file.path | downcase %}
  {% assign ext = file.extname | downcase %}
  {% if asset_path contains "assets/resources/" %}
    {% if ext == ".pdf" or ext == ".docx" %}
      {% assign filename = file.path | split: "/" | last %}
      {% assign date = filename | slice: 0, 10 %}
      {% assign title = filename | remove_first: date | remove_first: "-" | remove: ext | replace: "_", " " %}
      {% assign resource_url = "/assets/resources/" | append: filename %}

      {% if ext == ".docx" %}
        {% assign public_file_url = site.url | append: resource_url %}
        {% assign encoded_file_url = public_file_url | url_encode %}
        {% assign link_url = "https://view.officeapps.live.com/op/view.aspx?src=" | append: encoded_file_url %}
      {% else %}
        {% assign link_url = resource_url | relative_url %}
      {% endif %}

      <li>
        <time>{{ date }}</time> ·
        <a href="{{ link_url }}"{% if ext == ".docx" %} target="_blank" rel="noopener"{% endif %}>
          {{ title | escape }}
        </a>
      </li>
    {% endif %}
  {% endif %}
{% endfor %}
</ul>
