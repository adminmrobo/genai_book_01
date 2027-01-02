import sys
from PIL import Image, ImageDraw, ImageFont
B='/tmp/expr/fruitfly-lab-expressions/images/'
F=lambda s,bold=False: ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'%('Bold' if bold else 'Regular'), s, index=1)
COL={'하루':'#6A4C93','주판봇':'#C8553D','초파리':'#2B6CB0','박사':'#2E7D5B','시아':'#444444','모아':'#B07A2B'}
DIR={'하루':'haru','주판봇':'jupanbot','초파리':'fruitfly','박사':'doctor','시아':'sia','모아':'moa'}
PW,PH,S=980,480,250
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
    im=Image.new('RGB',(PW,PH),'white'); d=ImageDraw.Draw(im); n=len(whos); s={1:S,2:190}.get(n,150)
    fw=n*s+(n-1)*6; fx=30 if side=='L' else PW-30-fw; fy=PH-s-56
    for i,(w,e) in enumerate(zip(whos,exprs)):
        f=face(w,e).resize((s,s),Image.LANCZOS); im.paste(f,(fx+i*(s+6),fy)); d.rounded_rectangle([fx+i*(s+6),fy,fx+i*(s+6)+s,fy+s],14,outline='#CCCCCC',width=2)
    name='·'.join(whos); nf=F(24,True); tw=d.textlength(name,font=nf); cx=fx+fw/2
    d.rounded_rectangle([cx-tw/2-14,fy+s+8,cx+tw/2+14,fy+s+44],16,fill=COL[whos[0]]); d.text((cx-tw/2,fy+s+10),name,font=nf,fill='white')
    bx0=fx+fw+50 if side=='L' else 30; bx1=PW-30 if side=='L' else fx-50
    tf=F(37); lines=wrap(d,text,tf,bx1-bx0-52); lh=52; bh=len(lines)*lh+48; by0=max(24,(PH-bh)//2-20); by1=by0+bh
    d.rounded_rectangle([bx0,by0,bx1,by1],30,fill='#FFFFFF',outline='#333333',width=4)
    ty=min(by1-40,max(by0+40,fy+60))
    tail=[(bx0+3,ty-18),(bx0-34,ty+6),(bx0+3,ty+18)] if side=='L' else [(bx1-3,ty-18),(bx1+34,ty+6),(bx1-3,ty+18)]
    d.polygon(tail,fill='#FFFFFF'); d.line([tail[0],tail[1],tail[2]],fill='#333333',width=4)
    for i,l in enumerate(lines): d.text((bx0+26,by0+20+i*lh),l,font=tf,fill='#111111')
    d.rectangle([0,0,PW-1,PH-1],outline='#333333',width=4); return im
def strip(panels,out,cols=2):
    ims=[panel(*p) for p in panels]; rows=(len(ims)+cols-1)//cols; g=16
    im=Image.new('RGB',(cols*PW+(cols+1)*g,rows*PH+(rows+1)*g),'white')
    for i,p in enumerate(ims): im.paste(p,(g+(i%cols)*(PW+g),g+(i//cols)*(PH+g)))
    im.save(out); print(out,im.size)
H,J,C,D=['하루'],['주판봇'],['초파리'],['박사']
def four(q,j,c,d,out,je='E16_proud',last=D,le=None,qe='E09_thinking',ce='E07_explaining'):
    strip([(H,[qe],q,'L'),(J,[je],j,'R'),(C,[ce],c,'L'),(last,le or ['E08_guiding']*len(last),d,'R')],out)
CH={
1:("'린넨 셔츠가 시원해요.' AI는 이 후기를 어떻게 읽고 답글을 쓰는 걸까요?","간단합니다! 사람처럼 뜻을 읽고, 넣어 둔 답을 꺼내 오는 것 아닙니까?","허허, 아니라네. 글을 조각으로 잘라 숫자로 바꾸고, 다음에 올 조각을 하나씩 고른다네.","이 장에서는 그 과정을 차례로 따라가 봅니다. 원리를 알면 무엇을 맡기고 무엇을 확인할지 보입니다."),
2:("'상품 설명 써 줘'라고 했더니 어느 가게에나 붙일 뻔한 글이 나왔어요. 왜죠?","저도 그렇게 넣었습니다. 짧게 쓸수록 빨리 끝나는 줄 알았습니다.","어떤 상품인지, 누가 읽는지, 얼마나 길게 쓸지를 알려 주지 않았으니 그렇다네.","이 장에서는 목적·맥락·형식에서 시작해 프롬프트의 핵심 기법을 익힙니다."),
3:("시험이 두 주 남았는데 수업 자료가 80쪽이에요. '이거 요약해 줘'라고 하면 될까요?","저도 그렇게 넣었습니다. 그런데 받은 글이 시험 공부에는 쓸모가 없었습니다.","목적과 맥락과 형식을 주지 않았기 때문이라네. 2장에서 배운 그대로지.","이 장에서는 2장의 기법을 대학 생활의 여섯 장면에 차례로 써 봅니다."),
4:("월요일 아침인데 메일이 열두 통, 오전에는 회의, 오후에는 주간 보고예요. AI에게 맡겨도 될까요?","메일을 통째로 붙여 넣으면 됩니다! 손님 이름과 전화번호도 함께!","잠깐. 넣은 글은 내 컴퓨터 밖으로 나간다네. 무엇을 넣을지 가리는 일이 먼저라네.","이 장에서는 넣어도 되는 것부터 가린 뒤, 메일·회의·보고에 쓰는 프롬프트를 써 봅니다."),
5:("'옷을 팔고 싶다.' 이 한 줄로 가게를 열 수 있을까요?","AI에게 '20~30대가 좋아할 가게를 만들어 줘'라고 하면 됩니다!","'20~30대'는 너무 넓다네. 그리고 AI가 그려 준 손님은 실제 손님이 아니라네.","이 장에서는 온결과 온쉼, 두 가게로 고객을 정하고 가게 설정 카드를 만듭니다."),
6:("아침마다 문의를 붙여 넣고 정책을 다시 적어요. 어제 잘 쓴 프롬프트는 어디로 갔을까요?","매일 새로 쓰면 됩니다! 저는 기억나는 대로 씁니다.","그러니 날마다 답이 달라지지. 볼 자료, 하지 말 일, 답의 꼴, 검사를 미리 갖춰 두어야 한다네.","이 장에서는 잘 쓴 프롬프트를 내일도, 다른 사람도 똑같이 쓰게 하는 틀을 만듭니다."),
7:("'가을 느낌 배너 만들어 줘'라고 했더니 낙엽이 흩날리는 숲길이 나왔어요. 옷이 없어요!","그림은 고운데요? 저는 그대로 올리려 했습니다.","옷도 없고 글자를 넣을 자리도 없다네. 주문이 넓으면 가장 흔한 그림이 나온다네.","이 장에서는 그림에서도 주문을 좁히는 법을 배웁니다."),
8:("그림 한 장은 잘 나왔어요. 그런데 캐릭터는 다음 그림에서도 같은 사람이어야 하잖아요?","마음에 들 때까지 다시 만들면 됩니다!","그릴 때마다 디자인이 바뀌지 않게 주문서 다섯 줄부터 채워야 한다네.","이 장에서는 저희가 모델이에요. 주문서, 실루엣, 형태, 색을 차례로 정해요."),
9:("같은 캐릭터인데 그림마다 얼굴이 조금씩 달라요. 어디가 달라진 걸까요?","'더 예쁘게'라고 다시 요청하겠습니다!","어디가 다른지 짚을 말이 있어야 한다네. 원 하나와 선 세 줄이면 눈, 코, 입의 자리가 잡힌다네.","이 장에서는 얼굴, 머리카락, 표정을 부품으로 나눠 적어요."),
10:("온결에 필요한 것은 옷을 입은 사람의 그림이에요. 그런데 받은 그림이 어딘가 어색해요.","'자연스럽게 서 있는 모습'이라고 적었는데 말입니다.","어깨선과 골반선, 주름이 시작되는 곳, 카메라의 자리를 적어야 한다네.","이 장에서는 몸, 옷, 카메라, 포즈를 정하고 콘티까지 짜요."),
11:("캐릭터 만드는 법은 익혔어요. 이제 온결의 얼굴을 만들 차례죠?","슬로건, 로고, 마스코트를 따로따로 하나씩 만들겠습니다!","따로 만들면 서로 어울리지 않는다네. 가게 설정 카드의 같은 말에서 출발해야 하네.","이 장에서는 슬로건, 로고, 마스코트 보풀이를 만듭니다."),
12:("눈에 보이는 자산은 갖췄어요. 귀에 들리는 것과 움직이는 것은 어떻게 만들죠?","광고 글을 그대로 넣어 읽히겠습니다! 숫자와 영어도 그대로!","눈으로 읽던 글이 귀로 들으면 어색해진다네. 숫자와 영어는 한글로 풀어 적게나.","이 장에서는 목소리, CM송, 광고 영상을 만들고 권리까지 확인합니다."),
13:("주문은 꾸준히 들어오는데, 이 장사가 남는 장사인지 모르겠대요.","주문 표 1,676줄을 AI에 붙여 넣고 '분석해 줘'라고 하겠습니다!","AI는 줄이 많아지면 세다가 틀린다네. 무엇을 셀지 정하고 센 숫자를 풀이하는 데 쓰게나.","이 장에서는 핵심 지표, 손익, 검색어를 읽습니다."),
14:("반품이 많고, 재고를 얼마나 둘지 모르겠고, 광고비를 어디에 쓸지도 모르겠대요.","'반품이 왜 많을까' 하고 AI에게 물어보겠습니다!","그것은 고민이지 질문이 아니라네. 가진 자료를 세면 답이 나오는 꼴로 좁혀야 하네.","이 장에서는 고객을 나누고 앞으로의 판매를 어림해 봅니다."),
}
JE={2:'E14_sheepish',3:'E14_sheepish',4:'E12_cheering',7:'E09_thinking',10:'E15_flustered'}
CE={4:'E20_sweat_drop'}
if __name__=='__main__':
    strip([(['하루'],['E09_thinking'],'주판봇은 계산하는 로봇이니까 알겠어요. 그런데 초파리 같은 해충이 왜 AI 책에 나오죠? 혹시 AI로 만든 살충제를 시험하는 건가요?','L'),
           (['초파리'],['E01_joy'],'허허! 살충제라니. 나는 시험당하러 온 것이 아니라 알려 주러 왔다네.','R'),
           (['초파리'],['E07_explaining'],'빛도 냄새도 내 뇌에 닿을 때는 같은 꼴의 신호가 된다네. AI가 글과 그림을 숫자로 바꾸는 것과 까닭이 같지. 흥미가 생기거든 딥러닝을 찾아보게나.','R'),
           (['시아','모아','하루'],['E04_surprise','E04_surprise','E04_surprise'],'아, AI 살충제 시험용이 아니었구나! 어쩐지 말이 통하는 것 같아서 이상했어요.','L')],sys.argv[1]+'/front/figures/comic_why_fruitfly.png')
    for n,(q,j,c,d) in CH.items():
        kw=dict(je=JE.get(n,'E16_proud'),ce=CE.get(n,'E07_explaining'))
        if n in (8,10): kw.update(last=['시아','모아'],le=['E01_joy','E01_joy'])
        if n==9: kw.update(last=['모아','시아'],le=['E01_joy','E01_joy'])
        four(q,j,c,d,f'{sys.argv[1]}/ch{n:02d}/figures/comic_ch{n:02d}.png',**kw)
