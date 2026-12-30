"""Animaciones de la grulla: un pequeño resolutor de poses (alas que se pliegan de verdad, cuello en S y patas con apoyo) y los clips."""
import math, numpy as np
import grulla_a as G
A=G.A; n_=G.n_; FPS=60
def RX(a): a=math.radians(a); c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def RY(a): a=math.radians(a); c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def RZ(a): a=math.radians(a); c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
H={n:A(*b[0]) for n,b in G.B.items()}; Q={n:A(*b[1]) for n,b in G.B.items()}; PA={n:b[2] for n,b in G.B.items()}
def marco(d,x): d=n_(d); y=n_(x-d*(x@d)); return np.stack([y,d,np.cross(y,d)],1)
FEET={k:H["dedos"+k] for k in"LR"}; LT=np.linalg.norm(H["dedosL"]-H["tarsoL"]); LM=np.linalg.norm(H["piernaL"]-H["musloL"]); LP=np.linalg.norm(H["tarsoL"]-H["piernaL"])
def ang(d): return math.degrees(math.atan2(d[1],d[0]))
AP=[ang(d) for _,d,_,_ in G.PRI]; AS=[ang(d) for _,d,_,_ in G.SEC]; AT=[ang(d) for _,d,_,_ in G.TER]
BASE=dict(ry=0,loc=(0,0,0),rot=(0,0,0),nk=(0,0,0,0,0),ny=(0,0,0),hd=(4,0,0),mb=0,pn=0,ct=0,abL=0,abR=0,alL=0,alR=0,avL=0,avR=0,twL=0,twR=0,mu=0,fan=0,lag=0,fL=(0,0,0,0,0),fR=(0,0,0,0,0),aire=0)
con=lambda b,**k:{**b,**k}
def pose(p):
    """rotación local de cada hueso (en ejes de reposo del mundo) y desplazamiento del cuerpo"""
    R={}; ry=RZ(p["ry"]); D={}; X={}
    def pone(n,rot):
        q=PA[n]; R[n]=rot; D[n]=D[q]@rot; X[n]=X[q]+D[q]@(H[n]-H[q])
    R["root"]=D["root"]=ry; X["root"]=H["root"]; a,b,c=p["rot"]; rb=RZ(c)@RX(a)@RY(b); R["cuerpo"]=rb; D["cuerpo"]=ry@rb; X["cuerpo"]=ry@(H["cuerpo"]+A(*p["loc"])); lb=A(*p["loc"]); pone("pecho",RX(p.get("pc",0))); pone("cola",RX(p["ct"]))
    y=p["ny"]; s=0
    for i in range(5): pone("cuello%d"%(i+1),RZ(y[0]*(.5 if i==0 else .1 if i<3 else .15))@RX(p["nk"][i])@RY(y[1]*.2)); s+=p["nk"][i]
    h=p["hd"]; pone("cabeza",RZ(h[2])@RX(h[0]-s-a*(1 if not p.get("lib") else 0))@RY(h[1])); pone("mandibula",RX(-p["mb"]*-1)); pone("penacho",RX(-p["pn"]))
    for k,s in(("L",1),("R",-1)):
        u=p["ab"+k]; q=1-u; m=p["mu"]; al,av,tw=p["al"+k],p["av"+k],p["tw"+k]
        pone("brazo"+k,RX(-16*q)@RY(s*(72*q-al))@RZ(s*(76*q-av))@RX(tw)); pone("ante"+k,RZ(s*(-142*q))@RY(s*(-al*.12*u+m*.4))); pone("mano"+k,RZ(s*(140*q))@RY(s*(-al*.10*u+m)))
        for i,g in enumerate(AP): pone("pr%d%s"%(i,k),RZ(s*((91+.5*i-g-74)*q+p["fan"]*(4.5-i)*u))@RY(s*p["lag"]*(.4+.12*i)*u)@RX(-(1.2*i)*q))
        for i,g in enumerate(AS): pone("se%d%s"%(i,k),RZ(s*((93-g+66)*q))@RY(s*p["lag"]*.35*u)@RX(-2*q))
        for i,g in enumerate(AT): pone("te%d%s"%(i,k),RZ(s*((97-g-76)*q))@RX(-10*q-5*u))
        # pata: el pie manda
        f=p["f"+k]; ft=ry@(FEET[k]+A(f[0],f[1],f[2])); hip=X["cuerpo"]+D["cuerpo"]@(H["muslo"+k]-H["cuerpo"]); lat=ry@RZ(f[4])@A(1,0,0); Y=ry@A(0,1,0); baja=max(0,1.09+LT*.98-np.linalg.norm(hip-ft)); up=n_((ry@A(0,.13+.75*baja+f[3]*-.0,1.0))+.55*n_(hip-ft)); up=n_(up+Y*math.tan(math.radians(max(-70,min(70,f[3]*.55))))*.8) if f[3] else up
        for _ in range(12):
            an=ft+up*LT; v=hip-an; l=np.linalg.norm(v)
            if l<(LM+LP)*.995: break
            up=n_(up+.18*v/l)
        l=min(max(l,abs(LM-LP)+.02),(LM+LP)*.998); d=n_(v); c=(LP*LP+l*l-LM*LM)/(2*LP*l); po=-(D["cuerpo"]@A(0,1,0)); po=n_(po-d*(po@d)); kn=an+d*LP*c+po*LP*math.sqrt(max(0,1-c*c)); hip2=an+d*l
        def lleva(n,a,b,x): F0=marco(Q[n]-H[n],A(1,0,0)); F1=marco(b-a,x); q=PA[n]; D[n]=F1@F0.T; R[n]=D[q].T@D[n]; X[n]=a
        cx=D["cuerpo"]@A(1,0,0); lleva("muslo"+k,hip2,kn,cx); lleva("pierna"+k,kn,an,n_(cx+lat)); lleva("tarso"+k,an,ft,lat); D["dedos"+k]=ry@RZ(f[4])@RX(f[3]); R["dedos"+k]=D["tarso"+k].T@D["dedos"+k]
    return R,ry@(H["cuerpo"]+lb)-ry@H["cuerpo"],D,X
def mz(a,b,u): return a+(b-a)*u if isinstance(a,(int,float)) else tuple(mz(x,y,u) for x,y in zip(a,b))
E_={"l":lambda u:u,"io":lambda u:u*u*(3-2*u),"i":lambda u:u**3,"i2":lambda u:u*u,"o":lambda u:1-(1-u)**3,"o2":lambda u:1-(1-u)**2,"oo":lambda u:1-(1-u)**5,"b":lambda u:1-(1-u)**2*math.cos(u*5)}
def claves(ini,*L):
    o=[(0,"l",ini)]
    for t,e,k in L: o.append((t,e,{**o[-1][2],**k}))
    def f(t,T):
        for (a,_,p),(b,e,q) in zip(o,o[1:]):
            if t<=b: u=E_[e]((t-a)/(b-a)); r={k:mz(p[k],q[k],u) if k in p and not isinstance(p[k],bool) else q[k] for k in q}; break
        else: r=dict(o[-1][2])
        # vida: nada queda quieto del todo
        r["nk"]=tuple(x+.9*math.sin(t*5.2+i*.9) for i,x in enumerate(r["nk"])); return r
    f.T=o[-1][0]; f.fin=o[-1][2]; return f
S=lambda t,T,n=1,d=0.:math.sin(2*math.pi*(n*t/T+d)); s2=lambda x:math.sin(2*math.pi*x); c2=lambda x:math.cos(2*math.pi*x)
ALTO=(-14,-6,16,14,2); COIL=(-46,-26,52,60,24); TIRA=(66,30,2,-8,-10); DORSO=(-52,-62,-40,30,50)
def ala(b,v,**k): return con(b,abL=v,abR=v,**{x+l:y for x,y in k.items() for l in"LR"})
REP=con(BASE,nk=ALTO,hd=(8,0,0),mb=-4,ct=-6,rot=(-3,0,0)); GUA=con(REP,nk=(-28,-16,34,34,10),rot=(4,0,0),loc=(0,.05,-.14),hd=(12,0,0),fL=(.06,-.20,0,0,6),fR=(-.06,.22,0,0,-6),abL=.10,abR=.10,alL=-6,alR=-6)
def reposo(t,T): r=S(t,T); return con(REP,loc=(.03*S(t,T,1,.1),0,.018*r),nk=tuple(x+1.6*S(t,T,1,-.08*i) for i,x in enumerate(ALTO)),ny=(9*S(t,T,1,.2),4*S(t,T,2),0),hd=(8+3*S(t,T,2,.1),5*S(t,T,1,.3),10*S(t,T,1,.12)),ct=-6+3*S(t,T,2),pn=5*max(0,S(t,T,2,.2)),abL=.015+.012*r,abR=.015+.012*S(t,T,1,.2))
def guardia(t,T): r=S(t,T); return con(GUA,loc=(.05*S(t,T,1,.1),.05,-.14+.03*S(t,T,2)),nk=tuple(x+2.6*S(t,T,2,-.07*i) for i,x in enumerate(GUA["nk"])),ny=(7*r,5*S(t,T,1,.2),0),hd=(12+3*S(t,T,2,.1),6*S(t,T,1,.4),-5*r),pn=14+5*S(t,T,2),alL=-6+3*S(t,T,2),alR=-6+3*S(t,T,2,.1),ct=-10+4*S(t,T,2))
DOR=con(REP,loc=(-.20,.04,.02),rot=(-1,3,0),nk=(-40,-58,-50,-26,12),ny=(66,0,0),hd=(-150,0,46),mb=-4,pn=-10,fL=(-.10,-.26,1.02,62,0),fR=(.10,.02,0,0,-4),lib=1)
def dormida(t,T): r=S(t,T); return con(DOR,loc=(-.20+.012*S(t,T,1,.3),.04,.02+.022*r),nk=tuple(x+1.2*S(t,T,1,-.1*i) for i,x in enumerate(DOR["nk"])),abL=.02+.012*r,abR=.02+.012*r,ct=-6+2*r)
DESPERTAR=claves(DOR,(.35,"io",dict(nk=(-36,-52,-40,-20,14),hd=(-120,0,40))),(1.05,"io",dict(nk=(-20,-20,10,16,8),ny=(20,0,0),hd=(0,0,14),loc=(-.12,.02,-.02),lib=0)),(1.35,"io",dict(fL=(.08,-.06,.0,0,6),fR=(-.06,.10,0,0,-6),loc=(0,.02,-.12),ny=(0,0,0),nk=(-34,-22,40,42,14),hd=(16,0,0))),(1.75,"io",dict(loc=(0,.04,-.38),rot=(12,0,0),abL=.12,abR=.12)),(2.15,"o",dict(loc=(0,-.05,.05),rot=(-16,0,0),abL=1,abR=1,alL=46,alR=46,avL=12,avR=12,fan=1.4,nk=(-20,-10,12,6,-6),hd=(-26,0,0),mb=20,pn=34,ct=-24)),(2.6,"io",dict(alL=34,alR=34,lag=-4)),(3.15,"io",dict(alL=52,alR=52,mb=26,hd=(-34,0,0))),(3.8,"io",dict(GUA)))
def pasos(u,L,al,du):
    u%=1
    if u<du: k=u/du; return -L/2+L*k,0,0
    k=(u-du)/(1-du); e=k*k*(3-2*k); return L/2-L*e,al*math.sin(math.pi*k)**.8,52*math.sin(math.pi*min(1,k*1.25))*(1-k*.4)
def andar(t,T):
    u=t/T; a,b=pasos(u,1.30,.42,.60),pasos(u+.5,1.30,.42,.60); bob=lambda f:16*(abs(((u*2+f)%1)-.5)*2-.5); return con(REP,loc=(.05*s2(u+.05),0,-.05+.035*c2(2*u)),rot=(1+1.5*s2(2*u),2.5*s2(u),4*c2(u)),nk=(-14+bob(0)*.5,-6+bob(.1)*.6,16-bob(.1)*.7,14-bob(.2)*.3,2),ny=(-3*c2(u),0,0),hd=(8,0,0),fL=(-.07,a[0],a[1],a[2],3),fR=(.07,b[0],b[1],b[2],-3),abL=.03+.02*s2(2*u),abR=.03+.02*s2(2*u+.2),ct=-6+4*s2(2*u+.3),pn=3)
def correr(t,T):
    u=t/T; a,b=pasos(u,2.0,.72,.40),pasos(u+.5,2.0,.72,.40); return con(REP,loc=(.03*s2(u),-.05,-.16+.09*c2(2*u+.3)),rot=(17+2*s2(2*u),3*s2(u),5*c2(u)),nk=(24,8,2,0,-6),hd=(16+3*s2(2*u),0,0),fL=(-.10,a[0]+.1,a[1],a[2]*1.2,2),fR=(.10,b[0]+.1,b[1],b[2]*1.2,-2),abL=.42+.08*s2(2*u),abR=.42+.08*s2(2*u),alL=26+12*s2(2*u),alR=26+12*s2(2*u),mb=10,pn=16,ct=-14,fan=.5)
CAR=con(GUA,loc=(0,.42,-.20),rot=(-8,0,0),nk=COIL,hd=(6,0,0),mb=4,pn=26,abL=.24,abR=.24,alL=8,alR=8,fL=(.10,-.42,0,0,8),fR=(-.10,.46,0,0,-10)); PIC=con(CAR,loc=(0,-.86,-.52),rot=(30,0,0),nk=TIRA,hd=(47,0,0),mb=-5,pn=-6,abL=.46,abR=.46,alL=38,alR=38,avL=-34,avR=-34,ct=-26,fL=(.10,-.74,0,0,6),fR=(-.10,.52,0,16,-8))
PICOTAZO=claves(GUA,(.34,"io",dict(CAR)),(.56,"io",dict(loc=(0,.48,-.24),nk=(-52,-30,56,64,26),hd=(2,0,0))),(.64,"i2",dict(PIC)),(.70,"o",dict(loc=(0,-.90,-.56))),(.86,"io",dict(PIC,mb=8)),(1.30,"io",dict(GUA)))
DOBLE=claves(GUA,(.32,"io",dict(CAR,ny=(-10,0,0))),(.50,"io",dict(nk=(-52,-30,56,64,26))),(.575,"i2",dict(PIC,ny=(16,0,0),fL=(.10,-.42,0,0,6))),(.72,"io",dict(CAR,loc=(0,.02,-.26),ny=(14,0,0),fL=(.10,-.42,0,0,6),fR=(-.10,.10,.18,20,-8))),(.86,"l",dict(nk=(-52,-30,56,64,26),fR=(-.10,-.55,0,0,-6))),(.935,"i2",dict(PIC,loc=(0,-1.0,-.50),ny=(-18,0,0),fL=(.10,.42,0,14,6),fR=(-.10,-.66,0,0,-6))),(1.10,"io",dict(CAR,loc=(0,-.05,-.06),ny=(0,0,0),rot=(-20,0,0),abL=.75,abR=.75,alL=40,alR=40,fL=(.10,.42,0,8,6),fR=(-.10,-.50,0,0,-6))),(1.34,"io",dict(loc=(0,.10,.02),nk=(-56,-34,58,66,28))),(1.43,"i2",dict(PIC,loc=(0,-1.30,-.52),rot=(34,0,0),hd=(60,0,0),abL=.95,abR=.95,alL=58,alR=58,avL=-20,avR=-20,fL=(.10,-1.0,0,0,6),fR=(-.10,.20,0,14,-6))),(1.70,"io",dict(mb=8)),(2.15,"io",dict(GUA)))
ATRAS=dict(abL=1,abR=1,alL=38,alR=38,avL=-44,avR=-44,twL=-14,twR=-14,fan=-1.0)
ALETAZO=claves(GUA,(.30,"io",dict(loc=(0,.10,-.36),rot=(2,0,0),abL=.5,abR=.5,alL=16,alR=16)),(.72,"io",dict(ATRAS,loc=(0,.30,-.10),rot=(-24,0,0),nk=(-36,-22,34,36,10),hd=(-4,0,0),mb=10,pn=30,ct=-20)),(.84,"l",dict(alL=44,alR=44)),(.97,"i2",dict(alL=-34,alR=-34,avL=56,avR=56,twL=16,twR=16,mu=10,lag=-7,fan=1.2,loc=(0,-.34,-.62),rot=(24,0,0),nk=(10,4,16,18,0),hd=(22,0,0),mb=22)),(1.12,"o",dict(alL=-40,alR=-40,avL=68,avR=68,lag=4,loc=(0,-.10,-.58))),(1.40,"io",dict(alL=6,alR=6,avL=20,avR=20,mu=0,lag=0,abL=.7,abR=.7,twL=0,twR=0)),(1.80,"io",dict(GUA)))
GIRO=claves(GUA,(.30,"io",dict(loc=(0,.0,-.44),rot=(6,0,-26),abL=.35,abR=.35,ny=(-24,0,0))),(.56,"io",dict(ry=-34,abL=.9,abR=.9,alL=-4,alR=-4,avL=-22,avR=-22,loc=(0,0,-.50))),(.66,"i2",dict(ry=20,abL=1,abR=1,alL=-14,alR=-14,avL=4,avR=4,lag=6,fan=1.0,nk=(20,10,10,8,0),ny=(20,0,0),hd=(20,0,0),mb=16,loc=(0,0,-.30),rot=(8,10,0),fL=(.0,-.10,.30,20,0),fR=(-.06,.12,0,0,0))),(.92,"l",dict(ry=290,alL=-12,alR=-12)),(1.10,"o2",dict(ry=360,lag=-3,fL=(.10,-.35,0,0,6),fR=(-.10,.35,0,0,-6),loc=(0,0,-.46),rot=(8,0,0),ny=(0,0,0))),(1.35,"io",dict(abL=.6,abR=.6,alL=14,alR=14,lag=0,fan=0)),(1.75,"io",con(GUA,ry=360)))
PLUMAS=claves(GUA,(.28,"io",dict(loc=(0,0,-.46),rot=(8,0,0),abL=.3,abR=.3)),(.52,"o",dict(loc=(0,.2,1.05),rot=(-26,0,0),ATR=0,abL=1,abR=1,alL=64,alR=64,avL=-18,avR=-18,nk=(-30,-10,22,24,6),hd=(-2,0,0),pn=36,mb=12,fL=(0,.35,.95,56,0),fR=(0,.55,.85,56,0))),(.78,"io",dict(loc=(0,.3,1.20),alL=70,alR=70)),(.90,"i2",dict(alL=-24,alR=-24,avL=40,avR=40,mu=14,lag=-10,rot=(6,0,0),nk=(16,6,10,8,0),hd=(26,0,0),mb=24)),(1.10,"io",dict(alL=58,alR=58,avL=-14,avR=-14,mu=0,lag=8,rot=(-20,0,0))),(1.22,"i2",dict(alL=-26,alR=-26,avL=42,avR=42,mu=14,lag=-10,rot=(8,0,0))),(1.48,"io",dict(alL=26,alR=26,avL=0,avR=0,mu=0,lag=6,loc=(0,.1,.35),fL=(.06,-.05,.42,20,0),fR=(-.06,.15,.36,20,0))),(1.66,"i2",dict(loc=(0,.05,-.40),rot=(10,0,0),fL=(.08,-.22,0,0,6),fR=(-.08,.24,0,0,-6),abL=.6,abR=.6,lag=0)),(2.05,"io",dict(GUA)))
PC={k:v for k,v in PLUMAS.fin.items()}
VOL=con(BASE,aire=1,rot=(-14,0,0),nk=(18,6,8,8,-2),hd=(14,0,0),mb=0,ct=-10,abL=1,abR=1,fL=(.0,.75,.62,64,0),fR=(.0,.82,.56,64,0),pn=8)
def vuelo(t,T): u=t/T; a=c2(u); q=s2(u); m=max(0,q)*-14+max(0,-q)*10; return con(VOL,loc=(0,0,-.16*c2(u+.08)),rot=(-14+3*q,0,0),alL=12+40*a,alR=12+40*a,avL=6-12*q,avR=6-12*q,mu=m,lag=-9*q,twL=10*q,twR=10*q,fan=.6+.5*a,nk=(18+3*q,6,8,8-3*q,-2),fL=(0,.75,.62+.05*a,64,0),fR=(0,.82,.56+.05*a,64,0),ct=-10+6*q)
def planeo(t,T): r=S(t,T); return con(VOL,rot=(8+1.5*r,2*S(t,T,1,.3),0),loc=(0,0,.04*r),alL=12+3*r,alR=12+3*S(t,T,1,.1),avL=2,avR=2,fan=1.0,lag=2*r,nk=(48,16,4,-2,-4),hd=(12,0,0),fL=(0,1.05,.95,84,0),fR=(0,1.08,.93,84,0),mu=-6)
DIV=con(VOL,rot=(58,0,0),nk=(40,20,8,0,-6),hd=(64,0,0),mb=-5,abL=.62,abR=.62,alL=30,alR=30,avL=-52,avR=-52,fan=-1.4,lag=-4,fL=(0,1.55,1.75,120,0),fR=(0,1.60,1.70,120,0),pn=-12,ct=-4)
def picado(t,T): return con(DIV,lag=-4+3*S(t,T,3),alL=30+2*S(t,T,3),alR=30+2*S(t,T,3,.3),rot=(58,2.5*S(t,T,1),0))
DESPEGUE=claves(GUA,(.26,"io",dict(loc=(0,.05,-.58),rot=(12,0,0),abL=.55,abR=.55,alL=20,alR=20,avL=-10,avR=-10)),(.40,"io",dict(abL=1,abR=1,alL=62,alR=62)),(.56,"i2",dict(alL=-34,alR=-34,mu=12,lag=-10,loc=(0,-.05,.34),rot=(-22,0,0),nk=(4,2,10,10,0),fL=(.04,.10,.06,34,4),fR=(-.04,.20,.04,34,-4))),(.80,"io",dict(alL=52,alR=52,mu=-10,lag=8,fL=(0,.55,.55,60,0),fR=(0,.65,.50,60,0),loc=(0,0,.1))),(.95,"io",con(vuelo(0,1))))
ATERRIZA=claves(con(vuelo(0,1)),(.22,"io",dict(rot=(-34,0,0),alL=20,alR=20,avL=30,avR=30,fan=1.6,fL=(.06,-.45,.40,-10,4),fR=(-.06,-.30,.36,-10,-4),nk=(-6,0,16,16,4))),(.40,"i2",dict(rot=(-10,0,0),loc=(0,.0,-.36),alL=44,alR=44,avL=10,avR=10,fL=(.08,-.28,0,0,6),fR=(-.08,.20,0,0,-6))),(.62,"o",dict(loc=(0,.02,-.42),rot=(8,0,0),alL=26,alR=26,abL=.8,abR=.8)),(1.0,"io",dict(GUA)))
CLA=con(GUA,loc=(0,-.30,-.62),rot=(44,0,0),nk=(50,22,6,-2,-4),hd=(74,0,0),mb=2,abL=.8,abR=.8,alL=40,alR=40,avL=-10,avR=-10,fL=(.22,-.30,0,0,14),fR=(-.22,.40,0,0,-14),ct=-30,pn=20)
def clavada(t,T): j=s2(3*t/T)*(.4+.6*max(0,s2(t/T))); return con(CLA,loc=(0.02*j,-.30+.10*abs(j),-.62+.07*j),rot=(44-7*abs(j),5*j,6*s2(2*t/T)),alL=40+18*s2(2*t/T),alR=40+18*s2(2*t/T+.2),lag=-7*c2(2*t/T),nk=(50-6*abs(j),22,6,-2,-4),ny=(5*j,0,0),hd=(74+3*j,0,0))
IMPACTO=claves(con(picado(0,1)),(.05,"o",dict(CLA,fL=(.1,.30,.55,50,8),fR=(-.1,.45,.50,50,-8))),(.22,"i2",dict(CLA)),(.50,"io",dict(loc=(0,-.1,-.50),alL=54,alR=54)),(1.05,"io",dict(GUA)))
GRITO=claves(GUA,(.45,"io",dict(loc=(0,.12,-.38),rot=(10,0,0),nk=COIL,hd=(26,0,0),abL=.4,abR=.4,alL=8,alR=8)),(.80,"o",dict(loc=(0,-.05,.06),rot=(-22,0,0),nk=(-4,-6,-2,-4,-8),hd=(-66,0,0),mb=30,pn=48,abL=1,abR=1,alL=44,alR=44,avL=14,avR=14,fan=1.5,ct=-28)),(1.1,"io",dict(alL=36,alR=36,mb=34,lag=5)),(1.45,"io",dict(alL=50,alR=50,lag=-5,hd=(-72,0,0))),(1.8,"io",dict(alL=38,alR=38,lag=4,mb=26)),(2.4,"io",dict(GUA)))
GOLPE=claves(GUA,(.07,"o",dict(loc=(.10,.28,-.10),rot=(-10,8,6),nk=(-40,-4,20,30,14),ny=(24,12,0),hd=(-10,16,10),mb=18,abL=.4,abR=.3,alL=20,alR=14)),(.52,"io",dict(GUA)))
def aturdida(t,T): r=S(t,T); return con(GUA,loc=(.16*r,.05,-.26+.05*S(t,T,2)),rot=(12,6*r,4*S(t,T,1,.2)),nk=(20,18,22,14,0),ny=(26*S(t,T,1,.1),14*S(t,T,1,.3),0),hd=(44+8*S(t,T,2),16*S(t,T,1,.2),14*S(t,T,1,.25)),mb=12,abL=.35+.1*r,abR=.35-.1*r,alL=-12,alR=-12,fL=(.16,-.2,0,0,10),fR=(-.16,.25,0,0,-10),pn=-4)
CAI=con(GUA,loc=(0,.10,-1.52),rot=(4,-7,0),nk=(44,28,18,6,-8),ny=(20,0,0),hd=(58,10,0),mb=14,abL=.92,abR=.70,alL=-22,alR=-20,avL=-6,avR=-22,lag=6,fL=(.22,-.42,0,0,16),fR=(-.24,.20,0,0,-22),ct=2,pn=-12)
DERRIBADA=claves(GUA,(.14,"o",dict(loc=(.1,.30,.06),rot=(-22,10,0),nk=(-44,-10,10,20,10),hd=(-30,0,0),mb=30,abL=.8,abR=.8,alL=50,alR=40)),(.46,"i2",dict(CAI,loc=(0,.10,-1.58),alL=20,alR=22,nk=(20,10,20,20,0),lag=-8)),(.62,"o",dict(alL=-24,alR=-22,lag=8,loc=(0,.10,-1.48))),(.95,"io",dict(CAI)))
def rendida(t,T): r=S(t,T,2); return con(CAI,loc=(0,.10,-1.52+.03*r),nk=tuple(x+1.5*S(t,T,2,-.1*i) for i,x in enumerate(CAI["nk"])),ny=(20+5*S(t,T),0,0),hd=(58+3*r,10,3*S(t,T)),mb=14+5*r,alL=-22+1.5*r,alR=-20+1.5*r)
ALZARSE=claves(CAI,(.25,"io",dict(loc=(0,.05,-1.30),abL=.9,abR=.9,alL=10,alR=10,nk=(10,6,20,20,4),hd=(20,0,0))),(.55,"o",dict(loc=(0,0,-.30),alL=-30,alR=-30,lag=-8,rot=(-8,0,0),fL=(.10,-.24,0,0,8),fR=(-.10,.24,0,0,-8))),(.80,"io",dict(alL=34,alR=34,lag=6,nk=(-20,-10,24,24,4),hd=(-10,0,0),mb=18,pn=30)),(1.2,"io",dict(GUA)))
LIBERADA=claves(CAI,(1.2,"io",dict(nk=(30,20,18,10,0),hd=(34,0,0),mb=0,ny=(6,0,0))),(2.4,"io",dict(loc=(0,.05,-.90),rot=(0,0,0),abL=.5,abR=.5,alL=0,alR=0,nk=(-4,0,14,14,2),hd=(10,0,0),ny=(0,0,0),pn=6)),(3.3,"io",dict(loc=(0,0,.0),fL=(.02,-.06,0,0,3),fR=(-.02,.08,0,0,-3),nk=(-12,-4,14,12,0),hd=(0,0,0))),(4.3,"io",dict(rot=(-14,0,0),abL=1,abR=1,alL=50,alR=50,avL=10,avR=10,fan=1.3,nk=(-10,-8,2,-2,-6),hd=(-40,0,0),pn=26,lag=-3)),(5.0,"io",dict(alL=40,alR=40,lag=3)),(6.2,"io",dict(REP)))
REV=claves(REP,(1.1,"io",dict(rot=(20,0,0),loc=(0,-.05,-.22),nk=(56,40,26,8,-6),hd=(84,0,0),abL=.12,abR=.12)),(2.3,"io",dict(hd=(88,0,0))),(3.6,"io",dict(REP)))
f_=lambda n,f:(n,f,f.T)
CLIPS=[("reposo",reposo,4.0),("guardia",guardia,2.2),("dormida",dormida,5.5),f_("despertar",DESPERTAR),("andar",andar,1.2),("correr",correr,.62),f_("picotazo",PICOTAZO),f_("doble",DOBLE),f_("aletazo",ALETAZO),f_("giro",GIRO),f_("plumas",PLUMAS),("vuelo",vuelo,.86),("planeo",planeo,2.4),("picado",picado,.6),f_("despegue",DESPEGUE),f_("aterriza",ATERRIZA),("clavada",clavada,1.6),f_("impacto",IMPACTO),f_("grito",GRITO),f_("golpe",GOLPE),("aturdida",aturdida,2.2),f_("derribada",DERRIBADA),("rendida",rendida,2.8),f_("alzarse",ALZARSE),f_("liberada",LIBERADA),f_("reverencia",REV)]
def cuat(M):
    t=np.trace(M)
    if t>0: s=math.sqrt(t+1)*2; q=[s/4,(M[2,1]-M[1,2])/s,(M[0,2]-M[2,0])/s,(M[1,0]-M[0,1])/s]
    else:
        i=int(np.argmax(np.diag(M))); j,k=(i+1)%3,(i+2)%3; s=math.sqrt(max(1e-12,1+M[i,i]-M[j,j]-M[k,k]))*2; q=[(M[k,j]-M[j,k])/s,0,0,0]; q[i+1]=s/4; q[j+1]=(M[j,i]+M[i,j])/s; q[k+1]=(M[k,i]+M[i,k])/s
    return np.array(q)
def hornea(sk):
    import bpy
    sk.animation_data_create(); bpy.context.scene.render.fps=FPS; Rs={n:np.array(sk.data.bones[n].matrix_local.to_3x3()) for n in G.NOM}
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    for n in G.NOM: sk.pose.bones[n].rotation_mode="QUATERNION"
    for nom,f,T in CLIPS:
        ac=bpy.data.actions.new(nom); ac.use_fake_user=True; sk.animation_data.action=ac; N=round(T*FPS); prev={}
        for i in range(N+1):
            R,off,_,_=pose(f(min(i/FPS,T) if i<N else T,T))
            for b,r in R.items():
                pb=sk.pose.bones[b]; q=cuat(Rs[b].T@r@Rs[b]); q=-q if b in prev and prev[b]@q<0 else q
                if b in prev and i<N and i%2 and np.abs(q-prev[b]).max()<1e-5: continue
                prev[b]=q; pb.rotation_quaternion=q; pb.keyframe_insert("rotation_quaternion",frame=i)
            pb=sk.pose.bones["cuerpo"]; pb.location=Rs["cuerpo"].T@off; pb.keyframe_insert("location",frame=i)
    print("clips",len(bpy.data.actions))
