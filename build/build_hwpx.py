#!/usr/bin/env python3
"""chapters/ 의 머리말, 14개 장, 부록을 한 권의 hwpx로 묶는다. 제목·소제목·표 제목·그림 제목·본문 들여쓰기의 모양을 넣는다.
쓰는 법: python build/build_hwpx.py [출력 파일]   (pip install python-hwpx pillow)
"""
import io, os, re, sys, datetime
from PIL import Image
from hwpx.document import HwpxDocument
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'build', 'genai_book_draft.hwpx')
PARTS = [('1편 기초', [1, 2]), ('2편 프롬프트 활용', [3, 4, 5, 6]), ('3편 콘텐츠 디자인과 브랜드 자산', [7, 8, 9, 10, 11, 12]), ('4편 데이터 분석', [13, 14])]
doc = HwpxDocument.new(); S = doc.styles; W = 42520
NAVY = '#1F3A5F'
C = dict(body=S.ensure_run(size=10.5), bold=S.ensure_run(size=10.5, bold=True), small=S.ensure_run(size=9.5), smallb=S.ensure_run(size=9.5, bold=True),
         cover=S.ensure_run(size=24, bold=True, color=NAVY), part=S.ensure_run(size=20, bold=True, color=NAVY), h1=S.ensure_run(size=18, bold=True, color=NAVY),
         h2=S.ensure_run(size=14, bold=True, color=NAVY), h3=S.ensure_run(size=12, bold=True, color='#0B7A75'), white=S.ensure_run(size=9.5, bold=True, color='#FFFFFF'), monob=S.ensure_run(size=9, bold=True), h4=S.ensure_run(size=11, bold=True), cap=S.ensure_run(size=9.5, bold=True, color='#333333'),
         label=S.ensure_run(size=9.5, bold=True, color=NAVY), mono=S.ensure_run(size=9), toc=S.ensure_run(size=11))
PROTO = []
def proto(level=None, **kw):
    """모양을 한 번만 만들어 두고 그 번호를 돌려 쓴다."""
    p = doc.add_heading('x', level) if level else doc.add_paragraph('x')
    base = dict(alignment='JUSTIFY', indent_left_mm=0, indent_right_mm=0, first_line_indent_mm=0, line_spacing=160, spacing_before_pt=0, spacing_after_pt=0, page_break_before=False, keep_with_next=False); base.update(kw)
    for k, v in base.items(): setattr(p, k, v)
    PROTO.append(p); return p.para_pr_id_ref
P = dict(body=proto(alignment='JUSTIFY', first_line_indent_mm=3.5, line_spacing=165, spacing_after_pt=3),
         flat=proto(alignment='JUSTIFY', first_line_indent_mm=0, line_spacing=165, spacing_after_pt=3),
         lst=proto(alignment='JUSTIFY', indent_left_mm=7, first_line_indent_mm=-3.5, line_spacing=160, spacing_after_pt=2),
         cap=proto(alignment='CENTER', first_line_indent_mm=0, line_spacing=140, spacing_before_pt=10, spacing_after_pt=4, keep_with_next=True),
         label=proto(alignment='LEFT', first_line_indent_mm=0, line_spacing=140, spacing_before_pt=8, spacing_after_pt=3, keep_with_next=True),
         h4=proto(alignment='LEFT', first_line_indent_mm=0, line_spacing=150, spacing_before_pt=12, spacing_after_pt=4, keep_with_next=True),
         center=proto(alignment='CENTER', first_line_indent_mm=0, line_spacing=160, spacing_after_pt=6),
         cover=proto(alignment='CENTER', first_line_indent_mm=0, line_spacing=150, spacing_before_pt=150, spacing_after_pt=20),
         part=proto(1, alignment='CENTER', indent_left_mm=0, first_line_indent_mm=0, line_spacing=150, spacing_before_pt=220, spacing_after_pt=20, page_break_before=True),
         h1=proto(2, alignment='LEFT', indent_left_mm=0, first_line_indent_mm=0, line_spacing=150, spacing_before_pt=10, spacing_after_pt=18, page_break_before=True, keep_with_next=True),
         h2=proto(3, alignment='LEFT', indent_left_mm=0, first_line_indent_mm=0, line_spacing=150, spacing_before_pt=22, spacing_after_pt=8, keep_with_next=True),
         h3=proto(4, alignment='LEFT', indent_left_mm=0, first_line_indent_mm=0, line_spacing=150, spacing_before_pt=14, spacing_after_pt=5, keep_with_next=True),
         gap=proto(alignment='LEFT', first_line_indent_mm=0, line_spacing=60))
stat = {'문단': 0, '표': 0, '그림': 0, '상자': 0, '제목': 0, '없는 그림': []}
def clean(t): return re.sub(r'`([^`]*)`', r'\1', t.replace('**', ''))
def head(text, kind, level):
    p = doc.add_heading(clean(text), level, char_pr_id_ref=C[kind]); p.para_pr_id_ref = P[kind]; stat['제목'] += 1; return p
def plain(text, pp, cc):
    stat['문단'] += 1; return doc.add_paragraph(clean(text), para_pr_id_ref=P[pp], char_pr_id_ref=C[cc])
def para(text, pp='body'):
    text = text.rstrip(); p = doc.add_paragraph('', include_run=False, para_pr_id_ref=P[pp])
    for s in re.split(r'(\*\*.+?\*\*)', text):
        if s: p.add_run(clean(s), char_pr_id_ref=C['bold'] if s.startswith('**') and s.endswith('**') else C['body'])
    stat['문단'] += 1; return p
def gap(): doc.add_paragraph('', para_pr_id_ref=P['gap'])
def celltext(cell, text, cc):
    cell.set_text(text, split_paragraphs='\n' in text)
    for q in cell.paragraphs: q.char_pr_id_ref = C[cc]
def box(lines, shade, cc='small'):
    t = doc.add_table(1, 1, width=W); celltext(t.cell(0, 0), '\n'.join(clean(l) for l in lines), cc); t.set_cell_shading(0, 0, shade)
    try: t.set_in_margins(left=850, right=850, top=420, bottom=420)
    except Exception: pass
    stat['상자'] += 1; gap()
def table(rows):
    rows = [[clean(c.strip().replace('<br>', ' ')) for c in r.strip().strip('|').split('|')] for r in rows if not re.match(r'^\|[\s:|-]+\|$', r.strip())]
    n = max(len(r) for r in rows); t = doc.add_table(len(rows), n, width=W, header_rows=1)
    for i, r in enumerate(rows):
        for j in range(n):
            celltext(t.cell(i, j), r[j] if j < len(r) else '', 'smallb' if i == 0 else 'small')
            if i == 0: t.set_cell_shading(0, j, '#E6ECF4')
    stat['표'] += 1; gap()
def picture(path):
    if not os.path.exists(path): stat['없는 그림'].append(path); plain('(그림 파일 없음: ' + os.path.basename(path) + ')', 'center', 'small'); return
    im = Image.open(path).convert('RGB'); w, h = im.size
    mx = 2008 if os.path.basename(path).startswith('comic') else 1200
    if w > mx: im = im.resize((mx, round(h * mx / w)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=85)
    wmm = 65 if h > w * 1.2 else (100 if w < h * 1.3 else 148)
    doc.add_picture(b.getvalue(), 'jpg', width_mm=wmm, height_mm=wmm * h / w, alignment='CENTER'); stat['그림'] += 1
QUOTE, RESULT, CODE = '#FFF9E8', '#EEF4FB', '#F3F3F3'
KINDS = [('해 보기', '#C98A00', '#FFF9E8'), ('더 해 보기', '#C98A00', '#FFF9E8'), ('실무 메모', '#2E7D5B', '#EEF7F1'), ('박사의 실무 메모', '#2E7D5B', '#EEF7F1'), ('박사의 정리', '#2E7D5B', '#EEF7F1'), ('하루의 물음', '#6A4C93', '#F4F0F9'), ('주판봇의 실수', '#C8553D', '#FCF1EE'), ('초파리의 점검', '#2B6CB0', '#EDF4FB'), ('[참고]', '#5F6B7A', '#F3F4F6'), ('[읽을거리]', '#5F6B7A', '#F3F4F6'),
         ('이 장을 읽고 나면', '#1F3A5F', '#EEF2F8'), ('이 장에서 만드는 것', '#0B7A75', '#EAF6F5'), ('이 장에서 만든 것', '#0B7A75', '#EAF6F5'), ('보풀이의 한마디', '#3FA796', '#EFFAF7')]
def kind_of(first):
    m = re.match(r'\*\*(.+?)\*\*', first.strip())
    if not m: return None
    for k, dark, light in KINDS:
        if m.group(1).startswith(k): return dark, light
def labeled(lines, dark, light):
    """이름표 줄과 내용 줄로 된 상자."""
    body = [('· ' + x[2:]) if x.startswith('- ') else x for x in lines[1:] if x.strip()] or ['']
    t = doc.add_table(2, 1, width=W); celltext(t.cell(0, 0), clean(lines[0]), 'white'); t.set_cell_shading(0, 0, dark)
    celltext(t.cell(1, 0), '\n'.join(clean(x) for x in body), 'small'); t.set_cell_shading(1, 0, light)
    try: t.set_in_margins(left=850, right=850, top=300, bottom=300)
    except Exception: pass
    stat['상자'] += 1; gap()
def compare(lines):
    """처음 쓴 프롬프트와 고친 프롬프트를 나란히 놓는다."""
    k = lines.index('==='); t = doc.add_table(2, 2, width=W, header_rows=1)
    celltext(t.cell(0, 0), '주판봇이 처음 쓴 프롬프트', 'white'); t.set_cell_shading(0, 0, '#8A8F98'); celltext(t.cell(0, 1), '고친 프롬프트', 'white'); t.set_cell_shading(0, 1, '#1F3A5F')
    celltext(t.cell(1, 0), '\n'.join(lines[:k]), 'mono'); t.set_cell_shading(1, 0, '#F3F3F3'); celltext(t.cell(1, 1), '\n'.join(lines[k + 1:]), 'mono'); t.set_cell_shading(1, 1, '#EEF2F8')
    try: t.set_in_margins(left=700, right=700, top=300, bottom=300)
    except Exception: pass
    stat['상자'] += 1; gap()
def chapter(c, path=None):
    d = os.path.dirname(path) if path else os.path.join(R, 'chapters', f'ch{c:02d}'); L = open(path or os.path.join(d, '03_draft.md'), encoding='utf-8').read().split('\n'); i = 0; after_result = False
    while i < len(L):
        l = L[i]
        if not l.strip(): i += 1; continue
        m = re.match(r'(#{1,3}) (.+)', l)
        if m: head(m.group(2), 'h' + str(len(m.group(1))), len(m.group(1)) + 1); after_result = False; i += 1; continue
        m = re.match(r'!\[.*?\]\((.+?)\)', l)
        if m: picture(os.path.join(d, m.group(1))); gap(); i += 1; continue
        if l.startswith('```'):
            j = i + 1
            while j < len(L) and not L[j].startswith('```'): j += 1
            if l.strip() == '```견줌': compare(L[i + 1:j])
            else: box(L[i + 1:j], RESULT if after_result else CODE, 'mono')
            after_result = False; i = j + 1; continue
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
            kd = None if after_result or any(x.startswith('|') for x in buf) or not buf else kind_of(buf[0])
            if kd: labeled(buf, *kd); i = j; continue
            shade = RESULT if after_result else QUOTE; seg = []
            for x in buf + [None]:
                if x is not None and x.startswith('|') and (not seg or seg[-1].startswith('|')): seg.append(x); continue
                if seg and seg[0].startswith('|'):
                    table(seg) if len(seg) > 1 else box(seg, shade)
                    seg = []
                if x is None:
                    if seg: box(seg, shade)
                    break
                if seg and x.startswith('|'): box(seg, shade); seg = [x]
                else: seg.append(x)
            after_result = False; i = j; continue
        if l.startswith('**[그림') or l.startswith('**[표'): plain(l, 'cap', 'cap'); i += 1; continue
        if l.startswith('**실행 결과'): plain(l, 'label', 'label'); after_result = True; i += 1; continue
        if re.fullmatch(r'\*\*[^*]+\*\*', l.strip()): plain(l, 'h4', 'h4'); i += 1; continue
        if re.match(r'\d+\. ', l): para(l, 'lst'); i += 1; continue
        if l.startswith('- '): para('· ' + l[2:], 'lst'); i += 1; continue
        para(l); i += 1
# 표지
plain('생성형 AI와 프롬프트', 'cover', 'cover')
for q in PROTO: q.remove()
plain('콘텐츠 디자인에서 데이터 분석까지', 'center', 'h2')
plain(f'원고 초안 · {datetime.date.today().isoformat()} 묶음 · 제목은 임시', 'center', 'small')
para('이 파일은 머리말, 14개 장의 본문 초안, 부록을 한 권으로 묶은 것입니다. 글꼴, 판형, 쪽 나눔은 출판 양식이 정해진 뒤에 맞춥니다.', 'flat')
# 차례
p = head('차례', 'h1', 2)
plain('등장인물 소개', 'flat', 'toc'); plain('이 책을 읽는 법', 'flat', 'toc')
for name, chs in PARTS:
    plain(name, 'h4', 'h4')
    for c in chs: plain('　' + open(os.path.join(R, 'chapters', f'ch{c:02d}', '03_draft.md'), encoding='utf-8').readline().strip('# \n'), 'flat', 'toc')
plain('부록', 'h4', 'h4'); plain('　확인 문제 풀이', 'flat', 'toc'); plain('　용어 찾아보기', 'flat', 'toc')
chapter(0, os.path.join(R, 'chapters', 'front', '00_cast.md'))
chapter(0, os.path.join(R, 'chapters', 'front', '00_guide.md'))
for name, chs in PARTS:
    head(name, 'part', 1)
    for c in chs: chapter(c); print('장', c, stat['문단'], stat['표'], stat['그림'], flush=True)
head('부록', 'part', 1)
for f in ('a1_answers.md', 'a2_glossary.md'): chapter(0, os.path.join(R, 'chapters', 'back', f))
doc.tables.fix_page_overflow(scope="edited"); rep = doc.validate(); doc.save(OUT)
print(stat); print('검증:', (len(rep.errors), 'errors') if hasattr(rep, 'errors') else rep); print(OUT, os.path.getsize(OUT) // 1024, 'KB')
