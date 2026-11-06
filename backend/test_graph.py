import unittest
from collections import deque
from main import execute, prompt_for
from graph_reference import GRAPH_REFERENCE
from engine import Engine, ExecutionError

class GraphTests(unittest.TestCase):
    def test_safe_string_conversion_and_comparisons(self):
        self.assertEqual(Engine({}).expr('str(7)'),'7')
        with self.assertRaises(ExecutionError):Engine({}).expr('None is None')

    def test_reference_matches_independent_connectivity_oracle(self):
        pairs=[(u,v) for u in range(4) for v in range(u+1,4)]
        for mask in range(1<<len(pairs)):
            edges=[list(edge) for i,edge in enumerate(pairs) if mask&(1<<i)]
            for source in range(4):
                seen={source};queue=deque([source])
                while queue:
                    node=queue.popleft()
                    for u,v in edges:
                        neighbor=v if u==node else u if v==node else None
                        if neighbor is not None and neighbor not in seen:
                            seen.add(neighbor);queue.append(neighbor)
                for destination in range(4):
                    frames=execute(GRAPH_REFERENCE,{'n':4,'edges':edges,'source':source,'destination':destination})
                    self.assertEqual(frames[-1]['state']['found'],destination in seen)
                    self.assertEqual(set(frames[0]['state']['graph']),{'0','1','2','3'})
                    self.assertEqual(len(frames[-1]['state']['visited']),len(set(frames[-1]['state']['visited'])))

    def test_graph_prompt_uses_graph_context(self):
        prompt=prompt_for('Determine whether a path exists between vertices in an undirected graph.')
        self.assertIn('str(node)',prompt)
        self.assertNotIn('"title": "Reverse a linked list"',prompt)

    def test_reproduced_generation_with_str_runs(self):
        program=[{'op':'set','target':'adjacency','value':'{}'},
                 {'op':'set','target':'i','value':0},
                 {'op':'put','target':'adjacency','index':'str(i)','value':'[]'},
                 {'op':'emit','caption':'Graph initialized.'}]
        self.assertEqual(Engine({}).run(program)[0]['state']['adjacency'],{'0':[]})

    def test_nested_adjacency_updates_work_without_eval(self):
        program=[{'op':'set','target':'adj','value':"{'0': []}"},
                 {'op':'set','target':'u','value':"'0'"},
                 {'op':'append','target':'adj[u]','value':"'1'"},
                 {'op':'emit','caption':'One neighbor discovered.'}]
        self.assertEqual(Engine({}).run(program)[0]['state']['adj'],{'0':['1']})

    def test_nested_targets_cannot_mutate_input_or_access_attributes(self):
        for target in ["input['nodes']",'nodes.__class__',"__import__('os')"]:
            with self.assertRaises(ExecutionError):
                Engine({'nodes':[]}).run([{'op':'append','target':target,'value':0}])
