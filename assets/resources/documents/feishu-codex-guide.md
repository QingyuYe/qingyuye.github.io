# 飞书连接本机 Codex · Windows 迁移包

版本：1.0.0，整理日期：2026-12-15。本文和配套博客基于实际使用的桥接程序整理；新增安装入口经过离线检查，换机后的飞书后台授权和端到端收发需在目标电脑验证。

## 目录必须保留

```text
feishu-codex-1.0.0/
  setup.py
  Start-Feishu.cmd
  README.md
  CHANGELOG.md
  SHA256SUMS.txt
  outputs/feishu-codex/
    bridge.py
    launch.py
    requirements.txt
    connection.example.json
    persona.md
  tests/
    test_feishu_bridge.py
    test_feishu_launcher.py
  work/                       # 安装、启动后生成，不随下载包分发
    feishu-venv/
    feishu-tasks/
    feishu-runtime/
```

原程序通过自身位置推导根目录。不要只把 bridge.py 或 launch.py 单独搬走；应解压完整目录，再运行以下命令。所有命令从解压后的根目录执行，示例目录为 `C:\Tools\feishu-codex-1.0.0`。

## 1. 准备 Windows 和 Codex

安装 Python 3.13 和官方 Windows Codex CLI/桌面程序，完成登录及本机沙箱设置。官方仓库提供的 Windows 独立安装命令如下；执行前可先查看脚本，其执行策略参数仅作用于该次 PowerShell 进程，不修改全局策略。已安装原生 CLI 时跳过安装。[官方安装说明](https://github.com/openai/codex#installing-and-running-codex-cli)

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
```

桥接当前要求 PATH 中有可直接启动的 `codex.exe`，只找到 `codex.cmd` 或 `codex.bat` 会拒绝运行。若桌面程序自带的 CLI 没有加入 PATH，将该程序实际安装目录下的 `bin` 添加到用户 PATH，再重新打开 PowerShell。不要复制旧电脑的登录凭据文件。

```powershell
Set-Location 'C:\Tools\feishu-codex-1.0.0'
py -3.13 --version
Get-Command codex.exe
codex --version
codex login
codex login status
py -3.13 setup.py install
```

原环境记录为 Python 3.13、Codex CLI 0.177.4、lark-oapi 1.9.0；它们是整理时的基线，不代表未来所有版本都兼容。安装器只安装独立 Python 环境和锁定的直接 SDK 依赖，不安装或登录 Codex。未做其他 Python 版本的完整端到端验证。

## 2. 配置飞书后台

在 [飞书开放平台](https://open.feishu.cn/app) 创建或选择企业自建应用，开启机器人能力。申请并使以下应用身份权限生效：

| 权限 | 用途 |
| --- | --- |
| `im:message.p2p_msg:readonly` | 接收用户发给机器人的私聊消息 |
| `im:message:send_as_bot` | 以机器人身份回复 |

在“事件与回调 → 事件配置”选择“使用长连接接收事件”，添加“接收消息 v2.0”事件 `im.message.receive_v1`。此包不使用卡片交互，不需要卡片回调地址。若后台要求先有在线长连接，先按下一节运行识别模式，再回来保存。完成配置后创建并发布版本，可用范围包含自己；组织要求审核时等待通过。

长连接由本机主动建立，使用官方 Python SDK，不需要为此架设公网回调服务器。电脑应开机、联网且不休眠，保持接收器运行。官方参考：[Python SDK](https://github.com/larksuite/oapi-sdk-python)、[接收消息事件](https://open.feishu.cn/document/server-docs/im-v1/message/events/receive)。

## 3. 先识别本人，再填写配置

```powershell
& '.\work\feishu-venv\Scripts\python.exe' -u '.\outputs\feishu-codex\bridge.py' --mode identify
```

按提示输入 App ID，并在隐藏输入中粘贴同一应用的 App Secret。Secret 只在本机终端输入，不写进 JSON、聊天或脚本。终端的启动提示不等于连接成功，应等待 SDK 的 `connected` 日志。完成后台配置并发布后，向该机器人私聊发送 `ping`。

此时终端显示 `[identify] Your sender candidate open_id: ou_...`，手机不会收到 pong，模型也不会运行。确认该事件确实来自自己，再记下编号；不要自动信任第一个发送者。按 Ctrl+C 停止识别模式，随后运行：

```powershell
py -3.13 setup.py configure
py -3.13 setup.py check
```

configure 只要求 App ID 和刚核对过的本人 open_id，生成 `outputs/feishu-codex/connection.json`。`connection.example.json` 仅展示格式，不是可以直接上线的配置。换成另一飞书应用时，要重新识别 open_id，不能沿用旧应用中的编号。

## 4. 一行启动和密钥更新

```powershell
& '.\Start-Feishu.cmd'
```

首次启动在终端隐藏输入 App Secret，启动器以当前 Windows 用户范围的 DPAPI 加密保存，之后读取本机缓存。若密钥曾泄露，先在飞书后台重置，再输入新值。日常启动同一条命令；更新密钥使用：

```powershell
& '.\Start-Feishu.cmd' --configure
```

启动器的 `--check` 只检查本地配置与加密缓存状态，不测试网络或模型；已有缓存时会在接收器侧尝试解密，不输出 Secret。setup.py check 则完全不读取凭据缓存。

DPAPI 通常绑定原 Windows 用户与电脑，换机应重新输入 Secret，而不是复制密文。加密保护磁盘上的缓存，不等于隔离同一 Windows 账户下的所有程序。[微软 DPAPI 说明](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata)

## 5. 分层验收

在飞书依次发送，等上一条回复后再发下一条：

| 消息 | 验证的部分 |
| --- | --- |
| `ping` | 飞书与本机桥接通道；应回复 `pong：电脑端在线。`，此命令不调用模型 |
| `查看人设` | 本机人设读取，不调用模型 |
| `你好，请简短介绍你能做什么。` | Codex 登录、执行与最终回复链路 |
| `请报告当前工作目录并列出其中的文件名，不要修改文件。` | 工作区访问 |
| `请在当前工作目录创建 connection-test.txt，内容为 connection-ok。` | 仅在前面通过后验证工作区写入；回电脑核对文件 |

本发布包固定为 2026-12-15 的新版交互：接收可受理的普通文本后，桥接先发送一次回执；执行任务时，模型可输出带标记的公开行动计划，由桥接单独转发。之后默认每 300 秒根据 CLI JSON 事件报告当前阶段，仍未完成时相同阶段也会再次提示；整轮完成或失败后停止进展提示。最终结果单独发送，公开计划不是内部思考。旧版说明中的“无回执、30/60 秒、相同状态去重”不适用于此固定版本。

## 6. 日常命令和数据

`帮助` 查看用法；`状态` 或 `/status` 查看当前阶段；`新对话` 或 `/new` 开始新的 CLI 会话指向，但不删除历史。`设置人设 内容` 完整替换，`追加人设 内容` 追加，`恢复人设` 移除覆盖并重新使用 persona.md。飞书自定义人设优先于本机文件，文件应为 UTF-8、1–6000 个字符。编辑本机文件后下一轮读取；如果已有飞书覆盖，先发送“恢复人设”。人设调整表达，不扩大工具权限。

工作区为 `work/feishu-tasks/`，可按项目需要在其中放置 AGENTS.md。状态在 `work/feishu-runtime/`，其中的数据库含消息去重记录、会话 UUID 和人设覆盖。CLI 历史另由 Codex 管理，运行目录本身不包含全部历史。

同一条飞书会话使用明确的 UUID 恢复，不使用 `--last`。模型消息串行处理，待执行队列最多 10 条；默认每轮 600 秒、日志 5 MB 上限。进程崩溃和未执行的排队消息不会自动重放，需重新发送。最终结果仅为文本，长回复会截断；图片和文件应在电脑工作目录获取，此包没有自动上传附件的实现。

## 7. 在新电脑重新使用

1. 解压完整发布包，重建虚拟环境，安装并登录 Codex，完成沙箱初始化。
2. 同一飞书应用继续使用原 App ID 和已核对的 open_id；新应用重新识别。识别模式也可用于复核同一应用的编号。
3. 运行 setup.py configure 填写本地配置，再启动 Start-Feishu.cmd，在新电脑重新输入 Secret。
4. 迁移前等旧电脑任务完成并停止旧接收器，避免同一应用同时被两台电脑消费。此包的文件锁只管同一项目实例，不是跨电脑锁。
5. 默认从新对话开始。按需迁移任务文件、AGENTS.md 和脱敏后的 persona.md；不复制虚拟环境、DPAPI 缓存、账号凭据或运行日志。
6. 如需旧上下文，先另行规划 Codex 会话历史和数据库的迁移；只复制 seen.sqlite3 不足以恢复会话，工作目录变化也会改变映射键。此发布包不自动迁移上下文。
7. 重做第五节验收，不把 `connected` 或 `pong` 单独当成模型调用成功。

## 8. 排错与权限边界

| 现象 | 检查 |
| --- | --- |
| Python 环境缺失 | 回到包根目录运行 setup.py install |
| 没有 codex.exe 或只找到 .cmd | 安装原生 CLI，将实际 bin 目录加入 PATH，重新打开终端 |
| connected 但无事件 | 事件订阅、私聊权限、发布状态、可用范围、是否发给了正确应用 |
| identify 模式没有手机回复 | 正常；获得 open_id 后停止并切到正式启动器 |
| run 模式不回复 | 本人允许名单、发送权限、最新发布配置；群聊和非文本输入会忽略 |
| 旧编号失效 | 是否换了应用；重新 identify |
| 密文无法加载 | 在本机用 --configure 重新输入；不复制其他电脑的缓存 |
| 提示已有接收器运行 | 找到旧窗口，等待任务结束后按 Ctrl+C |
| PowerShell 出现 `>>` | 按 Ctrl+C，检查引号与完整命令；不要复制提示符 |
| .ps1 被执行策略阻止 | 使用本包 .cmd 或直接 Python 入口；无需调整全局执行策略 |
| Codex 执行失败 | 本机检查 codex login status、配额、沙箱与审批 |
| 发送很长的结果不完整 | 当前桥接截断文本；到电脑查看生成文件 |

CLI 使用 `workspace-write` 与 `on-request`，没有启用绕过沙箱的选项。飞书文本通道不提供完整审批交互；遇到审批阻止，应回电脑在相应界面或终端处理，再重发任务。不要把默认工作目录当成完全不可越界读取的隔离容器，具体可读写范围仍由 Codex 的配置、插件和权限决定。[Codex 非交互运行](https://developers.openai.com/codex/noninteractive/)

## 9. 离线验证与修改位置

```powershell
& '.\work\feishu-venv\Scripts\python.exe' -m unittest discover -s tests -v
```

这些测试使用临时目录与虚构凭据，不接入真实飞书，不调用模型；包括去重、用户过滤、上下文映射、五分钟进展、公开计划、密钥传递和 DPAPI 往返。受限沙箱可能无法调用当前 Windows 用户的 DPAPI；需要在目标电脑普通终端中验证加密用例，离线通过不能代替新电脑上的端到端验证。

相较本机源项目，bridge.py 与 launch.py 保留完整实现；新增 setup.py 和根目录启动入口解决环境重建及路径迁移，connection.example.json 与 persona.md 改为公共模板，说明书重新组织且不包含私人角色和账户配置。具体文件见 CHANGELOG.md；SHA256SUMS.txt 可用于核对包内文件完整性。

本轮整理验证：37项桥接离线测试通过，Python语法、ZIP内容、哈希、资源元数据及文内资源链接检查通过。DPAPI加密测试在受限环境中失败，申请普通用户环境运行未能发起，因此不计为通过。当地没有Ruby/Bundler，未运行完整Jekyll构建；发布后应检查GitHub Pages构建结果。上述限制不等于已经完成新电脑的在线验收。


博客与资源：[完整配置文章](/feishu-codex-setup/) · [软件资源区](/resources/software/#feishu-codex) · [完整 ZIP](/assets/resources/software/feishu-codex-1.0.0.zip)。
