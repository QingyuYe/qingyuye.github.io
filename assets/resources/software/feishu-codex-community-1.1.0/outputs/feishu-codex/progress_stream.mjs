// 只转发公开回复和工具事件；不读取、转发模型内部推理。
import { createInterface } from 'node:readline';

export async function* createGuXiEventStream(child, stderrChunks, getError, getStopReason, translator, intervalMs = 300000) {
  if (!child.pid) { yield { type: 'error', message: 'Codex failed to start.', terminationReason: 'failed' }; return; }
  const queue = []; let wake, ended = false, stage = '正在等待 Codex 生成回复或下一步操作', sawStdout = false, silentTimer;
  const push = event => { queue.push(event); if (wake) { const resolve = wake; wake = undefined; resolve(); } };
  const finish = () => { ended = true; if (wake) { const resolve = wake; wake = undefined; resolve(); } };
  const exit = child.exitCode !== null || child.signalCode !== null ? Promise.resolve(child.exitCode) : new Promise(resolve => child.once('exit', resolve));
  const rl = createInterface({ input: child.stdout, crlfDelay: Infinity });
  const onExit = () => { silentTimer = setTimeout(() => { if (!sawStdout && !child.stdout.readableEnded) child.stdout.destroy(); }, 50); };
  child.once('exit', onExit);
  const timer = setInterval(() => { if (!ended && !translator.terminalEmitted()) push({ type: 'text', delta: `\n【进度】目前${stage}；任务还在进行中。\n` }); }, intervalMs);
  push({ type: 'text', delta: '了解了，正在准备开始……我会先确认需求和已有文件，再执行并检查结果，最后汇总回复。\n' });
  // 后台读取 CLI，前台独立计时，长命令没有输出也能报告实际阶段。
  const pump = (async () => {
    try {
      for await (const line of rl) {
        sawStdout = true; let raw; try { raw = JSON.parse(line); } catch { continue; }
        const item = raw.item;
        if (raw.type === 'item.started' && item?.type === 'command_execution') stage = '正在执行本地命令（详见过程卡片中的工具记录）';
        if (raw.type === 'item.completed' && item?.type === 'command_execution') stage = '本地命令已完成，Codex 正在继续处理或整理结果';
        // 新版本带有公开 commentary phase；立即呈现，不把它滞留为最终答案。
        if (raw.type === 'item.completed' && item?.type === 'agent_message' && item.phase === 'commentary') {
          if (item.text) push({ type: 'text', delta: item.text + '\n' }); continue;
        }
        for (const event of translator.translate(raw)) push(event);
        if (translator.terminalEmitted()) clearInterval(timer);
      }
      const code = await exit, reason = getStopReason(), error = getError();
      if (!translator.terminalEmitted()) {
        const events = reason ? translator.finish(reason) : error ? translator.fail('Codex runtime error: ' + error.message) : code !== 0 && code !== null ? translator.fail('Codex exited with code ' + code) : translator.finish();
        for (const event of events) push(event);
      }
    } catch (error) { for (const event of translator.fail('Codex stream error: ' + error.message)) push(event); }
    finally { clearInterval(timer); if (silentTimer) clearTimeout(silentTimer); child.removeListener('exit', onExit); rl.close(); finish(); }
  })();
  try { while (!ended || queue.length) { if (queue.length) yield queue.shift(); else await new Promise(resolve => { wake = resolve; }); } await pump; }
  finally { clearInterval(timer); rl.close(); }
}
