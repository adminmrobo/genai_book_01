#!/usr/bin/env python3
"""chapters/chNN/03_draft.md 열네 개를 한 권의 hwpx로 묶는다.
쓰는 법: python build/build_hwpx.py [출력 파일]   (pip install python-hwpx pillow)
"""
import io, os, re, sys, datetime
from PIL import Image
from hwpx.document import HwpxDocument
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'build', 'genai_book_draft.hwpx')
PARTS = [('1편 기초', [1, 2]), ('2편 프롬프트 활용', [3, 4, 5, 6]), ('3편 콘텐츠 디자인과 브랜드 자산', [7, 8, 9, 10, 11, 12]), ('4편 데이터 분석', [13, 14])]
doc = HwpxDocument.new()
BOLD = doc.styles.ensure_run(bold=True); SMALL = doc.styles.ensure_run(size=9); CAP = doc.styles.ensure_run(bold=True, size=9)
stat = {'문단': 0, '표': 0, '그림': 0, '상자': 0, '없는 그림': []}
def clean(t): return re.sub(r'`([^`]*)`', r'\1', t.replace('**', ''))
def para(text, small=False):
    text = text.rstrip()
    parts = re.split(r'(\*\*.+?\*\*)', text)
    p = doc.add_paragraph('', include_run=False)
    for s in parts:
        if not s: continue
        if s.startswith('**') and s.endswith('**'): p.add_run(clean(s), char_pr_id_ref=CAP if small else BOLD)
        else: p.add_run(clean(s), char_pr_id_ref=SMALL if small else None)
    stat['문단'] += 1; return p
def box(lines):
    t = doc.add_table(1, 1, width=42520); t.cell(0, 0).set_text('\n'.join(clean(l) for l in lines)); stat['상자'] += 1; doc.add_paragraph('')
def table(rows):
    rows = [[clean(c.strip().replace('<br>', ' ')) for c in r.strip().strip('|').split('|')] for r in rows if not re.match(r'^\|[\s:|-]+\|$', r.strip())]
    n = max(len(r) for r in rows); t = doc.add_table(len(rows), n, width=42520, header_rows=1)
    for i, r in enumerate(rows):
        for j in range(n): t.cell(i, j).set_text(r[j] if j < len(r) else '')
    stat['표'] += 1; doc.add_paragraph('')
def picture(path):
    if not os.path.exists(path): stat['없는 그림'].append(path); para('(그림 파일 없음: ' + os.path.basename(path) + ')'); return
    im = Image.open(path).convert('RGB'); w, h = im.size
    if w > 1100: im = im.resize((1100, round(h * 1100 / w)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=85)
    wmm = 65 if h > w * 1.2 else (100 if w < h * 1.3 else 145)
    doc.add_picture(b.getvalue(), 'jpg', width_mm=wmm, height_mm=wmm * h / w, alignment='CENTER'); stat['그림'] += 1
def chapter(c, path=None):
    d = os.path.dirname(path) if path else os.path.join(R, 'chapters', f'ch{c:02d}'); L = open(path or os.path.join(d, '03_draft.md'), encoding='utf-8').read().split('\n'); i = 0
    while i < len(L):
        l = L[i]
        if not l.strip(): i += 1; continue
        m = re.match(r'(#{1,3}) (.+)', l)
        if m: doc.add_heading(clean(m.group(2)), level=len(m.group(1)) + 1); i += 1; continue
        m = re.match(r'!\[.*?\]\((.+?)\)', l)
        if m: picture(os.path.join(d, m.group(1))); i += 1; continue
        if l.startswith('```'):
            j = i + 1
            while j < len(L) and not L[j].startswith('```'): j += 1
            box(L[i + 1:j]); i = j + 1; continue
        if l.startswith('|'):
            j = i
            while j < len(L) and L[j].startswith('|'): j += 1
            table(L[i:j]); i = j; continue
        if l.startswith('>'):
            j = i; buf = []
            while j < len(L) and L[j].startswith('>'):
                x = L[j][1:].strip()
                if x.startswith('기존 원고의 그림을 그대로 쓴다'): j += 1; continue
                x = re.sub(r'^받을 실행 결과\((.+)\)$', r'[실행 결과가 들어갈 자리: \1]', x); x = re.sub(r'^(새로 만드는|받을) 그림\((.+?)\).*$', r'[받을 그림: \2]', x); buf.append(x); j += 1
            seg = []
            for x in buf + [None]:
                if x is not None and x.startswith('|') and (not seg or seg[-1].startswith('|')): seg.append(x); continue
                if seg and seg[0].startswith('|'):
                    if len(seg) > 1: table(seg)
                    else: box(seg)
                    seg = []
                if x is None:
                    if seg: box(seg)
                    break
                if seg and x.startswith('|'): box(seg); seg = [x]
                else: seg.append(x)
            i = j; continue
        if re.match(r'\d+\. ', l): para(l); i += 1; continue
        if l.startswith('- '): para('· ' + l[2:]); i += 1; continue
        para(l, small=l.startswith('**[그림') or l.startswith('**[표')); i += 1
doc.add_heading('생성형 AI와 프롬프트: 콘텐츠 디자인에서 데이터 분석까지', level=1)
para(f'원고 초안 · {datetime.date.today().isoformat()} 묶음 · 제목은 임시')
para('이 파일은 14개 장의 본문 초안을 한 권으로 묶은 것이다. 프롬프트의 실행 결과와 일부 그림은 아직 들어가지 않았고, 그 자리는 상자 안에 [실행 결과가 들어갈 자리], [받을 그림]으로 적혀 있다. 글꼴, 판형, 쪽 나눔은 출판 양식이 정해진 뒤에 맞춘다.')
doc.add_heading('차례', level=2)
for name, chs in PARTS:
    para('**' + name + '**')
    for c in chs:
        t = open(os.path.join(R, 'chapters', f'ch{c:02d}', '03_draft.md'), encoding='utf-8').readline().strip('# \n'); para('　' + t)
chapter(0, os.path.join(R, 'chapters', 'front', '00_guide.md'))
for name, chs in PARTS:
    doc.add_heading(name, level=1)
    for c in chs: chapter(c); print('장', c, stat['문단'], stat['표'], stat['그림'], flush=True)
doc.add_heading('부록', level=1)
for f in ('a1_answers.md', 'a2_glossary.md'): chapter(0, os.path.join(R, 'chapters', 'back', f))
doc.tables.fix_page_overflow(scope="edited"); rep = doc.validate(); doc.save(OUT)
print(stat); print('검증:', getattr(rep, 'ok', rep) if not hasattr(rep, 'errors') else (len(rep.errors), 'errors')); print(OUT, os.path.getsize(OUT) // 1024, 'KB')
