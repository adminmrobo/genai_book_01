import sys
from PIL import Image, ImageDraw, ImageFont
B='/tmp/expr/fruitfly-lab-expressions/images/'
F=lambda s,bold=False: ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'%('Bold' if bold else 'Regular'), s, index=1)
COL={'하루':'#6A4C93','주판봇':'#C8553D','초파리':'#2B6CB0','박사':'#2E7D5B','시아':'#444444','모아':'#B07A2B'}
DIR={'하루':'haru','주판봇':'jupanbot','초파리':'fruitfly','박사':'doctor','시아':'sia','모아':'moa'}
PW,PH,S=980,430,250
def wrap(d,text,font,w):
    out=[]
    for para in text.split('\n'):
        line=''
        for tok in para.split(' '):
            t=(line+' '+tok).strip()
            if d.textlength(t,font=font)<=w: line=t
            else: out.append(line); line=tok
        out.append(line)
    return out
def face(who,expr):
    a=Image.open(f'{B}{DIR[who]}/{expr}.png').convert('RGBA').resize((S,S),Image.LANCZOS); bg=Image.new('RGBA',(S,S),'white'); bg.alpha_composite(a); return bg.convert('RGB')
def panel(whos,exprs,text,side='L'):
    im=Image.new('RGB',(PW,PH),'white'); d=ImageDraw.Draw(im); n=len(whos); s=S if n==1 else 190
    fw=n*s+(n-1)*6; fx=30 if side=='L' else PW-30-fw; fy=PH-s-56
    for i,(w,e) in enumerate(zip(whos,exprs)):
        f=face(w,e).resize((s,s),Image.LANCZOS); im.paste(f,(fx+i*(s+6),fy)); d.rounded_rectangle([fx+i*(s+6),fy,fx+i*(s+6)+s,fy+s],14,outline='#CCCCCC',width=2)
    name='·'.join(whos); nf=F(24,True); tw=d.textlength(name,font=nf); cx=fx+fw/2
    d.rounded_rectangle([cx-tw/2-14,fy+s+8,cx+tw/2+14,fy+s+44],16,fill=COL[whos[0]]); d.text((cx-tw/2,fy+s+10),name,font=nf,fill='white')
    bx0=fx+fw+50 if side=='L' else 30; bx1=PW-30 if side=='L' else fx-50
    tf=F(30); lines=wrap(d,text,tf,bx1-bx0-56); lh=44; bh=len(lines)*lh+48; by0=max(24,(PH-bh)//2-20); by1=by0+bh
    d.rounded_rectangle([bx0,by0,bx1,by1],30,fill='#FFFFFF',outline='#333333',width=4)
    ty=min(by1-40,max(by0+40,fy+60))
    tail=[(bx0+3,ty-18),(bx0-34,ty+6),(bx0+3,ty+18)] if side=='L' else [(bx1-3,ty-18),(bx1+34,ty+6),(bx1-3,ty+18)]
    d.polygon(tail,fill='#FFFFFF'); d.line([tail[0],tail[1],tail[2]],fill='#333333',width=4)
    for i,l in enumerate(lines): d.text((bx0+28,by0+22+i*lh),l,font=tf,fill='#111111')
    d.rectangle([0,0,PW-1,PH-1],outline='#333333',width=4); return im
def strip(panels,out,cols=2):
    ims=[panel(*p) for p in panels]; rows=(len(ims)+cols-1)//cols; g=16
    im=Image.new('RGB',(cols*PW+(cols+1)*g,rows*PH+(rows+1)*g),'white')
    for i,p in enumerate(ims): im.paste(p,(g+(i%cols)*(PW+g),g+(i//cols)*(PH+g)))
    im.save(out); print(out,im.size)
if __name__=='__main__':
    strip([(['하루'],['E09_thinking'],'주판봇은 계산하는 로봇이니까 알겠어요. 그런데 초파리 같은 해충이 왜 AI 책에 나오죠? 혹시 AI로 만든 살충제를 시험하는 건가요?','L'),
           (['초파리'],['E01_joy'],'허허! 살충제라니. 나는 시험당하러 온 것이 아니라 알려 주러 왔다네.','R'),
           (['초파리'],['E07_explaining'],'빛도 냄새도 내 뇌에 닿을 때는 같은 꼴의 신호가 된다네. AI가 글과 그림을 숫자로 바꾸는 것과 까닭이 같지. 흥미가 생기거든 딥러닝을 찾아보게나.','R'),
           (['시아','모아','하루'],['E04_surprise','E04_surprise','E04_surprise'],'아, AI 살충제 시험용이 아니었구나! 어쩐지 말이 통하는 것 같아서 이상했어요.','L')],'/tmp/comic/comic_why_fruitfly.png')
