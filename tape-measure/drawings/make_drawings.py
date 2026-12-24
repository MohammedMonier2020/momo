"""2D drawings (PDF + one DXF per part) projected from the STEP files. Run: python3 make_drawings.py"""
import os, sys, math as m
import cadquery as cq, ezdxf
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepLib import BRepLib
H=os.path.dirname(os.path.abspath(__file__)); ST=H+'/../cad/step/'
V={'front':((0,-1,0),(1,0,0),'From the label side'),'back':((0,1,0),(-1,0,0),'From the clip side'),'right':((1,0,0),(0,1,0),'From the mouth'),'left':((-1,0,0),(0,-1,0),'From the rear'),'top':((0,0,1),(1,0,0),'From above'),'bottom':((0,0,-1),(1,0,0),'From below'),'iso':((1,-1.25,.85),(1.25,1,0),'')}
def project(shape,view):
    d,x,_=V[view]; pr=HLRAlgo_Projector(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(*d),gp_Dir(*x))); al=HLRBRep_Algo(); al.Add(shape.wrapped); al.Projector(pr); al.Update(); al.Hide(); hs=HLRBRep_HLRToShape(al); out=[]
    for name in('VCompound','Rg1LineVCompound','OutLineVCompound'):
        c=getattr(hs,name)()
        if c is None or c.IsNull(): continue
        BRepLib.BuildCurves3d_s(c)
        for e in cq.Shape(c).Edges():
            n=2 if e.geomType()=='LINE' else 90
            try: p=[e.positionAt(i/(n-1)) for i in range(n)]
            except Exception: continue
            out.append((name,[(q.x,q.y) for q in p]))
    return out
def section(shape,y):
    f=cq.Workplane('XZ',origin=(0,y,0)).rect(500,500).extrude(200).val(); return shape.cut(f)
GEN={'p':'Untoleranced sizes: ISO 20457 general tolerances, group to agree with the moulder','m':'Untoleranced sizes: ±0.1 up to 30 mm, ±0.2 above','r':''}
# d: (view,(u1,v1),(u2,v2),offset,'h'|'v',text)   c: (view,(u,v),(tu,tv),text)
P=[
 dict(n='case_front',t='Case, label side',mat='PC/ABS, white. Overmoulded with grip_front',g='p',vw=['front','back','right'],
  d=[('front',(-35,1.5),(37,1.5),-10,'h','72 ±0.3'),('front',(-35,1.5),(-35,71.5),-8,'v','70 ±0.3'),('back',(-31.6,17),(30,17),-24,'h','61.6 ±0.15'),('right',(-16.7,1.5),(1.4,1.5),-8,'h','18.1 ±0.15')],
  c=[('front',(0,36.5),(-52,80),'Label seat Ø40.4 +0.2/0, 0.4 deep'),('front',(17.7,54.2),(45,78),'Bare disc Ø50'),('back',(-31.6,17),(-62,28),'2 bosses Ø6.4, pilot Ø2.5 +0.05/0, 10 deep'),('back',(0,36.5),(-66,48),'Arbor seat 13.4 +0.1/0 square, R4.4, 1.3 deep'),('back',(-24,53),(-62,70),'Lock rail 0.9 thick, inner R30.35 ±0.1'),('back',(-15.4,5),(-40,-9),'3 blade ribs, top at Z6.0 ±0.1')],
  note='Walls 2.0 ±0.15. Draft 1° on walls, 0.5° on ribs and bosses. Parting face at Y0. Tongue 0.9 x 1.4 round the rim.'),
 dict(n='case_back',t='Case, clip side',mat='PC/ABS, white. Overmoulded with grip_back',g='p',vw=['back','front','right'],
  d=[('back',(-37,1.5),(35,1.5),-10,'h','72 ±0.3'),('back',(35,1.5),(35,71.5),9,'v','70 ±0.3'),('back',(-10.5,50.5),(10.5,50.5),30,'h','21 between rails +0.2/0'),('right',(0,1.5),(17.7,1.5),-8,'h','17.7 ±0.15')],
  c=[('back',(-31.6,17),(-66,26),'2 screw seats Ø6.2, hole Ø3.4 +0.1/0'),('back',(0,36.5),(-64,52),'Clip screw hole Ø3.4 +0.1/0'),('front',(0,36.5),(56,60),'Arbor end seat Ø9.1 +0.05/0'),('front',(-29.4,53.4),(-52,74),'Groove 1.05 wide, 1.6 deep')],
  note='Walls 2.0 ±0.15. Draft 1° on walls, 0.5° on ribs and bosses. Groove clears the tongue by 0.15 all round.'),
 dict(n='grip_front',t='Grip, label side (clip side: see grip_back.step)',mat='SEBS TPE, 65 Shore A, grade bonding to PC/ABS',g='p',vw=['front','back','bottom'],
  d=[('front',(-36.5,0),(38.5,0),-10,'h','75 ±0.3 (add 75 mm for inside measurements)'),('front',(-36.5,0),(-36.5,73),-8,'v','73 ±0.3')],
  c=[('front',(-22,60),(-60,80),'Gap for the corner cap, 105° to 168°'),('back',(0,20),(50,-14),'Inner face is the case half: use case_front.step as the core')],
  note='1.5 on the rim, 1.2 on the sides. R3 outer edge. Peel strength to be tested: tear in the rubber, not at the joint.'),
 dict(n='corner_cap',t='Corner cap',mat='ABS, orange',g='p',vw=['front','top','left'],
  d=[('left',(-16.7,42.6),(16.7,42.6),-7,'h','33.4 +0.1/-0.2'),('left',(16.7,42.6),(16.7,71.7),8,'v','29.1 ±0.2')],
  c=[('front',(-23,58.7),(-62,66),'2 snap nibs Ø3, 0.6 high, inside faces'),('front',(-12,71),(2,84),'Outer R36.5 ±0.15')],
  note='Opens at 136° in the X-Z plane. Nibs strip off the core. Walls 1.5 on the rim, 1.2 on the sides.'),
 dict(n='arbor',t='Arbor',mat='PA66-GF30, dark grey',g='p',vw=['front','right','back'],
  d=[('front',(-6.6,-6.6),(6.6,-6.6),-4,'h','13.2 0/-0.1'),('right',(-14.3,-6.6),(14.1,-6.6),-6,'h','28.4 ±0.1'),('right',(14.1,-4.5),(14.1,4.5),4,'v','Ø9 0/-0.05'),('right',(-14.3,6.6),(-13.1,6.6),4,'h','1.2')],
  c=[('back',(-3.6,0),(-14,-9),'Spring slot 1.0 +0.05/0, root R0.5'),('back',(0,0),(-13,9),'Pilot Ø2.5 +0.05/0, 15 deep')],
  note='Axis at the origin. Slot runs from Y14.1 to Y-11.5. No flash in the slot.'),
 dict(n='reel',t='Reel',mat='POM copolymer, natural',g='p',vw=['front','right','top'],
  d=[('front',(-25,-25),(25,-25),-7,'h','Ø50 ±0.1'),('front',(-23.5,25),(23.5,25),6,'h','Ø47 +0.1/0'),('right',(-12.7,-25),(12.7,-25),-7,'h','25.4 0/-0.1')],
  c=[('front',(3.3,3.3),(36,18),'Bore Ø9.3 +0.05/0'),('front',(24.3,0),(40,-8),'2 slots 1.6 +0.1/0 wide, open on this side')],
  note='Drum wall 1.5, web 1.2. Draft 0.25° in and out. Run-out of the drum to the bore 0.1 max.'),
 dict(n='reel_cover',t='Reel cover',mat='POM copolymer, natural',g='p',vw=['front','right'],
  d=[('front',(-23.9,-23.9),(23.9,-23.9),-6,'h','Ø47.75 +0.05/0'),('right',(-12.7,-23.9),(-11.5,-23.9),-6,'h','1.2 ±0.05')],c=[('front',(3.3,3.3),(34,18),'Bore Ø9.4 +0.05/0')],
  note='Pressed into the Ø47.8 seat in the reel and staked at 6 points. Push-off force to be tested: 100 N min.'),
 dict(n='lock',t='Lock slider with soft foot',mat='PA66, black. Foot: TPU 85 Shore A overmoulded',g='p',vw=['front','right','top'],extra='lock_pad',
  d=[('right',(-13.2,12),(13.2,12),-7,'h','26.4 0/-0.1'),('right',(-7.5,74.5),(7.5,74.5),5,'h','15 ±0.1')],
  c=[('front',(22,60),(48,70),'Strip 1.4 ±0.05, centre R32.0 ±0.1'),('front',(1,68),(-16,76),'Click ridge R0.5, 0.25 high'),('front',(20.6,12),(-2,14),'Soft foot 10 wide. Length set after first trials')],
  note='Pull along Y. Pockets keep button walls 1.4 to 2.0. Turns 17° between the two clicks.'),
 dict(n='hook',t='End hook',mat='HC340LA steel 0.9 ±0.03, black trivalent zinc',g='m',vw=['top','front','right'],
  d=[('top',(133.5,-10.4),(159.4,-10.4),-5,'h','25.9 ±0.1'),('right',(-10.4,.5),(10.4,.5),-5,'h','20.8 ±0.1'),('right',(10.4,.5),(10.4,13.1),4,'v','12.6 ±0.1'),('top',(137.85,4.7),(151.85,4.7),9,'h','2 pitches of 7.00 ±0.03')],
  c=[('top',(138.8,0),(122,-8),'3 slots 2.6 +0.05/0 x 3.5: slide = hook thickness 0.90 ±0.05'),('front',(159.4,4),(172,8),'Lug square to tongue within 0.05'),('right',(6.5,.8),(22,-3),'Scribe notch R1.2')],
  note='Tongue pressed to R14.9 to lie on the blade. Deburr all edges. Bake after plating if hardness is above 320 HV.'),
 dict(n='clip',t='Belt clip',mat='C75S strip 1.0 ±0.03, hardened to 42 to 48 HRC, black',g='m',vw=['back','right'],
  d=[('back',(-10,13.7),(10,13.7),-5,'h','20 0/-0.1'),('back',(10,13.7),(10,52.2),5,'v','38.5 ±0.3'),('right',(16.7,52.2),(23.6,52.2),4,'h','6.9 ±0.3')],
  c=[('back',(0,36.5),(-24,44),'Hole Ø3.3 +0.1/0, driver slot 7 x 13')],note='Inner bend R2.2. Corners R3. Bake against hydrogen cracking after any electroplating.'),
 dict(n='spring',t='Return spring',mat='C100S +QT strip 0.14 ±0.005 x 22 ±0.1, 1900 to 2050 MPa',g='m',vw=['front','right'],
  d=[('right',(-11,-23.2),(11,-23.2),-5,'h','22 ±0.1')],c=[('front',(3.5,0),(30,6),'Inner tab in the arbor slot'),('front',(-24,0),(-40,10),'Outer tab 12 wide')],
  note='Strip length 5000 ±20. 37.7 turns available, 29.9 used. Torque 93 ±10 N·mm out, 54 ±8 N·mm in. Rounded edges, light oil. Drawn as one solid ring.'),
 dict(n='blade',t='Blade',mat='C75S +QT strip 0.10 ±0.005 x 25 ±0.05, 500 to 550 HV. Coated to 0.14 ±0.015',g='m',vw=['front','top','right'],zoom=4,
  d=[('right',(-44.4,49.6),(44.4,49.6),9,'h','22.2 ±0.3 (25 flat)'),('right',(44.4,30),(44.4,49.6),9,'v','4.9 ±0.4')],
  c=[('right',(0,30),(-20,12),'Curve R15 ±1'),('top',(145.5,0),(110,-26),'3 holes Ø2.55 +0.05/0 at 7.00 ±0.03'),('front',(-29.9,36.5),(-60,60),'Coil Ø59.8 on the Ø50 reel')],
  note='Strip length 5150 +20/0. Scale printed at 50 N and 20 °C. First hole to scale zero 6.90 ±0.05. Coil drawn as one solid ring.'),
]
LW={'VCompound':.9,'OutLineVCompound':.9,'Rg1LineVCompound':.35}
def arrow(a,p,q): a.annotate('',p,q,arrowprops=dict(arrowstyle='<|-|>',lw=.6,color='#1240a0',mutation_scale=6,shrinkA=0,shrinkB=0))
def sheet(pdf,p,i,n):
    s=cq.importers.importStep(ST+p['n']+'.step').val()
    if p.get('extra'): s=cq.Compound.makeCompound([s,cq.importers.importStep(ST+p['extra']+'.step').val()])
    doc=ezdxf.new('R2010',setup=True); ms=doc.modelspace(); doc.layers.add('EDGES',color=7); doc.layers.add('DIM',color=5)
    f=plt.figure(figsize=(16.54,11.69)); f.patches.append(plt.Rectangle((.02,.025),.96,.95,fill=False,lw=1.2,transform=f.transFigure))
    vs=p['vw']; bb={}; data={v:project(s,v) for v in vs}
    if p.get('zoom'):
        cut=s.intersect(cq.Workplane('XY').box(30,60,200).translate((100,0,0)).val()); data['right']=[(k,[(a*p['zoom'],b*p['zoom']) for a,b in l]) for k,l in project(cut,'right')]
    for v in vs:
        X=[q[0] for _,l in data[v] for q in l]; Y=[q[1] for _,l in data[v] for q in l]
        for t in p['d']:
            if t[0]==v: X+=[t[1][0]+(t[3] if t[4]=='v' else 0)]; Y+=[t[1][1]+(t[3] if t[4]=='h' else 0)]
        for t in p['c']:
            if t[0]==v: X+=[t[2][0]]; Y+=[t[2][1]]
        bb[v]=(min(X)-4,max(X)+4,min(Y)-4,max(Y)+4)
    side=[v for v in vs if v in('front','back','left','right')]; lo=min(bb[v][2] for v in side) if side else 0; hi=max(bb[v][3] for v in side) if side else 0
    for v in side: bb[v]=bb[v][:2]+(lo,hi)
    wid=[bb[v][1]-bb[v][0]+10 for v in vs]; tot=sum(wid); sc=min(.92*420/tot,.52*297/max(b[3]-b[2] for b in bb.values()),6)
    x0=.04; off=0
    for v,wd in zip(vs,wid):
        b=bb[v]; W=wd*sc/420; Hh=(b[3]-b[2])*sc/297; a=f.add_axes([x0,.93-Hh-.02,W,Hh]); a.set(xlim=(b[0]-5,b[1]+5),ylim=(b[2],b[3])); a.set_aspect('equal'); a.axis('off')
        for k,l in data[v]: a.plot([q[0] for q in l],[q[1] for q in l],color='k',lw=LW[k],solid_capstyle='round'); ms.add_lwpolyline([(q[0]+off,q[1]) for q in l],dxfattribs={'layer':'EDGES'})
        for t in p['d']:
            if t[0]!=v: continue
            (u1,v1),(u2,v2),o,ty,tx=t[1:]
            if ty=='h':
                yy=v1+o; [a.plot([u,u],[vv,yy+(1 if o>0 else -1)*.8],color='#1240a0',lw=.4) for u,vv in((u1,v1),(u2,v2))]; arrow(a,(u1,yy),(u2,yy)); a.text((u1+u2)/2,yy+.35*(6/sc)**.5,tx,ha='center',va='bottom',fontsize=9.5,color='#1240a0')
                ms.add_linear_dim(base=(u1+off,yy),p1=(u1+off,v1),p2=(u2+off,v2),text=tx,dimstyle='EZDXF',override={'dimtxt':2,'dimasz':1.5},dxfattribs={'layer':'DIM'}).render()
            else:
                xx=u1+o; [a.plot([u,xx+(1 if o>0 else -1)*.8],[vv,vv],color='#1240a0',lw=.4) for u,vv in((u1,v1),(u2,v2))]; arrow(a,(xx,v1),(xx,v2)); a.text(xx-.6,(v1+v2)/2,tx,ha='right',va='center',rotation=90,fontsize=9.5,color='#1240a0')
                ms.add_linear_dim(base=(xx+off,v1),p1=(u1+off,v1),p2=(u2+off,v2),angle=90,text=tx,dimstyle='EZDXF',override={'dimtxt':2,'dimasz':1.5},dxfattribs={'layer':'DIM'}).render()
        for t in p['c']:
            if t[0]!=v: continue
            pt,tp,tx=t[1:]; words=tx.split(' '); ln=['']
            for q in words:
                if len(ln[-1])+len(q)>26: ln.append('')
                ln[-1]=(ln[-1]+' '+q).strip()
            a.annotate('\n'.join(ln),pt,tp,fontsize=9,color='#1240a0',ha='left' if tp[0]<pt[0] else 'center',va='center',arrowprops=dict(arrowstyle='-|>',lw=.6,color='#1240a0',mutation_scale=7),bbox=dict(fc='white',ec='none',pad=1)); ms.add_text(tx,height=2,dxfattribs={'layer':'DIM'}).set_placement((tp[0]+off,tp[1])); ms.add_line((tp[0]+off,tp[1]),(pt[0]+off,pt[1]),dxfattribs={'layer':'DIM'})
        f.text(x0+W/2,.945,'Cross-section, 4 times larger' if p.get('zoom') and v=='right' else V[v][2],ha='center',fontsize=11,color='#444'); x0+=W; off+=wd+20
    # iso and title block
    a=f.add_axes([.04,.05,.30,.26]); a.set_aspect('equal'); a.axis('off')
    for k,l in project(s,'iso'): a.plot([q[0] for q in l],[q[1] for q in l],color='#333',lw=LW[k]*.8)
    r=[('Part',p['t']),('Material',p['mat']),('Notes',p['note']),('General',GEN[p['g']]+'. Sizes in mm. Each view is labelled, not placed by projection. The STEP file rules for any size not shown.'),('Status','For quotes and prototypes. Not released: a qualified engineer must check it first.')]
    y=.285
    for k,t in r:
        f.text(.37,y,k,fontsize=10,color='#666',va='top'); import textwrap; tt=textwrap.wrap(t,95); f.text(.43,y,'\n'.join(tt),fontsize=11 if k!='Part' else 15,weight='bold' if k=='Part' else 'normal',va='top'); y-=.019*len(tt)+(.022 if k=='Part' else .014)
    f.text(.965,.04,f"TM5-25-{i-1:02d}  {p['n']}   rev A   scale {sc:.1f}:1 on A3   sheet {i} of {n}",ha='right',fontsize=10)
    f.add_artist(plt.Line2D([.36,.36],[.025,.31],color='k',lw=.8)); f.add_artist(plt.Line2D([.02,.98],[.31,.31],color='k',lw=.8))
    pdf.savefig(f); f.savefig(f"/tmp/dwg_{p['n']}.png",dpi=70); plt.close(f); doc.saveas(f"{H}/dxf/{p['n']}.dxf")
PARTS=[('1','Case, label side','PC/ABS'),('2','Case, clip side','PC/ABS'),('3','Grips (2)','SEBS TPE'),('4','Corner cap','ABS'),('5','Arbor','PA66-GF30'),('6','Reel and cover','POM'),('7','Return spring','C100S +QT'),('8','Blade','C75S +QT, coated'),('9','End hook','HC340LA'),('10','Rivets 2.5 mm (3)','Steel, bought'),('11','Lock slider and foot','PA66, TPU'),('12','Belt clip','C75S'),('13','Screws 3 x 16 (3)','Steel, bought'),('14','Label','PC film, bought'),('15','Wrist strap','Polyester, bought')]
BAL=[('7',(-20,36.5),(-58,36)),('8',(-27.5,36.5),(-58,46)),('5',(-3,33),(-58,24)),('6',(12,58),(20,84)),('11',(20,62),(48,78)),('4',(-24.6,61.9),(-52,72)),('3',(36,45),(58,58)),('9',(158,3),(166,20)),('10',(145,7),(145,22)),('1',(-33.5,30),(-58,12)),('13',(-31,12),(-58,1))]
def assembly(pdf,i,n):
    a0=cq.importers.importStep(H+'/../cad/tape_measure_assembly.step').val(); half=section(a0,0)
    f=plt.figure(figsize=(16.54,11.69)); f.patches.append(plt.Rectangle((.02,.025),.96,.95,fill=False,lw=1.2,transform=f.transFigure))
    a=f.add_axes([.03,.36,.62,.58]); a.set_aspect('equal'); a.axis('off'); a.set(xlim=(-66,172),ylim=(-16,92))
    for k,l in project(half,'front'): a.plot([q[0] for q in l],[q[1] for q in l],color='k',lw=LW[k]*.8)
    for k,pt,tp in BAL: a.annotate(k,pt,tp,fontsize=11,color='#1240a0',ha='center',va='center',arrowprops=dict(arrowstyle='-|>',lw=.6,color='#1240a0',mutation_scale=7),bbox=dict(boxstyle='circle',fc='white',ec='#1240a0',lw=.8))
    arrow(a,(-36.5,-6),(38.5,-6)); a.text(1,-5.4,'75 ±0.3',ha='center',va='bottom',fontsize=10,color='#1240a0'); arrow(a,(46,0),(46,73)); a.text(45,30,'73 ±0.3',rotation=90,ha='right',va='center',fontsize=10,color='#1240a0')
    f.text(.34,.945,'Cut through the middle, blade pulled 120 mm out',ha='center',fontsize=11,color='#444')
    b=f.add_axes([.67,.36,.30,.58]); b.set_aspect('equal'); b.axis('off')
    for k,l in project(a0,'right'): b.plot([q[0] for q in l],[q[1] for q in l],color='k',lw=LW[k]*.8)
    b.set(xlim=(-24,38),ylim=(-18,78)); arrow(b,(-16.7,-6),(16.7,-6)); b.text(0,-5.4,'33.4 +0.2/-0.3',ha='center',va='bottom',fontsize=10,color='#1240a0'); arrow(b,(-16.7,-14),(23.6,-14)); b.text(3,-13.4,'40.3 ±0.4 with clip',ha='center',va='bottom',fontsize=10,color='#1240a0')
    b.annotate('12',(23,45),(33,56),fontsize=11,color='#1240a0',ha='center',va='center',arrowprops=dict(arrowstyle='-|>',lw=.6,color='#1240a0',mutation_scale=7),bbox=dict(boxstyle='circle',fc='white',ec='#1240a0',lw=.8)); b.annotate('2',(17,62),(32,74),fontsize=11,color='#1240a0',ha='center',va='center',arrowprops=dict(arrowstyle='-|>',lw=.6,color='#1240a0',mutation_scale=7),bbox=dict(boxstyle='circle',fc='white',ec='#1240a0',lw=.8))
    f.text(.82,.945,'From the mouth',ha='center',fontsize=11,color='#444')
    for j,(k,nm,mt) in enumerate(PARTS):
        c,rw=divmod(j,8); f.text(.04+c*.24,.275-rw*.028,k,fontsize=10.5,weight='bold'); f.text(.06+c*.24,.275-rw*.028,nm,fontsize=10.5); f.text(.165+c*.24,.275-rw*.028,mt,fontsize=10.5,color='#666')
    f.text(.55,.275,'5 m x 25 mm tape measure, assembly',fontsize=15,weight='bold',va='top')
    f.text(.55,.24,'Screw torque: set by trial, start at 0.5 N·m.\nWind the spring about 5 turns before the blade is led out.\nHook must slide 0.90 ±0.05 mm. Class II: ±1.5 mm at 5 m from the hook.\nCoiled blade Ø59.8 against Ø60.7 free space in the case.\nItems 14 and 15 sit outside the cut and are not numbered on it.\nFor quotes and prototypes. Not released: a qualified engineer must check it first.',fontsize=11,va='top',linespacing=1.6)
    f.text(.965,.04,f'TM5-25-00  assembly   rev A   sheet {i} of {n}',ha='right',fontsize=10); f.add_artist(plt.Line2D([.02,.98],[.31,.31],color='k',lw=.8))
    pdf.savefig(f); f.savefig('/tmp/dwg_assembly.png',dpi=95); plt.close(f); print('assembly',flush=True)
if __name__=='__main__':
    os.makedirs(H+'/dxf',exist_ok=True); only=sys.argv[1:]
    with PdfPages(H+('/tape_measure_drawings.pdf' if not only else '/_test.pdf')) as pdf:
        if not only or 'assembly' in only: assembly(pdf,1,len(P)+1)
        L=[(i+2,p) for i,p in enumerate(P) if not only or p['n'] in only]
        for i,p in L: sheet(pdf,p,i,len(P)+1); print(p['n'],flush=True)
