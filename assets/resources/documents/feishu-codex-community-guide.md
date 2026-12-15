# 飞书连接本机Codex：社区版配置与新电脑迁移

资源包版本：1.1.0，社区桥接基线：0.7.1。

这次接入让手机上的飞书私聊可以继续本机 Codex 的工作：发消息、查看公开执行过程，并接收最终结果。最终采用 **lark-channel-bridge 0.7.1 社区桥接**，飞书保留自己的连续 CLI 会话；桌面专用对话与它共享人设和文件，聊天历史分别保存。

本文按已使用的代码、迁移说明和本次只读连通性检查整理。公开资源已将个人路径、应用和用户编号、会话 UUID、私人角色原稿全部替换为模板。新电脑的登录、应用授权、密钥输入和在线收发仍需在目标机器完成。

配套资源：[社区版完整迁移包 v1.1.0](/assets/resources/software/feishu-codex-community-1.1.0.zip) · [独立操作说明](/assets/resources/documents/feishu-codex-community-guide.md) · [资源区入口](/resources/software/#feishu-codex) · [完整代码与修改记录](/assets/resources/software/feishu-codex-community-1.1.0/CHANGELOG.md)。文章与资源区相互引用，单个脚本可预览或下载。

## 一、连接中的几层分别负责什么

```text
飞书本人私聊
    → 长连接接收消息
    → 社区桥接：profile、访问控制、工作目录及会话匹配
    → 本机已登录的 Codex CLI
    → 共享目录中的读取、分析或文件操作
    → 公开过程卡片与最终答复
```

飞书应用负责消息与卡片的权限，桥接负责把消息交给本机 agent，Codex 的登录及工具配置仍由电脑管理。桥接不是另一份模型账户。项目来源为 [Lark Coding Agent Bridge](https://github.com/zarazhangrui/lark-coding-agent-bridge)，固定版本与原始代码哈希随包保存，原项目采用 MIT 许可。

本次先做过自建 Python 文本接收器，随后切换到社区版并增加公开过程适配。早期 `bridge.py` 的 `ping`、中文“设置人设”等命令属于旧实现；当前日常使用以社区版的斜杠命令、项目 AGENTS.md 与 persona.md 为准。旧 Python 资源包仅保留为历史资料。

## 二、准备电脑：Node、Python 和 Codex

本次代码基线为 Windows、Node.js 24.21.0、Python 3.13、Codex CLI 0.177.4 和社区桥接 0.7.1。社区桥接要求 Node.js 至少20.12；迁移包安装脚本会核对版本。Python 只运行本机配置、DPAPI和补丁脚本，没有再次安装旧版飞书Python SDK。

先安装 [Node.js](https://nodejs.org/)、[Python](https://www.python.org/downloads/windows/) 与官方 Codex，并在普通 PowerShell 中确认：

```powershell
node --version
npm --version
py -3.13 --version
Get-Command codex.exe
codex --version
codex login
codex login status
```

尚未安装 Codex 时，可按[官方仓库的 Windows 安装说明](https://github.com/openai/codex#installing-and-running-codex-cli)使用独立安装器：

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://chatgpt.com/codex/install.ps1 | iex"
```

上面的执行策略参数只影响这次 PowerShell 进程。运行远程安装脚本前可先查看内容；已有原生 CLI 时无需再装。本迁移包要求能找到 `codex.exe`；若仅找到 `.cmd` 包装器，应将实际原生程序所在目录加入用户 PATH，再打开新的终端。

首次登录后，应在本机完成 Codex 的沙箱初始化，并验证一个简单项目任务。[Codex Windows 文档](https://developers.openai.com/codex/windows/)说明了宿主沙箱的配置方式。桥接设置不会覆盖宿主实际授予的权限。

## 三、飞书后台需要完成的配置

在[飞书开放平台](https://open.feishu.cn/app)创建或选择自己的应用，启用机器人能力。本文资源包走“复用已有应用”路线，不导入他人的应用配置。消息收发需要以下应用身份权限：

| 权限 | 用途 |
| --- | --- |
| `im:message.p2p_msg:readonly` | 接收发给机器人的私聊消息 |
| `im:message:send_as_bot` | 以应用身份发送回复 |

进入“事件与回调 → 事件配置”，使用长连接接收事件，添加“接收消息 v2.0”：`im.message.receive_v1`。若后台要求先建立在线连接再保存，可先完成后续安装与本机配置、启动接收器，再回来保存。无需为了消息长连接部署公网回调服务器。事件结构参见[飞书接收消息说明](https://open.feishu.cn/document/server-docs/im-v1/message/events/receive)。

配置好权限和事件后，在版本管理中创建并发布版本，确保应用可用范围包含本人；有组织审批时需等批准。过程卡片使用的权限应按平台实际报错补齐并发布。基础文本可收发不等于卡片权限已经全部生效。

App ID 和 Secret 必须来自同一应用。App Secret 只在本机隐藏输入，不发进聊天或截图。准备自己的应用内 open_id，可从开发者后台或 API 调试工具核对身份；不要将其他应用中的编号照搬过来。上游默认扫码向导还提供 PersonalAgent 创建和绑定流程，详见其项目文档；本包不替用户执行扫码或账号绑定。

## 四、安装固定版本和完整适配代码

解压完整包，例如放在 `C:\Tools\feishu-codex-community-1.1.0`，然后在根目录运行：

```powershell
Set-Location 'C:\Tools\feishu-codex-community-1.1.0'
py -3.13 bootstrap.py install
```

安装器在包自己的 `work/lark-channel-runtime/` 下用 npm ci 重建环境，不做全局安装。`runtime-lock/` 固定桥接0.7.1及依赖解析，下载包本身不携带旧电脑的 node_modules。Python运行环境则在 `work/feishu-venv/` 重建。

安装器随后应用两处可复现补丁：公开阶段和五分钟进度适配，以及0.7.1本地控制台 supervisor 对 `--skip-check-lark-cli` 的透传修正。补丁只接受记录中的原始 CLI SHA-256，遇到未知版本或字节会停止，不继续猜测替换。原版保存为 `cli.upstream.js`，完整补丁输出位于资源包的 `community-patch/cli.js`，采用相对导入，避免写入原电脑绝对路径。

公开包提供全部适配脚本与完整修改后文件。上游代码及其许可单独标注，不把社区项目说成自行开发的程序。不要用任意新版覆盖固定依赖后继续套用旧补丁。

## 五、生成本机配置并启动

先确认 Codex 登录与 PATH 可用，再执行：

```powershell
py -3.13 bootstrap.py configure
py -3.13 bootstrap.py check
```

configure 要求 App ID、本人在同一应用内的 open_id 和共享工作目录。留空目录时使用包内的 `workspace/`。它只写非敏感配置：应用身份引用、允许名单、工作区权限、过程展示和本机路径；不输入或保存明文 Secret，也不会覆盖已经存在的配置。

首次生成的 profile 名为 `codex`，其关键设置如下。这里只展示片段，不应直接覆盖真实配置：

```json
{
  "agentKind": "codex",
  "preferences": {
    "messageReply": "card",
    "showToolCalls": true,
    "cotMessages": "off",
    "maxConcurrentRuns": 1
  },
  "permissions": { "defaultAccess": "workspace", "maxAccess": "workspace" },
  "codex": { "inheritCodexHome": true, "ignoreUserConfig": false, "ignoreRules": false }
}
```

`bootstrap.py check` 不读取凭据缓存、不联网，只报告程序与配置文件是否存在。实际模型登录、应用权限和收发仍需后续验证。安装和配置命令应在电脑普通终端执行；脚本会拒绝在正在运行的bridge子进程里再次安装、重绑或启动实例。

首次启动：

```powershell
& '.\Start-Feishu.cmd' --configure
```

在 `New App Secret (hidden):` 提示中粘贴同一应用的有效 Secret，按回车；没有回显是正常的。以后直接运行：

```powershell
& '.\Start-Feishu.cmd'
```

启动器通过 Windows 当前用户范围的 DPAPI 保存加密缓存。社区桥接用 exec-provider 私有管道获取凭据，Secret 不进入公开JSON、命令行参数或模型提示。不要在普通终端直接运行 provider 并记录其标准输出，因为那是供桥接读取凭据的协议通道。

换电脑或 Windows 账户时，重新在本机输入 Secret。DPAPI密文通常依赖原用户和机器，不能当作通用迁移包；其边界见[微软 DPAPI 说明](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata)。若密钥曾泄露，应先在飞书后台重置。

## 六、过程卡片、本地控制台与日常命令

当前适配先在过程流显示开始说明，再展示公开行动计划、工具记录及五分钟阶段提示，最后单独发送最终结果。本地命令退出后，只能报告该命令结束；整个 Codex 轮次未结束时仍继续等待。内部推理不作为公开过程转发。上游设置名称中的“COT过程消息”是产品功能名，本包不会将它理解为公开内部推理的许可。

常用启动参数：

| 参数 | 用途 |
| --- | --- |
| 不带参数 | 使用已有配置和凭据启动或接续本机控制台托管的接收器 |
| `--console` | 在本机打开已存在的管理控制台 |
| `--headless` | 在当前窗口前台运行，Ctrl+C停止 |
| `--check` | 检查已配置的本地运行环境与DPAPI凭据，不发送飞书消息 |
| `--configure` | 在本机输入或更新Secret，之后启动 |
| `--stop` | 停止本包profile的接收器，控制台可继续保留 |

控制台侧边文件及URL包含管理令牌，只在本机保管，不加入公开资源。此包没有设置系统服务或开机自启；机器要开机、联网且不休眠。首次配置建议前台观察，确定正常后再按自己需要决定常驻方式。

飞书里常用命令：

| 命令 | 作用与注意事项 |
| --- | --- |
| `/status` | 查看应用、agent、工作目录和会话状态 |
| `/help` | 查看当前社区版本的帮助卡片 |
| `/resume` | 查看兼容并可恢复的历史会话 |
| `/stop` | 请求停止当前任务，停止不等于回滚已写入的文件 |
| `/new` | 新建上下文，不删除旧历史 |
| `/cd <目录>` | 更换工作目录，也会影响会话匹配 |
| `/config` | 在已有管理权限下调整展示与访问设置 |

上游还支持群聊、附件、命名工作区等能力；本次明确验证过的是私聊文字往返、过程展示和已有CLI会话在共享目录续接。其他能力需结合实际权限单独验收。

## 七、飞书和桌面如何共同使用一个工作目录

最终采用的边界是：**共享人设和项目文件，各自延续聊天历史**。在桌面打开同一目录创建专用对话，目录内放 `AGENTS.md` 和 `persona.md`，要求每轮读取人设、交付文件保存到outputs。模板随包提供，不带私人角色原稿。

共享文件意味着飞书生成的脚本或结果可由桌面读取，也意味着两边同时写同一文件可能冲突。它不意味着桌面实时显示飞书全部消息，或两个客户端可以同时占用一个CLI写入会话。实际迁移中已经遇到同会话写入者冲突，因此保留独立会话。

本次迁移记录中的321个文件表示任务材料的复制数量，不代表合并了321段聊天。可以用只读任务检查工作目录、persona.md与迁移记录，验证身份和文件到位；不要用“读到了迁移记录”代替模型历史恢复验证。

## 八、在新电脑上从头恢复

| 项目 | 处理方式 |
| --- | --- |
| Node、Python、Codex | 在新电脑安装，重新登录并完成沙箱初始化 |
| 社区桥接与npm依赖 | 使用完整迁移包和固定lock执行安装，不拷贝旧node_modules |
| App ID、本人open_id | 在本机重新填写；换应用时重新核对用户编号 |
| Secret | 新电脑隐藏输入，不复制旧DPAPI缓存 |
| 工作目录与人设 | 按需复制项目文件、AGENTS.md、persona.md及outputs |
| 控制台URL和日志 | 不迁移公开、不发布；新实例自行生成 |
| 聊天历史 | 默认开始新会话；需要旧上下文时另行检查Codex历史与兼容性 |
| 飞书个人资源授权 | 属于当前profile，在新电脑按需重新授权 |

操作顺序：等旧电脑任务完成并停止旧接收器；在新电脑安装登录Codex；解压本包执行 install、configure、check；首次用 `Start-Feishu.cmd --configure` 输入Secret；然后按下一节逐层验收。不要让旧电脑与新电脑同时消费同一应用的消息。

本包不会导入他人的会话UUID或直接改写会话目录索引。工作目录、权限和访问策略都参与历史匹配，只复制 `sessions.json` 或 catalog 不足以保证恢复。新机器上看不到旧消息时，先检查 `/resume` 的兼容会话；需要完整迁移时单独处理用户授权的历史文件，不复制登录凭据冒充恢复。

## 九、分层验收与排错

先在手机向正确应用发送 `/status`，核对Codex及工作目录；再发“测试”，确认收到最终答复；接着发一个只读任务：

```text
请读取当前工作目录中的AGENTS.md和persona.md，报告人设名字及当前目录。不要修改文件，不要联网。
```

最后，在确实需要写入测试时，再要求创建一个内容明确的临时文本文件，并到电脑核对。基础通道、模型执行、文件访问和卡片权限应分别判断，不把一条“已连接”日志当成全部验收通过。

| 现象 | 检查方向 |
| --- | --- |
| 在线但没有消息 | 长连接事件、私聊权限、应用发布、可用范围及是否发给正确应用 |
| 文字正常而卡片失败 | 飞书报错中的卡片相关权限、版本发布及展示设置 |
| 密文无法解密 | 是否换机器或账户；在本机--configure重新输入 |
| 提示已有接收器 | 先确认旧任务结束，再停止旧接收器，不同时开两个版本 |
| 上游版本或哈希不符 | 使用固定lock重建；不要向未知版本强行套补丁 |
| CLI未完成或审批失败 | 回电脑检查登录、额度、沙箱和相应授权；不靠角色文字改变权限 |
| 提示已有写入者 | 避免桌面和飞书同时控制同一个CLI会话 |
| 修改persona.md没有符合预期 | 核对工作目录与AGENTS.md读取约定；旧上下文仍可能包含先前角色信息 |
| lark-cli未绑定当前bridge | 停止相关操作，在本机重启bridge或运行doctor/preflight，不切普通profile绕过 |

基础聊天不要求额外的个人OAuth。本包跳过自动安装和绑定lark-cli；若后来需要日历、云盘等个人资源，按当前profile在私聊中完成授权。授权不能在群里随意发起，也不要把用户授权URL、device code或令牌收进博客资源。

权限方面，本包明确写入工作区级别，保留用户配置和项目规则。上游不同初始化方式可能具有不同默认权限，应在本机核对；当前真正生效的沙箱、可读写范围和审批仍由宿主配置决定。

## 十、资源组成、修改位置与验证范围

| 文件或目录 | 内容 |
| --- | --- |
| `bootstrap.py` | 独立安装、非敏感配置和只读检查 |
| `Start-Feishu.cmd` | 通用相对路径入口 |
| `outputs/feishu-codex/community_launch.py` | 当前profile启动、本地控制台及停止操作 |
| `outputs/feishu-codex/launch.py` | 保留DPAPI及配置函数，移除旧接收器入口 |
| `outputs/feishu-codex/dpapi_provider.py` | exec-provider私有管道协议 |
| `outputs/feishu-codex/progress_stream.mjs` | 公开阶段、五分钟进度与最终结果区分 |
| `outputs/feishu-codex/apply_community_patch.py` | 版本/哈希检查及可重现补丁 |
| `outputs/feishu-codex/community-patch/` | 修改后的完整CLI与相对导入模块 |
| `runtime-lock/` | 固定npm版本与依赖解析 |
| `templates/` | 公共人设、项目约定及配置示例 |
| `tests/` | 不接入真实飞书的配置、权限与事件翻译检查 |
| `SHA256SUMS.txt` | 包内文件完整性校验 |

本次整理会对公开配置、权限限制、依赖锁、公开过程/最终结果、失败/中断和内部推理排除进行离线检查，并检查源码语法、包内白名单、哈希与文内资源链接。模拟五分钟提示使用加速时钟，不能称为真实等待五分钟的在线测试。新电脑的DPAPI、网络、登录和端到端消息仍需目标电脑实测。

历史部署记录中已有私聊测试成功与共享目录只读续接结果。本次撰写与打包不重复向飞书发送测试消息，也不修改正在运行的接收器或绑定配置。完整修改位置见[CHANGELOG](/assets/resources/software/feishu-codex-community-1.1.0/CHANGELOG.md)，验证结果见[验证说明](/assets/resources/software/feishu-codex-community-1.1.0/VALIDATION.md)。

下载：[完整迁移ZIP](/assets/resources/software/feishu-codex-community-1.1.0.zip) · [独立说明](/assets/resources/documents/feishu-codex-community-guide.md) · [SHA-256清单](/assets/resources/software/feishu-codex-community-1.1.0/SHA256SUMS.txt) · [软件资源区](/resources/software/#feishu-codex)。使用本包只需要执行文中列出的入口，不要复制本机真实凭据、管理令牌或旧会话编号到公开页面。
