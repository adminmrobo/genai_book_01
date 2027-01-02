# 1장에서 정한 구성을 2~14장에 넓힌다.
import sys,re,glob; sys.path.insert(0,'build'); sys.path.insert(0,'/tmp/scripts'); import polite
from haruq import Q
T={}   # '11.4.5' -> 새 제목
def newtitle(t):
    if t and t[-1] in '다가까':
        u=polite.line(t+'.'); u=u[:-1] if u.endswith('.') else u
        u=re.sub(r'는가요$','나요?',u); u=re.sub(r'(인가|ㄹ까|을까|까)요$',r'\1요?',u)
        if u.endswith(('가','까')): u+='요?'
        return u
    return t
files=[f'chapters/ch{n:02d}/03_draft.md' for n in range(2,15)]
S={f:open(f,encoding='utf-8').read() for f in files}
for f in files:
    for m in re.finditer(r'^### (\d+\.\d+\.\d+) (.+)$',S[f],flags=re.M): T[m.group(1)]=newtitle(m.group(2).strip())
stat={}
def c(k,n=1): stat[k]=stat.get(k,0)+n
others=['chapters/ch01/03_draft.md','chapters/front/00_guide.md','chapters/back/a1_answers.md','chapters/back/a2_glossary.md']
for f in others: S[f]=open(f,encoding='utf-8').read()
def ref(m):
    k=m.group(1)
    if k not in T: c('못 찾은 참조'); return m.group(0)
    c('참조'); sec='.'.join(k.split('.')[:2]); return f"{sec}절 '{T[k]}'"
for f in S:
    s=S[f]
    if f in files:
        s=re.sub(r'^### (\d+\.\d+\.\d+) .+$',lambda m:(c('소절 제목'),'### '+T[m.group(1)])[1],s,flags=re.M)
    s=re.sub(r'(?<![\d.])(\d+\.\d+\.\d+)절',ref,s)
    if f in files:
        n=int(re.search(r'ch(\d+)',f).group(1))
        # 하루의 물음
        def hq(m):
            k=m.group(1)
            if k not in Q: c('물음 없음'); return m.group(0)
            c('하루의 물음'); return m.group(0)+'\n\n> **하루의 물음**\n> '+Q[k]
        s=re.sub(r'^## (\d+\.\d+) .+$',hq,s,flags=re.M)
        # 초파리의 점검
        s=re.sub(r'^\*\*결과 점검\.\*\* (.+)$',lambda m:(c('초파리의 점검'),'> **초파리의 점검**\n> '+m.group(1))[1],s,flags=re.M)
        # 주판봇
        s=re.sub(r'^\*\*처음 쓴 프롬프트\*\*',lambda m:(c('주판봇 프롬프트'),'**주판봇이 처음 쓴 프롬프트**')[1],s,flags=re.M)
        s=re.sub(r'^\*\*실행 결과 · 처음 쓴 프롬프트\*\*',lambda m:(c('주판봇 프롬프트'),'**실행 결과 · 주판봇이 처음 쓴 프롬프트**')[1],s,flags=re.M)
        # 해 보기
        who=['시아','모아']; k=[0]
        def hb(m): k[0]+=1; c('해 보기'); return f"> **{m.group(1)} · {who[(k[0]-1)%2]}와 함께**"
        s=re.sub(r'^> \*\*(해 보기 \d+-\d+)\*\*',hb,s,flags=re.M)
        # 박사
        s=re.sub(r'^> \*\*이 장에서 만든 것\*\*',lambda m:(c('박사의 정리'),'> **박사의 정리: 이 장에서 만든 것**')[1],s,flags=re.M)
        m=re.search(r'^\*\*이 장을 가게 일에 쓰는 곳\.\*\* (.+)\n((?:- .+\n)+)',s,flags=re.M)
        if m:
            box='> **박사의 실무 메모: 이 장을 가게 일에 쓰는 곳**\n> '+m.group(1)+'\n'+''.join('> '+x+'\n' for x in m.group(2).strip().split('\n'))
            s=s[:m.start()]+box+s[m.end():]; c('박사의 실무 메모')
        # 장 첫 쪽: 만드는 것
        m=re.search(r'^> \*\*박사의 정리: 이 장에서 만든 것\*\*\n((?:> .*\n?)+)',s,flags=re.M)
        if m and '이 장에서 만드는 것' not in s:
            body=m.group(1).rstrip('\n'); a=s.index('> **이 장을 읽고 나면**')
            s=s[:a]+'> **이 장에서 만드는 것**\n'+body+'\n\n'+s[a:]; c('첫 쪽 상자')
    S[f]=s
for f in S: open(f,'w',encoding='utf-8').write(S[f])
print(stat)
