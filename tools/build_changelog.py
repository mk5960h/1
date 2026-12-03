"""Write docs/개정반영_수정내역.md from app/data.json (revised questions + 미완성 questions).

Usage: python3 -I tools/build_changelog.py
"""
import json

MARK = '①②③④'
data = json.load(open('app/data.json', encoding='utf-8'))
rows = [q for q in data if q.get('rev')]
pend = [q for q in data if q.get('ex') and q['ex']['status'] == 'check']
n_det = sum(1 for q in data if q.get('ex', {}).get('choice_details'))

L = ['# 개정 반영 수정 내역', '',
     f'작년 문제은행의 사규 문제 중 현행 규정과 맞지 않던 문제를 점검했어요. **{len(rows)}문제는 최신 개정본 기준으로 고쳤고, '
     f'{len(pend)}문제는 최신 원문이 없거나 정답이 하나로 정해지지 않아 미완성**으로 남겼어요. '
     f'해설이 있는 {n_det}문제는 모든 보기마다 정오 이유와 근거 조문을 붙였어요.', '',
     '## 어떻게 만들었나', '',
     '| 단계 | 한 일 | 사용한 자료 |', '|---|---|---|',
     '| 1. 원문 확보 | 사규마다 LH 공식 게시판의 가장 최근 개정본(PDF·HWP)을 내려받아 글자로 변환 | 한국토지주택공사 누리집 > 정보공개 > 사규ㆍ법무 > 규정ㆍ시행세칙 |',
     '| 2. 충돌 찾기 | 문제의 정답·보기를 현행 조문과 하나씩 대조해 맞지 않는 문제를 표시 | 같은 원문 |',
     '| 3. 문제 고치기 | 같은 주제·유형을 유지하되 현행 조문 기준으로 정답이 하나만 되도록 최소한으로 수정. 주제가 삭제된 경우 그 자리를 대신한 현행 조문으로 교체 | 개정 후 조문만 사용(신·구조문대비표의 개정 전 칸은 쓰지 않음) |',
     '| 4. 부처 명칭 확인 | 게시판 파일이 개편 전 명칭(기획재정부)을 쓰는 경우, 현행 명칭(재정경제부)을 정부조직법으로 확인해 문제를 그대로 유지 | 국가법령정보센터 정부조직법 |',
     '| 5. 보기별 해설 | 모든 보기에 맞는/틀린 내용 판정, 이유, 근거 조문 원문을 붙임 | 같은 원문 |',
     '| 6. 검증 | 근거 조문 인용을 원문과 자동 대조. 스캔본 4종(도시재생사업규정, 토지은행업무규정, 주택임대규정, 복지후생규정)은 쪽 이미지를 눈으로 보고 옮겨 적었어요 | 같은 원문 |', '',
     '## 수정한 문제', '',
     '| 문항 | 수정 유형 | 무엇을 어떻게 고쳤나 | 정답 | 기준 문서 |', '|---|---|---|---|---|']
for q in rows:
    L.append(f"| {q['law']} {q['no']}번 | {q['rev']['change_type']} | {q['rev']['change_summary'].replace('|', '/')} | "
             f"{MARK[int(q['orig']['answer']) - 1]} → {MARK[int(q['answer']) - 1]} | {q['ex']['source']} |")
L += ['', '## 미완성', '', '| 문항 | 이유 |', '|---|---|']
for q in pend:
    L.append(f"| {q['law']} {q['no']}번 (미완성) | {q['ex']['check_reason'].replace('|', '/')} |")
open('docs/개정반영_수정내역.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print(len(rows), 'revised,', len(pend), '미완성')
