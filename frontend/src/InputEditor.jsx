import React from 'react';
import {isMatrix,fieldLabel} from './inputs';

function Field({sample,value,onChange,name,path,hints={}}) {
 const id='input-'+path.join('-');
 if(sample!==null&&typeof sample==='object'&&!Array.isArray(sample))return <fieldset className="input-group"><legend>{fieldLabel(name)}</legend>{Object.entries(sample).map(([key,child])=><Field hints={hints} key={key} name={key} path={[...path,key]} sample={child} value={value[key]} onChange={next=>onChange({...value,[key]:next})}/>)}</fieldset>;
 if(Array.isArray(sample)&&sample.some(v=>v!==null&&typeof v==='object')&&!isMatrix(sample,name))return <fieldset className="input-group"><legend>{fieldLabel(name)}</legend>{value.map((v,i)=><Field hints={hints} key={i} sample={sample[i]||sample[0]} value={v} name={'Item '+(i+1)} path={[...path,i]} onChange={next=>onChange(value.map((old,j)=>j===i?next:old))}/>)}</fieldset>;
 const matrix=isMatrix(sample,name);
 const array=Array.isArray(sample);
 const hint=hints[name] || (matrix?(name==='edges'?'One edge per line: 0, 1':'One row per line; separate values with commas.'):(array?(['tree','root'].includes(name)?'Level order, separated by commas. Use null for missing nodes.':'Separate values with commas. Leave blank for an empty list.'):null));
 return <div className="input-field"><label htmlFor={id}>{fieldLabel(name)}</label>{typeof sample==='boolean'?<select id={id} value={String(value)} onChange={e=>onChange(e.target.value==='true')}><option value="true">True</option><option value="false">False</option></select>:matrix?<textarea id={id} className="matrix-input" rows={Math.min(7,Math.max(3,String(value).split('\n').length))} value={value} onChange={e=>onChange(e.target.value)} spellCheck="false" aria-describedby={hint?id+'-hint':undefined}/>:<input id={id} type="text" inputMode={typeof sample==='number'?(Number.isInteger(sample)?'numeric':'decimal'):undefined} value={value} onChange={e=>onChange(e.target.value)} autoComplete="off" spellCheck="false" aria-describedby={hint?id+'-hint':undefined}/>} {hint&&<small id={id+'-hint'}>{hint}</small>}</div>;
}
export default function InputEditor({sample,draft,onChange,disabled,hints={}}) {
 return <fieldset className="input-fields" disabled={disabled}>{Object.entries(sample).map(([key,v])=><Field hints={hints} key={key} sample={v} name={key} path={[key]} value={draft[key]} onChange={value=>onChange({...draft,[key]:value})}/>)}</fieldset>;
}
