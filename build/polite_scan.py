import re,glob,collections,sys
R='/home/claude/genai_book_01/chapters'
files=sorted(glob.glob(R+'/ch*/03_draft.md'))+[R+'/front/00_guide.md',R+'/back/a1_answers.md']
def narrative_lines(path):
    L=open(path,encoding='utf-8').read().split('\n'); out=[]; code=False; i=0; after=False
    while i<len(L):
        l=L[i]
        if l.startswith('```'): code=not code; i+=1; continue
        if code or l.startswith('|') or l.startswith('#') or l.startswith('![') or not l.strip(): 
            if l.startswith('**실행 결과'): after=True
            i+=1; continue
        if l.startswith('**실행 결과'): after=True; i+=1; continue
        if l.startswith('>'):
            j=i
            while j<len(L) and L[j].startswith('>'): j+=1
            first=L[i]
            if re.match(r'> \*\*(해 보기|이 장을 읽고 나면|이 장에서 만든 것|더 해 보기)',first) and not after:
                out+=[(k,L[k]) for k in range(i,j)]
            after=False; i=j; continue
        if l.startswith('**[그림') or l.startswith('**[표'): i+=1; continue
        out.append((i,l)); i+=1
    return L,out
def mask(s):
    segs=[]; 
    def rep(m): segs.append(m.group(0)); return f'\x00{len(segs)-1}\x00'
    s=re.sub(r'"[^"]*"|“[^”]*”|`[^`]*`',rep,s); return s,segs
def unmask(s,segs): return re.sub(r'\x00(\d+)\x00',lambda m:segs[int(m.group(1))],s)
FIN=re.compile(r'([가-힣]+)(다)(?=(\)?[.?!]?)(\s|$|\*\*|\x00))')
if __name__=='__main__':
    cnt=collections.Counter()
    for f in files:
        L,out=narrative_lines(f)
        for k,l in out:
            s,segs=mask(l)
            for m in re.finditer(r'([가-힣]+다)(?=\)?[.?](\s|$|\*\*)|\)?$)',s): cnt[m.group(1)]+=1
            for m in re.finditer(r'([가-힣]+[자까가나])(?=[.?](\s|$))',s): cnt['Q:'+m.group(1)]+=1
    def jong(ch): return (ord(ch)-0xAC00)%28
    cats=collections.defaultdict(list)
    for w,c in cnt.items():
        if w.startswith('Q:'): cats['Q'].append((c,w[2:])); continue
        st=w[:-1]; j=jong(st[-1]) if st and '가'<=st[-1]<='힣' else -1
        key='ida' if w.endswith('이다') else 'hada' if w.endswith('하다') else 'n' if j==4 else 'ss' if j==20 else 'vowel' if j==0 else 'l' if j==8 else 'cons'
        cats[key].append((c,w))
    for k in cats:
        v=sorted(cats[k],reverse=True); print('==',k,len(v),sum(c for c,_ in v)); print(' '.join(f'{w}{c}' for c,w in (v if k in('vowel','l','cons','Q','hada','ida') else v[40:])))
