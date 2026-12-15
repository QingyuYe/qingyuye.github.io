# Tools与函数模块格式

## 页面组织

`/tools/`先给R、Python、Bash概览表及作用说明，再给选择建议与更新入口，全部模块放在最后。三种语言分别位于`/tools/r/`、`/tools/python/`、`/tools/bash/`，各自维护描述、更新日志、安装、示例与全部模块。

一类任务对应一个模块，如基因组信息提取、富集分析、轨迹、单细胞处理、统计或网络。按真实输入输出及算法职责归并，不按来源脚本编号排列。新增语言或模块时更新相应入口和数据索引；当前R/Python/Bash分别有9/9/1个模块，这些数字是快照，后续新增时据实同步。

## 当前文件链

`tools-r-genome.md`等页面使用`layout: whispersbio_document`、`hide_sidebar: true`、`tools_index: true`，`document_include`指向`whispersbio_documents/tools-r-genome.html`。`_data/whispersbio.yml`记录软件包、语言与模块导航；`_data/whispersbio_changelog.yml`分r/python/bash保存版本、日期和更新描述。

仓库同时存在`tools_module`布局和`_data/whispersbio_modules.yml`的旧文章链。修改当前Tools入口时沿用页面实际声明的include；维护引用旧布局的历史文章时保留其数据链。复杂HTML由布局展开，避免被GFM再次解释为表格或代码。

## 模块内部

按“读取检查 → 转换准备 → 计算 → 筛选汇总 → 展示 → 导出”的实际顺序逐个介绍函数。模块开头的选项卡分别放应用场景与作用、使用示例、演示与文件；随后给仅含函数、场景、作用的概览表及搜索框。

每个函数用`details.wb-function`折叠；summary显示函数名和短作用，同名变体保留稳定ID。展开后说明依赖、完整签名、所有参数及默认值、输入文件/对象、输出文件/对象、调用示例。只返回对象的函数应写明由调用者导出；R的`...`、Python关键字参数和Bash外部命令参数按原接口记录，不截断参数。

`../assets/function-module-template.html`使用站内真实`map_gene_ids`签名作为教学示例；按实际函数、参数与文件替换内容和ID，避免复制演示结果充当真实分析结果。

## JS与HTML接口

- 每组选项卡容器带`data-tab-group`，内有`role="tablist"`。
- 每个tab带唯一`id`、`data-tab-target`、`aria-controls`与`aria-selected`；目标panel的`id`与`aria-labelledby`反向对应tab。
- 当前JS负责点击、方向键/Home/End及URL hash切换。保持所有panel的ID唯一，避免模块与函数之间碰撞。
- 搜索框带`data-function-search`，概览行与折叠项分别带`data-function-row`和`data-function-item`；检索内容预先小写。
- 折叠项ID与概览链接一致，hash定位时已有脚本会展开对应details。

包更新同时维护`_data/whispersbio.yml`中的版本、安装包地址、SHA256、文件名与大小，并更新对应语言日志和使用示例。正式包的入口位于Tools；资源区的软件分区用于博客引用的独立代码。
