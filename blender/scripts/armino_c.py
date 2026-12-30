"""Animaciones del armiño: columna que ondula, cuatro patas con apoyo, hoces que se despliegan. La cadena de la cola se mueve sola en el juego."""
import math, numpy as np
import armino_a as G, grulla_c as C0
from grulla_c import RX,RY,RZ,marco,claves,S,s2,c2,con,cuat
A=G.A; n_=G.n_; FPS=60
H={n:A(*b[0]) for n,b in G.B.items()}; Q={n:A(*b[1]) for n,b in G.B.items()}; PA={n:b[2] for n,b in G.B.items()}
PAT={"f":("brazo","ante","carpo","mano","pecho",1),"h":("muslo","pierna","tarso","pie","cuerpo",-1)}; Z6=(0,0,0,0,0,0)
BASE=dict(ry=0,loc=(0,0,0),rot=(0,0,0),gi=0,sp=(0,0,0,0),sy=0,sr=0,nk=(0,0),ny=0,hd=(4,0,0),mb=0,ore=0,pa=0,co=(0,0,0,0,0),cy=0,gL=(0,1,.3,0,-.3,-1,0),gR=(0,1,.3,0,-.3,-1,0),pz=2.02,pw=1,cw=1,fL=Z6,fR=Z6,hL=Z6,hR=Z6)
CEN=A(0,.35,1.32)
def orto(d,e): d=n_(d); e=n_(e-d*(e@d)); return np.stack([d,e,np.cross(d,e)],1)
HF={k:orto(A(.06*s,2.74,.74),A(0,.3,-1)) for k,s in(("L",1),("R",-1))}
def pose(p):
    """El pecho busca su altura (pz), la cola su inclinación, los pies su apoyo y las hoces su dirección, todo en el mundo"""
    ry=RZ(p["ry"]); a,b,c=p["rot"]; lb=A(*p["loc"]); g=p["gi"]; Rg=RX(g) if g else None; w=p["pw"]
    def col(a):
        R={}; D={}; X={}
        def pone(n,rot): q=PA[n]; R[n]=rot; D[n]=D[q]@rot; X[n]=X[q]+D[q]@(H[n]-H[q])
        R["root"]=D["root"]=ry; X["root"]=H["root"]; rb=RZ(c)@RX(a)@RY(b); l=lb
        if g: l=CEN+Rg@(H["cuerpo"]+lb-CEN)-H["cuerpo"]; rb=Rg@rb
        R["cuerpo"]=rb; D["cuerpo"]=ry@rb; X["cuerpo"]=ry@(H["cuerpo"]+l); y,r=p["sy"],p["sr"]
        for i,n in enumerate(("lomo1","lomo2","lomo3","pecho")): pone(n,RZ(y*.25)@RX(p["sp"][i])@RY(r*.25))
        return R,D,X,l,pone
    if w>0:
        u,v=-100.,75.; alt=lambda a:(lambda q:(q[2]["pecho"]+q[1]["pecho"]@(A(0,-1.42,2.02)-H["pecho"]))[2])(col(a))
        for _ in range(16):
            m=(u+v)/2
            if alt(m)>p["pz"]: u=m
            else: v=m
        a=a*(1-w)+m*w
    R,D,X,lb,pone=col(a)
    pone("cuello1",RZ(p["ny"]*.5)@RX(p["nk"][0])); pone("cuello2",RZ(p["ny"]*.5)@RX(p["nk"][1])); h=p["hd"]
    if p.get("lib"): pone("cabeza",RZ(h[2])@RX(h[0])@RY(h[1]))
    else:
        d=D["cuello2"].T@D["root"]; f=d@A(0,-1,0); t=math.degrees(math.atan2(-f[2],-f[1])); pone("cabeza",RX(max(-80,min(80,t+h[0])))@RZ(h[2])@RY(h[1]))
    pone("mandibula",RX(p["mb"]))
    for k,s in(("L",1),("R",-1)): pone("oreja"+k,RX(p["ore"])@RY(s*p["ore"]*.5)); pone("parpado"+k,RX(-p["pa"]))
    for i in range(5):
        n="cola%d"%(i+1); yw=RZ(p["cy"]*(.12+.04*i)); k=p["co"][i]
        if p["cw"]>0:
            q=PA[n]; v=D["root"].T@D[q]@yw@n_(Q[n]-H[n]); e=math.degrees(math.asin(max(-1,min(1,v[2])))); k=k*(1-p["cw"])+max(-75,min(75,k-e))*p["cw"]
        pone(n,yw@RX(k))
    for t,(b0,b1,b2,b3,pad,po_) in PAT.items():
        for k,s in(("L",1),("R",-1)):
            f=p[t+k]; m=f[5]; n0,n1,n2,n3=b0+k,b1+k,b2+k,b3+k; L0,L1,L2=[np.linalg.norm(H[y_]-H[x_]) for x_,y_ in((n0,n1),(n1,n2),(n2,n3))]; ti=RZ(f[4])@RX(f[3]); wo=ry@(H[n3]+A(*f[:3])); hip=X[pad]+D[pad]@(H[n0]-H[pad]); base=ry; ft=wo; Df=ry@ti
            if m>0: q=X[pad]+D[pad]@(H[n3]+A(*f[:3])-H[pad]); ft=wo*(1-m)+q*m; Df=D[pad]@ti if m>.5 else Df; base=D[pad] if m>.5 else ry
            up=n_(Df@n_(H[n2]-H[n3])); Y=base@A(0,1,0)
            for _ in range(14):
                an=ft+up*L2; v=hip-an; l=np.linalg.norm(v)
                if l<(L0+L1)*.985: break
                up=n_(up+.16*v/l)
            l=min(max(l,abs(L0-L1)+.03),(L0+L1)*.997); d=n_(v); cc=(L1*L1+l*l-L0*L0)/(2*L1*l); po=Y*po_; po=n_(po-d*(po@d)); kn=an+d*L1*cc+po*L1*math.sqrt(max(0,1-cc*cc)); hip2=an+d*l; lat=Df@A(1,0,0)
            def lleva(n,a_,b_,x): F0=marco(Q[n]-H[n],A(1,0,0)); F1=marco(b_-a_,x); q=PA[n]; D[n]=F1@F0.T; R[n]=D[q].T@D[n]; X[n]=a_
            lleva(n0,hip2,kn,D[pad]@A(1,0,0)); lleva(n1,kn,an,n_(D[pad]@A(1,0,0)+lat)); lleva(n2,an,ft,lat); D[n3]=Df; R[n3]=D[n2].T@Df
            if t=="f":
                z=p["g"+k]; b=z[6]; P0=D[n1]; Dz=P0
                if b>.001:
                    T=ry@orto(A(*z[:3]),A(*z[3:6]))@HF[k].T; M=T@P0.T; an_=math.acos(max(-1,min(1,(np.trace(M)-1)/2)))
                    ax=A(M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1]); nn=np.linalg.norm(ax)
                    if nn>1e-6: ax=ax/nn; K_=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); th=an_*b; Dz=(np.eye(3)+math.sin(th)*K_+(1-math.cos(th))*K_@K_)@P0
                R["hoz"+k]=P0.T@Dz; D["hoz"+k]=Dz
    return R,ry@(H["cuerpo"]+lb)-ry@H["cuerpo"],D,X
def hz(s,dx,dy,dz,ex,ey,ez,b=1.): return (dx*s,dy,dz,ex*s,ey,ez,b)
def dos(*v): return dict(gL=hz(1,*v),gR=hz(-1,*v))
# claves() de la grulla añade vida al cuello "nk"; aquí tiene dos valores y sirve igual
PLE=(0,1,.3,0,-.3,-1,0.)
REP=con(BASE,sp=(5,5,5,3),nk=(-4,-6),hd=(6,0,0),co=(-14,-8,2,12,16)); GUA=con(REP,loc=(0,-.05,-.34),pz=1.60,sp=(9,9,9,5),nk=(2,-6),hd=(6,0,0),mb=5,ore=-26,co=(6,14,20,14,2),**dos(.55,.55,.75,0,-.5,-.6,.7),fL=(.10,-.22,0,0,6,0),fR=(-.10,.14,0,0,-6,0),hL=(.12,.10,0,0,8,0),hR=(-.12,-.18,0,0,-8,0))
def reposo(t,T): r=S(t,T); return con(REP,loc=(.02*S(t,T,1,.1),0,.02*r),pz=2.02+.02*S(t,T,1,.1),sp=(5+1.2*r,5-r,5+1.4*r,3),nk=(-4+2*S(t,T,1,-.1),-6+2*S(t,T,1,-.2)),ny=10*S(t,T,1,.2),hd=(6+3*S(t,T,2,.1),4*S(t,T,1,.3),8*S(t,T,1,.12)),cy=26*S(t,T,1,.3),co=(-14,-8+2*r,2+3*S(t,T,1,.2),12+4*S(t,T,1,.3),16+6*S(t,T,1,.4)),ore=-10*max(0,S(t,T,3,.2)))
def guardia(t,T): r=S(t,T); return con(GUA,loc=(.10*S(t,T,1,.1),-.05+.03*S(t,T,2),-.34+.035*S(t,T,2,.1)),pz=1.60+.05*S(t,T,2,.3),sy=6*r,sr=3*r,sp=(9+1.5*S(t,T,2),9,9-1.5*S(t,T,2),5),nk=(2+3*S(t,T,2,-.1),-6+2*S(t,T,2,-.2)),ny=-9*r,hd=(6+3*S(t,T,2,.2),5*S(t,T,1,.4),4*r),cy=60*S(t,T,1,.35),mb=5+3*S(t,T,2),co=(6,14,20+4*S(t,T,2),14+6*S(t,T,2,.1),2+8*S(t,T,2,.2)))
OVI=con(REP,pw=0,cw=1,loc=(-1.0,-1.7,-1.36),rot=(0,0,-52),sp=(1,1,1,1),sy=-190,sr=0,nk=(4,4),ny=-96,hd=(4,14,-24),lib=1,mb=0,ore=-40,pa=-46,co=(-10,-4,0,4,8),cy=230,fL=(.0,.55,.95,62,0,1),fR=(.0,.60,.95,62,0,1),hL=(0,-.75,1.05,-38,0,1),hR=(0,-.75,1.05,-38,0,1),gL=PLE,gR=PLE)
def dormida(t,T): r=S(t,T); return con(OVI,loc=(-1.0,-1.7,-1.36+.03*r),sp=(1+.6*r,1,1+.5*r,1),nk=(4+1.2*r,4),ore=-40+(16 if .62<t/T<.66 else 0))
DESPERTAR=claves(OVI,(.30,"io",dict(ore=0,pa=0,hd=(-10,8,-10))),(1.10,"io",dict(loc=(-.4,-.8,-.72),rot=(0,0,-24),pw=1,pz=1.5,sy=-86,ny=-40,cy=90,nk=(-8,-6),hd=(0,0,-14),fL=(0,.1,.05,0,0,0),fR=(0,.1,.05,0,0,0),hL=(-.3,-.4,.0,0,-20,0),hR=(-.3,-.4,.0,0,-20,0),lib=0)),(1.65,"io",dict(loc=(0,.05,-.55),pz=1.35,rot=(0,0,0),sy=0,ny=0,cy=0,nk=(6,0),hd=(16,0,0),fL=(.06,-.1,0,0,4,0),fR=(-.06,.1,0,0,-4,0),hL=(.08,.05,0,0,6,0),hR=(-.08,-.05,0,0,-6,0))),
 (1.80,"l",dict(sr=20)),(1.90,"l",dict(sr=-24,hd=(16,18,0))),(2.0,"l",dict(sr=22,hd=(16,-18,0))),(2.1,"l",dict(sr=-18,hd=(16,14,0))),(2.2,"l",dict(sr=0,hd=(14,0,0))),(2.62,"o",dict(loc=(0,.10,-.42),pz=2.35,sp=(2,0,-2,0),nk=(-14,-16),hd=(-28,0,0),mb=30,ore=-34,co=(24,30,30,20,8),**dos(.75,.15,.65,-.4,-.9,.0,1),fL=(.26,-.40,0,0,14,0),fR=(-.26,-.20,0,0,-14,0))),(3.2,"io",dict(**dos(.95,-.1,.35,-.1,-.95,-.2,1),mb=36,hd=(-32,0,0))),(3.8,"io",dict(GUA)))
def paso(u,L,al,du,z0=0.):
    u%=1
    if u<du: k=u/du; return (0,-L/2+L*k,z0,0)
    k=(u-du)/(1-du); e=k*k*(3-2*k); return (0,L/2-L*e,z0+al*math.sin(math.pi*k)**.8,46*math.sin(math.pi*min(1,k*1.3))*(1-k*.5))
pat=lambda x,q,yaw=0:(x+q[0],q[1],q[2],q[3],yaw,0)
def andar(t,T):
    u=t/T; L,al=1.35,.34; return con(REP,loc=(.05*s2(u+.1),0,-.18+.03*c2(2*u)),pz=1.78+.04*c2(2*u+.4),rot=(0,2*s2(u),5*c2(u)),sp=(8+2*s2(2*u),8,8-2*s2(2*u),4),sy=-14*c2(u),sr=-4*s2(u),nk=(2+3*s2(2*u),-6),ny=9*c2(u),hd=(8,0,0),ore=-14,co=(-4,6+4*s2(2*u),14,12,6),cy=40*s2(u+.15),**dos(.4,.75,.6,0,-.5,-.6,.5),fL=pat(.04,paso(u,L,al,.62)),fR=pat(-.04,paso(u+.5,L,al,.62)),hL=pat(.04,paso(u+.72,L,al,.62)),hR=pat(-.04,paso(u+.22,L,al,.62)))
def correr(t,T):
    u=t/T; f=c2(u); return con(REP,loc=(0,-.10+.32*s2(u),-.20+.24*c2(u+.30)),pz=1.72+.30*c2(u-.12),sp=(16*f+5,18*f+5,16*f+4,8*f),nk=(-2-10*f,-6-6*f),hd=(9,0,0),ore=-44,mb=6,co=(4-14*c2(u+.15),8-16*c2(u+.28),10-18*c2(u+.4),6-18*c2(u+.5),0-16*c2(u+.6)),**dos(.35,.92,.25,0,-.3,-.9,.8),fL=pat(.02,paso(u+.02,2.5,.62,.36)),fR=pat(-.02,paso(u+.10,2.5,.62,.36)),hL=pat(.10,paso(u+.50,2.6,.56,.36)),hR=pat(-.10,paso(u+.57,2.6,.56,.36)))
def carga(lado):
    s=1 if lado=="L" else -1; o="R" if lado=="L" else "L"; return {"loc":(-.10*s,.42,-.42),"pz":2.05,"rot":(0,0,0),"sp":(6,5,3,0),"sy":-24*s,"sr":-16*s,"nk":(-4,-8),"ny":20*s,"hd":(6,-8*s,0),"mb":16,"co":(14,22,24,14,2),"cy":-40*s,"f"+lado:(.85*s,-.10,1.35,-30,34*s,0),"g"+lado:hz(s,.62,.35,.72,-.2,-.9,.3),"f"+o:(-.16*s,-.05,0,0,-10*s,0),"g"+o:hz(-s,.55,.55,.75,0,-.5,-.6,.7)}
def corte(lado):
    s=1 if lado=="L" else -1; o="R" if lado=="L" else "L"; return {"loc":(.10*s,-.42,-.50),"pz":1.42,"rot":(0,0,0),"sp":(9,9,8,5),"sy":28*s,"sr":14*s,"nk":(4,-4),"ny":-22*s,"hd":(12,10*s,0),"mb":26,"co":(4,12,18,14,8),"cy":44*s,"f"+lado:(-.80*s,-1.00,.42,-8,-62*s,0),"g"+lado:hz(s,-.78,-.62,-.06,-.65,.75,0.),"f"+o:(-.16*s,-.05,0,0,-10*s,0)}
medio=lambda lado:(lambda s:{"f"+lado:(.50*s,-1.05,.60,-20,0,0),"g"+lado:hz(s,.45,-.90,.0,-.9,-.45,-.1),"pz":1.62,"sy":4*s,"sr":0})(1 if lado=="L" else -1)
ZARPA=claves(GUA,(.36,"io",carga("L")),(.54,"io",dict(loc=(-.12,.48,-.42),fL=(.95,.0,1.50,-34,38,0),pz=2.12)),(.63,"i2",medio("L")),(.71,"l",corte("L")),(.82,"o",dict(loc=(.12,-.46,-.52),gL=hz(1,-.98,-.1,.05,-.2,.95,0.))),(1.0,"io",dict(gL=hz(1,-.6,.3,.6,0,.5,-.6,.8))),(1.35,"io",dict(GUA)))
DOBLE=claves(GUA,(.32,"io",carga("R")),(.44,"l",dict(fR=(-.95,-.0,1.50,-34,-38,0))),(.52,"i2",medio("R")),(.60,"l",corte("R")),(.80,"io",{**carga("L"),"loc":(-.1,.0,-.40)}),(.90,"l",dict(fL=(.95,-.2,1.50,-34,38,0))),(.98,"i2",{**medio("L"),"loc":(0,-.4,-.4)}),(1.06,"l",{**corte("L"),"loc":(.10,-.80,-.50)}),(1.40,"io",dict(loc=(0,-.10,-.25),pz=3.35,sp=(3,2,2,2),sy=0,sr=0,nk=(12,10),ny=0,hd=(8,0,0),mb=32,cy=0,co=(-20,0,14,16,8),fL=(.85,-.1,2.5,-30,30,0),fR=(-.85,-.1,2.5,-30,-30,0),**dos(.60,.1,.80,-.3,-.9,.1))),(1.54,"l",dict(loc=(0,-.05,-.22),pz=3.45)),(1.62,"i2",dict(pz=2.3,loc=(0,-.6,-.35),fL=(.45,-1.45,1.0,-16,0,0),fR=(-.45,-1.45,1.1,-16,0,0),**dos(.2,-.97,.15,-.55,-.2,-.8))),(1.70,"l",dict(loc=(0,-1.0,-.58),pz=1.36,sp=(10,10,9,5),nk=(2,-6),hd=(14,0,0),co=(6,14,20,14,6),fL=(-.55,-1.55,.38,-6,-40,0),fR=(.55,-1.55,.52,-6,40,0),gL=hz(1,-.72,-.68,-.14,-.65,.7,-.2),gR=hz(-1,-.72,-.68,.0,-.65,.7,-.2),hL=(.12,-.55,0,0,8,0),hR=(-.12,-.7,0,0,-8,0))),(1.95,"io",dict(mb=10)),(2.3,"io",dict(GUA)))
ALTA=dict(loc=(0,.10,.0),pz=4.35,sp=(0,2,4,4),nk=(26,22),hd=(16,0,0),mb=24,co=(-30,-6,10,16,10),hL=(.16,.05,0,0,12,0),hR=(-.16,.05,0,0,-12,0),fL=(.30,-.9,1.1,-60,10,1),fR=(-.30,-.9,1.1,-60,-10,1),**dos(.25,.25,.95,0,-.95,.2))
SUELO_=dict(loc=(0,-.55,-.66),pz=1.16,sp=(12,13,13,8),nk=(-8,-14),hd=(18,0,0),mb=18,co=(22,26,20,8,0),fL=(-.05,-1.05,.10,14,-4,0),fR=(.05,-1.05,.10,14,4,0),**dos(.10,-.90,-.20,0,.2,-.95))
CLAVAR=claves(GUA,(.30,"io",dict(loc=(0,.30,-.60),pz=1.2,sp=(12,10,6,3),hd=(-6,0,0))),(.74,"o",dict(ALTA)),(.94,"io",dict(loc=(0,.16,.05),pz=4.55,**dos(.30,.45,.85,0,-.9,.4),fL=(.36,-.8,1.3,-70,14,1),fR=(-.36,-.8,1.3,-70,-14,1))),(1.02,"i2",dict(pz=3.0,loc=(0,-.3,-.3),fL=(.1,-1.2,1.4,-20,0,.2),fR=(-.1,-1.2,1.4,-20,0,.2),**dos(.15,-.75,.65,0,-.65,-.75))),(1.09,"l",dict(SUELO_)),(1.16,"o",dict(loc=(0,-.58,-.74),pz=1.08)),(1.30,"io",dict(loc=(0,-.52,-.66),pz=1.16)))
def clavada(t,T): j=s2(3*t/T); a=.3+.7*max(0,s2(t/T)); return con(GUA,**{**SUELO_,"loc":(.05*j*a,-.52+.16*a*abs(j),-.66+.08*abs(j)*a),"pz":1.16+.16*a*abs(j),"rot":(0,3*j*a,3*j*a),"nk":(-8-8*a*abs(j),-14),"hd":(18+10*j*a,8*j*a,0),"mb":18+8*a,"cy":50*s2(2*t/T),"ore":-46})
ARRANCA=claves(con(GUA,**SUELO_),(.18,"io",dict(loc=(0,-.40,-.76))),(.34,"o",dict(loc=(0,.30,-.25),pz=2.9,sp=(2,2,2,2),fL=(.4,-.3,1.8,-30,16,0),fR=(-.4,-.3,1.7,-30,-16,0),**dos(.45,-.2,.88,0,-.9,-.2),nk=(4,4),hd=(-8,0,0),mb=30)),(.85,"io",dict(GUA)))
BOLA=con(REP,pw=0,cw=0,loc=(0,-1.02,.02),rot=(30,0,0),sp=(50,52,50,44),nk=(40,36),hd=(30,0,0),lib=1,ore=-50,co=(-46,-52,-56,-58,-56),fL=(.04,.55,.70,60,0,1),fR=(-.04,.55,.70,60,0,1),hL=(.0,-.95,.95,-60,0,1),hR=(.0,-.95,.95,-60,0,1),gL=PLE,gR=PLE)
RUEDAIN=claves(GUA,(.22,"io",dict(loc=(0,.25,-.62),pz=1.25,nk=(10,6),hd=(20,0,0),mb=12)),(.40,"o",dict(loc=(0,.05,.45),pz=2.4,sp=(20,20,20,14),fL=(.1,.2,.8,30,0,.5),fR=(-.1,.2,.8,30,0,.5),hL=(0,-.3,.8,-20,0,.5),hR=(0,-.3,.8,-20,0,.5))),(.60,"io",dict(BOLA,gi=0)))
def rueda(t,T): return con(BOLA,gi=360*t/T)
RUEDAOUT=claves(con(BOLA,gi=0),(.16,"io",dict(gi=20)),(.36,"o",dict(con(GUA,loc=(0,.30,-.30),pz=2.3,gi=0,fL=(.30,-.35,0,0,16,0),fR=(-.30,-.15,0,0,-16,0),mb=20))),(.80,"io",dict(GUA)))
BUZ=con(REP,pw=0,cw=0,loc=(0,-3.6,-4.4),rot=(52,0,0),sp=(4,4,4,2),nk=(4,4),hd=(20,0,0),lib=1,ore=-50,co=(4,4,0,-4,-4),fL=(.0,-.4,.5,40,0,1),fR=(.0,-.4,.5,40,0,1),hL=(0,.5,.1,40,0,1),hR=(0,.5,.1,40,0,1),gL=PLE,gR=PLE)
HUNDIR=claves(GUA,(.26,"io",dict(loc=(0,.45,-.62),pz=1.2,hd=(-4,0,0),mb=10)),(.46,"o",dict(loc=(0,-.55,.45),pz=2.9,sp=(8,10,12,8),nk=(16,14),hd=(40,0,0),fL=(0,-.35,.5,10,0,.9),fR=(0,-.35,.5,10,0,.9),hL=(.1,.55,.10,50,0,0),hR=(-.1,.55,.10,50,0,0))),(.66,"l",dict(loc=(0,-1.7,.30),rot=(34,0,0),pw=0,sp=(12,12,10,6),lib=1,hd=(20,0,0),cw=0,co=(4,4,0,-4,-4),hL=(0,.5,.1,40,0,1),hR=(0,.5,.1,40,0,1))),(1.0,"i2",dict(BUZ)))
SALE=con(REP,pw=0,cw=0,loc=(0,-2.6,-5.6),rot=(-84,0,0),sp=(0,0,0,0),nk=(10,14),hd=(16,0,0),lib=1,mb=30,ore=-50,co=(0,0,0,0,0),fL=(.2,-.6,.7,-40,0,1),fR=(-.2,-.6,.7,-40,0,1),hL=(0,.5,.1,40,0,1),hR=(0,.5,.1,40,0,1),**dos(.35,-.1,.93,0,-.95,0))
EMERGER=claves(SALE,(.20,"o",dict(loc=(0,-2.5,.1),mb=36)),(.42,"io",dict(loc=(0,-2.1,.9),rot=(-62,0,0),sp=(10,14,16,14),nk=(26,22),hd=(10,0,0),**dos(.6,-.4,.65,0,-.8,-.5))),(.74,"i2",dict(con(GUA,loc=(0,-.05,-.62),pz=1.2,sp=(12,12,11,6),mb=20,lib=0,**dos(.8,-.5,.1,-.4,-.5,-.6)))),(1.15,"io",dict(GUA)))
COLA=claves(GUA,(.34,"io",dict(ry=38,loc=(0,.10,-.60),pz=1.4,sy=44,ny=-24,cy=-120,co=(4,4,4,4,4))),(.50,"l",dict(ry=44)),(.92,"i2",dict(ry=-250,sy=-44,ny=30,cy=130,loc=(0,0,-.52),co=(-8,-4,0,2,4),fL=(.1,-.2,.25,10,0,0),fR=(-.1,.1,.25,10,0,0),hL=(.1,.1,.2,10,0,0),hR=(-.1,-.1,.2,10,0,0))),(1.12,"o2",dict(ry=-360,sy=-10,ny=10,cy=60,loc=(0,0,-.64),fL=GUA["fL"],fR=GUA["fR"],hL=GUA["hL"],hR=GUA["hR"])),(1.70,"io",con(GUA,ry=-360)))
VENT=claves(GUA,(.26,"io",dict(loc=(0,.35,-.60),pz=1.25)),(.58,"o",dict(ALTA,fL=(.9,.1,1.5,-40,30,1),gL=hz(1,.7,.4,.6,-.3,-.9,0.))),(.72,"i2",dict(fL=(-.5,-1.3,.6,-20,-40,1),gL=hz(1,-.75,-.65,.0,-.65,.75,0),sy=18,sr=10,fR=(-.9,.1,1.5,-40,-30,1),gR=hz(-1,.7,.4,.6,-.3,-.9,0.))),(.94,"io",dict(sy=-6)),(1.06,"i2",dict(fR=(.5,-1.3,.6,-20,40,1),gR=hz(-1,-.75,-.65,.0,-.65,.75,0),sy=-18,sr=-10,fL=(.8,.1,1.6,-40,30,1),gL=hz(1,.7,.4,.6,-.3,-.9,0.))),(1.36,"io",dict(sy=0,sr=0,fR=(-.8,.1,1.6,-40,-30,1),gR=hz(-1,.7,.4,.6,-.3,-.9,0.),pz=4.5)),(1.50,"i2",dict(fL=(-.3,-1.5,.5,-20,-30,1),fR=(.3,-1.5,.5,-20,30,1),gL=hz(1,-.6,-.75,-.2,-.7,.6,0),gR=hz(-1,-.6,-.75,-.2,-.7,.6,0),pz=3.6,mb=36)),(1.85,"io",dict(con(GUA,loc=(0,-.1,-.55),pz=1.3))),(2.2,"io",dict(GUA)))
TENSA=claves(GUA,(.42,"io",dict(loc=(0,.62,-.92),pz=1.02,sp=(10,8,4,-2),nk=(-2,-8),hd=(2,0,0),mb=0,ore=-50,co=(30,34,28,14,0),**dos(.88,.45,.25,-.4,-.9,0.),fL=(.34,.15,0,0,24,0),fR=(-.34,.15,0,0,-24,0),hL=(.2,-.30,0,0,14,0),hR=(-.2,-.20,0,0,-14,0))),(.70,"io",dict(loc=(0,.70,-.98),pz=.98)))
RAYO=con(REP,loc=(0,-.3,-.35),pz=1.55,sp=(-1,-1,-1,0),nk=(-2,-4),hd=(6,0,0),mb=16,ore=-52,co=(4,4,2,0,0),fL=(.40,-.95,.80,-50,30,0),fR=(-.40,-.95,.80,-50,-30,0),hL=(.1,.95,.35,66,0,0),hR=(-.1,1.05,.35,66,0,0),**dos(.98,-.10,-.02,-.1,-.98,0.))
def rayo(t,T): return con(RAYO,sy=5*s2(t/T),co=(4+5*s2(t/T),4+5*s2(t/T-.15),2+5*s2(t/T-.3),0,0))
FRENA=claves(RAYO,(.16,"o",dict(loc=(0,.45,-.80),pz=1.5,sp=(8,8,5,2),hd=(14,0,0),fL=(.42,-.65,0,-10,24,0),fR=(-.42,-.55,0,-10,-24,0),hL=(.3,-.6,0,0,20,0),hR=(-.3,-.4,0,0,-20,0),**dos(.8,-.5,.3,-.4,.6,0.))),(.7,"io",dict(GUA)))
GRITO=claves(GUA,(.42,"io",dict(loc=(0,.30,-.66),pz=1.2,nk=(16,10),hd=(34,0,0))),(.78,"o",dict(loc=(0,.05,-.10),pz=2.75,sp=(0,-1,-1,0),nk=(-14,-18),hd=(-44,0,0),mb=38,ore=-50,co=(24,34,34,24,8),fL=(.35,-.30,0,0,20,0),fR=(-.35,-.10,0,0,-20,0),**dos(.9,.0,.5,-.3,-.9,0.))),(1.1,"io",dict(hd=(-50,6,0),mb=42)),(1.4,"io",dict(hd=(-46,-6,0),mb=36)),(1.7,"io",dict(hd=(-40,0,0),mb=30)),(2.2,"io",dict(GUA)))
GOLPE=claves(GUA,(.07,"o",dict(loc=(.14,.25,-.25),pz=1.85,rot=(0,8,8),sp=(0,2,-1,-3),sy=22,ny=26,nk=(-14,-12),hd=(-6,18,8),mb=24)),(.5,"io",dict(GUA)))
def aturdida(t,T): r=S(t,T); return con(GUA,loc=(.16*r,.1,-.55+.05*S(t,T,2)),pz=1.35+.06*S(t,T,2,.3),rot=(0,6*r,0),sy=16*S(t,T,1,.2),sr=8*r,nk=(12,10),ny=26*S(t,T,1,.1),hd=(34+8*S(t,T,2),18*S(t,T,1,.2),8*r),mb=16,ore=-6,pa=-18,cy=20*r,co=(-18,-14,-6,0,4),**dos(.62,.75,.02,.6,-.7,-.1,1),fL=(.30,-.15,0,0,18,0),fR=(-.30,.05,0,0,-18,0))
CAI=con(REP,loc=(.05,.0,-1.42),pz=.66,rot=(0,34,0),sp=(3,3,3,3),sy=18,sr=12,nk=(10,8),ny=10,hd=(22,22,10),mb=16,ore=-8,pa=-20,co=(-4,-1,1,2,2),cy=26,fL=(.85,-.85,.0,0,24,0),fR=(-.30,-1.25,.05,0,-8,0),hL=(.95,-.2,.05,0,40,0),hR=(-.25,-.95,.05,0,-10,0),gL=hz(1,.75,.65,.12,.6,-.75,0,1),gR=hz(-1,.6,.75,.25,.6,-.7,0,1))
DERRIBADA=claves(GUA,(.14,"o",dict(loc=(.1,.30,-.05),pz=2.6,rot=(0,16,0),sp=(0,0,0,0),hd=(-30,0,0),mb=36,nk=(-14,-14))),(.44,"i2",dict(CAI,loc=(.05,0,-1.50),pz=.56,hd=(40,24,10))),(.60,"o",dict(loc=(.05,0,-1.38),pz=.74,hd=(16,22,10))),(.95,"io",dict(CAI)))
def rendida(t,T): r=S(t,T,2); return con(CAI,loc=(.05,0,-1.42+.03*r),pz=.66+.03*r,nk=(-16+1.5*r,-16),hd=(38+3*r,8,4),mb=16+5*r,cy=26+4*S(t,T))
ALZARSE=claves(CAI,(.35,"io",dict(loc=(0,.2,-1.0),pz=1.6,rot=(0,10,0),sr=4,fL=(.4,-.4,0,0,14,0),fR=(-.3,-.3,0,0,-10,0),hL=(.4,0,0,0,20,0),hR=(-.2,-.4,0,0,-10,0),nk=(0,0),hd=(0,0,0),pa=0)),(.70,"o",dict(loc=(0,.05,-.25),pz=2.1,rot=(0,0,0),sy=0,sr=0,ny=0,cy=0,hL=GUA["hL"],hR=GUA["hR"],mb=24)),(1.2,"io",dict(GUA)))
SEN=con(REP,loc=(0,-.55,-.98),pz=3.62,sp=(6,4,2,2),nk=(30,26),hd=(4,0,0),pa=30,ore=4,co=(4,2,4,8,12),hL=(.10,-.52,0,0,10,0),hR=(-.10,-.52,0,0,-10,0),fL=(-.18,.10,1.15,26,-8,1),fR=(.18,.10,1.15,26,8,1),gL=PLE,gR=PLE)
def sentado(t,T): r=S(t,T); m=s2(t/T); return con(SEN,loc=(0,-.55,-.98+.02*r),pz=3.62+.03*r,ny=38*max(-1,min(1,1.6*m)),nk=(30+2*r,26),hd=(4+4*S(t,T,2),10*S(t,T,1,.25),6*m),ore=4-16*max(0,S(t,T,3)),cy=30*S(t,T,1,.2),fL=(-.18,.10,1.15+.03*S(t,T,2),26,-8,1),fR=(.18,.10,1.15+.03*S(t,T,2,.3),26,8,1))
LIBERADA=claves(CAI,(1.3,"io",dict(mb=0,nk=(6,4),hd=(26,8,4),pa=10)),(2.4,"io",dict(loc=(0,.1,-1.05),pz=1.4,rot=(0,8,0),sr=2,sy=4,fL=(.3,-.5,0,0,10,0),fR=(-.2,-.5,0,0,-6,0),hL=(.3,-.2,0,0,14,0),hR=(-.2,-.5,0,0,-8,0),hd=(4,0,0),nk=(0,-4),pa=26,ore=0)),(3.4,"io",dict(REP,pa=30)),(3.75,"l",dict(sr=24,hd=(8,-20,0))),(3.87,"l",dict(sr=-28,hd=(8,22,0))),(3.99,"l",dict(sr=26,hd=(8,-22,0))),(4.11,"l",dict(sr=-22,hd=(8,18,0))),(4.25,"o",dict(sr=0,hd=(6,0,0))),(5.2,"io",dict(SEN)),(6.2,"io",dict(SEN)))
MIMO=claves(con(REP,pa=30),(1.0,"io",dict(loc=(0,-.10,-.40),pz=1.15,sp=(9,9,9,6),nk=(12,8),hd=(30,0,0),pa=-10,ore=-16)),(1.7,"io",dict(hd=(26,16,8),ny=10,pa=-44)),(2.4,"io",dict(hd=(26,-14,-8),ny=-10)),(3.6,"io",dict(REP,pa=30)))
f_=lambda n,f:(n,f,f.T)
CLIPS=[("reposo",reposo,4.0),("guardia",guardia,2.4),("dormida",dormida,5.5),f_("despertar",DESPERTAR),("andar",andar,1.1),("correr",correr,.54),f_("zarpazo",ZARPA),f_("doble",DOBLE),f_("clavar",CLAVAR),("clavada",clavada,1.4),f_("arranca",ARRANCA),f_("rueda_in",RUEDAIN),("rueda",rueda,.42),f_("rueda_out",RUEDAOUT),f_("hundir",HUNDIR),f_("emerger",EMERGER),f_("cadenazo",COLA),f_("ventisca",VENT),f_("tensa",TENSA),("rayo",rayo,.4),f_("frena",FRENA),f_("grito",GRITO),f_("golpe",GOLPE),("aturdida",aturdida,2.0),f_("derribada",DERRIBADA),("rendida",rendida,2.8),f_("alzarse",ALZARSE),f_("liberada",LIBERADA),("sentado",sentado,5.0),f_("mimo",MIMO)]
def hornea(sk):
    C0.G=G; C0.pose=pose; C0.CLIPS=CLIPS; C0.hornea(sk)
if __name__=="__main__":
    for n,f,T in CLIPS:
        for t in(0,T*.5,T): pose(f(t,T))
    print("ok",len(CLIPS))
