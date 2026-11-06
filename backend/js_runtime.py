"""Local-demo JS runner: separate process, no host bindings, bounded CPU/heap/output."""
import json
import os
from pathlib import Path
import subprocess
import sys

class RuntimeFailure(ValueError):
    pass

def _worker(request):
    import quickjs
    ctx=quickjs.Context()
    ctx.set_memory_limit(32*1024*1024)
    ctx.set_max_stack_size(512*1024)
    ctx.set_time_limit(1.0)
    code=request['code']
    if request.get('syntax'):
        kind=ctx.eval('(function(){\n'+code+'\n;return typeof render;})()')
        if kind!='function':raise ValueError('Define function render(root,state).')
        return {'ok':True}
    # No Python callables, module loader, filesystem, DOM, network, or env exposed.
    ctx.eval('"use strict";\n'+code+'\n;if(typeof solve!=="function") throw Error("Define function solve(input, record).");')
    data=json.dumps(request['input'],allow_nan=False,ensure_ascii=True)
    output=ctx.eval('''(function(){
      const encode=JSON.stringify, decode=JSON.parse;
      const frames=[];let bytes=0;
      function record(state,caption,visible=[]){
        // Accept both explicit arguments and self-contained snapshot objects.
        if(caption===undefined && state && typeof state==='object'){
          caption=state.caption;
          visible=state.visibleLabels || state.visible || [];
        }
        if(frames.length>=300)throw Error('Trace exceeds 300 steps; use smaller input.');
        const text=encode({state,caption,visible});
        if(typeof text!=='string'||text.length>40000)throw Error('A state is too large.');
        bytes+=text.length;if(bytes>1500000)throw Error('Trace is too large.');
        const frame=decode(text);
        if(!frame.state||typeof frame.state!=='object'||typeof frame.caption!=='string')throw Error('record requires an object state and text caption.');
        if(!Array.isArray(frame.visible)||frame.visible.some(x=>typeof x!=='string'))throw Error('visible must be an array of text labels.');
        frames.push(frame);
      }
      const result=solve('''+data+''',record);
      if(result===undefined)throw Error('solve must return the final answer.');
      if(!frames.length)throw Error('No execution states recorded.');
      return encode({frames,result});
    })()''')
    if len(output)>2_000_000:raise ValueError('Output limit exceeded.')
    return json.loads(output)

def _invoke(request):
    # Strip credentials and proxy settings from the child environment.
    env={k:v for k,v in os.environ.items() if k in ('PATH','LANG','LC_ALL','SYSTEMROOT')}
    try:
        result=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--worker'],
            input=json.dumps(request,allow_nan=False),text=True,capture_output=True,
            timeout=3,env=env,cwd='/private/tmp' if sys.platform=='darwin' else '/tmp')
    except subprocess.TimeoutExpired:
        raise RuntimeFailure('Algorithm exceeded the execution time limit.') from None
    if result.returncode or len(result.stdout)>2_100_000:
        raise RuntimeFailure('Algorithm exceeded runtime limits or could not execute.')
    try:payload=json.loads(result.stdout)
    except ValueError:raise RuntimeFailure('Invalid algorithm output.') from None
    if 'error' in payload:raise RuntimeFailure(payload['error'])
    return payload

def execute_js(code,data):
    if len(code)>50000:raise RuntimeFailure('Algorithm source too large.')
    if len(json.dumps(data,allow_nan=False))>8000:raise RuntimeFailure('Use a smaller input (8 KB maximum).')
    def check(value,depth=0):
        if depth>15:raise RuntimeFailure('Input nesting is too deep.')
        if isinstance(value,(list,dict)):
            if len(value)>60:raise RuntimeFailure('For this demo, use at most 60 items per collection.')
            for item in (value.values() if isinstance(value,dict) else value):check(item,depth+1)
    check(data)
    return _invoke({'code':code,'input':data})

def check_render_syntax(code):
    if len(code)>50000 or '</script' in code.lower():raise RuntimeFailure('Invalid renderer source.')
    return _invoke({'code':code,'syntax':True})

if __name__=='__main__':
    try:
        payload=_worker(json.load(sys.stdin))
    except Exception as exc:
        payload={'error':str(exc)[:1800]}
    print(json.dumps(payload,allow_nan=False))
