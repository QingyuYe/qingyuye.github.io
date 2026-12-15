# 1.1.0 · 社区版桥接迁移资源

- 以实际部署的 lark-channel-bridge 0.7.1 为主线，替代1.0.0的自建Python文本桥接教程；旧包仅作历史资料。
- bootstrap.py 新增本机独立安装、配置生成和只读检查；运行中的bridge内禁止执行安装/配置。
- runtime-lock/ 固定顶层版本及全部npm依赖，不全局安装、不复制node_modules。
- launch.py 保留原DPAPI与公开配置函数，移除旧Python接收器入口；community_launch.py 改为通用codex profile、首次可输入Secret，并拒绝在bridge子进程内重绑环境。
- apply_community_patch.py 增加上游SHA-256验证，完整补丁输出改为相对导入；修复0.7.1 supervisor未透传skip-check的问题。
- progress_stream.mjs 保留原公开阶段/五分钟提示实现，源码和完整打补丁CLI同时提供；补丁不处理内部推理。
- 模板全部替换为通用配置与简短人设；不包含真实App ID、open_id、会话UUID、私人角色原稿、密钥、控制台令牌或运行日志。
- 明确飞书与桌面共享文件但历史独立；新电脑默认新会话，旧会话迁移另行评估，不能复制单个会话索引冒充历史恢复。
