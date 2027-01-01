import re,sys,glob,collections
sys.path.insert(0,'/tmp/scripts'); from polite_scan import narrative_lines, mask, unmask, R
files=sorted(glob.glob(R+'/ch*/03_draft.md'))+[R+'/front/00_guide.md',R+'/back/a1_answers.md',R+'/back/a2_glossary.md']
def jong(ch): return (ord(ch)-0xAC00)%28
def setj(ch,j): return chr(ord(ch)-jong(ch)+j)
ADJ={'다르','크','빠르','비싸','바르','이르'}
NOUN_I={'차이','높이','사이','보풀이','가랑이','길이','넓이','깊이','나이','아이','종이'}
log=collections.Counter()
def conv(w):
    st=w[:-1]
    if not st or not ('가'<=st[-1]<='힣'): return w
    if w=='는다': return '늡니다'
    if w.endswith('아니다'): return st[:-1]+'닙니다'
    if w.endswith('이다'):
        return st+'입니다' if st in NOUN_I or any(st.endswith(n) for n in NOUN_I) else st[:-1]+'입니다'
    if w.endswith('하다'): return st[:-1]+'합니다'
    j=jong(st[-1])
    if j==4:
        if st.endswith('는') and len(st)>1: return st[:-1]+'습니다'
        return st[:-1]+setj(st[-1],17)+'니다'
    if j==0:
        if any(st.endswith(a) for a in ADJ): return st[:-1]+setj(st[-1],17)+'니다'
        return st+'입니다'
    if j==8: return st[:-1]+setj(st[-1],17)+'니다'
    return st+'습니다'
def hort(w):
    st=w[:-1]; j=jong(st[-1])
    if j==0: return st[:-1]+setj(st[-1],17)+'시다'
    if j==8: return st[:-1]+setj(st[-1],17)+'시다'
    return st+'읍시다'
END=r'(?=\)?[.?](?:\s|$|\*\*|\)|\x00)|\)?$)'
def line(l):
    s,segs=mask(l)
    def r1(m): n=conv(m.group(1)); log[m.group(1)+'→'+n]+=1; return n
    s=re.sub(r'([가-힣]+다)'+END,r1,s)
    s=re.sub(r'(\x00\d+\x00|[0-9A-Za-z%\]])다'+END,lambda m:m.group(1)+'입니다',s)
    def r2(m): n=hort(m.group(1)); log[m.group(1)+'→'+n]+=1; return n
    s=re.sub(r'([가-힣]+자)(?=[.](?:\s|$))',r2,s)
    s=re.sub(r'([가-힣]+(?:ㄹ까|[가-힣]까|인가|는가|은가|운가|른가))(?=[.?](?:\s|$))',lambda m:m.group(1)+'요',s)
    s=re.sub(r'(까요|가요)\.(?=\s|$)',r'\1?',s)
    return unmask(s,segs)
if __name__=='__main__':
    dry='--dry' in sys.argv; n=0
    for f in files:
        L,out=narrative_lines(f)
        for k,l in out:
            nl=line(l)
            if nl!=l: n+=1; L[k]=nl
        if not dry: open(f,'w',encoding='utf-8').write('\n'.join(L))
    print('바뀐 줄',n,'바뀐 낱말 종류',len(log),'횟수',sum(log.values()))
    if dry:
        import random; random.seed(1)
        for k in random.sample(list(log),70): print(k,end=' | ')
