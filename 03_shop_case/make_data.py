"""가상 패션 쇼핑몰 '온결' 실습 데이터 만들기. 난수 씨앗을 고정해 언제 돌려도 같은 결과가 나온다.
쓰는 법: python3 make_data.py <저장할 폴더>"""
import csv, random, sys, datetime as dt
out = sys.argv[1]; rnd = random.Random(20261231)
P = [("P01","린넨 셔츠",39000,0.20,0.10),("P02","와이드 슬랙스",49000,0.20,0.22),("P03","니트 가디건",59000,0.16,0.08),
     ("P04","코튼 티셔츠",19000,0.24,0.05),("P05","데님 팬츠",55000,0.14,0.18),("P06","트렌치 코트",129000,0.06,0.12)]
CH = [("검색",0.030,0),("SNS 광고",0.012,420),("직접 방문",0.045,0),("오픈마켓",0.022,150)]  # 길, 구매 전환 비율, 방문 1회당 광고비(원)
BASE = {"검색":156,"SNS 광고":270,"직접 방문":78,"오픈마켓":183}
REASON = {"P02":["사이즈가 큼","사이즈가 작음","기장이 김"],"P05":["사이즈가 작음","색이 사진과 다름"],"*":["단순 변심","색이 사진과 다름","사이즈가 작음","배송 지연"]}
d0, d1 = dt.date(2026,9,1), dt.date(2026,11,30)
visits, orders, oid, cust = [], [], 0, 0
old = []
day = d0
while day <= d1:
    m = day.month; wk = 1.25 if day.weekday()>=5 else 1.0
    season = {9:1.0,10:1.12,11:1.3}[m]
    for ch, cv, cost in CH:
        v = int(BASE[ch]*wk*season*rnd.uniform(0.85,1.15))
        visits.append([day.isoformat(), ch, v, v*cost])
        n = sum(1 for _ in range(v) if rnd.random() < cv)
        for _ in range(n):
            oid += 1
            if old and rnd.random() < (0.38 if ch=="직접 방문" else 0.12): c = rnd.choice(old)
            else: cust += 1; c = f"C{cust:05d}"; old.append(c)
            w = [x[3]*(1.6 if (x[0] in("P03","P06") and m==11) else 0.6 if (x[0]=="P01" and m==11) else 1) for x in P]
            pid,name,price,_,rr = rnd.choices(P, weights=w)[0]
            qty = 2 if rnd.random()<0.12 else 1
            ret = rnd.random() < rr*(1.3 if ch=="SNS 광고" else 1.0)
            why = rnd.choice(REASON.get(pid, REASON["*"])) if ret else ""
            orders.append([f"O{oid:05d}", day.isoformat(), c, pid, name, qty, price, qty*price, ch, "예" if ret else "아니오", why])
    day += dt.timedelta(days=1)
def save(fn, head, rows):
    with open(f"{out}/{fn}","w",newline="",encoding="utf-8-sig") as f: w=csv.writer(f); w.writerow(head); w.writerows(rows)
save("products.csv",["상품번호","상품명","가격"],[[a,b,c] for a,b,c,_,_ in P])
save("visits_daily.csv",["날짜","들어온 길","방문 수","광고비"],visits)
save("orders.csv",["주문번호","날짜","고객번호","상품번호","상품명","수량","가격","주문금액","들어온 길","반품","반품 사유"],orders)
T = [("린넨 셔츠",[30,22,9]),("와이드 슬랙스",[26,28,31]),("니트 가디건",[8,24,46]),("트렌치 코트",[5,19,33]),("오버핏 셔츠",[14,13,10]),("출근룩",[21,25,27]),("슬랙스 기장",[9,12,15]),("가디건 보풀",[2,6,14])]
save("search_terms.csv",["검색어","9월","10월","11월"],[[t]+[int(x*rnd.uniform(9,11)) for x in v] for t,v in T])
R = [("린넨 셔츠",5,"시원하고 구김이 생각보다 적어요."),("린넨 셔츠",3,"비침이 조금 있어서 안에 받쳐 입어야 해요."),("와이드 슬랙스",2,"평소 사이즈로 샀는데 허리가 커서 반품했어요."),("와이드 슬랙스",4,"핏은 예쁜데 기장이 길어서 수선했어요."),("와이드 슬랙스",5,"출근할 때 매일 입어요. 편합니다."),("니트 가디건",5,"두께가 적당하고 색이 사진과 같아요."),("니트 가디건",3,"몇 번 입으니 보풀이 생겨요."),("코튼 티셔츠",4,"가격 대비 원단이 좋아요."),("데님 팬츠",2,"사진보다 색이 진해요. 사이즈도 작게 나왔어요."),("데님 팬츠",4,"탄탄하고 오래 입을 것 같아요."),("트렌치 코트",5,"가격은 있지만 마감이 좋아요."),("트렌치 코트",3,"배송이 일주일 걸렸어요.")]
save("reviews.csv",["상품명","별점","후기"],R)
