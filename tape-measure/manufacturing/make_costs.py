"""Builds the parts list and cost workbook. Blue cells are inputs; every price is an assumption until quoted."""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
H=os.path.dirname(os.path.abspath(__file__)); wb=Workbook()
F=lambda **k: Font(name='Arial',size=k.pop('size',10),**k); BLUE=dict(color='0000FF'); GREEN=dict(color='008000')
HD=PatternFill('solid',fgColor='1F2937'); SUB=PatternFill('solid',fgColor='E5E7EB'); YE=PatternFill('solid',fgColor='FFF9C4'); KEY=PatternFill('solid',fgColor='FFE0CC')
def put(ws,c,v,fmt=None,font=None,fill=None,wrap=False,al=None):
    x=ws[c]; x.value=v; x.font=font or F(); 
    if fmt: x.number_format=fmt
    if fill: x.fill=fill
    x.alignment=Alignment(wrap_text=wrap,vertical='top',horizontal=al)
    return x
def head(ws,r,vals,c0=1):
    for i,v in enumerate(vals):
        c=ws.cell(r,c0+i); c.value=v; c.font=F(bold=True,color='FFFFFF'); c.fill=HD; c.alignment=Alignment(wrap_text=True,vertical='center',horizontal='left' if i==0 else 'center')
def title(ws,t,s): put(ws,'A1',t,font=F(size=15,bold=True)); put(ws,'A2',s,font=F(color='555555'))
def widths(ws,w):
    for k,v in w.items(): ws.column_dimensions[k].width=v
Q=['B','C','D']
# ---------- Inputs
I=wb.active; I.title='Inputs'; title(I,'Inputs','Blue numbers are yours to change. All are assumptions in USD unless a source is named.')
head(I,4,['General','1,000','10,000','100,000','Basis']); n={}
gen=[('qty','Units made',(1000,10000,100000),'#,##0','The three quantities you asked for'),
('mult','Material price multiplier for small orders',(1.6,1.15,1.0),'0.00','Assumed: small lots cost more per kg'),
('mach','Moulding machine with operator ($/h)',(18,16,14),'$0.00','Assumed: Asian contract moulder'),
('lab','Assembly labour, all costs ($/h)',(7,7,7),'$0.00','Assumed: country not decided'),
('asm','Assembly time per tape (s)',(300,190,115),'0','Assumed from the 13 build steps. Time the pilot run'),
('test','Test and inspection time per tape (s)',(60,30,20),'0','Assumed: hook slide, lock and return checked on every tape'),
('pack','Hang card and carton ($/tape)',(.40,.20,.12),'$0.00','Assumed'),
('yld','Tapes lost in production',(.08,.04,.02),'0.0%','Assumed'),
('oh','Factory overhead and margin',(.30,.25,.18),'0.0%','Assumed'),
('scr','Plastic and strip waste',(.10,.06,.04),'0.0%','Assumed'),
('low','Low end of the range',(-.25,-.25,-.25),'0%','Estimate quality before any quote'),
('high','High end of the range',(.40,.40,.40),'0%','Estimate quality before any quote')]
r=5
for k,l,v,f,b in gen:
    put(I,f'A{r}',l); [put(I,f'{c}{r}',x,f,F(**BLUE),al='right') for c,x in zip(Q,v)]; put(I,f'E{r}',b,font=F(color='555555')); n[k]=r; r+=1
r+=1; head(I,r,['Material ($/kg at 100,000)','Price','','','Basis']); r+=1; mat={}
for k,v,b in [('PC/ABS',3.03,'21,500 CNY/t listed 2026-08-27, at an assumed 7.1 CNY/USD (guidechem.com)'),('SEBS TPE',4.5,'Assumed: no price found'),('ABS',1.85,'About 13,100 CNY/t, sunsirs.com, year unclear'),('PA66-GF30',3.0,'Assumed: no price found'),('PA66',2.23,'15,800 CNY/t, October 2025, sunsirs.com'),('POM',2.3,'Assumed: no price found'),('TPU',4.0,'Assumed: no price found'),('C75S blade strip 0.10',4.5,'Assumed. Thicker hardened strip is listed at 0.8 to 3.0 $/kg'),('C100S spring strip 0.14',4.0,'Assumed. Thicker hardened strip is listed at 0.8 to 3.0 $/kg'),('C75S clip strip 1.0',2.0,'Within the 0.8 to 3.0 $/kg listings'),('HC340LA 0.9',1.2,'Assumed')]:
    put(I,f'A{r}',k); put(I,f'B{r}',v,'$0.00',F(**BLUE)); put(I,f'E{r}',b,font=F(color='555555')); mat[k]=r; r+=1
r+=1; head(I,r,['Work and bought parts ($/tape)','1,000','10,000','100,000','Basis']); r+=1; buy={}
for k,v,b in [('Blade: coat, print, cover, curve, cut',(2.2,.75,.42),'Assumed: done by a tape-blade specialist'),('Spring: form ends, wind, set',(.60,.22,.12),'Assumed'),('Hook: cut, bend, plate',(.55,.16,.07),'Assumed'),('Clip: cut, bend, harden, black',(.70,.22,.10),'Assumed'),('Rivets, 3',(.06,.03,.015),'Assumed'),('Screws, 3',(.09,.04,.024),'Assumed'),('Printed label',(.15,.05,.025),'Assumed'),('Wrist strap',(.25,.10,.06),'Assumed')]:
    put(I,f'A{r}',k); [put(I,f'{c}{r}',x,'$0.000',F(**BLUE)) for c,x in zip(Q,v)]; put(I,f'E{r}',b,font=F(color='555555')); buy[k]=r; r+=1
r+=1; head(I,r,['Moulding','Cycle (s)','Per shot at 1,000','Per shot at 10,000','Per shot at 100,000']); r+=1; mo={}
for k,v in [('Case halves, pair',(32,1,1,2)),('Grips over the case, pair',(38,1,1,2)),('Corner cap',(22,1,2,4)),('Arbor',(20,1,2,8)),('Reel and cover, set',(24,1,1,4)),('Lock slider',(24,1,1,4)),('Lock foot over the slider',(25,1,1,4))]:
    put(I,f'A{r}',k); [put(I,f'{c}{r}',x,'0',F(**BLUE)) for c,x in zip('BCDE',v)]; mo[k]=r; r+=1
widths(I,{'A':42,'B':13,'C':13,'D':13,'E':70}); I.freeze_panes='A5'
# ---------- Parts list
B=wb.create_sheet('Parts list'); title(B,'Parts list for one tape','Mass comes from the CAD model. Costs come from Inputs.')
head(B,4,['No.','Part','Qty','Material','Mass, all pieces (g)','Make or buy','How it is made','Material price row','Work row','$ at 1,000','$ at 10,000','$ at 100,000','Needs confirming'])
mk='Make or contract mould'
parts=[('Case, label side',1,'PC/ABS',18.0,mk,'Injection moulding','Case halves, pair',.5,'Shrinkage, sink at bosses'),('Case, clip side',1,'PC/ABS',17.6,mk,'Injection moulding','Case halves, pair',.5,'Shrinkage, sink at bosses'),
('Grip, label side',1,'SEBS TPE',7.4,mk,'Overmoulding','Grips over the case, pair',.5,'Bond to PC/ABS: peel test'),('Grip, clip side',1,'SEBS TPE',7.4,mk,'Overmoulding','Grips over the case, pair',.5,'Bond to PC/ABS: peel test'),
('Corner cap',1,'ABS',2.5,mk,'Injection moulding','Corner cap',1,'Snap fit in drop test'),('Arbor',1,'PA66-GF30',2.4,mk,'Injection moulding','Arbor',1,'Creep under spring torque'),
('Reel',1,'POM',10.7,mk,'Injection moulding','Reel and cover, set',.5,'Run-out'),('Reel cover',1,'POM',2.9,mk,'Injection moulding','Reel and cover, set',.5,'Push-off force'),
('Lock slider',1,'PA66',3.8,mk,'Injection moulding','Lock slider',1,'Click force'),('Lock foot',1,'TPU',.2,mk,'Overmoulding','Lock foot over the slider',1,'Hold 10 N, wear on print'),
('Blade',1,'C75S blade strip 0.10',107.1,'Buy finished to drawing','Coat, print, cover, curve, cut','Blade: coat, print, cover, curve, cut',0,'Strength at 0.10 mm, scale accuracy'),
('Return spring',1,'C100S spring strip 0.14',121.0,'Buy finished to drawing','Slit, wind, prestress','Spring: form ends, wind, set',0,'Torque curve, 10,000-cycle life'),
('End hook',1,'HC340LA 0.9',3.2,'Buy to drawing','Press, bend, plate','Hook: cut, bend, plate',0,'Slot size after plating'),('Belt clip',1,'C75S clip strip 1.0',10.1,'Buy to drawing','Press, bend, harden','Clip: cut, bend, harden, black',0,'Plating method'),
('Tubular rivet 2.5 mm',3,None,.54,'Buy, stock part','','Rivets, 3',0,'Pull test at 100 N'),('Thread-forming screw 3 x 16',3,None,3.6,'Buy, stock part','','Screws, 3',0,'Torque trial, pilot size'),
('Label',1,None,.3,'Buy, printed','','Printed label',0,'Required markings'),('Wrist strap',1,None,1.0,'Buy, stock part','','Wrist strap',0,'50 N pull')]
r=5
for i,(p,q,m_,g,mb,how,w,share,fl) in enumerate(parts):
    put(B,f'A{r}',i+1); put(B,f'B{r}',p); put(B,f'C{r}',q); put(B,f'D{r}',m_ or 'Bought complete'); put(B,f'E{r}',g,'0.0',F(**BLUE)); put(B,f'F{r}',mb); put(B,f'G{r}',how or 'Standard item'); put(B,f'H{r}',mat.get(m_) or '-',font=F(color='999999'),al='center'); wr=buy.get(w) or mo[w]; put(B,f'I{r}',wr,font=F(color='999999'),al='center')
    for c,q_,pc in zip('JKL',Q,'CDE'):
        m1=f"E{r}/1000*Inputs!$B${mat[m_]}*Inputs!{q_}${n['mult']}*(1+Inputs!{q_}${n['scr']})" if m_ else '0'
        w1=f"{share}*Inputs!$B${wr}/Inputs!{pc}${wr}/3600*Inputs!{q_}${n['mach']}" if w in mo else f"Inputs!{q_}${wr}"
        put(B,f'{c}{r}',f'={m1}+{w1}','$0.000',F(**GREEN))
    put(B,f'M{r}',fl); r+=1
last=r-1; put(B,f'B{r}','Parts total',font=F(bold=True),fill=SUB); put(B,f'E{r}',f'=SUM(E5:E{last})','0',F(bold=True),SUB)
for c in 'JKL': put(B,f'{c}{r}',f'=SUM({c}5:{c}{last})','$0.00',F(bold=True),SUB)
PT=r; widths(B,{'A':5,'B':27,'C':5,'D':25,'E':12,'F':24,'G':28,'H':10,'I':8,'J':11,'K':11,'L':11,'M':36}); B.freeze_panes='C5'; B.row_dimensions[4].height=32
# ---------- Tooling
T=wb.create_sheet('One-off costs'); title(T,'One-off costs','Paid once, before the first tape. All assumed. Moulds follow published ranges of about $4,000 to $25,000 each.')
head(T,4,['Item','1,000','10,000','100,000','What you get at each quantity'])
tl=[('Case mould, 2 halves',5000,12000,28000,'Aluminium 1+1 | P20 steel 1+1 | hardened 2+2'),('Grip overmould, 2 halves',4000,10000,24000,'Aluminium 1+1 | P20 1+1 | hardened 2+2'),('Corner cap mould',2000,4000,8000,'1 | 2 | 4 per shot'),('Arbor mould',1800,3500,8000,'1 | 2 | 8 per shot, slide for the slot'),('Reel and cover mould',3000,7000,15000,'1 | 1 | 4 sets per shot'),('Lock and foot moulds',3500,8000,16000,'1 | 1 | 4 per shot'),('Hook tooling',1200,4500,11000,'Laser and bend | stage tools | progressive die'),('Clip tooling',1000,3500,8000,'Laser and bend | stage tools | progressive die'),('Blade print plates and rolls',1500,2500,5000,'Scale artwork, curve rolls'),('Spring winding tooling',500,1500,4000,'End forming, winding arbor'),('Assembly fixtures and gauges',2000,8000,30000,'Hand jigs | benches | part-automatic winding'),('Class II testing and approval',10000,10000,10000,'Depends on the country of sale'),('Prototypes and trials',4000,4000,4000,'Three rounds, see the plan')]
for i,t_ in enumerate(tl):
    r=5+i; put(T,f'A{r}',t_[0]); [put(T,f'{c}{r}',v,'$#,##0',F(**BLUE)) for c,v in zip(Q,t_[1:4])]; put(T,f'E{r}',t_[4],font=F(color='555555'))
r+=1; TT=r; put(T,f'A{r}','Total',font=F(bold=True),fill=SUB); [put(T,f'{c}{r}',f'=SUM({c}5:{c}{r-1})','$#,##0',F(bold=True),SUB) for c in Q]
widths(T,{'A':34,'B':13,'C':13,'D':13,'E':55})
# ---------- Summary
Z=wb.create_sheet('Summary',0); title(Z,'What one tape costs','Rough estimate before quotes, in USD. Excludes shipping, duty, sales tax and your own selling costs.')
head(Z,4,['Per tape','1,000','10,000','100,000'])
rows=[('Moulded parts',lambda c,k:f"=SUM('Parts list'!{c}5:{c}14)"),('Blade',lambda c,k:f"='Parts list'!{c}15"),('Return spring',lambda c,k:f"='Parts list'!{c}16"),('Hook, clip and bought parts',lambda c,k:f"=SUM('Parts list'!{c}17:{c}22)"),
('Assembly and testing',lambda c,k:f"=(Inputs!{k}{n['asm']}+Inputs!{k}{n['test']})/3600*Inputs!{k}{n['lab']}"),('Packing',lambda c,k:f"=Inputs!{k}{n['pack']}"),('Losses, overhead and factory margin',lambda c,k:f"=SUM({k}5:{k}10)*((1+Inputs!{k}{n['oh']})/(1-Inputs!{k}{n['yld']})-1)")]
for i,(l,fn) in enumerate(rows):
    r=5+i; put(Z,f'A{r}',l); [put(Z,f'{k}{r}',fn(c,k),'$0.00',F(**GREEN) if i<6 else F()) for c,k in zip('JKL',Q)]
put(Z,'A12','Running cost per tape',font=F(bold=True),fill=SUB); put(Z,'A13','One-off costs spread over the batch'); put(Z,'A14','Full cost per tape',font=F(bold=True),fill=KEY); put(Z,'A15','Low end'); put(Z,'A16','High end'); put(Z,'A18','One-off costs to pay first',font=F(bold=True)); put(Z,'A19','Total for the batch',font=F(bold=True))
for k in Q:
    put(Z,f'{k}12',f'=SUM({k}5:{k}11)','$0.00',F(bold=True),SUB); put(Z,f'{k}13',f"='One-off costs'!{k}{TT}/Inputs!{k}{n['qty']}",'$0.00',F(**GREEN)); put(Z,f'{k}14',f'={k}12+{k}13','$0.00',F(bold=True),KEY)
    put(Z,f'{k}15',f"={k}14*(1+Inputs!{k}{n['low']})",'$0.00'); put(Z,f'{k}16',f"={k}14*(1+Inputs!{k}{n['high']})",'$0.00'); put(Z,f'{k}18',f"='One-off costs'!{k}{TT}",'$#,##0',F(**GREEN)); put(Z,f'{k}19',f"={k}14*Inputs!{k}{n['qty']}",'$#,##0')
head(Z,21,['Your plan: 10,000, then 50,000 a year','First batch','End of year 1','End of year 2'])
put(Z,'A22','Tapes made in total'); [put(Z,f'{k}22',v,'#,##0',F(**BLUE)) for k,v in zip(Q,(10000,60000,110000))]
put(Z,'A23','Average full cost per tape, same P20 moulds',font=F(bold=True)); [put(Z,f'{k}23',f'=$C$12+$C$18/{k}22','$0.00',F(bold=True),KEY) for k in Q]
put(Z,'A24','Uses the 10,000-batch running cost throughout. Larger orders should lower it.',font=F(color='555555'))
head(Z,26,['Price check','Low','High','']); put(Z,'A27','Finished 25 mm tapes, wholesale listings, 2,400 or more'); put(Z,'B27',.70,'$0.00',F(**BLUE)); put(Z,'C27',.80,'$0.00',F(**BLUE))
put(Z,'A28','Alibaba listings; blade length not stated, quality unknown. Buying in beats own moulds on price at every quantity here. Own moulds pay only if the design itself earns a higher price.',font=F(color='555555'),wrap=True); Z.merge_cells('A28:D28'); Z.row_dimensions[28].height=44
ch=BarChart(); ch.type='bar'; ch.grouping='stacked'; ch.overlap=100; ch.title='Running cost per tape (USD)'; ch.add_data(Reference(Z,min_col=1,max_col=4,min_row=5,max_row=11),from_rows=True,titles_from_data=True); ch.set_categories(Reference(Z,min_col=2,max_col=4,min_row=4)); ch.height=9; ch.width=20; ch.roundedCorners=False; ch.legend.position='b'; ch.legend.overlay=False; ch.title.overlay=False; ch.x_axis.delete=False; ch.y_axis.delete=False; ch.y_axis.number_format='$0.00'
for s,c in zip(ch.series,['257DE0','F47230','00B894','F2A600','EE7FAC','008A17','6A4CE2']): s.graphicalProperties.solidFill=c
Z.add_chart(ch,'F4'); widths(Z,{'A':52,'B':14,'C':14,'D':14})
# ---------- Sources
X=wb.create_sheet('Sources'); title(X,'Where the numbers come from','Listing prices, not quotes. Read in 2026.')
for i,(a,b) in enumerate([('PC/ABS price','https://www.guidechem.com/price/en/detail-dssmfr.html'),('ABS price','https://www.sunsirs.com/commodity-news/petail-36853.html'),('Hardened strip price','https://www.alibaba.com/product-detail/Hardened-and-Tempered-Steel-Strips-ck67_1601144372824.html'),('Mould prices, China','https://www.haizol.com/news/china-injection-molding-industry-report-2026'),('Mould prices, P20','https://zetarmold.com/?p=52613'),('Mould prices, single cavity','https://dewinvietnam.pages.dev/blog/injection-molding-cost-vietnam-2026'),('Finished 25 mm tape price','https://www.alibaba.com/product-introduction/Measuring-Tape-Spring-Steel-Construction-Tools_1601168625269.html')]): put(X,f'A{4+i}',a); put(X,f'B{4+i}',b)
widths(X,{'A':30,'B':110})
for ws in wb: ws.sheet_view.showGridLines=False; ws.page_setup.orientation='landscape'; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0; ws.sheet_properties.pageSetUpPr.fitToPage=True
wb.save(H+'/bom_and_costs.xlsx')
