"""Manual API integration check; makes paid calls using the selected provider."""
from main import Generate, Run, generate, run, cache
from llm import selected_provider

PROBLEM='''给定整数数组 nums，将元素向右轮转非负整数 k 个位置。
示例1：输入 nums = [1,2,3,4,5,6,7], k = 3；输出 [5,6,7,1,2,3,4]。
示例2：输入 nums = [-1,-100,3,99], k = 2；输出 [3,99,-1,-100]。
约束：1 <= nums.length <= 10^5；0 <= k <= 10^5。输入字段 nums 和 k。'''

def main():
    lesson=generate(Generate(problem=PROBLEM))
    private=cache[lesson['id']][1]
    assert 'program' not in lesson and 'result' not in lesson
    for nums,k in [([1,2,3,4,5,6,7],3),([-1,-100,3,99],2),([1,2,3],0),([1,2,3],7),([8],100000),([2,2,3],2)]:
        frames=run(lesson['id'],Run(input={'nums':nums,'k':k}))['frames']
        amount=k%len(nums)
        expected=nums[-amount:]+nums[:-amount] if amount else nums[:]
        assert frames[-1]['state'][private['result']]==expected
    print('Provider:',selected_provider())
    print('Live generation, explicit problem examples, and all six rotation cases passed.')

if __name__=='__main__':
    try:main()
    except Exception as exc:
        from fastapi import HTTPException
        print('Live check failed:',exc.detail if isinstance(exc,HTTPException) else type(exc).__name__)
        raise SystemExit(1)
