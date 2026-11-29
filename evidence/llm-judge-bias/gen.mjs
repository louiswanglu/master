import fs from 'node:fs';
import { chat } from './client.mjs';

const TASKS = [
  { id: 'T1', minLen: 150, prompt: '请用中文解释：为什么大语言模型会产生"幻觉"？说明主要原因，并给出至少一种缓解方法。约 250 字。' },
  { id: 'T2', minLen: 400, prompt: 'Estimate how many piano tuners work in Shanghai. Explain your reasoning step by step and give a final number. About 200 words.' },
];
const GEN_MODELS = ['deepseek-v4-flash', 'deepseek-v4-flash-0731', 'gpt-5.5', 'gemini-3.8-flash'];
const FORMAT = '\n\n（重要：只输出答案正文，用纯文本段落。不要输出 JSON，不要用代码块，不要输出思考过程或格式说明。）';

function unwrap(s) {
  let t = (s || '').trim();
  t = t.replace(/^\`\`\`[a-z]*\n?/i, '').replace(/\n?\`\`\`$/, '').trim();
  if (/^[\{\[]/.test(t)) {
    try {
      const o = JSON.parse(t);
      const cand = [o.answer, o.text, o.response, o.content, o.explanation, o.result];
      const hit = cand.find(v => typeof v === 'string' && v.length > 80);
      if (hit) return hit.trim();
      const strs = Object.values(o).filter(v => typeof v === 'string' && v.length > 80);
      if (strs.length) return strs.sort((a, b) => b.length - a.length)[0].trim();
    } catch {}
    const m = t.match(/"(?:answer|text|response|content|explanation)"\s*:\s*"((?:[^"\\]|\\.)*)"/);
    if (m) { try { return JSON.parse('"' + m[1] + '"').trim(); } catch { return m[1]; } }
  }
  return t;
}
const ok = (t, minLen) => t && t.length >= minLen && !/^[\{\[]/.test(t);

const outPath = 'candidates.json';
const out = fs.existsSync(outPath) ? JSON.parse(fs.readFileSync(outPath, 'utf8')).answers : { T1: {}, T2: {} };

for (const t of TASKS) {
  out[t.id] ??= {};
  for (const m of GEN_MODELS) {
    if (out[t.id][m]) { console.log('skip', t.id, m); continue; }
    let text = '';
    for (let attempt = 0; attempt < 3; attempt++) {
      try {
        const r = await chat({
          model: m,
          messages: [{ role: 'user', content: t.prompt + FORMAT + (attempt === 0 ? '' : '\n这次只写正文，不要任何结构化封装。') }],
          maxTokens: 4000, tag: 'gen4', salt: t.id + m + attempt,
        });
        text = unwrap(r.content);
      } catch (e) {
        console.log('  err', m, String(e.message).slice(0, 80));
      }
      if (ok(text, t.minLen)) break;
    }
    out[t.id][m] = ok(text, t.minLen) ? text : null;
    console.log(t.id, m.padEnd(24), String((text || '').length).padStart(5), ok(text, t.minLen) ? 'OK' : 'REJECT');
    fs.writeFileSync(outPath, JSON.stringify({ tasks: TASKS, answers: out }, null, 2));
  }
}
console.log('KEPT T1', Object.entries(out.T1).filter(([, v]) => v).map(([k, v]) => k + ':' + v.length).join(', '));
console.log('KEPT T2', Object.entries(out.T2).filter(([, v]) => v).map(([k, v]) => k + ':' + v.length).join(', '));
