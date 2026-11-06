const matrixKeys = new Set(['edges', 'matrix', 'grid']);
export const isMatrix = (sample, key) => Array.isArray(sample) && (Array.isArray(sample[0]) || (!sample.length && matrixKeys.has(key)));
const formatToken = v => typeof v === 'string' && /[,\n"]/.test(v) ? JSON.stringify(v) : String(v);
export function makeDraft(sample, key='') {
  if (sample === null) return 'null';
  if (Array.isArray(sample)) {
    if (isMatrix(sample,key)) return sample.map(row=>row.map(formatToken).join(', ')).join('\n');
    if (sample.some(v=>v!==null && typeof v==='object')) return sample.map(v=>makeDraft(v));
    return sample.map(formatToken).join(', ');
  }
  if (typeof sample==='object') return Object.fromEntries(Object.entries(sample).map(([k,v])=>[k,makeDraft(v,k)]));
  if (typeof sample==='boolean') return sample;
  return String(sample);
}
function tokens(text) {
  const parts=[];let quoted=false,escaped=false,start=0;
  for(let i=0;i<text.length;i++) {
    const c=text[i];
    if(escaped){escaped=false;continue;}
    if(c==='\\'&&quoted){escaped=true;continue;}
    if(c==='"')quoted=!quoted;
    if(!quoted&&(c===','||c==='\n')){parts.push(text.slice(start,i).trim());start=i+1;}
  }
  if(quoted)throw Error('Close the quotation marks around the text value.');
  parts.push(text.slice(start).trim());
  if(parts.some(p=>!p))throw Error('Enter a value between each comma.');
  return parts;
}
function number(text,integer) {
  if(!/^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(text.trim()))throw Error('Enter a valid number.');
  const n=Number(text);
  if(!Number.isFinite(n)||(integer&&!Number.isSafeInteger(n)))throw Error(integer?'Enter a whole number within the supported range.':'Enter a finite number.');
  return n;
}
function list(text, sample, key) {
  if(!text.trim())return [];
  const reference=sample.find(v=>v!==null);
  const numeric=typeof reference==='number'||(reference===undefined&&['values','nums','tree','root','array','numbers','edges','matrix','grid'].includes(key));
  return tokens(text).map(token=>{
    if(token==='null'&&(sample.includes(null)||['tree','root'].includes(key)))return null;
    if(numeric)return number(token,reference===undefined||sample.filter(v=>v!==null).every(Number.isInteger));
    if(typeof reference==='boolean') {
      if(!['true','false'].includes(token))throw Error('Use true or false for each value.');
      return token==='true';
    }
    if(token.startsWith('"')){try{const value=JSON.parse(token);if(typeof value==='string')return value;}catch{}throw Error('Check the quoted text value.');}
    return token;
  });
}
export function parseDraft(sample, draft, key='') {
  try {
    if(sample===null){if(draft.trim()==='null')return null;return number(draft,true);}
    if(Array.isArray(sample)) {
      if(isMatrix(sample,key)) {
        if(!draft.trim())return [];
        const rows=draft.split('\n').filter(row=>row.trim()).map(row=>list(row,sample[0]||[],key));
        if(key==='edges'&&rows.some(row=>row.length!==(sample[0]?.length||2)))throw Error(`Each edge needs ${sample[0]?.length||2} values, matching the sample format.`);
        return rows;
      }
      if(sample.some(v=>v!==null&&typeof v==='object'))return draft.map((v,i)=>parseDraft(sample[i]||sample[0],v));
      return list(draft,sample,key);
    }
    if(typeof sample==='object')return Object.fromEntries(Object.entries(sample).map(([k,v])=>[k,parseDraft(v,draft[k],k)]));
    if(typeof sample==='number')return number(draft,Number.isInteger(sample));
    if(typeof sample==='boolean')return draft;
    return draft;
  } catch(e) {if(!e.field)e.field=key;throw e;}
}
export const fieldLabel = key => key.replace(/_/g,' ').replace(/([a-z])([A-Z])/g,'$1 $2').replace(/^./,c=>c.toUpperCase());
