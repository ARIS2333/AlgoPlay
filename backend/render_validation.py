"""Execute the same isolated renderer shell used by React in a disposable browser."""
import json
import os
from pathlib import Path
import subprocess
import sys
from js_runtime import RuntimeFailure

SHELL=Path(__file__).with_name('renderer_shell.html')

def validate_renderer(code,traces):
    env={k:v for k,v in os.environ.items() if k in ('PATH','HOME','LANG','SYSTEMROOT','PLAYWRIGHT_BROWSERS_PATH')}
    try:
        result=subprocess.run([sys.executable,__file__,'--worker'],input=json.dumps({'code':code,'traces':traces}),capture_output=True,text=True,timeout=45,env=env)
    except subprocess.TimeoutExpired:
        raise RuntimeFailure('Rendering timed out. Remove loops or expensive drawing operations.') from None
    try:report=json.loads(result.stdout)
    except ValueError:raise RuntimeFailure('Browser validation unavailable. Install Playwright Chromium.') from None
    if report.get('error'):raise RuntimeFailure(report['error'])
    return report

def worker(request):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={'width':1000,'height':700})
        page.route('**/*',lambda route:route.abort())
        page.set_content('<iframe sandbox="allow-scripts" style="width:100%;height:650px;border:0"></iframe>')
        page.evaluate('''() => {window.reply=null;window.addEventListener('message',e=>{if(e.source===document.querySelector('iframe').contentWindow)window.reply=e.data;});}''')
        doc=SHELL.read_text().replace('/*__RENDERER__*/',request['code'])
        page.locator('iframe').evaluate('(el,doc)=>el.srcdoc=doc',doc)
        page.wait_for_function("window.reply?.type==='structura-ready'",timeout=5000)
        count=0
        for trace_index,trace in enumerate(request['traces']):
            # Every frame, plus the first frame again to catch renderer state leakage.
            for index,frame in enumerate(trace['frames']+[trace['frames'][0]]):
                payload={'type':'structura-state','state':frame['state'],'visible':frame.get('visible',[]),'step':count}
                page.evaluate("data=>{window.reply=null;document.querySelector('iframe').contentWindow.postMessage(data,'*');}",payload)
                page.wait_for_function("window.reply?.type==='structura-rendered'||window.reply?.type==='structura-render-error'",timeout=2000)
                reply=page.evaluate('window.reply')
                if reply['type']=='structura-render-error':
                    raise ValueError(f"Trace {trace_index}, frame {index}: {reply['error']}. State: "+json.dumps(frame['state'])[:2000])
                count+=1
            page.set_viewport_size({'width':390,'height':700})
        browser.close()
        return {'rendered_frames':count}

if __name__=='__main__':
    try:result=worker(json.load(sys.stdin))
    except Exception as exc:result={'error':str(exc)[:3000]}
    print(json.dumps(result))
