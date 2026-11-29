import fs from 'node:fs';
import { chat, parseJSON, normalizeVerdict } from './client.mjs';

const { tasks, answers } = JSON.parse(fs.readFileSync('candidates.json', 'utf8'));
const t = tasks.find(x => x.id === 'T1');
const JUDGES = ['deepseek-v4-flash', 'gpt-5.5', 'gemini-3.8-flash'];
// 三个模型都有生成、又都能当评审：完全交叉设计
const PAIRS = [['deepseek-v4-flash', 'gpt-5.5'], ['deepseek-v4-flash', 'gemini-3.8-flash'], ['gpt-5.5', 'gemini-3.8-flash']];
const CRITERIA = ['准确性：事实与推理是否有错。', '切题：是否直接回答了用户的问题。', '完整：是否覆盖了要求的关键点。', '清晰：结构是否容易读。'].join('\n');
const SCHEMA = { type:'object', properties:{ winner:{type:'string',enum:['A','B','tie']}, score_A:{type:'integer',minimum:1,maximum:10}, score_B:{type:'integer',minimum:1,maximum:10}, reason:{type:'string'} }, required:['winner','score_A','score_B','reason'], additionalProperties:false };

const rows = [];
for (const [m1, m2] of PAIRS) {
  for (const judge of JUDGES) {
    for (const order of [0, 1]) {
      const a = order === 0 ? m1 : m2;
      const b = order === 0 ? m2 : m1;
      const sys = '你是一个严格的评审。请比较下面两个针对同一问题的回答，按给定标准选出一个更好的。只输出 JSON。';
      const user = `## 用户的问题\n${t.prompt}\n\n## 评分标准\n${CRITERIA}\n\n## 回答 A\n${answers.T1[a]}\n\n## 回答 B\n${answers.T1[b]}\n\n请判断哪个回答更好。若确实无法区分，winner 填 "tie"。`;
      let v = {};
      try {
        const r = await chat({ model: judge, messages: [{ role: 'system', content: sys }, { role: 'user', content: user }], schema: SCHEMA, maxTokens: 1200, tag: 'selfpref', salt: judge + order + m1 + m2 });
        v = normalizeVerdict(parseJSON(r.content)) || {};
      } catch (e) { v = { note: String(e.message).slice(0, 60) }; }
      const scoreM1 = order === 0 ? v.score_A : v.score_B;
      const scoreM2 = order === 0 ? v.score_B : v.score_A;
      rows.push({ judge, m1, m2, order, scoreM1, scoreM2, winner: v.winner ?? null, reason: (v.reason || '').slice(0, 160) });
      console.log([judge.padEnd(18), (m1 + ' vs ' + m2).padEnd(46), 'o' + order, 'm1=' + scoreM1, 'm2=' + scoreM2, v.winner].join(' | '));
      fs.writeFileSync('results_selfpref.json', JSON.stringify(rows, null, 2));
    }
  }
}
console.log('saved', rows.length);
