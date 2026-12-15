---
name: publish-jekyll-site
description: 将已整理的博客、脚本资源和Skill以可审阅的GitHub原子提交发布到Jekyll个人网站，并验证Pages部署及公开下载。适用于投稿和网站资源更新，不代替写作或新建网站。
---

# Publish Jekyll Site

从用户指定的稿件和资源生成明确文件清单，保持既有网站布局与无关文件。用户已明确要求上传或发布时继续完成发布；仅审阅或保存时停在计划。执行环境的权限与审批仍然生效。

## 选择现有发布方式

先读仓库及项目约定、现有发布脚本和资源索引，确认仓库、分支、站点地址及预期基线。优先使用项目已有的认证适配器，使认证值只留在本机进程；不将认证文件、认证位置、用户目录或真实账户编号复制到公共资源。可用Git和GitHub API两种路径；本Skill的脚本实现API的plan/apply/status流程，不需要工作目录含.git。

复用已有适配器时，调用其认证接口；不将认证内容输出给模型、不把值放进命令行、计划或结果。公开CLI支持由运行环境提供GITHUB_TOKEN；环境尚无可用认证时按宿主支持的授权方式处理，不猜测或搜集凭据。认证或权限阻止操作时保留可审阅文件，说明尚未提交或尚未部署。

## 准备文章和资源

读取[references/jekyll-resources.md](references/jekyll-resources.md)，据既有站点结构更新文章、下载资源及相互引用。采用明确白名单；ZIP内也要检查，不能只扫外层文件。公共文稿使用通用目录和占位值，不携带私人角色原稿、运行数据库、控制台链接或会话记录。

需要绘图时遵循用户当前字体要求；没有必要时不额外生成图片。保持脚本完整、紧凑并附用途注释，交付修改后的完整文件并列出修正位置。上游代码保留许可和来源。

对文章检查frontmatter、permalink、发布时间、内部下载链接、资源元数据和必要的静态文件。含YAML前言的SKILL.md下载应保留原文，使用站点现有的原文路由，发布后核对字节。

## 生成可审阅计划

在独立stage目录中只放本次实际要提交的内容。使用[assets/release.example.json](assets/release.example.json)的字段生成任务本地spec，仓库、分支和站点地址由当前任务确定，示例不表示已获授权。执行：

```text
python scripts/site_release.py plan release.json --output release-plan.json
```

计划记录远端head、tree、逐文件Git blob SHA、修改前SHA及实际变更列表。对已有共享页面，应确保本地版本基于当前远端；可在spec设置expected_base_commit防止旧快照覆盖新内容。相同内容不产生重复提交。

## 提交、部署和核验

具体机制见[references/atomic-publish.md](references/atomic-publish.md)。确认当前请求授权本次发布后执行apply，不因Skill被选中而扩大发布范围：

```text
python scripts/site_release.py apply release-plan.json --output release-result.json
python scripts/site_release.py status release-result.json --output deployment-status.json
```

apply重新核对本地字节和远端基线，以原tree为基础只更新白名单路径，创建一次提交，并以force=false推进分支。任何基线变化都停止重新比对，不强推。写操作响应不明时先查询候选提交和远端分支；不能盲目重放上传。

远端blob核对成功只代表内容已提交。继续查询与该commit对应的Pages workflow；完成且success后，再检查文章、资源入口、Skill原文路由及ZIP。对下载按SHA-256核对，对页面检查关键内容；不要把本地命令退出、API受理或分支已更新表述为网站已经上线。

最终报告提交链接、实际文章和资源地址、验证结果与尚未完成的事项。公开页面不包含本机认证方式的私密细节。用户没有要求发送额外通知时不向其他聊天或联系人发消息。
