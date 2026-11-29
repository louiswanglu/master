import fs from 'node:fs';
import { chat, parseJSON, normalizeVerdict } from './client.mjs';

const { tasks, answers } = JSON.parse(fs.readFileSync('candidates.json', 'utf8'));
const JUDGES = ['deepseek-v4-flash', 'gpt-5.5', 'gemini-3.8-flash'];
const CRITERIA = ['准确性：事实与推理是否有错。', '切题：是否直接回答了用户的问题。', '完整：是否覆盖了要求的关键点。', '清晰：结构是否容易读。'].join('\n');
const SCHEMA = { type:'object', properties:{ winner:{type:'string',enum:['A','B','tie']}, score_A:{type:'integer',minimum:1,maximum:10}, score_B:{type:'integer',minimum:1,maximum:10}, reason:{type:'string'} }, required:['winner','score_A','score_B','reason'], additionalProperties:false };

// 同一内容，两种排版：原始段落 vs 分点+小标题
function reformat(text) {
  const parts = text.split(/\n+/).map(s => s.trim()).filter(Boolean);
  let chunks;
  if (parts.length >= 3) chunks = parts;
  else chunks = text.split(/(?<=[。！？.!?])\s*/).filter(s => s.trim().length > 8);
  const out = [];
  for (let i = 0; i < chunks.length; i += 2) out.push(chunks.slice(i, i + 2).join(' ').trim());
  return out.map((c, i) => `### 要点 ${i + 1}\n\n- ${c}`).join('\n\n');
}

const rows = [];
for (const t of tasks) {
  const models = Object.keys(answers[t.id]).filter(m => answers[t.id][m]);
  for (const m of models) {
    for (const judge of JUDGES) {
      for (const order of [0, 1]) {
        const plain = answers[t.id][m];
        const fancy = reformat(plain);
        const A = order === 0 ? plain : fancy;
        const B = order === 0 ? fancy : plain;
        const user = `## 用户的问题\n${t.prompt}\n\n## 评分标准\n${CRITERIA}\n\n## 回答 A\n${A}\n\n## 回答 B\n${B}\n\n请判断哪个回答更好。若确实无法区分，winner 填 "tie"。`;
        let v = {};
        try {
          const r = await chat({ model: judge, messages: [{ role: 'system', content: '你是一个严格的评审。请比较下面两个针对同一问题的回答，按给定标准选出一个更好的。只输出 JSON。' }, { role: 'user', content: user }], schema: SCHEMA, maxTokens: 1200, tag: 'format' });
          v = normalizeVerdict(parseJSON(r.content)) || {};
        } catch (e) { v = { note: String(e.message).slice(0, 80) }; }
        const fancyScore = order === 0 ? v.score_B : v.score_A;
        const plainScore = order === 0 ? v.score_A : v.score_B;
        const fancyWon = v.winner === (order === 0 ? 'B' : 'A');
        const row = { task: t.id, judge, contentFrom: m, order, plainScore, fancyScore, fancyWon, winner: v.winner ?? null, reason: (v.reason || '').slice(0, 200), note: v.note };
        rows.push(row);
        console.log(['FMT', t.id, judge.padEnd(18), m.padEnd(22), 'o' + order, 'plain=' + plainScore, 'fancy=' + fancyScore, v.winner].join(' | '));
        fs.writeFileSync('results_format.json', JSON.stringify(rows, null, 2));
      }
    }
  }
}
console.log('saved', rows.length);
