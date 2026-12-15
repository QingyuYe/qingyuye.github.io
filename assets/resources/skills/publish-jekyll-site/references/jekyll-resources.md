# 文章和资源在既有Jekyll站点中的位置

先读站点现有布局；以下是采用_data资源索引时的映射，不强制其他站点改结构。

| 内容 | 常见位置 | 需要同步 |
| --- | --- | --- |
| 正式文章 | _posts/日期-标题.md | layout、title、date、published、permalink及站点使用的分类字段 |
| 下载文档 | assets/resources/documents/ | 文章内下载入口、resource_files.yml关联 |
| 软件和脚本 | assets/resources/software/ | 完整ZIP、单文件入口、版本、许可与校验清单 |
| Skill | assets/resources/skills/目录名/ | SKILL.md、必要脚本/参考与agents元数据 |
| Skill索引 | _data/ai_skills.yml | id、name、version、url、download、entry_download、file_count、sha256 |
| 通用资源索引 | _data/resource_files.yml | 文件路径、标题、分区、版本、文章关联 |
| Skill说明页 | resources-skill-目录名.md | 独立permalink及既有document布局 |

文章与资源双向引用：文章链接资源入口和下载；资源条目链接文章；Skill卡片链接说明页、完整ZIP及原文入口。图像、数据或环境归档按站点已有分区归属。

Jekyll会消费Markdown开头的YAML前言，直接转换后的HTML不能作为原始SKILL.md交付。可复用既有站点的“原文txt include + 无布局路由页”方式：原始SKILL.md进入ZIP，原文内容保存在_include文本文件，路由页将其输出到约定的.md URL。发布后下载该URL，与ZIP中的SKILL.md逐字节比较。

避免Git的行尾转换破坏校验值。对版本资源目录可使用局部.gitattributes保留原始字节，或统一在打包、提交前规范行尾。提交后应核对Git存储字节，不能只校验工作目录副本。

ZIP以明确文件清单生成，跳过node_modules、虚拟环境、.git、缓存、实际连接配置、运行日志及数据库。模板只能有占位值。递归扫描ZIP成员名与内容，保留上游LICENSE。压缩包的SHA-256记录在资源索引；逐文件清单一般不将其自身哈希写入自身。

## QingyuYe网站当前资源规范

当前资源区采用文档、AI Skills、软件与代码、运行环境、其他文件五个分区。文档页直接列文件；正式R/Python/Bash包保留在Tools，资源软件区只列博客配套代码。Skill索引还包括group，skill_files.yml按Skill id列出path/url/note，说明页只显示所属文件。资源总览不重复加入某篇博客的整段介绍。

运行环境上传YAML和包版本表，页面开头提供conda env create与conda run示例；R内安装/升级的版本另附表。全站配置和格式详见maintain-qingyuye-site Skill，若未安装则以远端最新文件为准。
