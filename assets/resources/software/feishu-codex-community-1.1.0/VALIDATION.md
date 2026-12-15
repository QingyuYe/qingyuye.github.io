# 社区版迁移包验证 · 2026-12-15

本文件只报告本轮实际完成的离线检查，不将历史部署记录或单条命令完成视为整套新电脑接入验收。

| 检查 | 本轮结果 |
| --- | --- |
| 配置生成与工作区权限 | Python unittest 4项通过：规则继承、SecretRef、bridge内禁止安装、固定依赖lock |
| 公开过程与最终结果 | 使用0.7.1真实JSONL翻译器及合成子进程事件通过；包括开始提示、公开commentary、唯一最终结果 |
| 五分钟阶段提示 | 25ms加速时钟测试通过；没有真实等待五分钟 |
| 失败和中断 | 合成进程非零退出及interrupted结果通过 |
| 内部推理排除 | 合成reasoning哨兵未出现在转发结果中 |
| 补丁重放 | 相同上游重复执行输出字节相同；哈希限制已写入补丁器 |
| Python与JavaScript语法 | AST解析及node --check通过 |
| 个人路径、真实账户编号、令牌与会话UUID扫描 | 公共白名单文件扫描通过；未读取实际配置或凭据缓存 |
| 包内完整性与资源链接 | 发布打包时执行白名单、ZIP CRC、逐文件SHA-256及文章资源链接检查 |

尚未进行：在另一台物理Windows电脑安装、DPAPI真实账户加解密、重新登录与后台授权、飞书在线消息收发、本地Ruby/Jekyll完整构建。本轮未重启或改动正在运行的bridge，未发送额外飞书测试消息，未读取或导出账号凭据。运行环境、权限与网络变化后需重新做在线验收。

执行离线测试：

```powershell
py -3.13 -m unittest discover -s tests -p test_configuration.py -v
node tests/test_progress.mjs
```

完整CLI副本供审阅，正常使用请执行根目录bootstrap.py和Start-Feishu.cmd；不要直接把community-patch/cli.js当作独立已安装程序运行。
