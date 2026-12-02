"""Merge the question bank and generated explanations into app/data.json.

Usage: python3 -I tools/build_data.py <questions.json> <out data.json> [expl_*.json ...]

questions.json: array of {id, law, no, answer, q, box, choices[4], hint} extracted from the
문제은행 workbook's DB sheet. Each expl file: array of {id, answer, explanation, choice_notes,
basis[{ref, quote}], status, check_reason}.
"""
import json
import sys

qpath, out, *expl_paths = sys.argv[1:]
questions = json.load(open(qpath, encoding='utf-8'))
expl = {}
for p in expl_paths:
    for e in json.load(open(p, encoding='utf-8')):
        expl[e['id']] = e

NATIONAL = {  # 국가 법령 (나머지 과목은 LH 사규)
    '개인정보보호법', '건설산업기본법', '건축법', '공간정보의 구축 및 관리 등에 관한 법률',
    '공공기관의 운영에 관한 법률', '공기업·준정부기관 계약사무규칙', '공공기관의 정보공개에 관한 법률',
    '공공주택 특별법', '공익사업을 위한 토지 등의 취득 및 보상에 관한 법률', '국가를 당사자로 하는 계약에 관한 법률',
    '국가를 당사자로 하는 소송에 관한 법률', '국토의 계획 및 이용에 관한 법률', '도시 및 주거환경정비법',
    '부동산등기법', '주거급여법', '주거기본법', '주택법', '주택공급에 관한 규칙', '주택임대차보호법',
    '집합건물의 소유 및 관리에 관한 법률', '택지개발촉진법', '한국토지주택공사법',
}

data, mismatched = [], []
for q in questions:
    item = {k: q[k] for k in ('id', 'law', 'no', 'answer', 'q', 'choices')}
    item['kind'] = '법령' if q['law'] in NATIONAL else '사규'
    item['box'] = q['box'].strip()
    item['hint'] = q['hint'].strip()
    e = expl.get(q['id'])
    if e:
        if str(e.get('answer')) != q['answer']:
            mismatched.append(q['id'])
        item['ex'] = {k: e.get(k) for k in ('explanation', 'choice_notes', 'basis', 'source', 'status', 'check_reason')}
    data.append(item)

with open(out, 'w', encoding='utf-8') as f:
    f.write('[\n' + ',\n'.join(json.dumps(d, ensure_ascii=False) for d in data) + '\n]\n')
n_ex = sum(1 for d in data if 'ex' in d)
n_check = sum(1 for d in data if d.get('ex', {}).get('status') == 'check')
print(f'{len(data)} questions, {n_ex} with explanations, {n_check} flagged for review')
if mismatched:
    print('answer key mismatch (explanation file vs bank):', ', '.join(mismatched))
