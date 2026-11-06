import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import httpx
from openai import APIStatusError
from llm import generate_lesson, ProviderError

class OpenAITests(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict('os.environ',{'PROVIDER':'openai','API_KEY':'unit-test-key','BASE_URL':'https://api.openai.com/v1','MODEL':'gpt-6.1-sol','REASONING_EFFORT':'low'})
        self.env.start();self.addCleanup(self.env.stop)

    def test_openai_dispatch_and_reasoning_parameters(self):
        with patch('llm.OpenAI') as sdk,patch('llm.MultiModalConversation.call') as dashscope:
            client=sdk.return_value.__enter__.return_value
            client.responses.create.return_value=SimpleNamespace(status='completed',output_text='{"title":"Test"}')
            self.assertEqual(generate_lesson('Return JSON.','Rotate an array.'),{'title':'Test'})
            sdk.assert_called_once_with(api_key='unit-test-key',base_url='https://api.openai.com/v1',timeout=120,max_retries=0)
            args=client.responses.create.call_args.kwargs
            self.assertEqual(args['model'],'gpt-6.1-sol')
            self.assertEqual(args['service_tier'],'default')
            self.assertIn('JSON',args['input'][0]['content'])
            self.assertEqual(args['input'][0]['role'],'developer')
            self.assertEqual(args['reasoning'],{'effort':'low'})
            self.assertFalse(args['store'])
            self.assertNotIn('temperature',args)
            dashscope.assert_not_called()

    def test_repair_context_is_included(self):
        with patch('llm.OpenAI') as sdk:
            client=sdk.return_value.__enter__.return_value
            client.responses.create.return_value=SimpleNamespace(status='completed',output_text='{}')
            generate_lesson('JSON contract','Problem',repair={'payload':{'program':[]},'error':'Wrong answer'})
            messages=client.responses.create.call_args.kwargs['input'][1:]
            self.assertEqual(messages[1]['role'],'assistant')
            self.assertEqual(json.loads(messages[1]['content']),{'program':[]})
            self.assertIn('Wrong answer',messages[2]['content'])

    def test_reasoning_none_is_rejected_for_requested_model(self):
        with patch.dict('os.environ',{'REASONING_EFFORT':'none'}),patch('llm.OpenAI') as sdk:
            with self.assertRaisesRegex(ProviderError,'does not support disabling'):generate_lesson('JSON','Problem')
            sdk.assert_not_called()

    def test_errors_are_sanitized_without_falling_back(self):
        response=httpx.Response(401,request=httpx.Request('POST','https://api.openai.com/v1/responses'))
        error=APIStatusError('Private request body',response=response,body={'code':'invalid_api_key','message':'Private request body'})
        with patch('llm.OpenAI') as sdk,patch('llm.MultiModalConversation.call') as dashscope:
            sdk.return_value.__enter__.return_value.responses.create.side_effect=error
            with self.assertRaises(ProviderError) as caught:generate_lesson('JSON','Problem')
            self.assertIn('401',str(caught.exception))
            self.assertNotIn('Private',str(caught.exception))
            dashscope.assert_not_called()

    def test_incomplete_output_is_not_published(self):
        with patch('llm.OpenAI') as sdk:
            sdk.return_value.__enter__.return_value.responses.create.return_value=SimpleNamespace(status='incomplete',output_text='{"partial":')
            with self.assertRaisesRegex(ProviderError,'did not complete'):generate_lesson('JSON','Problem')

    def test_unknown_provider_is_rejected(self):
        with patch.dict('os.environ',{'PROVIDER':'unknown'}):
            with self.assertRaisesRegex(ProviderError,'Unsupported PROVIDER'):generate_lesson('JSON','Problem')
