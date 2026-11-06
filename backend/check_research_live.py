"""Manual paid multi-problem check. Saves artifacts for browser inspection."""
import json
from pathlib import Path
from research_lessons import generate_research,cache,equal
from js_runtime import execute_js
from catalog import EXAMPLES

rotation='''给定整数数组 nums，将数组向右轮转非负整数 k 个位置。
示例1：输入 nums = [1,2,3,4,5,6,7], k = 3；输出 [5,6,7,1,2,3,4]。
示例2：输入 nums = [-1,-100,3,99], k = 2；输出 [3,99,-1,-100]。
输入为 nums 和 k。'''

def main():
    jobs=[('rotation',rotation,[({'nums':[1,2,3],'k':7},[3,1,2]),({'nums':[8],'k':100000},[8]),({'nums':[1,2],'k':0},[1,2])]),
          ('graphs',next(e['problem'] for e in EXAMPLES if e['id']=='graphs'),[({'n':1,'edges':[],'source':0,'destination':0},True),({'n':3,'edges':[],'source':0,'destination':2},False)]),
          ('dp',next(e['problem'] for e in EXAMPLES if e['id']=='dp'),[({'n':6},13),({'n':10},89)])]
    for name,problem,checks in jobs:
        print('Generating',name,flush=True)
        lesson=generate_research(problem)
        code=cache[lesson['id']][1]
        for data,expected in checks:
            actual=execute_js(code,data)['result']
            assert equal(actual,expected),(name,data,actual,expected)
        Path('/private/tmp/structura-research-'+name+'.json').write_text(json.dumps(lesson,ensure_ascii=False))
        print('PASS',name,'supplied:',lesson['checks']['examples'],'extra expected-answer cases:',len(checks),'frames:',len(lesson['frames']),flush=True)

if __name__=='__main__':
    from main import app # Load .env just as the server does.
    main()
