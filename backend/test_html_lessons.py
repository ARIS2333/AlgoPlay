import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app
from html_lessons import HTML_PROMPT
from llm import ProviderError

class HtmlLessonTests(unittest.TestCase):
    def setUp(self):self.client=TestClient(app)

    def test_generated_html_contract_is_not_limited_to_legacy_views(self):
        payload={'title':'Custom scene','html':'<!doctype html><html><body><svg aria-label="Custom view"></svg><script>window.solve=()=>({frames:[],result:1});</script></body></html>'}
        with patch('html_lessons.is_configured',return_value=True),patch('html_lessons.generate_lesson',return_value=payload) as provider:
            r=self.client.post('/api/html-experiment',json={'problem':'Example 1: nums = [1,2], k = 1 Output: [2,1]'})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()['kind'],'html')
        self.assertEqual(r.json()['cases'],[{'input':{'nums':[1,2],'k':1},'output':[2,1]}])
        self.assertNotIn('program',r.json())
        self.assertEqual(provider.call_args.args[0],HTML_PROMPT)

    def test_invalid_provider_credentials_are_not_silently_replaced(self):
        with patch('html_lessons.is_configured',return_value=True),patch('html_lessons.generate_lesson',side_effect=ProviderError('OpenAI request failed (HTTP 401).')):
            r=self.client.post('/api/html-experiment',json={'problem':'Rotate this integer array to the right by k positions.'})
        self.assertEqual(r.status_code,502)
        self.assertIn('401',r.json()['detail'])

    def test_invalid_artifacts_are_not_published(self):
        with patch('html_lessons.is_configured',return_value=True),patch('html_lessons.generate_lesson',return_value={'title':'Only a title'}):
            r=self.client.post('/api/html-experiment',json={'problem':'Rotate this integer array to the right by k positions.'})
        self.assertEqual(r.status_code,502)

    def test_no_key_is_actionable(self):
        with patch('html_lessons.is_configured',return_value=False):
            r=self.client.post('/api/html-experiment',json={'problem':'Rotate this integer array to the right by k positions.'})
        self.assertEqual(r.status_code,503)
