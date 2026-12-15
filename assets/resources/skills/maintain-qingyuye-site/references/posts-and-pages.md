# 博客、静态页面与归档格式

## 博客

新文章路径为`_posts/YYYY-MM-DD-标题.md`。参照`../assets/post-template.md`：`layout: post`、`title`、ISO日期、`type`、`summary`、标签列表、`published`、`hide_sidebar`和稳定`permalink`。`published`与`hide_sidebar`写YAML布尔值；模板按当前日期和任务改写。

标题由布局输出，正文从引言与二级标题开始。研究主线与详细方法按用户要求分别成文；技术文章先说明用途，再给输入、命令、输出与更新方法。代码围栏标注语言，表格分隔行紧接表头。现有全局默认链接是`/:slug.html`，新文章使用显式permalink可稳定外部引用；更新旧文章保留已有URL。

### type、categories、tags的差别

`type`控制首页和正文的类型徽标，如“生信实践”；它不会自动进入Jekyll分类归档。`_layouts/archive.html`把`which_category`传给`_includes/post_list.html`，后者读取`site.categories`。需要进入“分析实况”等归档时设置`categories: [分析实况]`。

`tags`用于`/tags/`及侧栏主题索引；当前标签锚点按排序位置生成`#tag-N`，复用已有渲染逻辑。`summary`在首页列表和正文标题下使用。`hide_sidebar: true`使当前页面单列；`published: false`用于暂不发布的文章。

## 静态页面

一般说明页采用`layout: page`、`title`、`permalink`和所需的`hide_sidebar`。复杂模块或资源页采用`layout: whispersbio_document`并指定`document_include`；include路径相对`_includes`，页面主体由该HTML提供。格式见静态页面模板。

## 图片与文件

图片使用`![具体说明](/images/项目/文件.png)`或当前网站真实图片目录。新绘科研图遵循Arial regular、6pt。参考资源与教程链接到资源区真实文件；Markdown下载版通常不带YAML前言，避免被Jekyll转换。文章中使用通用目录，不输出内部计算平台位置。

增加文章后核对标题、摘要、时间、分类归档、标签链接、图像以及资源下载。改版时先查最新源文件，保留无关段落和稳定链接。
