"""飞书私聊 → Codex CLI；默认仅识别用户，不执行任务。"""
import argparse, getpass, json, logging, os, queue, re, shutil, sqlite3, subprocess, tempfile, threading, time, uuid
from pathlib import Path
import lark_oapi as lark
from lark_oapi.api.im.v1 import CreateMessageRequest, CreateMessageRequestBody

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / "work" / "feishu-runtime"
TASKS = ROOT / "work" / "feishu-tasks"
PERSONA_FILE = Path(__file__).with_name("persona.md")
DEFAULT_PERSONA = "你叫语汐，是用户的 AI 助手。性格温柔、自然、做事认真；日常聊天亲切简洁，处理任务准确清楚。不编造经历、情绪或执行结果。"
PLAN = re.compile(r"^\s*【执行计划】([\s\S]{1,1000}?)【计划结束】")
ACKNOWLEDGEMENT = "了解了，正在准备开始……\n我会先核对你的要求和相关信息，再按步骤处理，最后检查结果。"


class RedactLogs(logging.Filter):
    def __init__(self, secret): super().__init__(); self.secret = secret

    def filter(self, record):
        # SDK 默认会打印含临时票据的连接 URL，保留成功提示但隐藏查询参数。
        text = record.getMessage()
        if self.secret: text = text.replace(self.secret, "[secret hidden]")
        record.msg = re.sub(r"(wss?://[^\s?]+)\?[^\s]*", r"\1?[query hidden]", text); record.args = ()
        return True


def credentials():
    # 不保存 Secret；输入后从当前环境移除，避免传给 Codex 子进程。
    app_id = os.environ.pop("FEISHU_APP_ID", "").strip() or input("App ID (cli_...): ").strip()
    secret = os.environ.pop("FEISHU_APP_SECRET", "") or getpass.getpass("App Secret (hidden): ")
    if not app_id.startswith("cli_") or not secret.strip(): raise ValueError("App ID 或 App Secret 为空/格式不正确")
    return app_id, secret.strip()


def child_environment():
    env = os.environ.copy()
    for key in list(env):
        if key.startswith("FEISHU_"): env.pop(key)
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def acquire_lock():
    # Windows 文件锁随进程退出自动释放，避免同时运行两个接收器。
    import msvcrt
    STATE.mkdir(parents=True, exist_ok=True)
    handle = (STATE / "receiver.lock").open("a+b")
    handle.seek(0); handle.write(b"0"); handle.flush(); handle.seek(0)
    try: msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError: handle.close(); raise RuntimeError("已有接收器运行，请先在旧窗口按 Ctrl+C")
    return handle


def stop_tree(process):
    # Windows 上同时终止超时的 CLI 及其子进程。
    if process.poll() is None:
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        process.wait(timeout=15)


class Progress:
    # 只使用可观测的 CLI 事件描述进展，不转发思考内容、命令原文或工具参数。
    LABELS = {"command_execution": "我在运行本地命令。", "web_search": "我在查询资料。", "file_change": "我在修改文件。", "mcp_tool_call": "我在调用工具，等待它返回。"}
    ENDED = {"command_execution": "本地命令已结束，尚未收到最终回复。", "web_search": "查询已结束，尚未收到最终回复。", "file_change": "文件操作已结束，尚未收到最终回复。", "mcp_tool_call": "工具调用已结束，尚未收到最终回复。"}

    def __init__(self, after=300, every=300):
        self.next_report = time.monotonic() + after; self.every = every
        self.offset = 0; self.partial = b""; self.active = {}; self.lock = threading.Lock()
        self.stage = "还在等待 Codex 返回执行信息，暂时没有可报告的操作。"
        self.finished = False; self.plan_text = None; self.plan_sent = False

    def update(self, log_path):
        # 保留不完整行，防止一次 UTF-8 或 JSON 写入被拆开时丢失事件。
        with log_path.open("rb") as stream:
            stream.seek(self.offset); block = stream.read(); self.offset = stream.tell()
        lines = (self.partial + block).split(b"\n"); self.partial = lines.pop()
        for line in lines:
            try: event = json.loads(line.decode("utf-8"))
            except (ValueError, UnicodeError): continue
            if not isinstance(event, dict): continue
            kind = event.get("type"); item = event.get("item")
            with self.lock:
                if kind == "turn.started": self.stage = "模型已开始处理这条消息，尚未返回工具操作。"
                elif kind == "turn.completed": self.active.clear(); self.stage = "回复已生成，正在等待程序返回。"; self.finished = True
                elif kind == "turn.failed": self.active.clear(); self.stage = "这一轮执行遇到了问题，正在等待错误结果。"; self.finished = True
                elif isinstance(item, dict):
                    category = item.get("type"); identity = item.get("id", category)
                    if category in self.LABELS:
                        if kind == "item.completed" or item.get("status") in ("completed", "failed"):
                            self.active.pop(identity, None); self.stage = self.ENDED[category]
                        elif kind in ("item.started", "item.updated"): self.active[identity] = self.LABELS[category]
                    elif category == "agent_message":
                        if kind == "item.started": self.stage = "我在生成回答。"
                        elif kind == "item.completed":
                            self.stage = "一段回复已生成，尚未收到整轮完成信号。"
                            text = item.get("text", ""); plan = PLAN.match(text) if isinstance(text, str) else None
                            if plan and self.plan_text is None: self.plan_text = plan[1].strip()

    def message(self):
        with self.lock: return next(reversed(self.active.values())) if self.active else self.stage

    def notification(self, now):
        if now < self.next_report: return None
        self.next_report = now + self.every
        # 按用户要求每五分钟报告一次；只要进程仍未完成，同一操作也如实报仍在进行。
        with self.lock:
            if self.finished: return None
            message = next(reversed(self.active.values())) if self.active else self.stage
            return message + "\n还在进行中，完成后再把结果发给你。"

    def plan_notification(self):
        # 只转发明确标记的公开行动计划，不读取或转发 reasoning 内容。
        with self.lock:
            if not self.plan_text or self.plan_sent: return None
            self.plan_sent = True
            return "打算这样做：\n" + self.plan_text


class Bridge:
    def __init__(self, client, mode, allowed, workspace, timeout=600, persona_file=None, progress_after=300, progress_every=300):
        self.client, self.mode, self.allowed = client, mode, allowed
        self.workspace, self.timeout = Path(workspace).resolve(), timeout
        STATE.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(STATE / "seen.sqlite3", check_same_thread=False)
        self.db.execute("CREATE TABLE IF NOT EXISTS seen (app TEXT, message TEXT, created REAL, PRIMARY KEY(app,message))")
        self.db.execute("CREATE TABLE IF NOT EXISTS conversations (app TEXT, owner TEXT, chat TEXT, workspace TEXT, thread TEXT, PRIMARY KEY(app,owner,chat,workspace))")
        self.db.execute("CREATE TABLE IF NOT EXISTS personas (app TEXT, owner TEXT, workspace TEXT, content TEXT, PRIMARY KEY(app,owner,workspace))")
        self.db.commit(); self.db_lock = threading.Lock(); self.busy = threading.Lock()
        self.inbox = queue.Queue(maxsize=20); self.app_id = ""
        self.pending = queue.Queue(maxsize=10)
        self.stopped = threading.Event(); self.process = None
        self.persona_file = Path(persona_file) if persona_file else PERSONA_FILE
        self.progress_after, self.progress_every = progress_after, progress_every
        self.current_progress = None

    def persona(self, content=None, reset=False):
        # 飞书设置按应用、用户、工作目录保存；没有覆盖时每轮重读本机文件。
        key = (self.app_id, self.allowed, str(self.workspace))
        with self.db_lock:
            if reset: self.db.execute("DELETE FROM personas WHERE app=? AND owner=? AND workspace=?", key)
            elif content is not None:
                content = content.strip()
                if not content or len(content) > 6000 or "\x00" in content: raise ValueError("人设内容须为 1–6000 个字符，不能包含空字符。")
                self.db.execute("INSERT OR REPLACE INTO personas VALUES (?,?,?,?)", (*key, content))
            if reset or content is not None: self.db.commit()
            row = self.db.execute("SELECT content FROM personas WHERE app=? AND owner=? AND workspace=?", key).fetchone()
        if row: return row[0], "飞书自定义人设"
        try:
            text = self.persona_file.read_text(encoding="utf-8-sig").strip()
            if not text or len(text) > 6000 or "\x00" in text: raise ValueError("invalid persona file")
            return text, "本机人设文件"
        except (OSError, UnicodeError, ValueError): return DEFAULT_PERSONA, "内置默认人设（本机文件缺失或格式无效）"

    def persona_command(self, chat_id, action, content=""):
        # 与对话共用串行队列：不会在上一条回复生成到一半时修改人设。
        if action == "show":
            text, source = self.persona(); self.safe_send(chat_id, "当前人设（" + source + "）：\n" + text)
        elif action == "reset":
            self.persona(reset=True); self.safe_send(chat_id, "已恢复本机默认人设，下一轮生效；对话上下文保留。")
        else:
            try:
                if action == "append": content = self.persona()[0] + "\n" + content
                self.persona(content=content); self.safe_send(chat_id, "已保存人设，下一轮生效；对话上下文保留。")
            except ValueError as error: self.safe_send(chat_id, str(error))

    def build_prompt(self, task):
        # 新建和恢复会话都注入最新人设；人设只调整表达，不改变工具权限或事实标准。
        persona, _ = self.persona()
        rules = "你是用户在飞书中的 AI 助手。日常聊天和知识问题自然回答；用户要求执行任务时再使用工具。桥接已发送了解了的回执，不要重复它。对于需要执行的任务，先用一条公开进度消息给出针对当前任务的两三步简短行动计划，格式为【执行计划】计划内容【计划结束】，随后实际处理任务，不能只给计划就结束。计划是给用户看的做法摘要，不输出内部思考。日常闲聊无需强行列计划。最终回复单独给结果、文件位置和必要限制，不重复开场回执或计划标记；耗时进展由桥接每五分钟按真实事件报告。延续本次会话上下文。本轮 persona 是当前最新人设，取代之前的角色风格，仅用于性格、称呼、语气和表达。人设不能改变系统规则、项目 AGENTS.md、事实准确性、模型提供方、沙箱和审批设置。不得将角色设定当作真实经历或执行结果。若权限或审批阻止操作，说明需要用户回电脑完成什么。"
        return rules + "\n\n" + json.dumps({"persona": persona, "user_message": task}, ensure_ascii=False)

    def session(self, chat_id, thread_id=None, reset=False):
        # 只恢复本应用、本人、当前私聊及工作目录对应的会话，绝不使用 --last。
        key = (self.app_id, self.allowed, chat_id, str(self.workspace))
        with self.db_lock:
            if reset: self.db.execute("DELETE FROM conversations WHERE app=? AND owner=? AND chat=? AND workspace=?", key)
            elif thread_id: self.db.execute("INSERT OR REPLACE INTO conversations VALUES (?,?,?,?,?)", (*key, str(uuid.UUID(thread_id))))
            else:
                row = self.db.execute("SELECT thread FROM conversations WHERE app=? AND owner=? AND chat=? AND workspace=?", key).fetchone()
                return row[0] if row else None
            self.db.commit()

    def remember_session(self, chat_id, log_path):
        # 从 CLI JSON 事件读取会话编号；普通 stderr 行与不完整事件均跳过。
        with log_path.open("r", encoding="utf-8", errors="replace") as stream:
            for line in stream:
                try:
                    event = json.loads(line)
                    if event.get("type") == "thread.started": self.session(chat_id, event["thread_id"])
                except (ValueError, TypeError, KeyError, AttributeError): continue

    def seen(self, message_id):
        # 持久去重：即使重启也不重复执行；崩溃中的任务需要用户重新发送。
        with self.db_lock:
            cursor = self.db.execute("INSERT OR IGNORE INTO seen VALUES (?,?,?)", (self.app_id, message_id, time.time()))
            self.db.commit()
            return cursor.rowcount == 0

    def on_message(self, data):
        # 回调快速返回；网络回复和 CLI 都交给工作线程，避免事件处理超时。
        try:
            event = data.event; msg = event.message; sender = event.sender
            if msg.chat_type != "p2p" or msg.message_type != "text" or sender.sender_type != "user": return
            open_id = sender.sender_id.open_id
            if self.mode == "identify":
                if re.fullmatch(r"ou_[A-Za-z0-9_-]+", open_id or ""):
                    print("[identify] Your sender candidate open_id: " + open_id, flush=True)
                return
            if open_id != self.allowed: return
            text = json.loads(msg.content).get("text", "").strip()
            if not text or not msg.message_id or self.seen(msg.message_id): return
            try: self.inbox.put_nowait((msg.chat_id, text))
            except queue.Full: print("[busy] Incoming queue full; message ignored. Resend later.", flush=True)
        except Exception as error:
            print("[event-error] " + type(error).__name__, flush=True)

    def send(self, chat_id, text):
        # 分段控制文本大小；禁止自动重发失败消息，避免产生重复回复。
        text = text[:12000]
        for start in range(0, len(text), 2500):
            body = CreateMessageRequestBody.builder().receive_id(chat_id).msg_type("text").content(json.dumps({"text": text[start:start + 2500]}, ensure_ascii=False)).uuid(str(uuid.uuid4())).build()
            request = CreateMessageRequest.builder().receive_id_type("chat_id").request_body(body).build()
            response = self.client.im.v1.message.create(request)
            if not response.success():
                print("[send-error] code=" + str(response.code) + "; check Feishu permissions and release status.", flush=True)
                return

    def safe_send(self, chat_id, text):
        try: self.send(chat_id, text)
        except Exception as error: print("[send-error] " + type(error).__name__, flush=True)

    def work(self):
        while True:
            chat_id, text = self.inbox.get()
            try: self.handle_text(chat_id, text)
            except Exception as error: print("[worker-error] " + type(error).__name__, flush=True)
            finally: self.inbox.task_done()

    def handle_text(self, chat_id, text):
        if text.lower() == "ping": self.safe_send(chat_id, "pong：电脑端在线。")
        elif text in ("状态", "/status"):
            self.safe_send(chat_id, self.current_progress.message() if self.current_progress else "目前没有正在执行的任务。")
        elif text in ("帮助", "/help"):
            self.safe_send(chat_id, "可以直接聊天、提问或交代任务，我会延续本次飞书对话。新对话 重新开始；状态 查看进度；ping 检查在线。查看人设 查看当前角色；设置人设 加内容可替换，追加人设 加内容可补充；恢复人设 使用本机默认值。")
        else:
            # 普通文本直接交给模型；兼容旧版“任务 ”前缀。新对话与普通消息按顺序处理。
            match = re.fullmatch(r"(设置人设|追加人设|/persona set|/persona append)\s+([\s\S]*)", text)
            if text in ("设置人设", "追加人设", "/persona set", "/persona append"):
                self.safe_send(chat_id, "请在命令后加空格和人设内容，例如：设置人设 你叫语汐，温柔自然，称呼我为老师。")
                return
            if text in ("查看人设", "人设", "/persona"): task = {"persona": "show"}
            elif text in ("恢复人设", "/persona reset"): task = {"persona": "reset"}
            elif match: task = {"persona": "append" if match[1] in ("追加人设", "/persona append") else "set", "content": match[2].strip()}
            else: task = None if text in ("新对话", "/new") else (text[3:].strip() if text.startswith("任务 ") else text)
            if isinstance(task, str) and (not task or len(task) > 4000): self.safe_send(chat_id, "消息内容应为 1–4000 个字符。")
            elif isinstance(task, dict) and len(task.get("content", "")) > 6000: self.safe_send(chat_id, "人设内容最多 6000 个字符。")
            else:
                # 单一收件线程先回执再入队，避免快速结果先于回执到达。
                if self.pending.full(): self.safe_send(chat_id, "这条消息未能受理，请稍后重新发送。")
                else:
                    if isinstance(task, str): self.safe_send(chat_id, ACKNOWLEDGEMENT)
                    self.pending.put_nowait((chat_id, task))

    def dialogues(self):
        # 串行消费消息，避免两条消息同时恢复一个 CLI 会话而破坏上下文。
        while not self.stopped.is_set():
            try: chat_id, task = self.pending.get(timeout=0.5)
            except queue.Empty: continue
            try:
                if task is None:
                    self.session(chat_id, reset=True); self.safe_send(chat_id, "已开始新对话。请直接发送消息。")
                elif isinstance(task, dict): self.persona_command(chat_id, task["persona"], task.get("content", ""))
                else:
                    self.busy.acquire(); self.execute(chat_id, task)
            except Exception as error: print("[dialogue-error] " + type(error).__name__, flush=True)
            finally: self.pending.task_done()

    def execute(self, chat_id, task):
        process = None
        try:
            if self.stopped.is_set(): return
            self.current_progress = progress = Progress(self.progress_after, self.progress_every)
            cli = shutil.which("codex.exe") or shutil.which("codex")
            if not cli: raise RuntimeError("未找到 Codex CLI")
            if Path(cli).suffix.lower() in (".cmd", ".bat"): raise RuntimeError("请安装可直接运行的 codex.exe")
            # 工作目录固定；任务从 stdin 传入，绝不拼接 shell 命令。
            thread_id = self.session(chat_id)
            prompt = self.build_prompt(task)
            with tempfile.TemporaryDirectory(prefix="job-", dir=STATE) as temp:
                folder = Path(temp); answer = folder / "answer.txt"; log_path = folder / "cli.log"
                args = [cli, "-a", "on-request", "exec", "--sandbox", "workspace-write", "--skip-git-repo-check", "--color", "never", "-C", str(self.workspace)]
                args += ["resume", thread_id, "--json", "-o", str(answer), "-"] if thread_id else ["--json", "-o", str(answer), "-"]
                with log_path.open("wb") as log:
                    process = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=log, stderr=log, env=child_environment(), creationflags=subprocess.CREATE_NO_WINDOW)
                    self.process = process
                    process.stdin.write(prompt.encode("utf-8")); process.stdin.close(); deadline = time.monotonic() + self.timeout
                    while process.poll() is None:
                        now = time.monotonic()
                        if self.stopped.is_set() or now > deadline or log_path.stat().st_size > 5_000_000:
                            stop_tree(process); self.remember_session(chat_id, log_path)
                            self.safe_send(chat_id, "达到运行时间或日志大小上限，已停止。请回电脑检查后再发送。")
                            return
                        progress.update(log_path)
                        plan = progress.plan_notification()
                        if plan: self.safe_send(chat_id, plan)
                        if not (answer.exists() and answer.stat().st_size > 0) and process.poll() is None:
                            update = progress.notification(now)
                            if update: self.safe_send(chat_id, update)
                        time.sleep(0.5)
                progress.update(log_path)
                plan = progress.plan_notification()
                if plan: self.safe_send(chat_id, plan)
                self.remember_session(chat_id, log_path)
                if process.returncode:
                    self.safe_send(chat_id, "Codex 未完成回复（退出码 " + str(process.returncode) + "）。请在电脑检查登录、额度及审批；若原会话不可用，可发送 新对话 后重试。")
                elif answer.exists():
                    with answer.open("r", encoding="utf-8", errors="replace") as stream: result = stream.read(13001)
                    embedded_plan = PLAN.match(result)
                    if embedded_plan:
                        with progress.lock:
                            if progress.plan_text is None: progress.plan_text = embedded_plan[1].strip()
                        plan = progress.plan_notification()
                        if plan: self.safe_send(chat_id, plan)
                        result = result[embedded_plan.end():].strip()
                    self.safe_send(chat_id, result[:11500] + ("\n[内容较长，后续内容已省略]" if len(result) > 11500 else "") if result.strip() else "这一轮没有返回实际结果，尚不能确认任务完成。")
                else: self.safe_send(chat_id, "任务结束，未生成最终回复文件，请回电脑检查。")
        except Exception as error:
            print("[task-error] " + type(error).__name__, flush=True)
            self.safe_send(chat_id, "电脑端执行出错，请检查本地终端。")
        finally:
            try:
                if process and process.poll() is None: stop_tree(process)
            finally: self.process = None; self.current_progress = None; self.busy.release()

    def shutdown(self):
        self.stopped.set()
        if self.process and self.process.poll() is None: stop_tree(self.process)


def main(credential_pair=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("identify", "run"), default="identify")
    parser.add_argument("--allowed-open-id", default="")
    parser.add_argument("--workspace", type=Path, default=TASKS)
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--persona-file", type=Path, default=PERSONA_FILE)
    parser.add_argument("--progress-after", type=int, default=300)
    parser.add_argument("--progress-every", type=int, default=300)
    options = parser.parse_args()
    if os.name != "nt": parser.error("此启动包适用于 Windows")
    if options.mode == "run" and not re.fullmatch(r"ou_[A-Za-z0-9_-]+", options.allowed_open_id): parser.error("run 模式必须提供你本人的 --allowed-open-id ou_...")
    if not 30 <= options.timeout <= 3600: parser.error("timeout 必须为 30–3600 秒")
    if not 5 <= options.progress_after <= 3600 or not 15 <= options.progress_every <= 3600: parser.error("progress-after 范围为 5–3600，progress-every 范围为 15–3600 秒")
    options.workspace.mkdir(parents=True, exist_ok=True)
    lock = acquire_lock()  # 保留引用到进程结束。
    app_id, secret = credential_pair if credential_pair else credentials()
    logging.getLogger("Lark").addFilter(RedactLogs(secret))
    # INFO 用于确认连接；不打开可能记录请求内容的 DEBUG 日志。
    client = lark.Client.builder().app_id(app_id).app_secret(secret).log_level(lark.LogLevel.WARNING).build()
    bridge = Bridge(client, options.mode, options.allowed_open_id, options.workspace, options.timeout, options.persona_file, options.progress_after, options.progress_every); bridge.app_id = app_id
    handler = lark.EventDispatcherHandler.builder("", "").register_p2_im_message_receive_v1(bridge.on_message).build()
    if options.mode == "run":
        threading.Thread(target=bridge.work, daemon=True).start()
        threading.Thread(target=bridge.dialogues, daemon=True).start()
    print("Mode: " + options.mode + "; workspace: " + str(options.workspace.resolve()), flush=True)
    print("Keep this window open. Wait for the SDK connected message; press Ctrl+C to stop.", flush=True)
    websocket = lark.ws.Client(app_id, secret, event_handler=handler, log_level=lark.LogLevel.INFO)
    try: websocket.start()
    finally: bridge.shutdown(); lock.close()


if __name__ == "__main__":
    try: main()
    except KeyboardInterrupt: print("\nStopped.")
    except Exception as error: print("Startup failed: " + type(error).__name__ + ". Check credentials, network, and whether another receiver is running."); raise SystemExit(1)
