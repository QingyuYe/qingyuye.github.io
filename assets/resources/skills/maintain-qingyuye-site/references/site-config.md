# 全站配置与实际渲染链

## 配置字段

当前站点配置位于 `_config.yml`。`title`为Chi's Lab Notes，`author`为Chi Zhou；`url`为`https://qingyuye.github.io`，`baseurl`为空字符串，`lang`为`zh-CN`，`timezone`为`Asia/Shanghai`。主题为`riggraz/no-style-please`，Markdown为kramdown的GFM输入，语法高亮为Rouge；默认文章链接是`/:slug.html`，单页可用`permalink`覆写。

`defaults`为posts设定`layout: post`；`theme_config`保留light外观、日期格式`%Y-%m-%d`等字段。当前`jekyll-feed`与`jekyll-seo-tag`分别提供RSS和SEO。完整公开配置快照见`../assets/config.snapshot.yml`，应与当前仓库比较后按字段修改。

## 文件与生效范围

| 修改目标 | 实际文件 | 关联内容 |
| --- | --- | --- |
| HOME / ABOUT / TAGS / TOOLS / RESOURCES顶栏 | `_layouts/default.html` | 链接使用`relative_url`；当前页用`aria-current` |
| 站点名称、页脚、网页描述 | `_config.yml`与`_layouts/default.html` | SEO、RSS链接、身份区域 |
| 首页介绍和笔记列表 | `index.md`、`_layouts/home.html` | 列表读取`site.posts`，优先显示`summary` |
| 正文、侧栏 | `_layouts/post.html`、`_includes/sidebar.html` | `hide_sidebar: true`切换单列 |
| 全局颜色、背景和正文样式 | `assets/css/custom.css` | 当前真正由default布局加载的全局样式 |
| 资源卡片和资源表 | `assets/css/resources-hub.css` | 由`resource_index`或`reference_article`启用 |
| 选项卡与按函数检索 | `assets/js/whispersbio-tabs.js`、`assets/js/whispersbio-docs.js` | 按既有data属性绑定 |
| 主题遗留菜单 | `_data/menu.yml` | 部分类目入口的历史数据；当前顶栏是布局内链接 |

主布局链为`default → home/page/post`；`whispersbio_document → page → default`。`page.document_include`在`whispersbio_document`布局阶段展开，复杂HTML由这一链路插入。

## 已有视觉参数

当前CSS采用绿色主题：`--text: #29352e`、`--muted: #7a857e`、`--accent: #426750`、`--line: #e5e9e5`、`--soft: #f3f6f3`。正文15px，系统中文字体栈；站点标题用Georgia/Times New Roman。中心面板最大1120px，背景图片为`/image/background.jpg`；双列侧栏宽250px，`site-grid-single`为单列。

全局主要响应式断点为800px、480px；资源网格为800px、520px，Tools表格等还有600px/640px的局部规则。按目标组件修改已有选择器，不把科研图的6pt要求应用到网页正文。

## 部署

仓库的`.github/workflows/jekyll.yml`监听master push及手动触发，声明Ruby 3.4、Bundler和`bundle exec jekyll build --baseurl ...`。但截至本快照，GitHub Pages设置实际为`build_type: legacy`，来源是`master`分支根目录；最近实际运行的是内置`dynamic/pages/pages-build-deployment`，日志为GitHub Pages 232/Jekyll 3.10.0。以Pages设置和本次提交的实际workflow run判断部署链，不能仅凭仓库存在工作流就认定其生效。

Gemfile保留GFM解析及当前运行依赖。修改工作流时保留`on`键的原意，避免用YAML 1.1解析后往返写入造成键名变化；无需改部署时保持工作流和Pages来源设置不变。
