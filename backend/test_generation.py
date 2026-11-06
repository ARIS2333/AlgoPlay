import copy
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app
from demos import DEMOS
from catalog import EXAMPLES

class GenerationTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app)
        self.good=copy.deepcopy(DEMOS['reverse'])
        self.env=patch.dict('os.environ',{'API_KEY':'test-only'})
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_type_error_repaired_privately(self):
        bad=copy.deepcopy(self.good)
        bad['program']=[{'op':'set','target':'a','value':'[]'},{'op':'set','target':'value','value':'a[None]'}]
        with patch('main.generate_lesson',side_effect=[bad,self.good]) as provider:
            r=self.client.post('/api/lessons',json={'problem':EXAMPLES[0]['problem']})
            self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(provider.call_count,2)
            repair=provider.call_args.kwargs['repair']
            self.assertIn('TypeError',repair['error'])
            self.assertIn('a[None]',repair['error'])
            self.assertNotIn('program',r.json())
            self.assertNotIn('a[None]',r.text)

    def test_list_valued_loop_counter_is_repaired(self):
        bad=copy.deepcopy(self.good)
        bad['program']=[{'op':'set','target':'i','value':'[1]'},
                        {'op':'while','test':'i < 3','body':[]}]
        with patch('main.generate_lesson',side_effect=[bad,self.good]) as provider:
            r=self.client.post('/api/lessons',json={'problem':EXAMPLES[0]['problem']})
            self.assertEqual(r.status_code,200,r.text)
            self.assertIn("'<' not supported",provider.call_args.kwargs['repair']['error'])

    def test_empty_list_checked_before_publish(self):
        bad=copy.deepcopy(self.good)
        bad['program'].insert(0,{'op':'set','target':'first','value':"input['values'][0]"})
        with patch('main.generate_lesson',side_effect=[bad,self.good]) as provider:
            r=self.client.post('/api/lessons',json={'problem':EXAMPLES[0]['problem']})
            self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(provider.call_count,2)

    def test_invalid_container_assignment_is_repaired(self):
        bad=copy.deepcopy(self.good)
        bad['program']=[{'op':'set','target':"pointer['val']",'value':'0'}]
        with patch('main.generate_lesson',side_effect=[bad,self.good]) as provider:
            r=self.client.post('/api/lessons',json={'problem':EXAMPLES[0]['problem']})
            self.assertEqual(r.status_code,200,r.text)
            self.assertIn("pointer['val']",provider.call_args.kwargs['repair']['error'])

    def test_repair_is_bounded_and_does_not_publish_broken_lesson(self):
        bad=copy.deepcopy(self.good)
        bad['program']=[{'op':'set','target':'x','value':'[][None]'}]
        with patch('main.generate_lesson',return_value=bad) as provider:
            r=self.client.post('/api/lessons',json={'problem':EXAMPLES[0]['problem']})
            self.assertEqual(r.status_code,502)
            self.assertEqual(provider.call_count,3)
            self.assertNotIn('TypeError',r.text)
            self.assertNotIn('[][None]',r.text)
