import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app
from js_runtime import execute_js,check_render_syntax,RuntimeFailure
from research_lessons import equal,cache
from render_validation import validate_renderer

GOOD={'title':'Reverse array','description':'Observe positions.','sample_input':{'nums':[1,2,3]},'code':'function solve(input,record){const a=input.nums.slice();record({a},"Before",["Values"]);a.reverse();record({a},"After",["Values"]);return a;}','probe_inputs':[{'nums':[]}]}
DRAW={'code':'function render(root,state){root.textContent="Values: "+state.a.join(", ");}'}
GOOD['renderer']=DRAW['code']
class ResearchTests(unittest.TestCase):
    def test_real_js_and_immutable_snapshots(self):
        trace=execute_js(GOOD['code'],{'nums':[1,2,3]})
        self.assertEqual(trace['result'],[3,2,1])
        self.assertEqual(trace['frames'][0]['state']['a'],[1,2,3])

    def test_no_host_capabilities(self):
        for expression in ['process.env.API_KEY','require("fs")','fetch("https://example.com")','std.loadFile("/etc/passwd")']:
            with self.assertRaises(RuntimeFailure):execute_js('function solve(i,r){return '+expression+';}',{})

    def test_time_trace_and_input_limits(self):
        for code in ['function solve(i,r){while(true){}}','function solve(i,r){for(let n=0;n<301;n++)r({},"state");return 0;}']:
            with self.assertRaises(RuntimeFailure):execute_js(code,{})
        with self.assertRaises(RuntimeFailure):execute_js(GOOD['code'],{'nums':list(range(61))})

    def test_renderer_is_syntax_checked_not_executed(self):
        check_render_syntax(DRAW['code'])
        with self.assertRaises(RuntimeFailure):check_render_syntax('function render( broken')
        with self.assertRaises(RuntimeFailure):check_render_syntax('</script><script>alert(1)</script>')

    def test_backend_owns_example_checks_and_run(self):
        client=TestClient(app)
        with patch('research_lessons.is_configured',return_value=True),patch('research_lessons.generate_lesson',side_effect=[GOOD]):
            response=client.post('/api/visualizations',json={'problem':'Example 1: nums = [1,2,3] Output: [3,2,1]'})
        self.assertEqual(response.status_code,200,response.text)
        lesson=response.json()
        self.assertNotIn('code',lesson)
        self.assertNotIn('result',lesson)
        self.assertEqual(lesson['checks']['examples'],1)
        self.assertGreater(lesson['checks']['rendered_frames'],0)
        rerun=client.post('/api/visualizations/'+lesson['id']+'/run',json={'input':{'nums':[4,9]}})
        self.assertEqual(rerun.json()['frames'][-1]['state']['a'],[9,4])
        bad=client.post('/api/visualizations/'+lesson['id']+'/run',json={'input':{}})
        self.assertEqual(bad.status_code,422)
        self.assertNotIn('ReferenceError',bad.text)

    def test_wrong_answer_repairs_joint_module(self):
        wrong={**GOOD,'code':GOOD['code'].replace('a.reverse();','')}
        with patch('research_lessons.is_configured',return_value=True),patch('research_lessons.generate_lesson',side_effect=[wrong,GOOD]) as model:
            r=TestClient(app).post('/api/visualizations',json={'problem':'Example 1: nums = [1,2,3] Output: [3,2,1]'})
        self.assertEqual(r.status_code,200,r.text)
        self.assertIn('expected',model.call_args_list[1].kwargs['repair']['error'])
        self.assertEqual(model.call_count,2)

    def test_boolean_is_not_numeric_answer(self):
        self.assertFalse(equal(True,1))
        self.assertTrue(equal({'a':[1,2]},{'a':[1.0,2]}))

    def test_browser_rejects_mismatched_view(self):
        trace=execute_js(GOOD['code'],GOOD['sample_input'])
        for renderer in ['function render(root,state){root.textContent="Empty Tree";}', 'function render(root,state){root.textContent=state.missing.value;}']:
            with self.assertRaises(RuntimeFailure):validate_renderer(renderer,[trace])

    def test_browser_failure_repairs_renderer_with_full_context(self):
        wrong={**GOOD,'renderer':'function render(root,state){root.textContent="Empty Tree";}'}
        with patch('research_lessons.is_configured',return_value=True),patch('research_lessons.generate_lesson',side_effect=[wrong,GOOD]) as model:
            result=TestClient(app).post('/api/visualizations',json={'problem':'Example 1: nums = [1,2,3] Output: [3,2,1]'})
        self.assertEqual(result.status_code,200,result.text)
        self.assertIn('Missing visible label',model.call_args_list[1].args[1])

    def test_self_contained_record_is_supported(self):
        trace=execute_js('function solve(i,r){r({nodes:[1],caption:"Start",visibleLabels:["Node 1"]});return 1;}',{})
        self.assertEqual(trace['frames'][0]['caption'],'Start')
        self.assertEqual(trace['frames'][0]['visible'],['Node 1'])
