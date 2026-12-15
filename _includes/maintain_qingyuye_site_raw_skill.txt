---
name: maintain-qingyuye-site
description: 维护QingyuYe个人Jekyll网站的配置、博客与静态页格式、Tools函数文档和资源区结构。适用于在现有站点新增内容或调整版式。
---

# 个人网站配置与版式维护

网站是 `https://qingyuye.github.io`，仓库是 `QingyuYe/qingyuye.github.io`，当前主分支是 `master`。本Skill保存2026年12月15日的实际结构与用户约定。先读取任务涉及文件的最新远端版本，再按请求准备修改；用户后续明确调整结构时，以新要求为准。

## 按任务读取规则

| 任务 | 读取内容 | 可复用模板 |
| --- | --- | --- |
| 标题、导航、首页、背景、布局或部署 | [全站配置](references/site-config.md) | `assets/config.snapshot.yml`、`assets/site-map.yml` |
| 写博客、建立静态页面、处理分类与标签 | [文章与页面](references/posts-and-pages.md) | `assets/post-template.md`、`assets/static-page-template.md` |
| Tools总览、语言手册、更新日志或函数模块 | [Tools格式](references/tools-modules.md) | `assets/function-module-template.html` |
| 文档、Skill、博客代码或环境定义 | [资源分区](references/resource-sections.md) | `assets/skill-metadata.example.yml` |
| 增加下载、导出Skill或完成发布 | [下载与发布](references/downloads-and-release.md) | 本Skill的检查脚本 |

只读取当前任务需要的参考。配置快照用于定位现有字段，修改时合并最新文件；它不是整站覆盖文件。`assets/site-map.yml`标明入口、布局、资源数据与脚本之间的关系。

## 网站当前约定

- 保持现有中文内容、绿色主题和导航；全局菜单实际由 `_layouts/default.html` 的顶部导航维护，`_data/menu.yml`不是当前顶栏的数据源。
- 普通博客采用Markdown；复杂函数选项卡、参数表和折叠详情放在HTML include，通过 `whispersbio_document` 布局插入。
- Tools按任务组织模块，R/Python/Bash独立维护说明、安装、示例和日志。函数概览仅显示名称、场景、作用，详情按处理顺序折叠展示。
- 资源区采用文档、AI Skills、软件与代码、运行环境、其他文件五个分区。文档页直接列文档；软件页放博客配套代码；正式三语言包归Tools。
- 运行环境提供YAML和包版本资料，页面前部写创建与调用方法。完整环境归档、云盘等大文件的托管由用户当前要求决定。
- 公开稿件使用相对资源路径与通用示例目录。新绘科研图按用户当前要求使用Arial regular、6 pt；网页字体沿用站点CSS。

## 检查与交付

在本地准备完整修改文件，记录来源基线。检查脚本需要Python 3.9+和PyYAML；它检查frontmatter、页面路由、选项卡ID、Skill归属及资源数据结构，不执行分析或安装环境：

```bash
python scripts/check_content.py --root stage
```

如只检查部分文件，可加 `--paths 文件1 文件2`。在完整网站检出中加 `--complete-site`，进一步检查Skill单文件目标是否存在。模板中的日期、标题和路径应按当前任务修改。

用户已要求上传时继续完成发布，无需重复询问既有授权；仅保存或审阅时交付本地文件。可衔接现有 `$publish-jekyll-site`，也可用项目已有Git/API发布方式。按当前远端基线提交精确文件，随后确认对应Pages部署与公开页面、下载字节。Skill不包含任何认证值或本机认证位置。
