import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app

class ApiTests(unittest.TestCase):
    def setUp(self): self.client=TestClient(app)

    def test_examples_and_deterministic_replay(self):
        for key in ['reverse','stack','bfs']:
            r=self.client.post('/api/examples/'+key)
            self.assertEqual(r.status_code,200)
            lesson=r.json()
            self.assertNotIn('program',lesson)
            replay=self.client.post('/api/lessons/'+lesson['id']+'/run',json={'input':lesson['sample_input']})
            self.assertEqual(replay.status_code,200)
            self.assertEqual(replay.json()['frames'],lesson['frames'])

    def test_missing_key_has_actionable_error(self):
        with patch.dict('os.environ',{'API_KEY':'','DASHSCOPE_API_KEY':'','OPENAI_API_KEY':''}):
            r=self.client.post('/api/lessons',json={'problem':'Reverse a singly linked list in place.'})
            self.assertEqual(r.status_code,503)
            self.assertIn('API_KEY',r.json()['detail'])

    def test_bad_input_and_expired_session(self):
        lesson=self.client.post('/api/examples/reverse').json()
        r=self.client.post('/api/lessons/'+lesson['id']+'/run',json={'input':{}})
        self.assertEqual(r.status_code,422)
        self.assertEqual(self.client.post('/api/lessons/missing/run',json={'input':{}}).status_code,404)

if __name__=='__main__':unittest.main()
