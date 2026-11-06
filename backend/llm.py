"""Provider-selected OpenAI and DashScope adapters; algorithms remain private."""
import json
import os
from urllib.parse import urlsplit, urlunsplit
from dashscope import MultiModalConversation
from openai import OpenAI, APIStatusError, APIConnectionError, APITimeoutError

class ProviderError(RuntimeError):
    pass

def selected_provider():
    provider=os.getenv('PROVIDER','dashscope').strip().lower()
    if provider not in ('openai','dashscope'):
        raise ProviderError('Unsupported PROVIDER. Use openai or dashscope.')
    return provider

def api_key(provider):
    return os.getenv('API_KEY') or os.getenv('OPENAI_API_KEY' if provider=='openai' else 'DASHSCOPE_API_KEY')

def is_configured():
    try:return bool(api_key(selected_provider()))
    except ProviderError:return False

def native_base_url(url):
    parts = urlsplit(url.strip())
    if parts.scheme != 'https' or not parts.netloc or parts.username or parts.password or parts.query or parts.fragment:
        raise ProviderError('BASE_URL must be an HTTPS API base URL without credentials or query parameters.')
    path = parts.path.rstrip('/')
    if path == '/compatible-mode/v1':
        path = '/api/v1'
    elif path != '/api/v1':
        raise ProviderError('DashScope BASE_URL must end in /compatible-mode/v1 or /api/v1.')
    return urlunsplit((parts.scheme,parts.netloc,path,'',''))

def safe_code(code):
    code=str(code or 'unknown')
    return code if len(code)<80 and all(c.isalnum() or c in '._-' for c in code) else 'unknown'

def _messages(problem,repair):
    messages=[{'role':'user','content':problem}]
    if repair is not None:
        messages.extend([
            {'role':'assistant','content':json.dumps(repair['payload'])},
            {'role':'user','content':'Your generated module failed execution or visualization validation. Repair the complete JSON lesson, keeping the same problem and input field names. Diagnostic: '+repair['error']}])
    return messages

def _openai(prompt,messages):
    model=os.getenv('MODEL','gpt-6.1-sol')
    effort=os.getenv('REASONING_EFFORT','low').strip().lower()
    if effort not in ('none','minimal','low','medium','high','xhigh','max'):
        raise ProviderError('Invalid REASONING_EFFORT configuration.')
    if model.startswith('gpt-6.1-sol') and effort in ('none','minimal'):
        raise ProviderError('gpt-6.1-sol does not support disabling reasoning. Set REASONING_EFFORT=low or higher.')
    try:
        with OpenAI(api_key=api_key('openai'),base_url=os.getenv('BASE_URL','https://api.openai.com/v1'),timeout=120,max_retries=0) as client:
            response=client.responses.create(
                model=model,instructions=prompt,
                input=[{'role':'developer','content':'Return a JSON object following the provided instructions.'}]+messages,
                service_tier='default',
                reasoning={'effort':effort},
                text={'format':{'type':'json_object'}},
                max_output_tokens=16000,store=False)
        if response.status!='completed':
            raise ProviderError('OpenAI generation did not complete. Try again or increase the output budget.')
        return response.output_text
    except APIStatusError as exc:
        body=exc.body if isinstance(exc.body,dict) else {}
        detail=body.get('error',body)
        detail=detail if isinstance(detail,dict) else {}
        code=safe_code(detail.get('code') or exc.code or detail.get('type'))
        param=safe_code(detail.get('param'))
        if exc.status_code==400:
            guidance='Request parameters were rejected; this does not indicate an expired key or insufficient balance.'
        elif exc.status_code==401:
            guidance='Check the configured API key.'
        elif exc.status_code==429:
            guidance='Check API quota, billing and rate limits.'
        else:
            guidance='Check service availability and model access.'
        raise ProviderError(f'OpenAI request failed (HTTP {exc.status_code}, {code}, parameter: {param}). {guidance}') from None
    except (APIConnectionError,APITimeoutError):
        raise ProviderError('OpenAI connection failed or timed out. Check network access and retry.') from None

def _dashscope(prompt,messages):
    result=MultiModalConversation.call(
        api_key=api_key('dashscope'),
        base_address=native_base_url(os.getenv('BASE_URL','https://dashscope.aliyuncs.com/api/v1')),
        model=os.getenv('MODEL','qwen3.8-flash'),
        messages=[{'role':'system','content':[{'text':prompt}]}]+[
            {'role':m['role'],'content':[{'text':m['content']}]} for m in messages],
        enable_thinking=False,temperature=0.1,
        response_format={'type':'json_object'},max_tokens=10000,timeout=90)
    if result.status_code!=200:
        raise ProviderError(f'Qwen request failed (HTTP {result.status_code}, {safe_code(result.code)}). Check model access and API configuration.')
    content=result.output.choices[0].message.content
    return content if isinstance(content,str) else ''.join(part.get('text','') for part in content)

def generate_lesson(prompt,problem,repair=None):
    provider=selected_provider()
    if not api_key(provider):raise ProviderError('Configure API_KEY for the selected provider in backend/.env.')
    messages=_messages(problem,repair)
    text=_openai(prompt,messages) if provider=='openai' else _dashscope(prompt,messages)
    if len(text)>220000:raise ProviderError('Generated lesson is too large.')
    return json.loads(text)
