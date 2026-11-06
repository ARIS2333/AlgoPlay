"""Manual paid-provider integration check; run explicitly, never during unit tests."""
from main import generate, run, Generate, Run, health
from llm import selected_provider

def main():
    assert health()['ai_configured']
    lesson=generate(Generate(problem='Given an array of integers, reverse it in place using two pointers. Show the array and pointer movement. Accept custom arrays including empty arrays and duplicates. Use input field values.'))
    assert lesson['source']=='ai' and 'program' not in lesson
    print('Sample generation and execution passed.', flush=True)
    key=next(k for k,v in lesson['sample_input'].items() if isinstance(v,list))
    custom={**lesson['sample_input'],key:[9,2,2,5]}
    result=run(lesson['id'],Run(input=custom))
    assert result['frames']
    assert any(result['frames'][-1]['state'].get(v['variable'])==[5,2,2,9] for v in lesson['views']), 'Reversal result did not match the independent expected output.'
    empty=run(lesson['id'],Run(input={**custom,key:[]}))
    assert empty['frames']
    print('Live generation succeeded for',selected_provider(),'; sample, custom input, and empty input executed. Private algorithm excluded from response.')
    print('Generated title:',lesson['title'])
    print('Frame counts:',len(lesson['frames']),len(result['frames']),len(empty['frames']))

if __name__=='__main__':
    try: main()
    except Exception as exc:
        from fastapi import HTTPException
        print('Live check failed:',exc.detail if isinstance(exc,HTTPException) else type(exc).__name__)
        raise SystemExit(1)
