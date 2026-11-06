import React,{useEffect,useMemo,useRef,useState} from 'react';

export function sandboxDocument(html,cases){
 const data=JSON.stringify(cases).replace(/</g,'\\u003c').replace(/\u2028/g,'\\u2028').replace(/\u2029/g,'\\u2029');
 // Policy precedes ALL generated markup. iframe also has no same-origin privilege.
 const policy="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; font-src 'none'; connect-src 'none'; frame-src 'none'; child-src 'none'; worker-src 'none'; object-src 'none'; media-src 'none'; base-uri 'none'; form-action 'none'";
 return `<!doctype html><html><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="${policy}"><meta name="viewport" content="width=device-width,initial-scale=1"><script>Object.defineProperty(window,'STRUCTURA_CASES',{value:Object.freeze(${data}),writable:false,configurable:false});</script></head><body>${html}</body></html>`;
}
export default function HtmlVisualization({lesson}){
 const ref=useRef();
 const [status,setStatus]=useState(null),[mounted,setMounted]=useState(true);
 const document=useMemo(()=>sandboxDocument(lesson.html,lesson.cases),[lesson]);
 useEffect(()=>{
  setStatus(null);setMounted(true);
  const receive=event=>{
   if(event.source!==ref.current?.contentWindow||event.data?.type!=='structura-check')return;
   const d=event.data;
   if(typeof d.passed==='boolean'&&Number.isInteger(d.count)&&d.count>=0&&d.count===lesson.cases.length)setStatus(d);
  };
  window.addEventListener('message',receive);
  return()=>window.removeEventListener('message',receive);
 },[lesson]);
 return <section className="generated-lesson"><div className="generated-heading"><h2>{lesson.title}</h2><button className="text-button" onClick={()=>setMounted(v=>!v)}>{mounted?'Close visualization':'Reopen visualization'}</button></div><p className="generated-status" role="status">{status?(status.count===0?'No supplied example checks.':status.passed?`Generated page reports ${status.count} example checks passed. Algorithm not independently verified.`:'Example checks failed. Generate again before using this visualization.'):'AI-generated page · algorithm not independently verified.'}</p>{mounted&&<iframe ref={ref} title={lesson.title} className="generated-frame" sandbox="allow-scripts" referrerPolicy="no-referrer" srcDoc={document}/>}</section>;
}
