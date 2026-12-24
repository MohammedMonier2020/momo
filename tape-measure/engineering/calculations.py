"""5 m x 25 mm tape measure: engineering calculations.
Run: python3 calculations.py  -> results.json and the charts beside it.
Every input is stated here. Items marked ASSUMED need a supplier or a test to confirm."""
import json, math as m, os
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=os.path.dirname(os.path.abspath(__file__)); pi=m.pi
R={}
# ---------------- inputs (match the CAD) ----------------
E=205e3; nu=.3; rho=7.85e-6
w=25.; ts=.10; tc=.02; Rc=15.; Lb=5150.        # blade: width, steel, coating a side, curve radius, length with tail
Rd=25.; pack=.85                               # drum radius; packing ASSUMED
rail=30.35                                     # first thing the coil could touch
b=22.; h=.14; Ls=5000.; Rm=1900.; r_open=.68   # spring strip; share of tensile strength at full extension
Rcav=23.3; Rpost=4.5; packs=.92                # packing ASSUMED
eta=.88; Fm=.25                                # reel friction loss and mouth drag ASSUMED
# ---------------- blade ----------------
def blade(ts=ts,Rc=Rc,pack=pack):
    t=ts+2*tc; D=E*ts**3/12/(1-nu**2)
    Ro=m.sqrt(Rd**2+Lb*t/pack/pi); N=(Ro-Rd)/(t/pack)
    kl=2/(Ro+Rd); kt=1/Rc
    U=.5*D*w*(kl**2+kt**2-2*nu*kl*kt)          # energy per mm to flatten and coil = force the spring must beat
    sig=E*ts/2/(1-nu**2)*max(1/Rd-nu*kt,kt-nu/Rd)
    a=w/2/Rc
    return dict(t=t,Ro=Ro,turns=N,U=U,sigma=sig,chord=2*Rc*m.sin(a),depth=Rc*(1-m.cos(a)),mass=Lb*w*(ts*rho+2*tc*1.2e-6))
def standout(ts=ts,Rc=Rc,tip_g=4.0):
    n=121; y=np.linspace(-w/2,w/2,n); dy=y[1]-y[0]; z0=Rc-Rc*np.cos(y/Rc); D=E*ts**3/12/(1-nu**2)
    D2=np.zeros((n-2,n))
    for i in range(n-2): D2[i,i:i+3]=[1,-2,1]
    D2/=dy**2; W=np.full(n,dy); W[[0,-1]]=dy/2; P=np.eye(n)-np.outer(np.ones(n),W/w); K0=D*dy*D2.T@D2; Q=P.T@np.diag(W)@P
    def en(k):
        wv=np.linalg.solve(K0+E*ts*k*k*Q+1e-9*np.eye(n)*D,-E*ts*k*k*Q@z0-D*nu*k*dy*D2.T@np.ones(n-2)); z=z0+wv
        return .5*E*ts*k*k*np.sum(W*(P@z)**2)+.5*D*dy*np.sum(k*k+(D2@wv)**2+2*nu*k*(D2@wv))
    ks=np.geomspace(1e-6,3e-2,90); M=[(en(k*1.001)-en(k*.999))/(k*.002) for k in ks]; i=1
    while i<len(M)-1 and M[i+1]>M[i]: i+=1
    q=blade(ts,Rc)['mass']*9.81/Lb; F=tip_g*1e-3*9.81
    return M[i],(-F+m.sqrt(F*F+2*q*M[i]))/q
B=blade(); Mc,Lso=standout()
R['blade']={k:round(v,3) for k,v in B.items()}|{'buckling_moment_Nmm':round(Mc),'standout_m':round(Lso/1e3,2)}
R['coil_fit']=[dict(pack=p,outer_radius=round(blade(pack=p)['Ro'],2),gap_to_rail=round(rail-blade(pack=p)['Ro'],2)) for p in(.75,.80,.85,.90)]
# ---------------- spring ----------------
def spring(h=h,Rc=Rc,r=r_open,eta=eta,L=Ls,elastic=True):
    bl=blade(Rc=Rc); I=b*h**3/12; rate=E*I*2*pi/L
    Mo=r*Rm*b*.14**2/6*(h/.14)**3; Mcl=Mo-rate*bl['turns']
    net=lambda M,rad: eta*M/rad-bl['U']-Fm
    return dict(M_open=Mo,M_closed=Mcl,rate=rate,F_open=Mo/(Rd+.1),F_closed=Mcl/bl['Ro'],net_open=net(Mo,Rd+.1),net_closed=net(Mcl,bl['Ro']))
A=Ls*h/packs/pi
turns_free=(m.sqrt(Rpost**2+A)-Rpost)/(h/packs)-(Rcav-m.sqrt(Rcav**2-A))/(h/packs)
S=spring(); so=6*S['M_open']/b/h**2; sc=6*S['M_closed']/b/h**2; sa,sm=(so-sc)/2,(so+sc)/2
Se=.36*Rm; s_ar=sa/(1-sm/Rm); bb=-m.log10(.9*Rm/Se)/3; Nf=1e6*(s_ar/Se)**(1/bb)
R['spring']={k:round(v,2) for k,v in S.items()}|dict(turns_available=round(turns_free,1),turns_used=round(B['turns'],1),turns_share_with_5_preturns=round((B['turns']+5)/turns_free,2),mass_g=round(Ls*b*h*rho*1e3),
  stress_open=round(so),stress_closed=round(sc),amplitude=round(sa),mean=round(sm),goodman_infinite_life=round(1/(sa/Se+sm/Rm),2),cycles_estimate=float('%.1e'%min(Nf,1e7)))
sb=B['sigma']/2; sarb=sb/(1-sb/1700); R['blade_fatigue']=dict(range=round(B['sigma']),equivalent_amplitude=round(sarb),endurance_estimate=round(.36*1700),factor=round(.36*1700/sarb,2))
# energy and snap-back: upper bound, all net work into the coil and hook end
W=2*pi*B['turns']*(S['M_open']+S['M_closed'])/2*eta/1e3-(B['U']+Fm)*5.0
J=.5*(.107+.011)*(.0275**2)/(.0275**2)+.121*.5*.6; v=m.sqrt(2*W/(.107*.85+J*.5)); R['snap_back']=dict(net_work_J=round(W,1),speed_upper_bound_m_s=round(v,1))
# sensitivity of the closed pull
base=S['net_closed']; sens=[]
for n,lo,hi in(('Strip thickness ±0.005 mm',spring(h=.135),spring(h=.145)),('Spring set, 63% to 73% of strength',spring(r=.63),spring(r=.73)),('Reel friction loss 20% to 6%',spring(eta=.80),spring(eta=.94)),('Curve radius 14 to 16 mm',spring(Rc=14),spring(Rc=16))): sens.append((n,lo['net_closed'],hi['net_closed']))
R['closed_pull_sensitivity']=[(n,round(a,2),round(c,2)) for n,a,c in sens]
# ---------------- lock ----------------
ang=17.; th=m.radians(49.55+ang); x,z=32.7*m.cos(th),32.7*m.sin(th); R['lock']=dict(friction_to_self_lock=round(x/z,2),pull_to_hold_N=round(S['F_open'],1),click_force_needed_at_mu_0p3_N=round(max(0,S['F_open']/.3*(x-.3*z))/31.4,2))
# ---------------- strength by hand ----------------
R['hand_checks']=dict(blade_stress_at_100N=round(100/(w*ts)),rivet_shear_at_100N=round(100/(3*pi*2.5**2/4),1),stretch_5m_at_50N_mm=round(50*5000/(w*ts*E),2),strap_bar_stress_at_50N=round(25*2.3/(pi*3.2**3/32),1),screw_pullout_estimate_N=round(pi*3*6.5*20*.5),steel_growth_5m_per_K_mm=round(11.5e-6*5000,4))
# ---------------- accuracy stack ----------------
# (name, half-range at length L in m, applies to zero end?)
def stack(L):
    return [('Printing scale pitch, 0.06 mm/m',.06*L),('Strip temperature at print, ±3 °C',11.5e-3*L*3),('Print pull off by ±5 N',5*L*1e3/(w*ts*E)),('Curl and coil set',.02*L),
            ('Hook hole to scale zero',.12),('Hook lug square and flat',.08),('Slide vs hook thickness',.06)]
rng=np.random.default_rng(1); limits=lambda L:.3+.2*m.ceil(L)
R['accuracy']=[]
for L in(1,2,3,4,5):
    c=stack(L); wc=sum(v for _,v in c); s=sum(rng.normal(0,v/2.576,400000) for _,v in c)   # each half-range taken as 99% limits (Cpk about 0.86)
    R['accuracy'].append(dict(L=L,limit_from_hook=round(limits(L)+.2,2),limit_marks=round(limits(L),2),worst_case=round(wc,2),rss_99=round(float(np.quantile(abs(s),.99)),2),share_outside=float((abs(s)>limits(L)+.2).mean())))
R['stack_5m']=[(n,round(v,3)) for n,v in stack(5)]
json.dump(R,open(f'{OUT}/results.json','w'),indent=1,ensure_ascii=False)
if __name__=='__main__': print(json.dumps(R,indent=1,ensure_ascii=False))
# ---------------- charts ----------------
BL,OR,INK,MU,GR='#2a78d6','#eb6834','#1c1d1f','#6b6e73','#e4e5e7'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.edgecolor':GR,'axes.labelcolor':MU,'xtick.color':MU,'ytick.color':MU,'text.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlesize':13,'savefig.dpi':180,'savefig.bbox':'tight'})
# 1 retraction force
f,a=plt.subplots(figsize=(8.4,4.2)); x=np.linspace(0,5,60); n=x/5*B['turns']; rad=B['Ro']-(B['Ro']-Rd-.1)*x/5
gross=eta*(S['M_closed']+S['rate']*n)/rad; need=np.full_like(x,B['U']+Fm)
a.plot(x,gross,color=BL,lw=2.2); a.plot(x,need,color=OR,lw=2.2); a.fill_between(x,need,gross,color=BL,alpha=.10,lw=0)
a.text(1.9,2.72,'Spring pull at the blade',color=INK); a.text(2.2,1.02,'Needed to flatten the curve and beat friction',color=INK)
a.annotate(f"{S['net_open']:.1f} N spare\nfully out",(5,(gross[-1]+need[-1])/2),ha='right',va='center'); a.annotate(f"{S['net_closed']:.2f} N spare\nat the very end",(0.02,gross[0]),(.25,2.45),arrowprops=dict(arrowstyle='-',color=MU))
a.set(xlabel='Blade out (m)',ylabel='Pull (N)',ylim=(0,3.6),xlim=(0,5)); a.grid(axis='y',color=GR,lw=.8); a.set_title('The spring beats the blade all the way, but only just at the end'); f.savefig(f'{OUT}/chart_retraction.png'); plt.close(f)
# 2 accuracy
f,a=plt.subplots(figsize=(8.4,4.2)); Ls_=[d['L'] for d in R['accuracy']]
a.step([0]+Ls_,[R['accuracy'][0]['limit_from_hook']]+[d['limit_from_hook'] for d in R['accuracy']],where='pre',color=INK,lw=2); a.bar([l-.5-.17 for l in Ls_],[d['worst_case'] for d in R['accuracy']],.3,color=OR); a.bar([l-.5+.17 for l in Ls_],[d['rss_99'] for d in R['accuracy']],.3,color=BL)
for d in R['accuracy']: a.text(d['L']-.5-.17,d['worst_case']+.02,f"{d['worst_case']:.2f}",ha='center',fontsize=9.5); a.text(d['L']-.5+.17,d['rss_99']+.02,f"{d['rss_99']:.2f}",ha='center',fontsize=9.5)
a.text(4.98,1.53,'Class II limit from the hook, ±1.5 mm at 5 m',ha='right'); a.set(xlabel='Length measured, rounded up (m)',ylabel='Error (± mm)',ylim=(0,1.75),xlim=(0,5)); a.set_xticks([l-.5 for l in Ls_],Ls_)
a.legend(handles=[plt.Rectangle((0,0),1,1,color=OR),plt.Rectangle((0,0),1,1,color=BL)],labels=['Everything at its worst','99 of 100 tapes'],frameon=False,loc='upper left'); a.set_title('Predicted error stays inside Class II at every metre'); f.savefig(f'{OUT}/chart_accuracy.png'); plt.close(f)
# 3 stack
f,a=plt.subplots(figsize=(8.4,3.4)); c=sorted(R['stack_5m'],key=lambda t:t[1]); a.barh([n for n,_ in c],[v for _,v in c],color=BL,height=.6)
for i,(n,v) in enumerate(c): a.text(v+.004,i,f'±{v:.2f}',va='center')
a.set(xlim=(0,.36),xticks=[]); a.spines['bottom'].set_visible(False); a.tick_params(axis='y',length=0,labelcolor=INK); a.set_title('Where the error at 5 m comes from (mm)'); f.savefig(f'{OUT}/chart_error_sources.png'); plt.close(f)
# 4 sensitivity
f,a=plt.subplots(figsize=(8.4,3)); 
for i,(n,lo,hi) in enumerate(reversed(sens)):
    l,u=min(lo,hi),max(lo,hi); a.barh(i,u-max(l,0),left=max(l,0),color=BL,height=.5)
    if l<0: a.barh(i,min(u,0)-l,left=l,color=OR,height=.5)
    a.text(u+.02,i,f'{u:.2f}',va='center'); a.text(l-.02,i,f'{l:.2f}',va='center',ha='right')
a.axvline(0,color=INK,lw=1.5); a.axvline(base,color=MU,lw=1,ls=':'); a.set_yticks(range(len(sens)),[n for n,_,_ in reversed(sens)]); a.tick_params(axis='y',length=0,labelcolor=INK); a.set(xlabel='Spare pull with the blade fully in (N). Below zero it stops short',xlim=(min(min(x[1:]) for x in sens)-.2,max(max(x[1:]) for x in sens)+.2)); a.set_title('What could stop it closing fully'); f.savefig(f'{OUT}/chart_sensitivity.png'); plt.close(f)
