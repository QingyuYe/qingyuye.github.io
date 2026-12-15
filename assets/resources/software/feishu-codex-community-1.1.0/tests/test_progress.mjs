// 使用固定上游真实翻译器及合成事件，验证公开过程与最终结果；不启动bridge、不发送消息。
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { createGuXiEventStream } from '../outputs/feishu-codex/progress_stream.mjs';

const upstream = readFileSync(new URL('../outputs/feishu-codex/community-patch/cli.js', import.meta.url), 'utf8');
const start = upstream.indexOf('// src/agent/codex/jsonl.ts'), end = upstream.indexOf('// src/agent/codex/adapter.ts', start);
assert(start >= 0 && end > start); const Translator = new Function('log', upstream.slice(start, end) + ';return CodexJsonlTranslator;')({ warn() {} });
async function run(events, exitCode = 0, reason) {
  const script = `for(const [ms,event] of ${JSON.stringify(events)})setTimeout(()=>console.log(JSON.stringify(event)),ms);setTimeout(()=>process.exit(${exitCode}),180);`;
  const child = spawn(process.execPath, ['-e', script], { stdio: ['pipe', 'pipe', 'pipe'] }), result = [];
  for await (const event of createGuXiEventStream(child, [], () => null, () => reason, new Translator(), 25)) result.push(event);
  return result;
}
const events = await run([[5,{type:'thread.started',thread_id:'11111111-1111-4111-8111-111111111111'}],[10,{type:'item.started',item:{id:'c1',type:'command_execution',command:'Read example.txt'}}],[55,{type:'item.completed',item:{id:'r1',type:'reasoning',text:'PRIVATE_REASONING_SENTINEL'}}],[70,{type:'item.completed',item:{id:'p1',type:'agent_message',phase:'commentary',text:'PUBLIC_PLAN'}}],[100,{type:'item.completed',item:{id:'c1',type:'command_execution',exit_code:0,output:'ok'}}],[130,{type:'item.completed',item:{id:'a1',type:'agent_message',text:'FINAL_RESULT'}}],[150,{type:'turn.completed',usage:{}}]]);
assert(events[0].delta.startsWith('了解了')); assert(events.some(e=>e.type==='text' && e.delta.includes('正在执行本地命令')));
assert(events.some(e=>e.type==='text' && e.delta.includes('PUBLIC_PLAN'))); assert.equal(events.filter(e=>e.type==='final_text').length,1);
assert.equal(events.find(e=>e.type==='final_text').content,'FINAL_RESULT'); assert(!JSON.stringify(events).includes('PRIVATE_REASONING_SENTINEL'));
const done = events.findIndex(e=>e.type==='done'); assert(done>=0); assert(!events.slice(done+1).some(e=>e.type==='text'));
assert((await run([],3)).some(e=>e.type==='error')); assert((await run([],0,'interrupted')).some(e=>e.type==='done' && e.terminationReason==='interrupted'));
console.log('PASS: acknowledgement, accelerated progress, public commentary, final result, reasoning exclusion, terminal stop, failure and interruption.');
