# Jekyll资源分区与原子发布

## 资源分类与打开方式

当前个人网站分区：文档与教程、AI Skills、软件与代码、运行环境、其他文件。文档页直接列全部文档；正式三语言包在Tools维护，软件区保留博客配套代码；已移除数据与参考配置分区。显式元数据优先，其次文件夹，最后以名称/扩展名辅助。Skill文件夹下的脚本、JSON和文档整体归AI Skills；环境归档不能仅因后缀是tar.gz就归软件。

PDF可浏览器预览；Office可提供在线查看与原文件下载；图片打开图像；文本、Markdown、表格文本、代码和配置可安全文本预览；音视频可播放；安装包、环境归档和其他二进制下载后使用。预览读取设合理上限，使用`textContent`显示文本，不把下载文件当HTML执行。

大库的资源卡允许只有文章、清单和空的云盘地址。下载按钮只对实际存在的文件或用户提供的链接显示。Skill提供完整ZIP，同时保留SKILL.md、参考与脚本单文件下载，便于审阅和更新。

带YAML前言的SKILL.md会被Jekyll当作页面，即使改成txt扩展名也可能被解析。单文件下载应提供原文输出路由：将原文放在include中，使用layout为null的文本页面通过permalink输出原文件名；最后以HTTP下载的SHA256确认前言和正文完整。ZIP中的原始SKILL.md直接保留。

## 生成与发布

1. 读取网站当前布局、路径和资源；保持既有文章与资源链接。先准备本地完整结果。
2. 复杂HTML由布局阶段include，避免GFM再次解析多行代码、表格或details；新JS/CSS插入可重复生成。
3. 为所有待变更文件生成固定清单。凭据由本地环境变量或用户指定文件提供，只用于认证。
4. 使用下述脚本生成精确计划；在当前任务已经授权发布时执行apply。脚本不代替任务授权。
5. 检查Pages部署结果、实际HTML、交互和下载SHA256。中文文件链接比较前URL解码；带演示表的模块应定位函数概览表，而非假设第一个表永远是概览。

```bash
python scripts/site_release.py plan release.json --output release-plan.json
python scripts/site_release.py apply release-plan.json --output release-result.json
python scripts/site_release.py status release-result.json
```

`release.json`字段见 [../assets/release.example.json](../assets/release.example.json)。`stage`相对该文件所在目录解析；`files`列出要发布的全部相对路径。脚本支持环境变量`GITHUB_TOKEN`/`GITHUB_PAT`或`--token-file`。没有凭据时停止，不把令牌粘贴进Skill、计划或网页。

脚本先固定远端head和目标文件哈希，再一次建立Git树、提交和分支更新。计划后本地内容或远端head变化会中止；不使用force。若分支更新响应不明，重新读取head确认是否已生效。恢复时先检查现状，再生成新的计划；不循环重复发布。

## 当前网站的展示与环境约定

Skill以中文显示名称说明职责，稳定id保留英文文件夹名；skill_files.yml记录每个辅助文件的归属和作用，同名脚本不跨Skill混列。运行环境发布YAML及包版本表，创建与conda run示例放在列表前；R内另行安装或升级的包附实测版本表。参考当前maintain-qingyuye-site Skill可获取站点布局与模板；未安装时直接读取网站最新配置。
