import sys,re; sys.path.insert(0,'/tmp/scripts'); sys.path.insert(0,'build'); import polite
for f in polite.files:
    if 'ch01' in f: continue
    L,out=polite.narrative_lines(f); c=0
    for k,l in out:
        if l.startswith(('#','>','-','|','*')) or len(l)<60: continue
        ss=re.split(r'(?<=[.?])\s+',l)
        best=None
        for i in range(len(ss)-2):
            w=ss[i:i+3]
            if all(len(x)<=30 and x.endswith('니다.') for x in w):
                best=' '.join(w); break
        if best: c+=1; print(f[9:13],'|',best)
    print('--',f[9:13],c)
