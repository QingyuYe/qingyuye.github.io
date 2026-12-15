# 五个资源分区与索引格式

当前资源总览`/resources/`只汇总五个分区：文档与教程、AI Skills、软件与代码、运行环境、其他文件。现有`/resources/data/`仅保留回总览的兼容跳转，数据与参考配置不在当前导航中。除非用户后续改变要求，维护时沿用这五项。

| 分区 | 页面及include | 内容格式 |
| --- | --- | --- |
| documents | `resources-documents.md` → `resource_section` → `resource_rows` | “全部文档与教程”下直接列文件，无飞书或其他主题推广块 |
| skills | `resources-skills.md` → `ai_skill_cards` | 每个Skill独立卡片、完整下载与入口；辅助文件按归属折叠并附注释 |
| software | `resources-software.md` → `resource_rows` | 博客配套代码、独立工具、迁移文件；正式三语言包在Tools维护 |
| environments | `resources-environments.md` → `conda_environment_resources` | 顶部创建/调用方法，随后YAML与包版本清单 |
| other | `resources-other.md` → `resource_rows` | 其余文件，依实际类型预览或下载 |

`_data/resource_sections.yml`控制分区名称、描述、URL及空状态；`resource_hub.html`给总览卡片；`resource_nav.html`给分区导航。`resource_category.html`和`resource_rows.html`管理静态文件归属与列表，修改分类时检查旧文件不会意外转入其他分区。

## 文档与代码

文档存`assets/resources/documents/`；博客代码存`assets/resources/software/`，文章与文件互相链接。`_data/resource_files.yml`以完整站内文件路径为键，字段可含`title`、`category`、`version`、`article_url`、`download_name`。同一资源只在所属分区展示；现有三语言安装包保留Tools访问。

`resource_actions.html`按扩展名给PDF、Office、图片、文本或音视频选择操作。文本预览通过`data-resource-preview`和唯一`#resource-preview`容器，JS使用`textContent`显示，大小上限1MB；二进制提供下载。

## Skill归属

`_data/ai_skills.yml`每项包含id、中文name、group、version、updated、description、url、download、entry_download、file_count与ZIP sha256。id是稳定文件夹名；显示名说明职责。

`_data/skill_files.yml`以Skill id为键，每个文件记录Skill内相对path、站内url和note作用注释。同名`site_release.py`等文件通过所属Skill区分，不在软件区重复展示。`skill_file_table.html`接受`skill_id`，只输出该Skill的文件；说明页也应限制到自身。

新增Skill需要完整文件夹ZIP、说明页、SKILL.md原文下载、这两份索引及按需的resource_files元数据。详细原文路由见下载参考。示例字段见`../assets/skill-metadata.example.yml`。

## 运行环境

环境资源是`assets/resources/environments/日期/名称.environment.yml`和包版本表；`_data/conda_environments.yml`记录name、group、purpose、highlights、python、r、yaml_url、依赖数量及可选r_packages_url。

页面开头示例：`conda env create -f 名称.environment.yml -n 新名称`，随后`conda activate 新名称`或`conda run -n 新名称 ...`。YAML保留名称、公开软件源、Conda/Pip依赖，移除本机prefix、环境变量与本地源码URL。R内另行安装/升级的包附实测版本表；不要把Conda旧记录写成R当前版本。当前18份定义来源是Linux x86_64；发布的是定义与包信息，约88KB的定义ZIP与完整环境二进制是不同交付物。
