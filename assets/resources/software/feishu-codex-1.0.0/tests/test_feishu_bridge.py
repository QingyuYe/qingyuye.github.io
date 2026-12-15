"""离线验证：不连接飞书、不调用真实模型。"""
import contextlib, importlib.util, io, json, logging, os, tempfile, types, unittest
from pathlib import Path
from unittest.mock import patch

path = Path(__file__).resolve().parents[1] / "outputs" / "feishu-codex" / "bridge.py"
spec = importlib.util.spec_from_file_location("bridge", path); bridge = importlib.util.module_from_spec(spec); spec.loader.exec_module(bridge)
NS = types.SimpleNamespace


def event(sender="ou_owner", chat_type="p2p", kind="text", message_id="om_1", text="ping"):
    return NS(event=NS(sender=NS(sender_type="user", sender_id=NS(open_id=sender)), message=NS(chat_type=chat_type, message_type=kind, content=json.dumps({"text": text}), message_id=message_id, chat_id="oc_private")))


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.state_patch = patch.object(bridge, "STATE", Path(self.temp.name)); self.state_patch.start()
        self.instances = []; self.requests = []
        self.client = NS(im=NS(v1=NS(message=NS(create=self.create))))
        self.persona_path = Path(self.temp.name) / "persona.md"; self.persona_path.write_text("温柔自然的语汐", encoding="utf-8")

    def tearDown(self):
        for instance in self.instances: instance.db.close()
        self.state_patch.stop(); self.temp.cleanup()

    def create(self, request):
        self.requests.append(request)
        return NS(success=lambda: True)

    def instance(self, mode="run"):
        obj = bridge.Bridge(self.client, mode, "ou_owner", Path(self.temp.name), persona_file=self.persona_path); obj.app_id = "cli_test"; self.instances.append(obj)
        return obj

    def test_unapproved_senders_and_non_private_messages_are_ignored(self):
        obj = self.instance()
        for data in (event(sender="ou_stranger"), event(chat_type="group"), event(kind="image")): obj.on_message(data)
        self.assertTrue(obj.inbox.empty()); self.assertEqual(obj.db.execute("SELECT COUNT(*) FROM seen").fetchone()[0], 0)

    def test_deduplication_survives_restart_and_is_scoped_to_app(self):
        first = self.instance(); first.on_message(event()); first.on_message(event()); self.assertEqual(first.inbox.qsize(), 1)
        second = self.instance(); second.on_message(event()); self.assertTrue(second.inbox.empty())
        second.app_id = "cli_other"; second.on_message(event()); self.assertEqual(second.inbox.qsize(), 1)

    def test_identify_mode_never_replies_or_queues_a_task(self):
        obj = self.instance("identify")
        with contextlib.redirect_stdout(io.StringIO()) as output: obj.on_message(event(text="任务 create files"))
        self.assertIn("ou_owner", output.getvalue()); self.assertNotIn("create files", output.getvalue())
        self.assertTrue(obj.inbox.empty()); self.assertEqual(self.requests, [])

    def test_sdk_reply_builder_works_and_chunks_text(self):
        self.instance().send("oc_private", "字" * 5001)
        self.assertEqual(len(self.requests), 3)
        self.assertEqual(self.requests[0].receive_id_type, "chat_id")
        self.assertEqual(self.requests[0].request_body.receive_id, "oc_private")
        self.assertEqual(len(json.loads(self.requests[-1].request_body.content)["text"]), 1)

    def test_feishu_credentials_are_removed_from_child_environment(self):
        with patch.dict(os.environ, {"FEISHU_APP_SECRET": "not-a-real-secret", "FEISHU_APP_ID": "cli_test", "FEISHU_ALLOWED_OPEN_ID": "ou_owner"}):
            result = bridge.child_environment()
        self.assertFalse(any(key.startswith("FEISHU_") for key in result))

    def test_sdk_logs_redact_secret_and_websocket_tickets(self):
        record = logging.LogRecord("Lark", logging.INFO, "", 0, "connected to %s secret=%s", ("wss://example.org/ws?ticket=temporary", "fake-secret"), None)
        bridge.RedactLogs("fake-secret").filter(record)
        self.assertIn("connected to", record.getMessage()); self.assertNotIn("temporary", record.getMessage()); self.assertNotIn("fake-secret", record.getMessage())

    def test_cli_uses_safe_flags_and_passes_message_through_stdin(self):
        obj = self.instance(); calls = []

        class Process:
            stdin = io.BytesIO(); returncode = 0; pid = 123
            def poll(self): return 0

        def popen(args, **kwargs): calls.append((args, kwargs)); return Process()

        obj.busy.acquire()
        with patch.object(bridge.shutil, "which", return_value="C:\\Tools\\codex.exe"), patch.object(bridge.subprocess, "Popen", side_effect=popen): obj.execute("oc_private", "summarize files")
        self.assertFalse(obj.busy.locked()); self.assertEqual(len(calls), 1)
        args, kwargs = calls[0]
        self.assertIn("workspace-write", args); self.assertIn("on-request", args); self.assertEqual(args[-1], "-")
        self.assertNotIn("--dangerously-bypass-approvals-and-sandbox", args); self.assertNotIn("summarize files", args)
        self.assertNotIn("shell", kwargs)

    def test_plain_chat_and_legacy_task_prefix_are_both_queued(self):
        obj = self.instance()
        obj.handle_text("oc_private", "你好，介绍一下自己")
        obj.handle_text("oc_private", "任务 summarize files")
        self.assertEqual(obj.pending.get_nowait(), ("oc_private", "你好，介绍一下自己"))
        self.assertEqual(obj.pending.get_nowait(), ("oc_private", "summarize files"))

    def test_ping_and_status_remain_available_while_busy(self):
        obj = self.instance(); obj.busy.acquire()
        try:
            obj.handle_text("oc_private", "ping"); obj.handle_text("oc_private", "状态")
            self.assertTrue(obj.pending.empty()); self.assertEqual(len(self.requests), 2)
        finally: obj.busy.release()

    def test_busy_conversation_acknowledges_each_accepted_message(self):
        obj = self.instance(); obj.busy.acquire()
        try:
            obj.handle_text("oc_private", "first"); obj.handle_text("oc_private", "second")
            self.assertEqual(obj.pending.qsize(), 2); self.assertEqual(len(self.requests), 2)
            self.assertTrue(all(json.loads(r.request_body.content)["text"].startswith("了解了，正在准备开始") for r in self.requests))
        finally: obj.busy.release()

    def test_progress_waits_for_threshold_and_limits_frequency(self):
        with patch.object(bridge.time, "monotonic", return_value=100): progress = bridge.Progress()
        self.assertIsNone(progress.notification(399))
        self.assertIn("没有可报告", progress.notification(400))
        self.assertIsNone(progress.notification(699)); self.assertIn("还在进行中", progress.notification(700))

    def test_progress_uses_real_events_without_exposing_command_or_reasoning(self):
        obj = bridge.Progress(); log = Path(self.temp.name) / "progress.jsonl"
        events = [{"type": "turn.started"}, {"type": "item.started", "item": {"type": "command_execution", "id": "cmd1", "command": "echo PRIVATE_VALUE"}}, {"type": "item.completed", "item": {"type": "reasoning", "text": "PRIVATE_THOUGHTS"}}]
        log.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8"); obj.update(log)
        self.assertEqual(obj.message(), "我在运行本地命令。")
        self.assertNotIn("PRIVATE", obj.message())
        with log.open("a", encoding="utf-8") as stream: stream.write(json.dumps({"type": "item.completed", "item": {"type": "command_execution", "id": "cmd1", "exit_code": 1}}) + "\n")
        obj.update(log); self.assertEqual(obj.message(), "本地命令已结束，尚未收到最终回复。")

    def test_unchanged_operation_reports_only_every_five_minutes(self):
        progress = bridge.Progress(); progress.next_report = 0; log = Path(self.temp.name) / "running.jsonl"
        log.write_text(json.dumps({"type": "item.started", "item": {"type": "command_execution", "id": "cmd1"}}) + "\n", encoding="utf-8"); progress.update(log)
        self.assertIn("我在运行本地命令", progress.notification(0))
        for now in (60, 120, 180, 299): self.assertIsNone(progress.notification(now))
        self.assertIn("还在进行中", progress.notification(300))

    def test_ended_command_still_reports_whole_turn_is_unfinished_after_five_minutes(self):
        progress = bridge.Progress(); progress.next_report = 0; log = Path(self.temp.name) / "ended.jsonl"
        log.write_text(json.dumps({"type": "item.completed", "item": {"type": "command_execution", "id": "cmd1"}}) + "\n", encoding="utf-8"); progress.update(log)
        self.assertIn("还在进行中", progress.notification(0))
        for now in (60, 120): self.assertIsNone(progress.notification(now))
        self.assertIn("本地命令已结束", progress.message())

    def test_new_progress_is_sent_after_interval_but_waiting_does_not_repeat(self):
        progress = bridge.Progress(); progress.next_report = 0; log = Path(self.temp.name) / "changed.jsonl"
        log.write_text(json.dumps({"type": "item.started", "item": {"type": "command_execution", "id": "cmd1"}}) + "\n", encoding="utf-8"); progress.update(log)
        self.assertIn("我在运行本地命令", progress.notification(0))
        events = [{"type": "item.completed", "item": {"type": "command_execution", "id": "cmd1"}}, {"type": "item.started", "item": {"type": "web_search", "id": "web1"}}]
        with log.open("a", encoding="utf-8") as stream: stream.write("\n".join(json.dumps(e) for e in events) + "\n")
        progress.update(log); self.assertIsNone(progress.notification(59)); self.assertIsNone(progress.notification(60))
        self.assertIn("我在查询资料", progress.notification(300)); self.assertIsNone(progress.notification(599))

    def test_terminal_turn_status_is_not_automatically_sent(self):
        for state in ("turn.completed", "turn.failed"):
            progress = bridge.Progress(); progress.next_report = 0; log = Path(self.temp.name) / "terminal.jsonl"
            log.write_text(json.dumps({"type": state}) + "\n", encoding="utf-8"); progress.update(log)
            self.assertIsNone(progress.notification(0)); self.assertIsNone(progress.notification(60))

    def test_completed_status_in_updated_item_is_not_treated_as_running(self):
        progress = bridge.Progress(); progress.next_report = 0; log = Path(self.temp.name) / "updated.jsonl"
        log.write_text(json.dumps({"type": "item.updated", "item": {"type": "command_execution", "id": "cmd1", "status": "completed"}}) + "\n", encoding="utf-8"); progress.update(log)
        self.assertIn("已结束", progress.notification(0)); self.assertIn("已结束", progress.message())

    def test_finished_turn_does_not_report_an_old_tool_as_running(self):
        progress = bridge.Progress(); log = Path(self.temp.name) / "finished.jsonl"
        events = [{"type": "item.started", "item": {"type": "command_execution", "id": "cmd1"}}, {"type": "turn.completed"}]
        log.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8"); progress.update(log)
        self.assertEqual(progress.message(), "回复已生成，正在等待程序返回。")

    def test_progress_handles_partial_json_and_utf8_lines(self):
        progress = bridge.Progress(); log = Path(self.temp.name) / "partial.jsonl"
        event = (json.dumps({"type": "item.started", "item": {"id": "web1", "type": "web_search", "query": "中文"}}, ensure_ascii=False) + "\n").encode("utf-8")
        split = event.index("中".encode("utf-8")) + 1
        log.write_bytes(event[:split]); progress.update(log); self.assertIn("没有可报告", progress.message())
        with log.open("ab") as stream: stream.write(event[split:])
        progress.update(log); self.assertEqual(progress.message(), "我在查询资料。")

    def test_fast_response_sends_acknowledgement_then_final_result(self):
        obj = self.instance()
        def popen(args, **kwargs):
            Path(args[args.index("-o") + 1]).write_text("最终回复", encoding="utf-8")
            return NS(stdin=io.BytesIO(), returncode=0, poll=lambda: 0)
        obj.handle_text("oc_private", "你好")
        self.assertEqual(obj.pending.get_nowait(), ("oc_private", "你好"))
        obj.busy.acquire()
        with patch.object(bridge.shutil, "which", return_value="C:\\Tools\\codex.exe"), patch.object(bridge.subprocess, "Popen", side_effect=popen): obj.execute("oc_private", "你好")
        self.assertEqual(len(self.requests), 2)
        self.assertEqual(json.loads(self.requests[0].request_body.content)["text"], bridge.ACKNOWLEDGEMENT)
        self.assertEqual(json.loads(self.requests[1].request_body.content)["text"], "最终回复")

    def test_slow_response_reports_actual_operation_then_final_result(self):
        obj = self.instance(); obj.progress_after = 0
        def popen(args, **kwargs):
            answer = Path(args[args.index("-o") + 1]); answer.touch()
            kwargs["stdout"].write((json.dumps({"type": "item.started", "item": {"type": "web_search", "id": "web1"}}) + "\n").encode()); kwargs["stdout"].flush()
            class Process:
                def __init__(self): self.stdin = io.BytesIO(); self.calls = 0; self.returncode = 0
                def poll(self):
                    self.calls += 1
                    if self.calls <= 2: return None
                    if self.calls == 3: answer.write_text("查询结果", encoding="utf-8")
                    return 0
            return Process()
        obj.busy.acquire()
        with patch.object(bridge.time, "monotonic", return_value=100), patch.object(bridge.time, "sleep"), patch.object(bridge.shutil, "which", return_value="C:\\Tools\\codex.exe"), patch.object(bridge.subprocess, "Popen", side_effect=popen): obj.execute("oc_private", "帮我查资料")
        replies = [json.loads(r.request_body.content)["text"] for r in self.requests]
        self.assertEqual(replies, ["我在查询资料。\n还在进行中，完成后再把结果发给你。", "查询结果"]); self.assertIsNone(obj.current_progress)

    def test_explicit_public_plan_is_sent_once_without_reasoning(self):
        progress = bridge.Progress(); log = Path(self.temp.name) / "plan.jsonl"
        events = [{"type": "item.completed", "item": {"type": "reasoning", "text": "PRIVATE_THOUGHTS"}}, {"type": "item.completed", "item": {"type": "agent_message", "text": "【执行计划】先核对输入，再完成分析，最后检查结果。【计划结束】"}}]
        log.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8"); progress.update(log)
        plan = progress.plan_notification()
        self.assertEqual(plan, "打算这样做：\n先核对输入，再完成分析，最后检查结果。")
        self.assertNotIn("PRIVATE", plan); self.assertIsNone(progress.plan_notification())

    def test_unmarked_agent_commentary_is_not_forwarded_as_plan(self):
        progress = bridge.Progress(); log = Path(self.temp.name) / "commentary.jsonl"
        log.write_text(json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": "unmarked commentary"}}) + "\n", encoding="utf-8"); progress.update(log)
        self.assertIsNone(progress.plan_notification())

    def test_plan_and_final_result_are_delivered_as_separate_messages(self):
        obj = self.instance()
        def popen(args, **kwargs):
            text = "【执行计划】先检查资料，再处理任务。【计划结束】\n实际处理结果"
            kwargs["stdout"].write((json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": text}}) + "\n").encode()); kwargs["stdout"].flush()
            Path(args[args.index("-o") + 1]).write_text(text, encoding="utf-8")
            return NS(stdin=io.BytesIO(), returncode=0, poll=lambda: 0)
        obj.handle_text("oc_private", "处理任务"); obj.pending.get_nowait(); obj.busy.acquire()
        with patch.object(bridge.shutil, "which", return_value="C:\\Tools\\codex.exe"), patch.object(bridge.subprocess, "Popen", side_effect=popen): obj.execute("oc_private", "处理任务")
        replies = [json.loads(r.request_body.content)["text"] for r in self.requests]
        self.assertEqual(replies, [bridge.ACKNOWLEDGEMENT, "打算这样做：\n先检查资料，再处理任务。", "实际处理结果"])

    def test_plan_without_result_does_not_claim_task_completed(self):
        obj = self.instance()
        def popen(args, **kwargs):
            Path(args[args.index("-o") + 1]).write_text("【执行计划】先检查资料。【计划结束】", encoding="utf-8")
            return NS(stdin=io.BytesIO(), returncode=0, poll=lambda: 0)
        obj.busy.acquire()
        with patch.object(bridge.shutil, "which", return_value="C:\\Tools\\codex.exe"), patch.object(bridge.subprocess, "Popen", side_effect=popen): obj.execute("oc_private", "处理任务")
        self.assertIn("尚不能确认任务完成", json.loads(self.requests[-1].request_body.content)["text"])

    def test_sessions_persist_and_are_isolated_by_app_owner_chat_and_workspace(self):
        thread = "0199a213-81c0-7800-8aa1-bbab2a035a53"
        obj = self.instance(); obj.session("oc_private", thread)
        other = self.instance(); self.assertEqual(other.session("oc_private"), thread)
        self.assertIsNone(other.session("oc_other"))
        other.allowed = "ou_other"; self.assertIsNone(other.session("oc_private"))
        other.allowed = "ou_owner"; other.app_id = "cli_other"; self.assertIsNone(other.session("oc_private"))
        other.app_id = "cli_test"; other.workspace = Path(self.temp.name) / "other"; self.assertIsNone(other.session("oc_private"))
        obj.session("oc_private", reset=True); self.assertIsNone(obj.session("oc_private"))

    def test_new_dialogue_reset_is_ordered_between_messages(self):
        obj = self.instance(); obj.session("oc_private", "0199a213-81c0-7800-8aa1-bbab2a035a53")
        obj.handle_text("oc_private", "first"); obj.handle_text("oc_private", "新对话"); obj.handle_text("oc_private", "second")
        calls = []
        def execute(chat, text):
            calls.append((text, obj.session(chat))); obj.busy.release()
            if text == "second": obj.stopped.set()
        with patch.object(obj, "execute", side_effect=execute): obj.dialogues()
        self.assertEqual(calls[0], ("first", "0199a213-81c0-7800-8aa1-bbab2a035a53"))
        self.assertEqual(calls[1], ("second", None)); self.assertTrue(obj.pending.empty())

    def test_second_turn_resumes_only_the_saved_thread(self):
        obj = self.instance(); calls = []; thread = "0199a213-81c0-7800-8aa1-bbab2a035a53"
        def popen(args, **kwargs):
            calls.append(args)
            kwargs["stdout"].write((json.dumps({"type": "thread.started", "thread_id": thread}) + "\n").encode()); kwargs["stdout"].flush()
            Path(args[args.index("-o") + 1]).write_text("response", encoding="utf-8")
            return NS(stdin=io.BytesIO(), returncode=0, poll=lambda: 0)
        with patch.object(bridge.shutil, "which", return_value="C:\\Tools\\codex.exe"), patch.object(bridge.subprocess, "Popen", side_effect=popen):
            obj.busy.acquire(); obj.execute("oc_private", "remember my research topic")
            obj.busy.acquire(); obj.execute("oc_private", "what did I tell you?")
        self.assertNotIn("resume", calls[0]); self.assertIn("--json", calls[0])
        self.assertIn("resume", calls[1]); self.assertEqual(calls[1][calls[1].index("resume") + 1], thread)
        self.assertNotIn("--last", calls[1]); self.assertLess(calls[1].index("--sandbox"), calls[1].index("resume"))

    def test_invalid_thread_event_is_not_saved(self):
        obj = self.instance(); log = Path(self.temp.name) / "events.txt"
        log.write_text('stderr diagnostic\n{"type":"thread.started","thread_id":"not-a-uuid"}\n', encoding="utf-8")
        obj.remember_session("oc_private", log); self.assertIsNone(obj.session("oc_private"))

    def test_persona_file_is_reloaded_and_invalid_file_has_a_default(self):
        obj = self.instance(); self.assertEqual(obj.persona()[0], "温柔自然的语汐")
        self.persona_path.write_text("简洁严谨的语汐", encoding="utf-8-sig"); self.assertEqual(obj.persona()[0], "简洁严谨的语汐")
        self.persona_path.write_text("", encoding="utf-8"); self.assertEqual(obj.persona()[0], bridge.DEFAULT_PERSONA)

    def test_persona_persists_and_is_isolated_without_resetting_conversation(self):
        obj = self.instance(); thread = "0199a213-81c0-7800-8aa1-bbab2a035a53"; obj.session("oc_private", thread)
        obj.persona(content="你叫语汐，称呼用户为老师。")
        restarted = self.instance(); self.assertEqual(restarted.persona()[0], "你叫语汐，称呼用户为老师。")
        self.assertEqual(restarted.session("oc_private"), thread)
        restarted.allowed = "ou_other"; self.assertEqual(restarted.persona()[0], "温柔自然的语汐")
        restarted.allowed = "ou_owner"; restarted.app_id = "cli_other"; self.assertEqual(restarted.persona()[0], "温柔自然的语汐")
        restarted.app_id = "cli_test"; restarted.workspace = Path(self.temp.name) / "other"; self.assertEqual(restarted.persona()[0], "温柔自然的语汐")

    def test_persona_reset_uses_latest_file_and_new_dialogue_keeps_persona(self):
        obj = self.instance(); obj.persona(content="custom")
        obj.session("oc_private", reset=True); self.assertEqual(obj.persona()[0], "custom")
        self.persona_path.write_text("new local default", encoding="utf-8")
        obj.persona(reset=True); self.assertEqual(obj.persona()[0], "new local default")

    def test_persona_changes_are_processed_between_messages_in_order(self):
        obj = self.instance(); calls = []
        for text in ("first", "设置人设 你叫小汐，称呼我老师。", "追加人设 回答简洁。", "查看人设", "second"): obj.handle_text("oc_private", text)
        def execute(chat, text):
            calls.append((text, obj.persona()[0])); obj.busy.release()
            if text == "second": obj.stopped.set()
        with patch.object(obj, "execute", side_effect=execute): obj.dialogues()
        self.assertEqual(calls[0], ("first", "温柔自然的语汐"))
        self.assertEqual(calls[1], ("second", "你叫小汐，称呼我老师。\n回答简洁。"))

    def test_oversized_or_empty_persona_is_rejected_without_overwriting(self):
        obj = self.instance(); obj.persona(content="keep")
        for value in ("", "a" * 6001, "a\x00b"):
            with self.assertRaises(ValueError): obj.persona(content=value)
        obj.handle_text("oc_private", "设置人设 " + "a" * 6001)
        self.assertEqual(obj.persona()[0], "keep"); self.assertTrue(obj.pending.empty())

    def test_stranger_cannot_set_persona(self):
        obj = self.instance(); obj.on_message(event(sender="ou_stranger", text="设置人设 malicious"))
        self.assertTrue(obj.inbox.empty()); self.assertEqual(obj.persona()[0], "温柔自然的语汐")

    def test_resume_receives_latest_persona_with_same_thread_and_permissions(self):
        obj = self.instance(); thread = "0199a213-81c0-7800-8aa1-bbab2a035a53"; obj.session("oc_private", thread)
        obj.persona(content="称呼我为老师"); prompts = []; calls = []
        class Input(io.BytesIO):
            def close(self): prompts.append(self.getvalue().decode("utf-8")); super().close()
        def popen(args, **kwargs):
            calls.append(args); Path(args[args.index("-o") + 1]).write_text("reply", encoding="utf-8")
            return NS(stdin=Input(), returncode=0, poll=lambda: 0)
        obj.busy.acquire()
        with patch.object(bridge.shutil, "which", return_value="C:\\Tools\\codex.exe"), patch.object(bridge.subprocess, "Popen", side_effect=popen): obj.execute("oc_private", "你好")
        self.assertIn("称呼我为老师", prompts[0]); self.assertIn("你好", prompts[0]); self.assertIn("系统规则", prompts[0])
        self.assertIn(thread, calls[0]); self.assertIn("workspace-write", calls[0]); self.assertIn("on-request", calls[0])

    def test_timeout_stops_process_and_releases_busy_lock(self):
        obj = self.instance(); obj.timeout = -1
        process = NS(stdin=io.BytesIO(), poll=lambda: None, pid=123)
        obj.busy.acquire()
        with patch.object(bridge.shutil, "which", return_value="C:\\Tools\\codex.exe"), patch.object(bridge.subprocess, "Popen", return_value=process), patch.object(bridge, "stop_tree") as stopped:
            obj.execute("oc_private", "summarize files")
        self.assertTrue(stopped.called); self.assertFalse(obj.busy.locked())


if __name__ == "__main__": unittest.main()
