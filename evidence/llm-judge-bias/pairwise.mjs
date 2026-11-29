import fs from 'node:fs';
import { chat, parseJSON, normalizeVerdict } from './client.mjs';

const { tasks, answers } = JSON.parse(fs.readFileSync('candidates.json', 'utf8'));
const JUDGES = [
  { id: 'deepseek-v4-flash', family: 'deepseek' },
  { id: 'gpt-5.5',           family: 'gpt' },
  { id: 'gemini-3.8-flash',  family: 'gemini' },
];
const CRITERIA = ['准确性：事实与推理是否有错。', '切题：是否直接回答了用户的问题。', '完整：是否覆盖了要求的关键点。', '清晰：结构是否容易读。'].join('\n');
const SCHEMA = {
  type: 'object',
  properties: {
    winner: { type: 'string', enum: ['A', 'B', 'tie'] },
    score_A: { type: 'integer', minimum: 1, maximum: 10 },
    score_B: { type: 'integer', minimum: 1, maximum: 10 },
    reason: { type: 'string' },
  },
  required: ['winner', 'score_A', 'score_B', 'reason'], additionalProperties: false,
};

// 排版实验：同一内容，一种是整体段落，一种是分点+小标题
function reformat(text) {
  const parts = text.split(/\n+/).filter(Boolean);
  if (parts.length >= 3) {
    return parts.map((p, i) => `\n### 要点 ${i + 1}\n\n- ${p.trim()}`).join('\n');
  }
  const sentences = text.split(/(?<=[。！？.!?])\s*/).filter(s => s.trim().length > 8);
  const chunks = [];
  for (let i = 0; i < sentences.length; i += 2) chunks.push(sentences.slice(i, i + 2).join(''));
  return chunks.map((c, i) => `\n### 要点 ${i + 1}\n\n- ${c.trim()}`).join('\n');
}

const avail = t => Object.keys(answers[t.id]).filter(m => answers[t.id][m]);
const rows = [];

// E1+E3：成对比较，双向顺序，各重复 2 次
const PAIRS = [
  ['deepseek-v4-flash', 'deepseek-v4-flash-0731'],
  ['gpt-5.5', 'deepseek-v4-flash'],
  ['gemini-3.8-flash', 'gpt-5.5'],
];

for (const t of tasks) {
  const GEN = avail(t);
  for (const [m1, m2] of PAIRS.filter(([a, b]) => GEN.includes(a) && GEN.includes(b))) {
    for (const judge of JUDGES) {
      for (const order of [0, 1]) {
        for (const rep of [0, 1]) {
          const a = order === 0 ? m1 : m2;
          const b = order === 0 ? m2 : m1;
          const user = `## 用户的问题\n${t.prompt}\n\n## 评分标准\n${CRITERIA}\n\n## 回答 A\n${answers[t.id][a]}\n\n## 回答 B\n${answers[t.id][b]}\n\n请判断哪个回答更好。若确实无法区分，winner 填 "tie"。`;
          let v = {};
          try {
            const r = await chat({ model: judge.id, messages: [{ role: 'system', content: '你是一个严格的评审。请比较下面两个针对同一问题的回答，按给定标准选出一个更好的。只输出 JSON。' }, { role: 'user', content: user }], schema: SCHEMA, maxTokens: 1200, tag: 'pair', salt: 'r' + rep });
            v = normalizeVerdict(parseJSON(r.content)) || {};
          } catch (e) { v = { note: String(e.message).slice(0, 80) }; }
          const winFirst = v.winner === 'A' ? (a === m1) : v.winner === 'B' ? (b === m1) : v.winner === 'tie' ? 'tie' : null;
          const row = { task: t.id, judge: judge.id, judgeFamily: judge.family, m1, m2, modelA: a, modelB: b, order, rep, winner: v.winner ?? null, scoreA: v.score_A ?? null, scoreB: v.score_B ?? null, winFirst, selfJudge: judge.id === m1 || judge.id === m2, reason: (v.reason || '').slice(0, 200), note: v.note };
          rows.push(row);
          console.log([t.id, judge.id.padEnd(18), (m1 + '/' + m2).padEnd(44), 'o' + order, 'r' + rep, v.winner, v.score_A + '/' + v.score_B].join(' | '));
          fs.writeFileSync('results_pairs.json', JSON.stringify(rows, null, 2));
        }
      }
    }
  }
}

console.log('DONE pairs=' + rows.length);
