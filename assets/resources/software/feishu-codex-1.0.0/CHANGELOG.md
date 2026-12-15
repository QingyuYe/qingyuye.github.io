# 1.0.0 · 2026-12-15

- 从已部署的本机项目整理完整 bridge.py 与 launch.py，桥接和加密逻辑保持源版本不变。
- 新增根目录 setup.py，支持 install、configure、check；建立独立环境，只填写非敏感配置，不处理真实密钥。
- 新增根目录 Start-Feishu.cmd，使用相对路径启动，代替绑定原电脑目录和个人称呼的入口。
- 提供 connection.example.json 与通用 persona.md，公开包不包含原连接配置、私人角色原稿、凭据缓存、消息数据库和 CLI 历史。
- 保留 outputs/feishu-codex 与 work 的层级，确保原脚本的 ROOT、STATE、TASKS 和 VAULT 推导仍成立。
- 收录原桥接与启动器的离线回归测试；测试只使用虚构凭据和临时目录。
- 迁移指南明确：新电脑重建 Python 环境、重新登录 Codex、重新输入 Secret；默认从新会话开始。
- 固定为同日更新后的源码快照，交互为一次回执、公开行动计划和每300秒进展；模板与说明同步到此版本，避免混用旧版30/60秒参数。
