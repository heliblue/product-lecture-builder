# 사용: python3 data/topic_rounds/report/make_xlsx.py HH:MM  → 최종보고.xlsx(파일 하나) 다시 생성. 생성 뒤 xlsx 스킬의 recalc.py로 수식 재계산
import csv, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
import subprocess,datetime,zoneinfo
ROOT=subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip()
D=ROOT+'/data/topic_rounds/'
TODAY=datetime.datetime.now(zoneinfo.ZoneInfo('Asia/Seoul'))
OUT=D+'최종보고.xlsx'  # 파일 하나만 유지. 날짜·시간 추적은 '시간별_기록'·'일자별_요약' 시트
STAMP=sys.argv[1] if len(sys.argv)>1 else ''
ev=list(csv.DictReader(open(D+'events.csv',encoding='utf-8-sig')))
ide=list(csv.DictReader(open(D+'ideas.csv',encoding='utf-8-sig')))
F='Arial'
H=Font(name=F,bold=True,color='FFFFFF'); HF=PatternFill('solid',fgColor='305496')
B=Font(name=F); BB=Font(name=F,bold=True); T=Font(name=F,bold=True,size=14)
thin=Side(style='thin',color='BFBFBF'); BOX=Border(left=thin,right=thin,top=thin,bottom=thin)
WR=Alignment(wrap_text=True,vertical='top')
wb=Workbook()
def sheet(name,first=False):
    ws=wb.active if first else wb.create_sheet()
    ws.title=name; return ws
def header(ws,row,cols,widths=None):
    for j,c in enumerate(cols,1):
        x=ws.cell(row=row,column=j,value=c); x.font=H; x.fill=HF; x.alignment=Alignment(wrap_text=True,vertical='center'); x.border=BOX
    if widths:
        for j,w in enumerate(widths,1): ws.column_dimensions[chr(64+j)].width=w
def put(ws,row,vals,bold=False):
    for j,v in enumerate(vals,1):
        x=ws.cell(row=row,column=j,value=v); x.font=BB if bold else B; x.alignment=WR; x.border=BOX
    return row+1

# ---- data sheets first (built later in order, but referenced by name) ----
N=len(ev)+1
E=f"이벤트!$C$2:$C${N}"
# 1 요약
ws=sheet('1_숫자요약',True)
ws['A1']='주제 순환 루프 최종 보고 ('+TODAY.strftime('%Y-%m-%d')+' 기준)'; ws['A1'].font=T
ws['A2']=f'숫자는 이벤트·장부 시트에서 수식으로 계산됨. 기준 시각 {STAMP} KST'; ws['A2'].font=Font(name=F,italic=True,color='595959')
header(ws,4,['항목','값','설명'],[34,16,70])
cnt=lambda k:f'=COUNTIF({E},"{k}")'
rows=[('라운드 수',f'=MAX(장부!$C$2:$C${len(ide)+1})','R01부터 마지막 라운드까지'),
('후보 생성',cnt('생성'),'라운드당 20개'),
('중복(D-DUP)',cnt('중복'),'장부에 같은 원리 소재가 이미 있음'),
('중복 비율','=B7/B6','중복 ÷ 후보'),
('1차 통과(10점 이상, 0점 관문 없음)',cnt('1차통과'),'서로 다른 소재 9개'),
('반박 검수 탈락',cnt('반박탈락'),'events.csv 기준'),
('생존확정',cnt('생존확정'),'T-0088 유튜브 꾹 눌러 2배속'),
('재심 강등',cnt('재심강등'),'T-0088: 절약 시간 출처 없음(G6=0) → 9점'),
('최종 챔피언',f'=COUNTIF({E},"챔피언진입")-COUNTIF({E},"재심강등")','합격 소재 0개'),
('트랙 B(구매 필요, 챔피언 제외)',f'=COUNTIF(장부!$G$2:$G${len(ide)+1},"B")','제휴 후보')]
r=5
for a,b,c in rows: r=put(ws,r,[a,b,c])
ws['B8'].number_format='0.0%'
for rr in range(5,r):
    if rr!=8: ws.cell(rr,2).number_format='#,##0'
ws['B13'].font=Font(name=F,bold=True,color='C00000')
r+=1; ws.cell(r,1,'관문별 평균 점수(1차 채점, 만점 2)').font=BB; r+=1
header(ws,r,['관문','평균','뜻']); r+=1
gm={'G1':'한 문장 이해','G2':'새로움(몰랐던 정보)','G3':'매주 겪는 상황','G4':'행동 크기(3터치·무료)','G5':'그날 확인','G6':'혜택 크기(회당 1만원·월 5천원·하루 10분)'}
mask=lambda col:(f'((이벤트!$C$2:$C${N}="1차탈락")+(이벤트!$C$2:$C${N}="중복")+(이벤트!$C$2:$C${N}="제외")+(이벤트!$C$2:$C${N}="1차통과"))*(이벤트!${col}$2:${col}${N}<>"")')
for k,col in zip(gm,'DEFGHI'):
    f=f'=SUMPRODUCT({mask(col)}*이벤트!${col}$2:${col}${N})/SUMPRODUCT({mask(col)})'
    put(ws,r,[k,f,gm[k]]); ws.cell(r,2).number_format='0.00'
    if k in('G3','G6'): ws.cell(r,2).font=Font(name=F,bold=True,color='C00000')
    r+=1
r+=1
ws.cell(r,1,'해석').font=BB; r+=1
for s in ['합격선(10/12, 0점 관문 없음)을 끝까지 넘은 소재가 없다. 막힌 곳은 G3(매주 겪는 상황)와 G6(혜택 크기) 두 관문.',
          '18시 이후 장부가 1,000개를 넘으면서 중복(D-DUP)이 1위 사유가 됐다.',
          '반복된 패턴: 돈이 크면 드문 일(국내선 노쇼 1.5만원, 퇴직연금 평균 225만원), 매주 겪으면 돈이 작다(택시 할증 960원, 조조할인 310원).']:
    c=ws.cell(r,1,s); c.font=B; ws.merge_cells(start_row=r,start_column=1,end_row=r,end_column=3); c.alignment=WR; ws.row_dimensions[r].height=30; r+=1

# 2 챔피언
ws=sheet('2_챔피언')
header(ws,1,['순위','ID','주제','점수','상태'],[8,10,50,8,50])
put(ws,2,['-','-','없음','-','생존확정 소재 0개'])
put(ws,4,['참고','T-0088','유튜브 화면 꾹 눌러 2배속',9,'유일한 생존확정이었으나 전체 재심(review_05)에서 G6=0으로 강등. R68 재검증에서도 출처 없음'])

# 3 상위3 카드 개요
ws=sheet('3_상위3_카드개요')
ws['A1']='챔피언이 없어 합격선 바로 아래(9점) 근접작 3개로 대신함. 통과작이 아니므로 게시 전 "막힌 점"을 먼저 풀어야 함. 텍스트만(이미지 없음)'; ws['A1'].font=BB
ws.merge_cells('A1:G1'); ws['A1'].alignment=WR; ws.row_dimensions[1].height=32
header(ws,3,['ID','주제(검증)','막힌 점','1장 훅','2장 통념','3장 사실','4장 행동','5장 근거·반대'],[9,24,30,18,24,36,24,32])
top=[('T-0088','유튜브 꾹 누르면 2배속 (9점, 원문확인)','하루 몇 분을 아끼는지 출처 없음(G6=0)','꾹 누르면 2배속','빨리 보려면 설정→재생 속도를 바꿔야 한다','영상을 길게 누르는 동안만 2배속, 손 떼면 원래 속도(구글 고객센터)','지루한 구간에서 화면 길게 누르기','공식 기능 / 이미 아는 사람이 많을 수 있음, 절약 시간은 숫자로 안 씀'),
('T-0426','쿠팡이츠 와우, 한집배달 대신 묶음배달 (9점, 보도2곳일치)','1,490원은 서울 최고값, 월 5,960원은 주 1회 가정 계산값 → 과장 판정(D-A4). 지역별 890~1,490원','주문마다 최대 1,490원(지역별 표기)','와우회원이면 배달비는 늘 0원','2026.12 한집배달 할인 종료, 지역별 890~1,490원. 묶음배달은 와우 무료 유지(바이라인·리틀빗)','주문 화면 배달 방식에서 묶음배달 선택','묶음배달은 더 늦음, 와우 유료회원 한정'),
('T-0158','보일러 설정 1℃ 낮추기 (9점, 보도1곳)','효과가 고지서로만 보임(G5=1). 월 약 5,150원은 같은 매체 기사 2건뿐','1도에 월 5천원','1℃ 차이로는 요금이 거의 안 바뀐다','1℃ 낮추면 약 7% 절감(에너지공단 인용 보도), 서울 도시가스 단가 환산 월 약 5,150원','조절기 아래 버튼 1번','단열·난방 방식에 따라 다름, 지역난방 해당 없음 / 에너지공단 원문 재확인 필요')]
r=4
for t in top: r=put(ws,r,list(t)); ws.row_dimensions[r-1].height=75

# 4 사유코드
ws=sheet('4_사유코드_조합')
header(ws,1,['사유코드','건수','뜻'],[12,10,60])
codes=[('D-DUP','장부에 같은 원리 소재가 이미 있음'),('D-G3','매주 겪는 상황 아님(대상 좁음·연 1회)'),('D-G6','혜택 크기 미달 또는 숫자 출처 없음'),('D-G4','행동이 큼(가입·인증·앱 갈아타기)'),('D-G5','그날 확인 불가'),('D-G2','이미 흔한 팁'),('D-G1','설명이 김'),('D-EXC','제외 규칙(투자·대출·의료 등)'),('D-A1','반박: 대상 과장'),('D-A4','반박: 최대치·가정 계산으로 과장'),('D-A2','반박: 효과 불확실'),('D-A3','반박: 기타')]
r=2
for c,m in codes:
    f='='+'+'.join(f'COUNTIFS(이벤트!$K$2:$K${N},"{c}",{E},"{t}")' for t in ['1차탈락','중복','제외','반박탈락'])
    r=put(ws,r,[c,f,m]); ws.cell(r-1,2).number_format='#,##0'
put(ws,r,['합계',f'=SUM(B2:B{r-1})',''],bold=True); r+=2
ws.cell(r,1,'살린 이유(1차 통과 기준): K-BIG 6, K-EASY 3, K-NEW 2').font=B; r+=2
ws.cell(r,1,'가장 나은 조합 / 실험 결과').font=BB; r+=1
for s in ['생존율은 모든 조합 0. 1차 통과를 낸 조합: 구역3 새는 돈(알뜰주유소·숏 사이즈·묶음배달), 구역5 숨은 기능×M2(T-0088), 구역2 기본값(챗GPT 고·제미나이)',
 '9점 근접작은 교통·배달·결제 앱 기본값에 가장 많이 몰림',
 '18:18 G6 근거 완화(보도2곳일치 허용): 1차 통과는 늘었지만 반박 검수에서 모두 탈락',
 '19:22 구글 인기 검색어 재료(R64): 평균 4.7점으로 최저, G3 0점 20개 중 13개 → 루프 재료에서 제외(별도 채널안으로 이관)',
 '19:38 부활 라운드(R68·R69): 근접작 40개 재검증, 점수가 오른 소재 0개',
 '19:55~20:30 마지막 구간(R74~R87): 덜 판 조합, 통계 역추적, 시간 기준, 제조사 FAQ, 근접작 재채점까지 시도. 라운드당 중복 10~17개',
 'R85 T-0264 재도전: 페이 잔액 통지 255억원·176만명은 중복 포함 집계라 1인 평균 불가 → G6=1, 8점',
 'R86 근접작 재채점: 쿠팡이츠 묶음배달 하한 890원(월 3,560원), 배민 알뜰배달 하한 500원(월 2,000원) → 둘 다 G6=1 유지(기준 완화 안 함)',
 'R87 반례 찾기: 커피 저가 브랜드 잔당 2,800원(가게 바꿔야 해 G4=0, 중복), 구내식당 점심 끼니당 2,321원(보도2곳일치, 2,500원 미달)',
 'R88~R90 상위 구역(6·5·3) 집중: 맥도날드 픽업 1,300원, KTX 입석 15%, 밥솥 자동세척, 12월 요금 개편 등 모두 G3·G6 미달 또는 중복']:
    c=ws.cell(r,1,s); c.font=B; ws.merge_cells(start_row=r,start_column=1,end_row=r,end_column=3); c.alignment=WR; ws.row_dimensions[r].height=30; r+=1

# 5 근접작
ws=sheet('5_아깝게_떨어진')
header(ws,1,['ID','주제','점수','G1','G2','G3','G4','G5','G6','막힌 관문','되살릴 단서'],[9,32,7,5,5,5,5,5,5,12,44])
near=[('T-0088','유튜브 꾹 눌러 2배속',(2,1,2,2,2,0),'G6','2배속 이용 비율·절약 분 통계'),
('T-0426','쿠팡이츠 와우 묶음배달',(2,1,1,2,2,1),'G6·A4','지역 평균 금액 출처'),
('T-0158','보일러 1℃ 낮추기',(2,1,2,2,1,1),'G5·G6','에너지공단 원문, 스마트 계량기 가스앱'),
('T-0105','지하철 하차 미태그 1,550원',(2,1,1,2,2,1),'G6','1회 1,550원 < 1만원 기준'),
('T-0052','배민 한집배달 대신 알뜰배달',(2,1,1,2,2,1),'G6','2026.3 개편 후 차액 약 1천원, 월 4천원')]
r=2
for i,t,g,b,h in near:
    r=put(ws,r,[i,t,f'=SUM(D{r}:I{r})',*g,b,h])
r+=1; ws.cell(r,1,'함께 볼 것').font=BB; r+=1
for s in ['T-1630 네·카·토 페이 잠든 충전금(255억원·176만명, 보도2곳일치): 1차 12점 만점이나 T-0264와 같은 원리로 중복. 1인 금액 없음(R85 재채점 8점)',
          'T-0746 청소년 교통카드 등록(월 2만6천원 계산값, 보도2곳일치), T-0796 K-패스 다자녀 인증(월 6,200원 계산값): 혜택은 만점, 인증·적용 지연으로 G4·G5=1(8점)']:
    c=ws.cell(r,1,s); c.font=B; ws.merge_cells(start_row=r,start_column=1,end_row=r,end_column=11); c.alignment=WR; ws.row_dimensions[r].height=30; r+=1

# 6 트랙B
ws=sheet('6_트랙B')
score={}
for x in ev:
    if x['합계'] and x['이벤트'] in('1차탈락','중복','제외','1차통과'): score[x['ID']]=int(x['합계'])
tb=[x for x in ide if x['트랙']=='B']
tb.sort(key=lambda x:(-score.get(x['ID'],0),x['ID']))
header(ws,1,['ID','라운드','주제','점수','혜택 숫자','검증상태','출처 URL'],[9,8,44,7,40,14,50])
r=2
for x in tb:
    r=put(ws,r,[x['ID'],int(x['라운드']),x['주제'],score.get(x['ID']),x['혜택숫자'],x['검증상태'],x['출처URL']])
put(ws,r,['합계',None,f'=COUNTA(A2:A{r-1})&"개"',None,'18:18 이후 G6=2를 보도2곳일치로 준 행은 원문 미열람. 게시 전 원문 확인 필수',None,None],bold=True)
ws.freeze_panes='A2'

# 7 결정
ws=sheet('7_운영자_결정')
ws.column_dimensions['A'].width=6; ws.column_dimensions['B'].width=110
ws['A1']='운영자가 고를 것 (한 문장)'; ws['A1'].font=T
ws['B3']='합격선을 그대로 두면 이 구조로는 챔피언이 나오지 않으니, ① G6 기준을 "1회 1천원 또는 월 3천원"으로 내리거나 PASS를 9점으로 낮춰 근접작 5개 중 하나로 첫 게시를 테스트할지, ② 기준은 두고 인기 검색어 기반 별도 채널(content/trend_channel/컨셉검토_20261216.md)로 방향을 바꿀지 골라 주세요.'
ws['B3'].font=Font(name=F,bold=True,color='C00000'); ws['B3'].alignment=WR; ws.row_dimensions[3].height=60
ws['A5']='함께 결정할 것'; ws['A5'].font=BB
items=['막힌 출처 사이트 허용(opinet.co.kr, korea.kr, fsc.go.kr, news.seoul.go.kr, mediahub.seoul.go.kr 등): 서브에이전트는 원문확인 불가였음',
'23시 하루 정리 작업에 구글 드라이브 커넥터 추가',
'장부 정리: 1,700여 행 누적으로 중복이 1위 사유. 다음 루프는 "원리 목록"을 먼저 만들어 생성 단계에서 거르기',
'새 채널을 열려면 기존 4개 프로젝트(P0~P3) 중 1개 내리기(동시 최대 3개 규칙)',
'기존 할 일: 쿠팡 캡처, 채널 이름, 약 18MB 파일 삭제, 쿠팡 파트너스 가입(모두 운영자 확인 필요)']
for k,s in enumerate(items):
    ws.cell(6+k,1,k+1).font=B; c=ws.cell(6+k,2,s); c.font=B; c.alignment=WR


# ===== 점수 분석 시트 =====
ZN={'1':'안 찾아간 돈','2':'기본값 바꾸기','3':'새는 돈','4':'무료 공공 서비스','5':'가진 물건의 숨은 기능','6':'순서·습관 바꾸기'}
MN={'M1':'통념 뒤집기','M2':'기본값 추적','M3':'통계 역추적','M4':'FAQ 역추적'}
sc={x['ID']:x for x in ev if x['이벤트'] in('1차탈락','중복','제외','1차통과')}
final={}
for x in ev:
    if x['이벤트'] in('반박탈락','생존확정','재심강등','챔피언진입'): final[x['ID']]=x['이벤트']
cand=[]
for x in ide:
    e=sc.get(x['ID'])
    if not e or not e['합계']: continue
    res=final.get(x['ID'],e['이벤트'])
    cand.append([x['ID'],int(x['라운드']),int(x['구역']),ZN[x['구역']],x['방법'],MN[x['방법']],x['트랙'],x['훅유형'],x['검증상태'],res,e['사유코드'],
                 *[int(e[g]) for g in ('G1','G2','G3','G4','G5','G6')],int(e['합계']),x['주제'],x['혜택숫자']])
M=len(cand)+1
C=lambda col:f"후보점수!${col}$2:${col}${M}"
def ws_new(name,title,note):
    w=sheet(name); w['A1']=title; w['A1'].font=T
    w['A2']=note; w['A2'].font=Font(name=F,italic=True,color='595959'); return w
NOTE='모든 숫자는 후보점수 시트에서 수식으로 계산. 점수=1차 채점 합계(G1~G6, 만점 12). 중복 후보도 채점 점수 그대로 포함'
GC=dict(zip(['G1','G2','G3','G4','G5','G6'],'LMNOPQ'))

# 점수 분포
w=ws_new('점수_분포','점수별 후보 분포 (합계 0~12점)',NOTE+'. 합격선 10점(0점 관문 없음)')
header(w,4,['점수','후보 수','비율','누적(이 점수 이상)','트랙 A','트랙 B','중복','1차 통과'],[8,10,9,16,9,9,9,10])
r=5
for k in range(12,-1,-1):
    put(w,r,[k,f'=COUNTIF({C("R")},A{r})',f'=B{r}/SUM($B$5:$B$17)',f'=SUM($B$5:B{r})',
             f'=COUNTIFS({C("R")},A{r},{C("G")},"A")',f'=COUNTIFS({C("R")},A{r},{C("G")},"B")',
             f'=COUNTIFS({C("R")},A{r},{C("J")},"중복")',f'=COUNTIFS({C("R")},A{r},{C("J")},"<>1차탈락",{C("J")},"<>중복",{C("J")},"<>제외")'])
    w.cell(r,3).number_format='0.0%'
    if k>=10: 
        for j in range(1,9): w.cell(r,j).fill=PatternFill('solid',fgColor='E2EFDA')
    elif k==9:
        for j in range(1,9): w.cell(r,j).fill=PatternFill('solid',fgColor='FFF2CC')
    r+=1
put(w,r,['합계','=SUM(B5:B17)','=SUM(C5:C17)','','=SUM(E5:E17)','=SUM(F5:F17)','=SUM(G5:G17)','=SUM(H5:H17)'],bold=True); w.cell(r,3).number_format='0.0%'
r+=2
for lab,f in [('평균 점수',f'=AVERAGE({C("R")})'),('중앙값',f'=MEDIAN({C("R")})'),('10점 이상',f'=COUNTIF({C("R")},">=10")'),('9점(근접작)',f'=COUNTIF({C("R")},9)'),('0점 관문이 하나라도 있는 후보',f'=SUMPRODUCT(--((({C("L")}=0)+({C("M")}=0)+({C("N")}=0)+({C("O")}=0)+({C("P")}=0)+({C("Q")}=0))>0))')]:
    put(w,r,[lab,f]); w.cell(r,2).number_format='0.00' if '평균' in lab or '중앙' in lab else '#,##0'; r+=1
w.cell(r,1,'노란색=9점 근접작, 초록=10점 이상(1차 통과 후보, 중복이면 탈락)').font=Font(name=F,italic=True,color='595959')

def group_sheet(name,title,col,keys,labels):
    w=ws_new(name,title,NOTE)
    cols=['구분','이름','후보 수','평균 점수','최고 점수','9점 이상','10점 이상','중복','중복률','1차 통과','G1','G2','G3','G4','G5','G6']
    header(w,4,cols,[10,22,9,9,9,9,9,8,9,9,7,7,7,7,7,7])
    r=5
    for k,lab in zip(keys,labels):
        crit=f'{C(col)},A{r}'
        row=[k,lab,f'=COUNTIF({C(col)},A{r})',f'=IFERROR(AVERAGEIF({C(col)},A{r},{C("R")}),0)',f'=_xlfn.MAXIFS({C("R")},{crit})',
             f'=COUNTIFS({crit},{C("R")},">=9")',f'=COUNTIFS({crit},{C("R")},">=10")',f'=COUNTIFS({crit},{C("J")},"중복")',f'=IFERROR(H{r}/C{r},0)',
             f'=COUNTIFS({crit},{C("J")},"<>1차탈락",{C("J")},"<>중복",{C("J")},"<>제외")']
        row+= [f'=IFERROR(AVERAGEIF({C(col)},A{r},{C(GC[g])}),0)' for g in GC]
        put(w,r,row)
        w.cell(r,4).number_format='0.00'; w.cell(r,9).number_format='0.0%'
        for j in range(11,17): w.cell(r,j).number_format='0.00'
        r+=1
    tot=['전체','',f'=SUM(C5:C{r-1})',f'=AVERAGE({C("R")})',f'=MAX({C("R")})',f'=SUM(F5:F{r-1})',f'=SUM(G5:G{r-1})',f'=SUM(H5:H{r-1})',f'=H{r}/C{r}',f'=SUM(J5:J{r-1})']
    tot+=[f'=AVERAGE({C(GC[g])})' for g in GC]
    put(w,r,tot,bold=True); w.cell(r,4).number_format='0.00'; w.cell(r,9).number_format='0.0%'
    for j in range(11,17): w.cell(r,j).number_format='0.00'
    w.freeze_panes='C5'
    return w

group_sheet('점수_구역별','구역별 점수',"C",[1,2,3,4,5,6],[ZN[str(k)] for k in range(1,7)])
group_sheet('점수_방법별','방법별 점수',"E",['M1','M2','M3','M4'],[MN[k] for k in ['M1','M2','M3','M4']])
group_sheet('점수_훅유형별','훅 유형별 점수',"H",['비밀형','손실형','잭팟형','금지형'],['몰랐던 기능·제도','안 하면 손해','받을 돈·할인','하지 말 것'])
group_sheet('점수_검증상태별','출처 검증 수준별 점수',"I",['원문확인','보도2곳일치','보도1곳(미확인)'],['원문을 직접 봄','보도 2곳 숫자 일치','보도 1곳, 미확인'])
group_sheet('점수_트랙별','트랙별 점수',"G",['A','B'],['구매 없이 받는 혜택','구매가 있어야 받는 혜택(챔피언 제외)'])
rounds=sorted({c[1] for c in cand})
group_sheet('점수_라운드별','라운드별 점수',"B",rounds,[f'R{k:02d} 구역{next(c[2] for c in cand if c[1]==k)}×{next(c[4] for c in cand if c[1]==k)}' for k in rounds])

# 구역x방법
w=ws_new('구역x방법','구역 × 방법 조합표',NOTE)
w.column_dimensions['A'].width=24
blocks=[('후보 수',lambda z,m:f'=COUNTIFS({C("C")},{z},{C("E")},"{m}")','#,##0'),
        ('평균 점수',lambda z,m:f'=IFERROR(AVERAGEIFS({C("R")},{C("C")},{z},{C("E")},"{m}"),"-")','0.00'),
        ('9점 이상 수',lambda z,m:f'=COUNTIFS({C("C")},{z},{C("E")},"{m}",{C("R")},">=9")','#,##0'),
        ('중복률',lambda z,m:f'=IFERROR(COUNTIFS({C("C")},{z},{C("E")},"{m}",{C("J")},"중복")/COUNTIFS({C("C")},{z},{C("E")},"{m}"),"-")','0.0%')]
r=4
for title,fn,fmt in blocks:
    w.cell(r,1,title).font=BB; r+=1
    header(w,r,['구역 \\ 방법']+[f'{m} {MN[m]}' for m in MN])
    for j in range(2,6): w.column_dimensions[chr(64+j)].width=16
    r+=1
    for z in range(1,7):
        put(w,r,[f'{z} {ZN[str(z)]}']+[fn(z,m) for m in MN])
        for j in range(2,6): w.cell(r,j).number_format=fmt
        r+=1
    r+=1

# 관문별 분포
w=ws_new('점수_관문별','관문(G1~G6)별 점수 분포',NOTE)
header(w,4,['관문','뜻','0점','1점','2점','평균','0점 비율','2점 비율'],[7,40,9,9,9,8,10,10])
r=5
for g,col in GC.items():
    put(w,r,[g,gm[g],f'=COUNTIF({C(col)},0)',f'=COUNTIF({C(col)},1)',f'=COUNTIF({C(col)},2)',f'=AVERAGE({C(col)})',f'=C{r}/SUM(C{r}:E{r})',f'=E{r}/SUM(C{r}:E{r})'])
    w.cell(r,6).number_format='0.00'; w.cell(r,7).number_format='0.0%'; w.cell(r,8).number_format='0.0%'
    if g in('G3','G6'):
        for j in range(1,9): w.cell(r,j).fill=PatternFill('solid',fgColor='FCE4D6')
    r+=1
r+=1; w.cell(r,1,'9점 근접작(점수=9)이 1점을 받은 관문').font=BB; r+=1
header(w,r,['관문','9점 중 1점','9점 중 0점']); r+=1
for g,col in GC.items():
    put(w,r,[g,f'=COUNTIFS({C("R")},9,{C(col)},1)',f'=COUNTIFS({C("R")},9,{C(col)},0)']); r+=1

# 사유코드별 평균점수
w=ws_new('점수_사유코드별','탈락 사유 코드별 점수',NOTE)
header(w,4,['사유코드','뜻','후보 수','평균 점수','최고 점수','9점 이상'],[10,40,9,9,9,9])
r=5
for c,m in codes:
    put(w,r,[c,m,f'=COUNTIF({C("K")},A{r})',f'=IFERROR(AVERAGEIF({C("K")},A{r},{C("R")}),"-")',f'=_xlfn.MAXIFS({C("R")},{C("K")},A{r})',f'=COUNTIFS({C("K")},A{r},{C("R")},">=9")'])
    w.cell(r,4).number_format='0.00'; r+=1
w.cell(r+1,1,'해석: D-DUP 평균이 높은 것은 이미 장부에 있는(검증된) 좋은 소재를 다시 만든 경우가 많기 때문').font=Font(name=F,italic=True,color='595959')

# 9점 이상 목록
w=sheet('9점이상_목록')
top9=sorted([c for c in cand if c[17]>=9],key=lambda c:(-c[17],c[0]))
header(w,1,['ID','라운드','구역','방법','트랙','검증상태','결과','사유코드','G1','G2','G3','G4','G5','G6','합계','주제','혜택 숫자'],[9,7,18,12,6,14,9,9,5,5,5,5,5,5,6,40,44])
r=2
for c in top9:
    r=put(w,r,[c[0],c[1],c[3],c[5],c[6],c[8],c[9],c[10],*c[11:17],f'=SUM(I{r}:N{r})',c[18],c[19]])
w.freeze_panes='B2'; w.auto_filter.ref=f'A1:Q{r-1}'

# 후보점수 (분석 원본)
w=sheet('후보점수')
header(w,1,['ID','라운드','구역','구역명','방법','방법명','트랙','훅유형','검증상태','결과','사유코드','G1','G2','G3','G4','G5','G6','합계','주제','혜택숫자'])
for i,c in enumerate(cand,2):
    for j,v in enumerate(c,1): w.cell(i,j,v).font=B
w.freeze_panes='B2'; w.auto_filter.ref=f'A1:T{M}'

# data sheets
ws=sheet('이벤트')
cols=list(ev[0].keys()); header(ws,1,cols)
for i,x in enumerate(ev,2):
    for j,c in enumerate(cols,1):
        v=x[c]
        if c in('G1','G2','G3','G4','G5','G6','합계'): v=int(v) if v.strip() else None
        ws.cell(i,j,v).font=B
ws.freeze_panes='A2'
ws=sheet('장부')
cols=list(ide[0].keys()); header(ws,1,cols)
for i,x in enumerate(ide,2):
    for j,c in enumerate(cols,1):
        v=x[c]
        if c=='라운드': v=int(v)
        ws.cell(i,j,v).font=B
ws.freeze_panes='A2'

# ---- 시간 단위 추적: 시간별_기록.csv(파일 하나, append-only) ----
import os
HF_=D+'시간별_기록.csv'
hrs=list(csv.DictReader(open(HF_,encoding='utf-8-sig'))) if os.path.exists(HF_) else []
ws=sheet('시간별_기록')
hc=['일시','날짜','시각','누적라운드','이번라운드','누적후보','이번후보','누적1차통과','이번1차통과','챔피언','메모']
header(ws,1,hc,[17,12,8,11,11,11,10,12,12,8,60])
for r,x in enumerate(hrs,2):
    for j,c in enumerate(hc,1):
        v=x.get(c,'')
        if c not in('일시','날짜','시각','메모') and str(v).strip()!='': v=int(v)
        ws.cell(r,j,v).font=B
ws.freeze_panes='A2'
NH=max(len(hrs)+1,2)
ws=sheet('일자별_요약')
header(ws,1,['날짜','기록 횟수','이번라운드 합','이번후보 합','이번1차통과 합','하루 끝 누적라운드','하루 끝 챔피언'],[12,10,13,12,14,17,14])
days=sorted({x['날짜'] for x in hrs})
R=f"시간별_기록!$B$2:$B${NH}"
for r,dte in enumerate(days,2):
    ws.cell(r,1,dte).font=B
    ws.cell(r,2,f'=COUNTIF({R},A{r})')
    ws.cell(r,3,f'=SUMIF({R},A{r},시간별_기록!$E$2:$E${NH})')
    ws.cell(r,4,f'=SUMIF({R},A{r},시간별_기록!$G$2:$G${NH})')
    ws.cell(r,5,f'=SUMIF({R},A{r},시간별_기록!$I$2:$I${NH})')
    ws.cell(r,6,f'=_xlfn.MAXIFS(시간별_기록!$D$2:$D${NH},{R},A{r})')
    ws.cell(r,7,f'=INDEX(시간별_기록!$J$2:$J${NH},MATCH(2,1/({R}=A{r}),1))')
ws.freeze_panes='A2'
for nm,pos in (('일자별_요약',1),('시간별_기록',2)):
    w_=wb[nm]; wb.move_sheet(w_,offset=pos-wb.sheetnames.index(nm))
wb.save(OUT); print(OUT)
