# 原文下载、版本包与发布核验

## Skill原文路由

Jekyll会处理SKILL.md的YAML前言。网站采用三个配套位置提供原文：

1. ZIP中`技能目录/SKILL.md`保存完整原始字节。
2. `_includes/技能名_raw_skill.txt`保存同样原文。
3. `assets/resources/skills/技能名/SKILL.md.txt`是无布局路由页，permalink指向`/assets/resources/skills/技能名/SKILL.md`，其正文仅include原文。

路由页内容形如：

{% raw %}
```liquid
---
layout: null
permalink: /assets/resources/skills/example-skill/SKILL.md
---
{% include example_skill_raw_skill.txt %}
```
{% endraw %}

直接把SKILL.md或改后缀的文件放进Jekyll目录，不代表自动保留原始字节。带frontmatter的博客和静态页模板也应通过原文include路由下载，避免样例permalink或不存在的include参与网站构建。以HTTP下载结果与ZIP成员逐字节比较为准，注意路由include后不附加额外换行。

当前Pages内置插件也可能渲染没有frontmatter的Markdown。Liquid在Markdown代码围栏之前处理；参考文档中的字面Liquid示例应使用raw区块包裹，例如本段前面的完整路由示例，避免示例include被执行。检查时把这些文档也纳入渲染范围。

## 版本化文件

ZIP文件名带固定版本，如`maintain-qingyuye-site-1.0.0.zip`，内部保留技能根目录。索引记录ZIP SHA256与文件数；更新时发布新版本并更新当前入口，旧版本包保留原文件。单文件目录展示当前版本，各文件注释明确归属。

脚本、环境定义和模板按用途进入各自分区。所有公开文件与ZIP内容需要移除认证、私有配置及本机运行信息；配置快照仅来自已经公开的站点文件，不包含执行环境凭据。原始分析代码、数据和大归档的公开范围由当前任务单独确定。

## 任务与发布

读取当前远端head后建立stage白名单和逐文件hash；共享数据文件以最新远端为基础合并。用户明确要求上传时完成这次发布，读取Skill不额外产生权限。可使用已有项目发布脚本或`$publish-jekyll-site`；认证由宿主和现有本机方式提供，不写入公共模板。

提交后先核对远端文件，再等待对应commit的Pages workflow成功。检查相关页面：全站导航、文章分类、Tools选项卡与折叠、资源分区、Skill原文以及ZIP和单文件下载。SHA256和字节一致性属于下载检查；语法检查不等同于页面已经上线。
