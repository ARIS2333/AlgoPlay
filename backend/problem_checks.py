"""Extract explicit JSON-compatible examples; never infer expected answers."""
import json
import re

_DECODER=json.JSONDecoder()

def explicit_cases(problem):
    cases=[]
    for section in re.split(r'(?:示例\s*\d+|Example\s*\d+)',problem,flags=re.I)[1:11]:
        parts=re.split(r'(?:输出|Output)\s*[:：]?\s*',section,maxsplit=1,flags=re.I)
        if len(parts)!=2:continue
        inputs={}
        for match in re.finditer(r'([A-Za-z_]\w*)\s*=\s*',parts[0]):
            try:value,_=_DECODER.raw_decode(parts[0][match.end():].lstrip())
            except ValueError:continue
            inputs[match.group(1)]=value
        if not inputs:continue
        output=parts[1].lstrip('` \n\t')
        output=re.sub(r'^[A-Za-z_]\w*\s*=\s*','',output)
        try:expected,_=_DECODER.raw_decode(output)
        except ValueError:continue
        cases.append({'input':inputs,'output':expected})
    return cases
