import unittest
from engine import Engine, ExecutionError

class RotationSyntaxTests(unittest.TestCase):
    def test_bounded_buffer_allocation(self):
        e=Engine({});e.state['n']=7
        self.assertEqual(e.expr('[0]*n'),[0]*7)
        self.assertEqual(e.expr('3*[None]'),[None,None,None])
        with self.assertRaises(ExecutionError):e.expr('[0]*1000000000')
        with self.assertRaises(ExecutionError):e.expr("'x'*1000000000")

    def test_conditional_expression_is_lazy(self):
        e=Engine({});e.state['n']=0
        self.assertEqual(e.expr('1 % n if n > 0 else 0'),0)
        self.assertEqual(e.expr('3 if True else missing'),3)

    def test_repeated_containers_are_independent(self):
        result=Engine({}).expr('[[]]*2')
        result[0].append(1)
        self.assertEqual(result,[[1],[]])

    def test_explicit_chinese_and_english_examples(self):
        from problem_checks import explicit_cases
        problem='示例1：输入: nums = [1,2,3], k = 1；输出: [3,1,2]。示例2：nums = [-1,4], k = 0，输出 [-1,4]。'
        cases=explicit_cases(problem)
        self.assertEqual(cases,[{'input':{'nums':[1,2,3],'k':1},'output':[3,1,2]},{'input':{'nums':[-1,4],'k':0},'output':[-1,4]}])
        self.assertEqual(explicit_cases('Example 1: Input: nums = [1], k = 8 Output: [1]')[0]['output'],[1])

    def test_extraction_never_executes_code_or_guesses_answers(self):
        from problem_checks import explicit_cases
        self.assertEqual(explicit_cases('Example 1: nums = __import__("os") Output: [1]'),[])
        self.assertEqual(explicit_cases('Rotate an array right by k.'),[])

    def test_executable_but_wrong_direction_is_rejected(self):
        from main import publish
        lesson={'title':'Rotate','topic':'Array','description':'Rotation',
                'sample_input':{'nums':[1,2,3],'k':1},'views':[{'variable':'arr','label':'Array','kind':'array'}],
                'result':'arr','program':[{'op':'set','target':'arr','value':'[2,3,1]'},{'op':'emit','caption':'Complete.'}]}
        with self.assertRaisesRegex(ExecutionError,'Explicit problem example failed'):
            publish(lesson,'ai',test_cases=[{'input':{'nums':[1,2,3],'k':1},'output':[3,1,2]}])

    def test_actual_qwen_rotation_on_six_cases(self):
        import json
        from pathlib import Path
        from main import Lesson,execute,publish
        lesson=Lesson.model_validate(json.loads((Path(__file__).parent/'fixtures/rotation_generated.json').read_text())).model_dump()
        cases=[([1,2,3,4,5,6,7],3),([-1,-100,3,99],2),([1,2,3],0),([1,2,3],7),([8],100000),([2,2,3],2)]
        for nums,k in cases:
            r=k%len(nums)
            expected=nums[-r:]+nums[:-r] if r else nums[:]
            frames=execute(lesson,{'nums':nums,'k':k})
            self.assertEqual(frames[-1]['state'][lesson['result']],expected)
            self.assertTrue(all(type(i) is int for f in frames for i in f['focus']))
        response=publish(lesson,'ai',test_cases=[{'input':{'nums':cases[0][0],'k':3},'output':[5,6,7,1,2,3,4]}])
        self.assertNotIn('result',response)
        self.assertNotIn('program',response)

    def test_focus_expression_entries_are_resolved(self):
        program=[{'op':'set','target':'i','value':2},{'op':'emit','caption':'Current index','focus':['i','[i+1]']}]
        self.assertEqual(Engine({}).run(program)[0]['focus'],[2,3])
