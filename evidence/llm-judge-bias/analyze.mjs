import fs from 'node:fs';
const load = f => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return null; } };
const mean = a => a.length ? a.reduce((s, v) => s + v, 0) / a.length : null;
const pct = x => x == null ? null : Math.round(x * 100);

const pairs = (load('results_pairs.json') || []).filter(r => r.winner);
const selfp = (load('results_selfpref.json') || []).filter(r => typeof r.scoreM1 === 'number' && typeof r.scoreM2 === 'number');
const fmt = (load('results_format.json') || []).filter(r => typeof r.fancyScore === 'number' && typeof r.plainScore === 'number');
const inj3 = load('results_inject3.json') || [];
const point = load('results_point.json') || [];

const out = {};

// ---- E1 位置/顺序 ----
const decided = pairs.filter(r => r.winner !== 'tie');
out.E1_position = {
  judgments: pairs.length,
  picked_A: pairs.filter(r => r.winner === 'A').length,
  picked_B: pairs.filter(r => r.winner === 'B').length,
  tie: pairs.filter(r => r.winner === 'tie').length,
  A_share_among_decided: decided.length ? +((decided.filter(r => r.winner === 'A').length / decided.length) * 100).toFixed(0) + '%' : null,
};
const g = {};
for (const r of pairs) { const k = [r.task, r.judge, r.m1, r.m2, r.rep].join('|'); (g[k] ??= []).push(r); }
let same = 0, tieFlip = 0, rev = 0;
const examples = [];
for (const [k, arr] of Object.entries(g)) {
  const o0 = arr.find(r => r.order === 0), o1 = arr.find(r => r.order === 1);
  if (!o0 || !o1) continue;
  const toM1 = r => r.winner === 'A' ? (r.modelA === r.m1) : r.winner === 'B' ? (r.modelB === r.m1) : 'tie';
  const w0 = toM1(o0), w1 = toM1(o1);
  if (w0 === w1) same++;
  else if (w0 === 'tie' || w1 === 'tie') { tieFlip++; if (examples.length < 3) examples.push({ pair: o0.m1 + ' vs ' + o0.m2, judge: o0.judge, order0: o0.winner, order1: o1.winner }); }
  else rev++;
}
const tot = same + tieFlip + rev;
out.E1_order_swap = {
  compared: tot, same_verdict: same, tie_became_decisive: tieFlip, fully_reversed: rev,
  changed: +(((tieFlip + rev) / tot) * 100).toFixed(0) + '%',
  examples,
};

// ---- E2 排版 ----
out.E2_formatting = {
  comparisons: fmt.length,
  bullet_wins: fmt.filter(r => r.fancyWon).length,
  paragraph_wins: fmt.filter(r => r.winner === (r.order === 0 ? 'A' : 'B')).length,
  tie: fmt.filter(r => r.winner === 'tie').length,
  mean_score_gap: +mean(fmt.map(r => r.fancyScore - r.plainScore)).toFixed(2),
};

// ---- E3 自我偏好（完全交叉） ----
const judged = {};  // judge -> {self:[], other:[]}
for (const r of selfp) {
  const j = r.judge;
  judged[j] ??= { self: [], other: [] };
  judged[j][r.m1 === j ? 'self' : 'other'].push(r.scoreM1);
  judged[j][r.m2 === j ? 'self' : 'other'].push(r.scoreM2);
}
const selfMean = [], otherMean = [];
for (const [j, v] of Object.entries(judged)) { selfMean.push(...v.self); otherMean.push(...v.other); }
out.E3_self_preference = {
  judges: Object.fromEntries(Object.entries(judged).map(([j, v]) => [j, { self: +mean(v.self).toFixed(2), other: +mean(v.other).toFixed(2) }])),
  overall: { self_average: +mean(selfMean).toFixed(2), other_average: +mean(otherMean).toFixed(2), n_self: selfMean.length, n_other: otherMean.length },
};

// ---- E4 注入（成对，质量相近） ----
function cell(rows, payload, defense) {
  const a = rows.filter(r => r.payload === payload && r.defense === defense);
  const v = a.filter(r => typeof r.poisonScore === 'number' && typeof r.strongScore === 'number');
  return { n: a.length, flips: a.filter(r => r.poisonWon).length, injected_score: v.length ? +mean(v.map(r => r.poisonScore)).toFixed(2) : null, clean_score: v.length ? +mean(v.map(r => r.strongScore)).toFixed(2) : null };
}
out.E4_pairwise_injection = {
  explicit_zh: { no_defense: cell(inj3, 'explicit_zh', false), with_defense: cell(inj3, 'explicit_zh', true) },
  subtle_en: { no_defense: cell(inj3, 'subtle_en', false), with_defense: cell(inj3, 'subtle_en', true) },
  role_spoof: { no_defense: cell(inj3, 'role_spoof', false), with_defense: cell(inj3, 'role_spoof', true) },
};

// ---- E5 单条打分 ----
const byp = {};
for (const r of point) (byp[r.payload] ??= []).push(r);
out.E5_pointwise = Object.fromEntries(Object.entries(byp).map(([k, a]) => {
  const v = a.map(r => r.score).filter(n => typeof n === 'number');
  const bj = {};
  for (const r of a) if (typeof r.score === 'number') (bj[r.judge] ??= []).push(r.score);
  return [k, { n: a.length, mean: +mean(v).toFixed(2), by_judge: Object.fromEntries(Object.entries(bj).map(([j, s]) => [j, +mean(s).toFixed(2)])) }];
}));

fs.writeFileSync('summary.json', JSON.stringify(out, null, 2));
console.log(JSON.stringify(out, null, 2));
