import React, {useEffect,useState} from 'react';
import {createRoot} from 'react-dom/client';
import {ArrowRight,ArrowLeft,RotateCcw,Layers,Braces,Sparkles,BookOpen,FlaskConical,AlertCircle} from 'lucide-react';
import './style.css';
import InputEditor from './InputEditor';
import HtmlVisualization from './HtmlVisualization';
import ResearchVisualization from './ResearchVisualization';
import {makeDraft,parseDraft,fieldLabel} from './inputs';

async function api(path,body){const r=await fetch('/api'+path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});const d=await r.json();if(!r.ok)throw Error(typeof d.detail==='string'?d.detail:'Please check the problem or input format.');return d;}
const pretty=v=>typeof v==='string'?v:JSON.stringify(v);
function Structure({view,state,focus=[]}){
 const value=state[view.variable];
 if(value===undefined)return <p className="muted">Waiting for this structure…</p>;
 if(view.kind==='links'&&Array.isArray(value)){
  const width=Math.max(340,value.length*85+45);
  return <svg className="link-diagram" viewBox={`0 0 ${width} 150`} role="img" aria-label="Linked node pointers"><defs><marker id={'link-'+view.variable} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M 0 0 L 10 5 L 0 10 z" fill="#a68bce"/></marker></defs>{value.map((next,i)=>{const x=35+i*85;const tx=35+next*85;return <g key={i}>{next!==-1&&next>=0&&next<value.length?<path d={next>i?`M ${x+21} 61 Q ${(x+tx)/2} 30 ${tx-23} 61`:`M ${x-21} 79 Q ${(x+tx)/2} 115 ${tx+23} 79`} fill="none" stroke="#a68bce" strokeWidth="1.8" markerEnd={'url(#link-'+view.variable+')'}/>:<text x={x} y="120" textAnchor="middle" fill="#b0a4c0" fontSize="10">↓ null</text>}<rect x={x-23} y="47" width="46" height="46" rx="9" fill={state.current===i?'#eee8fc':'#fff'} stroke={state.current===i?'#a18ad8':'#c8d2df'} strokeWidth="1.5"/><text x={x} y="75" textAnchor="middle" fill="#6c5d83" fontSize="14">#{i}</text>{state.current===i&&<text x={x} y="25" textAnchor="middle" fill="#9175bd" fontSize="9">current</text>}{state.previous===i&&<text x={x} y="142" textAnchor="middle" fill="#9175bd" fontSize="9">previous</text>}</g>;})}{value.length===0&&<text x="170" y="75" textAnchor="middle" fill="#a4adba" fontSize="12">∅ Empty chain</text>}</svg>;
 }
 if(['graph','tree'].includes(view.kind)&&value&&typeof value==='object'&&!Array.isArray(value)){
  const keys=[...new Set([...Object.keys(value),...Object.values(value).flat().map(String)])];
  const pos=Object.fromEntries(keys.map((k,i)=>[k,[240+160*Math.cos(i*2*Math.PI/keys.length-Math.PI/2),140+100*Math.sin(i*2*Math.PI/keys.length-Math.PI/2)]]));
  return <svg className="graph" viewBox="0 0 480 280" role="img" aria-label={view.label}><defs><marker id={'arrow-'+view.variable} viewBox="0 0 10 10" refX="25" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#a6b1c0"/></marker></defs>{Object.entries(value).flatMap(([a,bs])=>Array.isArray(bs)?bs.map((b,i)=>pos[b]&&<line key={a+i} x1={pos[a][0]} y1={pos[a][1]} x2={pos[b][0]} y2={pos[b][1]} stroke="#b8c3d1" strokeWidth="2" markerEnd={'url(#arrow-'+view.variable+')'}/>):[])}{keys.map(k=><g key={k}><circle cx={pos[k][0]} cy={pos[k][1]} r="23" fill={state.current===k?'#dcd6fb':'#fff'} stroke={state.current===k?'#8b73de':'#becbd9'} strokeWidth="2"/><text x={pos[k][0]} y={pos[k][1]+5} textAnchor="middle" fill="#354358">{k}</text></g>)}</svg>;
 }
 if(Array.isArray(value)||typeof value==='string'){
  const a=typeof value==='string'?[...value]:value;
  return <div className={'cells '+(view.kind==='stack'?'stack':'')}>{a.length===0?<span className="empty-structure">∅ &nbsp; Empty {view.kind}</span>:a.map((v,i)=><React.Fragment key={i}><div className={'cell '+(focus.includes(i)?'active':'')}><span className="cell-value">{pretty(v)}</span><span className="index">{i}</span>{view.kind==='links'&&<span className="pointer">→ {v===-1?'null':'#'+v}</span>}</div>{view.kind==='array'&&view.variable==='nodes'&&i<a.length-1&&<span className="node-gap">·</span>}</React.Fragment>)}</div>;
 }
 return <div className="table-data">{value&&typeof value==='object'?Object.entries(value).map(([k,v])=><div key={k}><strong>{k}</strong><span>{pretty(v)}</span></div>):pretty(value)}</div>;
}
function App(){
 const [editing,setEditing]=useState(true);
 const [examples,setExamples]=useState([]),[selectedExample,setSelectedExample]=useState(null),[lesson,setLesson]=useState(null),[problem,setProblem]=useState(''),[input,setInput]=useState({}),[frames,setFrames]=useState([]),[step,setStep]=useState(0),[busy,setBusy]=useState(false),[error,setError]=useState(''),[inputError,setInputError]=useState(''),[tab,setTab]=useState('explore');
 useEffect(()=>{api('/examples').then(setExamples).catch(e=>setError(e.message));},[]);
 async function generate(){
  setBusy(true);setError('');
  try{const l=await api('/visualizations',{problem});setLesson(l);setEditing(false);setFrames([]);setStep(0);setInputError('');}
  catch(e){setError(e.message);}finally{setBusy(false);}
 }
 async function run(event){
  event?.preventDefault();
  setBusy(true);setError('');setInputError('');
  try{const data=parseDraft(lesson.sample_input,input);const r=await api('/lessons/'+lesson.id+'/run',{input:data});setFrames(r.frames);setStep(0);}
  catch(e){setInputError(e.field?fieldLabel(e.field)+': '+e.message:e.message);}finally{setBusy(false);}
 }
 function useExample(example){setEditing(true);setProblem(example.problem);setLesson(null);setFrames([]);setStep(0);setError('');setTab('explore');}
 const move=n=>setStep(Math.max(0,Math.min(frames.length-1,n)));
 const frame=frames[step];
 return <div className="app-shell"><aside className="sidebar"><a className="brand" href="/" aria-label="Structura home"><span className="brand-icon"><Layers size={21}/></span>structura<span className="brand-dot">.</span></a><button aria-label="Visualization lab" className={'nav-item '+(tab==='explore'?'selected':'')} onClick={()=>setTab('explore')}><FlaskConical size={18}/><span>Visualization lab</span></button><button aria-label="Example library" className={'nav-item '+(tab==='library'?'selected':'')} onClick={()=>setTab('library')}><BookOpen size={18}/><span>Example library</span></button></aside>
 <main><header><div className="breadcrumb">Structura <span>/</span> <b>{tab==='explore'?'Visualization lab':'Example library'}</b></div></header><div className="page"><div className="page-intro"><div><h1>{tab==='explore'?'Visualization lab':'Example library'}</h1><p>{tab==='explore'?'Enter a problem, then explore it one step at a time.':'Choose a problem to bring into the lab.'}</p></div></div>
 {error&&<div className="error" role="alert"><AlertCircle size={18}/>{error}<button onClick={()=>setError('')} aria-label="Dismiss error">×</button></div>}
 {tab==='library'?<>
 {selectedExample?<section className="problem-detail"><button className="text-button back-button" onClick={()=>setSelectedExample(null)}><ArrowLeft size={15}/>All examples</button><div className="tags"><span className="tag">{selectedExample.topic}</span><span className={'difficulty '+selectedExample.difficulty.toLowerCase()}>{selectedExample.difficulty}</span></div><h2>{selectedExample.title}</h2><p>{selectedExample.statement}</p><p>{selectedExample.input_format}</p>{selectedExample.cases.map((c,i)=><div className="problem-case" key={i}><h3>Example {i+1}</h3><pre><b>Input:</b> {JSON.stringify(c.input)}{'\n'}<b>Output:</b> {JSON.stringify(c.output)}</pre><p>{c.explanation}</p></div>)}<h3>Constraints</h3><ul>{selectedExample.constraints.map(c=><li key={c}>{c}</li>)}</ul><div className="detail-actions"><a href={selectedExample.source_url} target="_blank" rel="noreferrer">Adapted from LeetCode ↗</a><button className="primary" disabled={busy} onClick={()=>useExample(selectedExample)}>Use this problem<ArrowRight size={16}/></button></div></section>:<div className="library-grid">{examples.map(e=><button className="example-card" key={e.id} onClick={()=>setSelectedExample(e)}><div className="tags"><span className="tag">{e.topic}</span><span className={'difficulty '+e.difficulty.toLowerCase()}>{e.difficulty}</span></div><h2>{e.title}</h2><p>{e.statement}</p><span className="example-link">Read problem <ArrowRight size={16}/></span></button>)}</div>}
 </>:<>
 {lesson&&!editing?<div className="problem-summary"><span>Problem: <strong>{lesson.title}</strong></span><button className="secondary" onClick={()=>setEditing(true)}>Edit problem</button></div>:<section className="problem-panel"><div className="panel-heading"><h2>Programming problem</h2></div><textarea disabled={busy} className="problem-text" aria-label="Programming problem" placeholder="Enter your programming problem here…" value={problem} onChange={e=>setProblem(e.target.value)} maxLength={12000}/><div className="problem-actions">{lesson&&<button className="text-button" disabled={busy} onClick={()=>setEditing(false)}>Back to visualization</button>}<button className="primary" disabled={busy||problem.trim().length<20} onClick={generate}><Sparkles size={16}/>{busy?'Building & checking…':'Generate visualization'}<ArrowRight size={16}/></button></div>{busy&&<p className="generation-progress" role="status">Designing the visualization and testing its steps. This may take a minute.</p>}</section>}
 {lesson?.kind==='research'&&<ResearchVisualization key={lesson.id} lesson={lesson}/>}
 {lesson?.kind==='html'&&<HtmlVisualization lesson={lesson}/>}
 {lesson&&frame&&<><div className="section-divider"><h2>Visualization</h2></div><div className="lab-grid"><section className="visual-panel"><div className="visual-header"><div><h2>{lesson.title}</h2><p>{lesson.description}</p></div></div><div className="canvas"><div className="canvas-top"><span>Step {step+1} of {frames.length}</span></div>{lesson.views.map(v=><div className="structure" key={v.variable}><div className="structure-label">{v.label}</div><Structure view={v} state={frame.state} focus={frame.focus}/></div>)}<div className="legend"><span className="legend-dot"/>Active / current</div></div><div className="caption" aria-live="polite"><p>{frame.caption}</p></div><div className="manual-steps"><button className="text-button" disabled={busy||step===0} onClick={()=>move(0)}><RotateCcw size={15}/>Reset</button><div><button className="secondary" aria-label="Previous step" disabled={busy||step===0} onClick={()=>move(step-1)}><ArrowLeft size={15}/>Previous</button><button className="primary" aria-label="Next step" disabled={busy||step===frames.length-1} onClick={()=>move(step+1)}>Next step<ArrowRight size={15}/></button></div></div></section>
 <aside className="inspector"><form className="input-panel" onSubmit={run}><div className="panel-title"><Braces size={17}/><h3>Input</h3></div><InputEditor sample={lesson.sample_input} draft={input} onChange={draft=>{setInput(draft);setInputError('');}} disabled={busy}/>{inputError&&<p className="input-error" role="alert">{inputError}</p>}<div className="input-buttons"><button type="button" className="text-button" disabled={busy} onClick={()=>{setInput(makeDraft(lesson.sample_input));setInputError('');}}>Reset input</button><button type="submit" className="secondary" disabled={busy}>Run input<ArrowRight size={14}/></button></div></form><section className="state-panel"><div className="panel-title"><Layers size={16}/><h3>Variables</h3></div><div className="state-list">{Object.entries(frame.state).filter(([k])=>k!=='input'&&!lesson.views.some(v=>v.variable===k)).map(([k,v])=><div key={k}><span>{k}</span><code>{pretty(v)}</code></div>)}</div></section></aside></div></>}
 </>}
 </div></main></div>;
}
createRoot(document.getElementById('root')).render(<App/>);
