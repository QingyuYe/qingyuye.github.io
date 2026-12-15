# GitHub API原子发布与不确定响应处理

使用现有认证适配器向api.github.com发送请求。公开脚本只接受运行环境提供的认证值，不内置本机路径；HTTP错误只输出状态码，不输出请求头或响应中的敏感内容。GET可有限重试，POST/PATCH不自动重试。

1. plan读取目标branch的head和递归tree，保存stage白名单字节对应的Git blob SHA、远端同路径的原SHA。tree被截断时停止。
2. apply重新读取stage并逐字节算SHA。文件、路径、branch或tree变化均拒绝继续。
3. 上传变更blob，验证GitHub返回SHA。以base_tree创建新tree，保留未列出的文件。
4. 创建以base_commit为父的提交，先保存候选commit。再次确认branch未变化后，以force=false更新ref。
5. PATCH响应不明时查询branch；若其head已是候选commit，继续内容验证；否则保存结果并停止，不自动覆盖新head。
6. 查询提交tree，逐一核对所有白名单文件。再轮询head_sha等于该commit的Pages workflow，记录status、conclusion及运行链接。

提交和部署是两个状态。Workflow不存在、排队、失败、取消或超时都不能报告已上线；保留已完成的commit，修复明确问题后继续同一部署链路。轮询应有间隔和总时限；网络故障不应触发第二次发布。

若result旁存在.pending.json但没有最终result，先用其中candidate_commit查询Git对象及目标branch，再决定恢复或重新计划。候选提交已在远端祖先链上时，应验证文件并记录实际状态，不依赖“当前head必须相等”判断历史提交是否存在。

公开校验应检查实际部署URL的正文和下载SHA-256，可采用缓存绕过查询参数。文章页200但正文仍是旧版、下载返回HTML错误页，均算未通过。不要把鉴权回调、私有控制台URL或本机路径写入公开发布记录。
