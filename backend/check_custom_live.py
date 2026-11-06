"""Manual integration check against the configured provider (uses API credits)."""
import json
import sys
from pathlib import Path
from main import app
from catalog import EXAMPLES
from research_lessons import generate_research,rerun_research,cache,equal
from js_runtime import execute_js
import research_lessons
original_generate=research_lessons.generate_lesson
def observed_generate(*args,**kwargs):
    repair=kwargs.get("repair")
    if repair: print("Repair:",repair["error"][:2000],flush=True)
    result=original_generate(*args,**kwargs)
    # Keep generated private source out of saved public lesson artifacts.
    return result
research_lessons.generate_lesson=observed_generate

if __name__=='__main__':
    for example in [e for e in EXAMPLES if e['id'] in (sys.argv[1:] or ['tree','graphs','dp'])]:
        print('Generating',example['id'],flush=True)
        lesson=generate_research(example['problem'])
        for case in example['cases']:
            rerun_research(lesson['id'],case['input'])
        if example['id'] in ('tree','trees'):
            data={next(iter(lesson['sample_input'])):[8,3,10,None,6,9,14]}
            assert equal(execute_js(cache[lesson['id']][1],data)['result'],3)
            rerun_research(lesson['id'],data)
        Path('/private/tmp/structura-custom-'+example['id']+'.json').write_text(json.dumps(lesson))
        print('PASS',example['id'],lesson['checks'],flush=True)
