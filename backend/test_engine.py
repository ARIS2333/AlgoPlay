import unittest
from engine import Engine, ExecutionError
from demos import DEMOS

class EngineTests(unittest.TestCase):
    def test_reversal_preserves_nodes_and_reverses_links(self):
        for values in [[],[1],[1,1,2],[4,3,2,1]]:
            frames=Engine({'values':values}).run(DEMOS['reverse']['program'])
            state=frames[-1]['state']
            cursor=state['previous']; seen=[]
            while cursor!=-1:
                self.assertNotIn(cursor,seen)
                seen.append(cursor);cursor=state['next'][cursor]
            self.assertEqual([state['nodes'][i] for i in seen],values[::-1])
            self.assertEqual(state['nodes'],values)
            if values:self.assertEqual(frames[0]['state']['next'][-1],-1)

    def test_stack(self):
        for text, expected in [('',True),('(()())',True),(')(',False),('(()',False),('())(',False)]:
            result=Engine({'text':text}).run(DEMOS['stack']['program'])[-1]['state']
            self.assertEqual(result['balanced'],expected)

    def test_bfs_cycles_and_disconnected_nodes(self):
        data={'graph':{'A':['B','C'],'B':['A','C'],'C':['C'],'X':[]},'start':'A'}
        frames=Engine(data).run(DEMOS['bfs']['program'])
        self.assertEqual(frames[-1]['state']['visited'],['A','B','C'])
        self.assertEqual(frames[-1]['state']['queue'],[])
        self.assertEqual(frames[0]['state']['queue'],['A'])

    def test_json_literals_are_safe_and_copied(self):
        value=[1,{'x':2}]
        result=Engine({}).expr(value)
        result[1]['x']=3
        self.assertEqual(value,[1,{'x':2}])
        self.assertEqual(Engine({}).expr(4),4)

    def test_blocks_python_execution(self):
        for source in ["__import__('os')", "input.__class__", "[x for x in input]", "'x' * 999999999"]:
            with self.assertRaises(ExecutionError): Engine({}).expr(source)

    def test_infinite_loop_bounded(self):
        with self.assertRaises(ExecutionError): Engine({}).run([{'op':'while','test':'True','body':[]}])

    def test_malformed_input_fails(self):
        with self.assertRaises(ExecutionError):Engine({}).run(DEMOS['reverse']['program'])

if __name__=='__main__': unittest.main()
