import unittest
from types import SimpleNamespace
from unittest.mock import patch
from llm import native_base_url, generate_lesson, ProviderError

class ProviderTests(unittest.TestCase):
    def test_native_url_keeps_workspace_host(self):
        self.assertEqual(native_base_url('https://example.aliyuncs.com/compatible-mode/v1/'),'https://example.aliyuncs.com/api/v1')
        self.assertEqual(native_base_url('https://example.aliyuncs.com/api/v1'),'https://example.aliyuncs.com/api/v1')
        with self.assertRaises(ProviderError):native_base_url('http://example.com/api/v1')

    def test_sdk_parameters_and_content_extraction(self):
        response=SimpleNamespace(status_code=200, output=SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=[{'text':'{"title":"test"}'}]))]))
        with patch.dict('os.environ',{'PROVIDER':'dashscope','API_KEY':'test-key','BASE_URL':'https://example.aliyuncs.com/compatible-mode/v1','MODEL':'qwen3.8-flash'}),patch('llm.MultiModalConversation.call',return_value=response) as call:
            self.assertEqual(generate_lesson('system','problem'),{'title':'test'})
            self.assertEqual(call.call_args.kwargs['model'],'qwen3.8-flash')
            self.assertEqual(call.call_args.kwargs['base_address'],'https://example.aliyuncs.com/api/v1')
            self.assertFalse(call.call_args.kwargs['enable_thinking'])

    def test_errors_do_not_expose_provider_message(self):
        response=SimpleNamespace(status_code=401,code='InvalidApiKey',message='secret request data')
        with patch.dict('os.environ',{'PROVIDER':'dashscope','API_KEY':'test-only','BASE_URL':'https://example.aliyuncs.com/api/v1'}),patch('llm.MultiModalConversation.call',return_value=response):
            with self.assertRaises(ProviderError) as caught:generate_lesson('system','problem')
            self.assertNotIn('secret',str(caught.exception))
