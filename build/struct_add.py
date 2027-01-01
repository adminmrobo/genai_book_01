import sys,re,os; sys.path.insert(0,'/tmp/scripts'); import sd
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/genai_book_01'
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def font(s): return ImageFont.truetype(F,s,index=1)
END="Art style: high-quality anime illustration, clean confident lineart, two-tone cel shading. Plain off-white background.\nAll characters are adults (women in their twenties unless stated) with adult faces and adult proportions of about 7 heads tall (horizontally longer eyes, a defined nose); never childlike.\nBroadcast-safe everyday clothing exactly as described; correct hands with five fingers; not resembling any real person or famous character; no text, letters, numbers or logos in the image."
NOTE="The guide colors only label the parts: eyebrows, eyes and hair keep the character's own natural colors. Do not add glasses, accessories or hair strands that are not described below.\n"
def parts(M,it,guide=True):
    kept=guide and (M.get('v1') or it.get('frb') in (False,'fr'))
    g1="The FIRST attached image is a structure guide (colored lines on white). Follow its positions, angles, sizes and framing exactly, but do NOT draw the guide lines, dots or colors in the final picture."
    g2=it.get('guide_en',M['guide_en']); note='' if kept else NOTE.strip()
    r="the SECOND attached image" if guide else "the attached image"
    match="Match the face, hair, colors and accessories of "+r
    ch=f"Character: {it['who']}. {match}; the clothes are as written here."
    fr=it['fr'] if it.get('fr') and not (kept and it.get('frb') is False) else ''
    end=END.replace("Plain off-white background.",it.get('bg',"Plain off-white background."))
    return dict(size="Illustration, vertical 2:3.",g1=g1,g2=g2,note=note,ch=ch,pr=[en for _,_,en in it['pr']],fr=fr,fix=it['fix'][1],end=end)
def full(p,guide=True):
    L=[p['size']]
    if guide: L.append(p['g1']+' '+p['g2']); 
    if guide and p['note']: L.append(p['note'])
    L.append(p['ch']); L+=p['pr']
    if p['fr']: L.append(p['fr'])
    L.append(p['fix']); L+=p['end'].split('\n'); return L
def fig(d,it,out):
    b=f'/tmp/site/drawing_lab_{d}/assets/'; P=[b+f"img/{it['img']}.webp",b+f"structure/{it['key']}_guide.png",b+f"img/{it['key']}_a.webp",b+f"img/{it['key']}_b.webp"]
    lab=['완성 그림','구도선','A: 글만 넣은 결과','B: 글과 구도선을 함께 넣은 결과']; H=600; ims=[]
    for p in P:
        im=Image.open(p).convert('RGB'); ims.append(im.resize((round(im.size[0]*H/im.size[1]),H),Image.LANCZOS))
    W=sum(i.size[0] for i in ims)+16*(len(ims)-1); s=Image.new('RGB',(W,H+46),'white'); dr=ImageDraw.Draw(s); x=0; f=font(22)
    for im,l in zip(ims,lab):
        s.paste(im,(x,0)); dr.rectangle([x,0,x+im.size[0]-1,H-1],outline=(200,205,210)); w=dr.textlength(l,font=f); dr.text((x+(im.size[0]-w)/2,H+10),l,font=f,fill=(40,45,55)); x+=im.size[0]+16
    s.save(out); return s.size
KO={
('11','cloak'):dict(t='별빛 망토의 시아: 삼각형 하나로 끝낸다',lead='머리부터 바닥까지가 하나의 삼각형이다.',n=['밑단 너비 ÷ 어깨 너비: 3.5배','검은색의 비율: 74%(머리카락까지 넣은 값)','강조: 목 아래의 보석 하나'],pr=['망토와 치마를 한 삼각형으로 묶는다','망토 안감에만 별을 넣는다','목 아래 보석 하나만 둔다'],fix='완성 그림은 손이 망토 안에 있어 작게 보면 팔이 사라진다. 두 손이 안감 앞에 보이게 한다',to='작화선생',why='머리가 짧은 인물에게서도 삼각형이 유지되는지 본다.',res='머리가 짧은 작화선생에게서도 삼각형이 유지되었다. B는 밑단의 너비까지 구도선과 겹쳐 삼각형이 넓고 안정되어 보인다. A는 삼각형이 좁다. 두 그림 모두 손이 안감 앞에서 또렷하게 보인다.'),
('03','calm'):dict(t='담담한 시아: 눈 사이가 좁을 때',lead='차분하고 집중한 인상을 주는 얼굴이다. 눈 사이를 재면 까닭이 보인다.',n=['눈 사이 ÷ 눈 너비: 0.77배','눈 높이: 정수리에서 66%(정수리가 0%, 턱끝이 100%다. 아래로 내려갈수록 앳되어 보인다)','눈 너비 ÷ 얼굴 너비: 0.32배'],pr=['정면이고 눈 높이는 수평이다','눈 사이를 눈 하나 너비까지 벌린다','힘을 뺀 입과 곧은 눈썹'],fix='완성 그림은 눈 사이가 눈 하나보다 좁다. 두 눈을 조금 바깥으로 옮긴다',to='눈 사이를 벌린 시아',why='간격만 바꿨을 때 인상이 부드러워지는지 본다.',res='눈 사이가 눈 너비의 0.77배에서 약 1.15배로 벌어졌다. 목표한 1배보다 조금 넓지만 인상은 부드러워졌다. 글만 넣은 A도 약 1.15배로 똑같이 벌어졌다. 이 요소는 글만으로도 옮겨졌다.'),
('03','profile'):dict(t='시아의 옆얼굴: 귀는 가운데보다 뒤',lead='옆얼굴에서 가장 자주 틀리는 귀의 자리를 본다.',n=['코끝에서 귀까지: 머리 앞뒤 길이의 59%(50%를 넘으면 귀가 가운데보다 뒤에 있다)','머리 앞뒤 ÷ 위아래: 0.96배(머리카락까지 넣은 값)','입술: 코끝과 턱끝을 이은 선 가까이'],pr=['왼쪽을 보는 완전한 옆모습','귀는 가운데보다 조금 뒤, 눈썹과 코 사이의 높이','이마, 코끝, 입술, 턱이 차례로 이어진다'],fix='완성 그림은 머리카락이 부풀어 뒤통수가 조금 크게 보인다. 머리카락을 뒤통수에 붙인다',to='뒤통수를 줄인 시아',why='뒤통수를 줄여도 귀의 자리가 유지되는지 본다.',res='B의 귀는 앞뒤 길이의 약 58% 자리로 완성 그림과 거의 같다. 줄이려던 뒤통수는 거의 줄지 않았다. 긴 머리카락이 덮고 있으면 머리뼈의 선만으로는 부피를 줄이기 어렵다. A의 귀도 약 58% 자리여서 둘의 차이가 거의 없다. 고친 줄이 듣지 않은 보기다.'),
('08','sad'):dict(t='슬픔: 눈물이 볼을 타고 흐른다',lead='눈은 기쁠 때처럼 감겼는데 눈썹과 입이 슬픔을 알려 준다.',n=['열쇠가 되는 신호: 안쪽이 올라간 눈썹과 눈물','눈썹의 기울기: 23도(안쪽이 높다. 화면 왼쪽 눈썹)','입의 높이 ÷ 얼굴 높이: 9%','눈물: 두 줄, 눈에서 턱까지'],pr=['꼭 감고 눈물을 흘린다','안쪽이 올라간다','네모나게 벌리고 떨린다'],fix='감은 눈이 위로 볼록하면 웃는 눈과 헷갈린다. 감은 눈꺼풀을 곧은 선에 가깝게 한다',to='모아',why='감은 눈을 곧게 바꾸면 슬픔이 더 또렷해지는지 본다.',res='둘 다 감은 눈 위로 눈썹 안쪽이 올라가 웃는 눈과 헷갈리지 않는다. 눈물이 흐르는 자리도 비슷하다. B의 입은 구도선보다 크게 벌어졌다.'),
('08','fear'):dict(t='공포: 입이 옆으로 당겨진다',lead='놀람과 눈은 비슷한데 눈썹과 입이 다르다.',n=['열쇠가 되는 신호: 옆으로 당겨진 입','입의 높이 ÷ 너비: 0.23배(놀람은 0.60배였다)','눈썹의 기울기: 17도(안쪽이 높다. 화면 오른쪽 눈썹)'],pr=['옆으로 당기고 떨린다','안쪽이 올라가 서로 가까워진다','크게 뜨고 굳는다'],fix='완성 그림은 볼의 붉은 기가 따뜻해 보여 공포가 약해진다. 붉은 기를 빼고 이마에 푸른 그늘을 넣는다',to='시아',why='붉은 기를 빼고 이마를 창백하게 하면 공포가 세지는지 본다.',res='B의 눈썹, 눈, 입이 구도선과 거의 겹친다. 한쪽으로 기운 입까지 옮겨졌다. 두 그림 모두 이마에 푸른 그늘이 생겨 공포가 세졌다.'),
('14','sit'):dict(t='다리를 꼰 모아: 겹친 다리 풀기',lead='다리가 겹치면 어느 쪽 무릎인지 헷갈리기 쉽다. 색으로 나눠 본다.',n=['어깨선: 거의 수평','골반선: 15도, 화면 왼쪽이 낮다','두 무릎의 높이 차: 머리 길이의 0.46배','올린 발: 아래 발보다 머리 0.5개만큼 높다'],pr=['왼다리를 오른다리 위에 올리고 앉는다','왼팔은 등받이에, 오른손은 무릎에 둔다','의자 다리까지 다 담는다'],fix='처음 요청문에는 오른손 이야기가 없어 AI가 알아서 무릎에 올렸다. 두 무릎이 따로 보이게 높이와 자리를 적는다',to='하루',why='치마 대신 바지를 입혀, 가려졌던 허벅지와 골반이 구도선대로 이어지는지 본다.',res='둘 다 다리를 꼬고 한 팔을 등받이에 걸쳤다. 의자의 높이와 발의 자리는 B가 구도선에 더 가깝다. B에는 요청문에 없던 흰 가운이 생겼다. 함께 넣은 기준 그림의 옷이 따라온 것이다.'),
('15','yaw'):dict(t='비스듬히 본 시아: 카메라가 옆으로 돌았다',lead='인물은 그대로 서 있고 카메라만 둘레를 돌면 어깨가 좁아진다.',n=['어깨 너비 ÷ 머리 높이: 1.1배(관절 사이로 잰 값)','45도 돌았을 때 남는 너비: 정면의 71%(계산한 값. 몸의 두께는 뺐다)','키 ÷ 머리 높이: 6.6배(카메라가 눈높이여서 비율이 바뀌지 않는다)'],pr=['카메라가 옆으로 45도 돌아간다','카메라는 가슴 높이','오른손을 허리에 올린다'],fix='완성 그림은 발이 거의 정면을 보고 있어 몸을 돌린 방향과 어긋난다. 발도 같은 쪽을 보게 한다',to='하루',why='몸, 얼굴, 발이 모두 같은 방향을 보는지 본다.',res='두 그림 모두 몸, 얼굴, 발이 같은 쪽을 본다. 다만 45도보다 더 돌아 거의 옆모습에 가깝다. 구도선에 어깨 너비를 넣었는데도 각도는 정확히 지켜지지 않았다.'),
('15','low'):dict(t='바닥에서 올려다본 모아: 구두가 머리보다 크다',lead='카메라가 바닥에 붙으면 가까운 발이 커지고 먼 얼굴이 작아진다.',n=['구두 바닥 ÷ 머리 높이: 2.8배(얼굴보다 구두가 먼저 보인다)','카메라의 눈높이: 아래에서 11%(지평선이 화면 아래쪽에 있다)','세로선: 위로 갈수록 모인다(나무와 몸이 함께 좁아진다)'],pr=['카메라를 바닥 가까이 내린다','앞발은 머리의 1.4배까지만 키운다','세로선이 위로 갈수록 모인다'],fix='완성 그림은 구두가 화면을 덮어 인물이 가려진다. 구도선의 발도 작게 고쳤다. 긴 바지를 입힌다',to='작화선생',why='발을 줄여도 올려다보는 힘이 남는지 본다.',res='발을 줄여도 나무와 몸이 위로 모여 올려다보는 힘이 남았다. B는 몸과 지평선의 자리가 구도선과 거의 겹친다. A에는 기준 그림에 있던 스케치북이 따라왔다.'),
}
LAB={'11':['옷의 큰 덩어리','안쪽 색','강조'],'03c':['기준선','눈','표정'],'03p':['기준선','귀','옆선'],'08s':['눈','눈썹','입'],'08f':['입','눈썹','눈'],'14':['자세','팔','범위'],'15y':['카메라의 방향','카메라의 높이','자세'],'15l':['카메라의 높이','크기','선']}
def item(c,nf,nt,d,k,lab,showfull):
    M=sd.load(d).META; it=next(x for x in sd.load(d).ITEMS if x['id']==k); ko=KO[(d,k)]; p=parts(M,it)
    fn=f'site{d}_{it["key"]}_set.png'; fig(d,it,f'{R}/chapters/ch{c:02d}/figures/{fn}')
    o=[f'**{ko["t"]}**','',ko['lead'],'',f'**[그림 {c}-{nf}] {ko["t"].split(":")[0]}: 완성 그림, 구도선, 옮겨 만든 두 결과**','',f'![그림 {c}-{nf}](figures/{fn})','','구도선에서 잰 값은 다음과 같다.','']+['- '+x for x in ko['n']]+['',
      f'이 값을 문장으로 옮겨 다른 인물({ko["to"]})에게 넣는다. {ko["why"]}','',f'**[표 {c}-{nt}] {ko["t"].split(":")[0]}: 프롬프트를 요소로 나눈 것**','','| 요소 | 하려는 것 | 실제로 넣은 줄 |','|---|---|---|',
      '| 구도선 | 첫째 첨부 그림이 구도선임을 알린다. 자리와 각도는 따르되 선과 색은 그리지 말라고 한다 | '+p['g1']+' (뒤에 색의 뜻을 적은 문장이 이어진다) |',
      '| 인물 | 누구를 그리는지와 옷. 둘째 첨부 그림의 얼굴과 머리와 색을 따르게 한다 | '+p['ch']+' |']
    for l,kk,en in zip(lab,ko['pr'],p['pr']): o.append(f'| {l} | {kk} | {en} |')
    if p['fr']: o.append(f'| 범위 | 그림에 담을 범위 | {p["fr"]} |')
    o.append(f'| 고친 곳 | {ko["fix"]} | {p["fix"]} |')
    e=p['end'].split('\n'); o.append(f'| 화풍과 배경 | 그림의 꼴과 배경 | {e[0]} |'); o.append(f'| 지킬 것 | 어른으로 그린다, 손가락은 다섯, 실제 사람이나 이름난 캐릭터를 닮지 않게, 글자 없음 | {e[1]} {e[2]} |')
    o+=['']
    if showfull:
        o+=['요소를 줄마다 하나씩 이으면 실제로 넣은 프롬프트가 된다. 아래가 B에 넣은 글의 전문이다. 줄의 머리에 붙은 `Character:`, `Framing:`, `Art style:` 같은 이름이 요소를 나누는 구분 기호다.','','```']+full(p)+['```','','A에는 같은 글에서 구도선을 말하는 첫 줄을 빼고 넣었고, 그림은 인물의 기준 그림 한 장만 붙였다.','']
    o+=[f'**결과 점검.** {ko["res"]}','']
    return o
def put(c,blocks):
    p=f'{R}/chapters/ch{c:02d}/03_draft.md'; L=open(p,encoding='utf-8').read().split('\n'); i=next(k for k,l in enumerate(L) if l.startswith('### 이 장의 정리와 확인 문제'))
    L[i:i]=blocks+['']; open(p,'w',encoding='utf-8').write('\n'.join(L))
def nums(c):
    s=open(f'{R}/chapters/ch{c:02d}/03_draft.md',encoding='utf-8').read(); return len(re.findall(r'\*\*\[그림 \d+-\d+\]',s))+1,len(re.findall(r'\*\*\[표 \d+-\d+\]',s))+1
