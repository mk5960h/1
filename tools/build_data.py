"""Merge the question bank and generated explanations into app/data.json.

Usage: python3 -I tools/build_data.py <questions.json> <out data.json> [expl_*.json ...]

questions.json: array of {id, law, no, answer, q, box, choices[4], hint} extracted from the
문제은행 workbook's DB sheet. Each expl file: array of {id, answer, explanation, choice_notes,
basis[{ref, quote}], status, check_reason}.
"""
import json
import sys

qpath, out, *paths = sys.argv[1:]
questions = json.load(open(qpath, encoding='utf-8'))
expl, revs, dets = {}, {}, {}
for p in paths:
    # "rev:<file>" = questions rewritten to match the current regulation
    # "det:<file>" = per-choice explanations (choice_details) for every choice
    kind = p[:3] if p[:4] in ('rev:', 'det:') else ''
    target = {'rev': revs, 'det': dets}.get(kind, expl)
    for e in json.load(open(p[4:] if kind else p, encoding='utf-8')):
        target[e['id']] = e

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
        if str(e.get('answer')) != q['answer'] and q['id'] not in revs:
            mismatched.append(q['id'])
        item['ex'] = {k: e.get(k) for k in ('explanation', 'choice_notes', 'basis', 'source', 'status', 'check_reason')}
    r = revs.get(q['id'])
    if r:
        item['orig'] = {k: item[k] for k in ('q', 'box', 'choices', 'answer')}
        item['orig']['reason'] = (item.get('ex') or {}).get('check_reason', '')
        item.update(q=r['q'], box=(r.get('box') or '').strip(), choices=r['choices'], answer=str(r['answer']))
        item['ex'] = {k: r.get(k) for k in ('explanation', 'choice_notes', 'basis', 'source')}
        item['ex'].update(status='revised', check_reason='')
        item['rev'] = {k: r.get(k) for k in ('change_type', 'change_summary', 'changed_parts')}
    det = dets.get(q['id'])
    if det and item.get('ex'):
        item['ex']['choice_details'] = det['choice_details']
        if det.get('flag'):
            item['ex']['detail_flag'] = det['flag']
        # The keyed choice must be the only one with its truth value; otherwise the
        # question has no single answer under the regulation, so mark it 미완성.
        truth = [c['truth'] for c in det['choice_details']]
        k = int(item['answer']) - 1
        if len(truth) == 4 and sum(1 for t in truth if t == truth[k]) != 1 and item['ex'].get('status') != 'check':
            item['ex']['status'] = 'check'
            item['ex']['check_reason'] = det.get('flag') or '정답 외에도 같은 판정의 보기가 있어 정답이 하나로 정해지지 않아요.'
    data.append(item)

with open(out, 'w', encoding='utf-8') as f:
    f.write('[\n' + ',\n'.join(json.dumps(d, ensure_ascii=False) for d in data) + '\n]\n')
n_ex = sum(1 for d in data if 'ex' in d)
n_check = sum(1 for d in data if d.get('ex', {}).get('status') == 'check')
n_rev = sum(1 for d in data if 'rev' in d)
n_det = sum(1 for d in data if d.get('ex', {}).get('choice_details'))
print(f'{len(data)} questions, {n_ex} with explanations, {n_check} flagged for review, {n_rev} revised, {n_det} with per-choice details')
if mismatched:
    print('answer key mismatch (explanation file vs bank):', ', '.join(mismatched))
