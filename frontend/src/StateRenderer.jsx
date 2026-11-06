import React,{useEffect,useMemo,useRef,useState} from 'react';
import shell from '../../backend/renderer_shell.html?raw';
export function rendererDocument(code){return shell.replace('/*__RENDERER__*/',()=>code);}
export default function StateRenderer({code,frame,step}){
 const ref=useRef();const [status,setStatus]=useState('loading');
 const doc=useMemo(()=>rendererDocument(code),[code]);
 const latest=useRef({frame,step});latest.current={frame,step};
 const send=()=>{const {frame,step}=latest.current;ref.current?.contentWindow?.postMessage({type:'structura-state',state:frame.state,visible:frame.visible,step},'*');};
 useEffect(()=>{
  const receive=e=>{
   if(e.source!==ref.current?.contentWindow)return;
   if(e.data?.type==='structura-ready')send();
   if(e.data?.step!==latest.current.step)return;
   if(e.data?.type==='structura-rendered')setStatus('ready');
   if(e.data?.type==='structura-render-error')setStatus('failed');
  };
  window.addEventListener('message',receive);
  return()=>window.removeEventListener('message',receive);
 },[code]);
 useEffect(()=>{setStatus('loading');send();const timer=setTimeout(()=>setStatus(s=>s==='loading'?'failed':s),5000);return()=>clearTimeout(timer);},[frame,step,code]);
 return <div className="renderer-wrap" aria-busy={status==='loading'}><iframe ref={ref} className="state-render-frame" title="Algorithm state visualization" sandbox="allow-scripts" referrerPolicy="no-referrer" onLoad={send} srcDoc={doc}/>{status==='failed'&&<div className="render-notice" role="alert">This step could not be displayed. Try another step or regenerate the visualization.</div>}</div>;
}
