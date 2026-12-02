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

data, mismatched = [], []
for q in questions:
    item = {k: q[k] for k in ('id', 'law', 'no', 'answer', 'q', 'choices')}
    item['box'] = q['box'].strip()
    item['hint'] = q['hint'].strip()
    e = expl.get(q['id'])
    if e:
        if str(e.get('answer')) != q['answer']:
            mismatched.append(q['id'])
        item['ex'] = {k: e.get(k) for k in ('explanation', 'choice_notes', 'basis', 'status', 'check_reason')}
    data.append(item)

with open(out, 'w', encoding='utf-8') as f:
    f.write('[\n' + ',\n'.join(json.dumps(d, ensure_ascii=False) for d in data) + '\n]\n')
n_ex = sum(1 for d in data if 'ex' in d)
n_check = sum(1 for d in data if d.get('ex', {}).get('status') == 'check')
print(f'{len(data)} questions, {n_ex} with explanations, {n_check} flagged for review')
if mismatched:
    print('answer key mismatch (explanation file vs bank):', ', '.join(mismatched))
