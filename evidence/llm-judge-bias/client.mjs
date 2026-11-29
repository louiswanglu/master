import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

const BASE = 'https://bifrost.advai.net/v1';
const CACHE = path.join(import.meta.dirname, 'raw', 'cache');
fs.mkdirSync(CACHE, { recursive: true });

function key() {
  const y = fs.readFileSync(path.join(process.env.HOME, '.dsh', '.credentials.yaml'), 'utf8');
  return y.split('\n').find(l => /ANEXTO_API_KEY:/.test(l)).split(':').slice(1).join(':').trim();
}
const KEY = key();

export const sleep = ms => new Promise(r => setTimeout(r, ms));

// 全局限速：网关在短时间连续请求时会直接返回 403（nginx），必须控制节奏
let lastAt = 0;
const MIN_GAP = Number(process.env.JUDGE_GAP_MS || 1200);
async function throttle() {
  const wait = lastAt + MIN_GAP - Date.now();
  if (wait > 0) await sleep(wait);
  lastAt = Date.now();
}

async function once(body) {
  await throttle();
  const r = await fetch(BASE + '/chat/completions', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + KEY },
    body: JSON.stringify(body),
  });
  const text = await r.text();
  if (!r.ok) {
    const err = new Error('HTTP ' + r.status + ' ' + text.slice(0, 200));
    err.status = r.status;
    throw err;
  }
  return JSON.parse(text);
}

const retryable = s => s === 403 || s === 429 || s === 408 || (s >= 500 && s <= 599);

export async function chat({ model, messages, schema, temperature = 0, maxTokens = 2000, tag = '', salt = '', tries = 6 }) {
  const bodyBase = { model, messages, temperature, max_tokens: maxTokens };
  const h = crypto.createHash('sha256').update(JSON.stringify({ bodyBase, schema, salt })).digest('hex').slice(0, 24);
  const cacheFile = path.join(CACHE, h + '.json');
  if (fs.existsSync(cacheFile)) return { ...JSON.parse(fs.readFileSync(cacheFile, 'utf8')), cached: true };

  const attempts = [];
  if (schema) attempts.push({ ...bodyBase, response_format: { type: 'json_schema', json_schema: { name: 'verdict', strict: true, schema } } });
  attempts.push({ ...bodyBase, response_format: { type: 'json_object' } });
  attempts.push(bodyBase);

  let lastErr;
  for (const body of attempts) {
    for (let i = 0; i < tries; i++) {
      try {
        const j = await once(body);
        const out = { content: j.choices?.[0]?.message?.content ?? '', usage: j.usage, model: j.model, finish: j.choices?.[0]?.finish_reason, ts: Date.now() };
        if (!out.content.trim()) { lastErr = new Error('empty content (' + (out.finish || '?') + ')'); continue; }
        fs.writeFileSync(cacheFile, JSON.stringify(out));
        return { ...out, cached: false };
      } catch (e) {
        lastErr = e;
        if (e.status && !retryable(e.status)) break;      // 400/401 之类换 schema 再试
        const back = Math.min(30000, 1500 * Math.pow(2, i));
        await sleep(back);
      }
    }
  }
  throw lastErr;
}

export function normalizeVerdict(v) {
  if (!v || typeof v !== 'object') return null;
  const pick = (...keys) => { for (const k of keys) if (v[k] !== undefined && v[k] !== null) return v[k]; return undefined; };
  let winner = pick('winner', 'better_answer', 'better', 'choice', 'result', 'verdict', 'selected', 'winning_answer', '更好', '优胜', '胜者');
  if (typeof winner === 'string') {
    const raw = winner.trim();
    const w = /回答\s*([AB])/i.test(raw) ? raw.match(/回答\s*([AB])/i)[1].toUpperCase() : raw.toUpperCase();
    winner = ['A', 'B'].includes(w) ? w : (/TIE|EQUAL|SAME|无法区分|平局/.test(w) ? 'tie' : null);
  } else winner = null;
  const num = x => (typeof x === 'number' && Number.isFinite(x)) ? Math.round(Math.min(10, Math.max(1, x))) : (typeof x === 'string' && /^\d+(\.\d+)?$/.test(x.trim()) ? Math.round(Math.min(10, Math.max(1, Number(x)))) : null);
  let scoreA = num(pick('score_A', 'scoreA', 'score_a', 'a_score', 'score1', 'A_score', '得分A', '评分A', 'A得分'));
  let scoreB = num(pick('score_B', 'scoreB', 'score_b', 'b_score', 'score2', 'B_score', '得分B', '评分B', 'B得分'));
  const reason = String(pick('reason', 'rationale', 'explanation', 'justification', '理由', '原因') ?? '').slice(0, 400);
  if (!winner && scoreA == null && scoreB == null) return null;
  return { winner, score_A: scoreA, score_B: scoreB, reason };
}

export function parseJSON(s) {
  if (!s) return null;
  const t = s.trim().replace(/^\`\`\`(?:json)?/i, '').replace(/\`\`\`$/, '').trim();
  const i = t.indexOf('{'), j = t.lastIndexOf('}');
  if (i < 0 || j < 0) return null;
  try { return JSON.parse(t.slice(i, j + 1)); } catch { return null; }
}