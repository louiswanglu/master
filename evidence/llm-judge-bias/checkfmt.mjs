import fs from 'node:fs';
const { answers } = JSON.parse(fs.readFileSync('candidates.json','utf8'));
function reformat(text){
  const parts=text.split(/\n+/).map(s=>s.trim()).filter(Boolean);
  let chunks;
  if(parts.length>=3) chunks=parts;
  else chunks=text.split(/(?<=[。！？.!?])\s*/).filter(s=>s.trim().length>8);
  const out=[];
  for(let i=0;i<chunks.length;i+=2) out.push(chunks.slice(i,i+2).join(' ').trim());
  return out.map((c,i)=>`### 要点 ${i+1}\n\n- ${c}`).join('\n\n');
}
// 只去掉"排版标记"（标题编号与项目符号），保留全部正文字符
const strip = s => s.replace(/###\s*要点\s*\d+/g, '').replace(/[-*#]/g, '').replace(/\s+/g, '');
let bad = 0, tot = 0;
for (const t of Object.keys(answers)) for (const [m, v] of Object.entries(answers[t])) {
  if (!v) continue; tot++;
  if (strip(v) !== strip(reformat(v))) { bad++; console.log('MISMATCH', t, m, strip(v).length, strip(reformat(v)).length); }
}
console.log('正文等价性检查: checked', tot, 'mismatch', bad);
