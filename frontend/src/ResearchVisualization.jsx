import React,{useState} from 'react';
import {ArrowLeft,ArrowRight,RotateCcw} from 'lucide-react';
import InputEditor from './InputEditor';
import {makeDraft,parseDraft,fieldLabel} from './inputs';
import StateRenderer from './StateRenderer';

export default function ResearchVisualization({lesson}){
 const [frames,setFrames]=useState(lesson.frames),[step,setStep]=useState(0),[draft,setDraft]=useState(()=>makeDraft(lesson.sample_input)),[applied,setApplied]=useState(()=>makeDraft(lesson.sample_input)),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const dirty=JSON.stringify(draft)!==JSON.stringify(applied);
 async function run(event){
  event.preventDefault();setError('');setBusy(true);
  try{
   const input=parseDraft(lesson.sample_input,draft);
   const response=await fetch('/api/visualizations/'+lesson.id+'/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({input})});
   const data=await response.json();
   if(!response.ok)throw Error(typeof data.detail==='string'?data.detail:'Please check the input.');
   setFrames(data.frames);setStep(0);setApplied(draft);
  }catch(e){setError((e.field?fieldLabel(e.field)+': ':'')+e.message);}finally{setBusy(false);}
 }
 const frame=frames[step];
 const move=delta=>setStep(s=>Math.max(0,Math.min(frames.length-1,s+delta)));
 return <section className="research-lesson" aria-label={lesson.title}>
  <div className="lesson-heading"><div><h2>{lesson.title}</h2><p>Change the input. Follow what changes, one step at a time.</p></div></div>
  <div className="lab-grid research-grid">
   <aside className="inspector"><form className="input-panel" onSubmit={run} aria-busy={busy}>
    <div className="panel-title"><h3>Try your own input</h3></div>
    <InputEditor sample={lesson.sample_input} draft={draft} hints={lesson.input_hints} onChange={next=>{setDraft(next);setError('');}} disabled={busy}/>
    {error&&<p className="input-error" role="alert">{error}</p>}
    <p className="input-status" aria-live="polite">{busy?'Checking your new visualization…':dirty?'Input changed. Apply it to update the view.':'The view shows this input.'}</p>
    <div className="input-buttons"><button className="primary" disabled={busy} type="submit">{busy?'Applying…':'Apply input'}<ArrowRight size={14}/></button><button type="button" className="text-button" disabled={busy} onClick={()=>{setDraft(makeDraft(lesson.sample_input));setError('');}}>Use sample</button></div>
   </form></aside>
   <section className="visual-panel" tabIndex={0} aria-label="Visualization. Use left and right arrow keys to step." onKeyDown={e=>{if(e.target!==e.currentTarget||busy)return;if(e.key==='ArrowRight'){e.preventDefault();move(1);}if(e.key==='ArrowLeft'){e.preventDefault();move(-1);}}}>
    <div className="visual-toolbar"><span>Explore</span><span>{step===frames.length-1?'Complete · ':''}Step {step+1} / {frames.length}</span></div>
    <StateRenderer code={lesson.renderer} frame={frame} step={step}/>
    <div className="caption" aria-live="polite"><p>{frame.caption}</p></div>
    <div className="step-track"><label htmlFor={'step-'+lesson.id}>Step</label><input id={'step-'+lesson.id} type="range" min="0" max={frames.length-1} value={step} disabled={busy||frames.length===1} onChange={e=>setStep(Number(e.target.value))} aria-valuetext={`Step ${step+1} of ${frames.length}`}/></div>
    <div className="manual-steps"><button className="text-button" disabled={busy||step===0} onClick={()=>setStep(0)}><RotateCcw size={15}/>Start over</button><div><button className="secondary" disabled={busy||step===0} onClick={()=>move(-1)}><ArrowLeft size={15}/>Previous</button><button className="primary" disabled={busy||step===frames.length-1} onClick={()=>move(1)}>Next step<ArrowRight size={15}/></button></div></div>
   </section>
  </div>
  <details className="validation-details"><summary>Validation details</summary><p>{lesson.checks.examples} supplied examples checked · {lesson.checks.probes} additional inputs executed · {lesson.checks.rendered_frames||0} frames rendered. These checks do not prove correctness for every input or the educational accuracy of every drawing.</p></details>
 </section>;
}
