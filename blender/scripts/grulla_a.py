"""La grulla del alba: cuerpo, plumas, pico, patas, adornos y zarzas malditas. Todo por código (numpy), con las alas abiertas en reposo."""
import numpy as np, math
from scipy.spatial import cKDTree
rng=np.random.default_rng(41)
A=lambda *v:np.array(v,float)
def n_(v): v=np.asarray(v,float); return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
mix=lambda a,b,t:np.asarray(a)+(np.asarray(b)-np.asarray(a))*np.asarray(t)[...,None] if np.ndim(t) else np.asarray(a)+(np.asarray(b)-np.asarray(a))*t
def ruido(P,f=1.,s=0):
    P=np.asarray(P)*f+s*7.31; i=np.floor(P).astype(int); g=P-i; g=g*g*(3-2*g); h=lambda d:np.modf(np.abs(np.sin((i[...,0]+d[0])*127.1+(i[...,1]+d[1])*311.7+(i[...,2]+d[2])*74.7)*43758.5))[0]; r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+h((a,b,c))*(g[...,0] if a else 1-g[...,0])*(g[...,1] if b else 1-g[...,1])*(g[...,2] if c else 1-g[...,2])
    return r
def curva(P,n):
    P=np.asarray(P,float); from_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; from scipy.interpolate import CubicSpline as C; return C(from_/from_[-1],P,axis=0,bc_type="natural")(np.linspace(0,1,n))
# ---- esqueleto en reposo: nombre: (cabeza, cola, padre)
NUCA=[(0,-.74,2.78),(0,-1.08,3.04),(0,-1.17,3.42),(0,-1.07,3.82),(0,-1.04,4.18),(0,-1.17,4.46)]
B={"root":((0,0,0),(0,.4,0),None),"cuerpo":((0,.12,2.40),(0,.62,2.34),"root"),"pecho":((0,-.12,2.44),(0,-.62,2.62),"cuerpo"),"cola":((0,.86,2.36),(0,1.5,2.26),"cuerpo")}
for i in range(5): B["cuello%d"%(i+1)]=(NUCA[i],NUCA[i+1],"pecho" if i==0 else "cuello%d"%i)
B["cabeza"]=(NUCA[5],(0,-1.62,4.50),"cuello5"); B["mandibula"]=((0,-1.36,4.43),(0,-2.45,4.32),"cabeza"); B["penacho"]=((0,-1.06,4.60),(0,-.5,4.52),"cabeza")
HU,CO,MU,PU=(.40,-.42,2.86),(1.42,-.06,3.00),(2.42,-.56,3.08),(3.26,-.40,3.05)
def ejeplano(a): return A(math.cos(a),math.sin(a),0)
PRI=[]; SEC=[]; TER=[]
for i in range(10):
    u=i/9; b=mix(MU,PU,.06+.94*u); a=math.radians(74-60*u**1.05); PRI.append((b+A(0,.05,-.010*i+.02),ejeplano(a),[2.05,2.22,2.36,2.48,2.56,2.58,2.50,2.34,2.08,1.70][i],.34-.07*u))
for i in range(11):
    u=i/10; b=mix(CO,MU,.02+.94*u); a=math.radians(94-16*u); SEC.append((b+A(0,.06,-.03),ejeplano(a),1.52+.36*u,.36))
for i in range(6):
    u=i/5; b=mix(HU,CO,.25+.75*u); a=math.radians(100-4*u); TER.append((b+A(0,.08,.01),ejeplano(a),1.95-.25*abs(u-.5),.38))
for s,k in((1,"L"),(-1,"R")):
    m=lambda p:tuple(A(*p)*A(s,1,1)); B["brazo"+k]=(m(HU),m(CO),"pecho"); B["ante"+k]=(m(CO),m(MU),"brazo"+k); B["mano"+k]=(m(MU),m(PU),"ante"+k)
    for L,q,pa in((PRI,"pr","mano"),(SEC,"se","ante"),(TER,"te","brazo")):
        for i,(b,d,l,w) in enumerate(L): B["%s%d%s"%(q,i,k)]=(m(b),m(b+d*l*.5),pa+k)
    B["muslo"+k]=(m((.27,.10,2.22)),m((.31,-.26,1.86)),"cuerpo"); B["pierna"+k]=(m((.31,-.26,1.86)),m((.27,.13,1.13)),"muslo"+k); B["tarso"+k]=(m((.27,.13,1.13)),m((.27,.0,.10)),"pierna"+k); B["dedos"+k]=(m((.27,.0,.10)),m((.27,-.40,.03)),"tarso"+k)
for n,p,pa in(("cascabelC",(0,-1.10,2.62),"pecho"),("cascabelL",(.30,-.98,2.68),"pecho"),("cascabelR",(-.30,-.98,2.68),"pecho"),("cintaL",(.27,.0,.86),"tarsoL")): B[n]=(p,tuple(A(*p)-A(0,0,.35)),pa)
NOM=list(B); IX={n:i for i,n in enumerate(NOM)}
# ---- acumulador de mallas
class Malla:
    def __init__(s): s.V=[]; s.F=[]; s.C=[]; s.L=[]; s.U=[]; s.W=[]; s.n=0
    def pon(s,V,F,C,L,U,W):
        """V n3; F m3; C color n3; L color liberado+luz n4; U uv n2; W: lista (nombre,peso n|escalar)"""
        n=len(V); s.V.append(V); s.F.append(np.asarray(F)+s.n); b=lambda x,k:np.broadcast_to(np.asarray(x,float),(n,k)); s.C.append(b(C,3)); s.L.append(b(L,4)); s.U.append(b(U,2)); w=np.zeros((n,len(NOM)),"f")
        for k,v in W: w[:,IX[k]]+=v
        s.W.append(w/np.maximum(w.sum(1,keepdims=True),1e-6)); s.n+=n
    def junta(s): return[np.concatenate(x) for x in(s.V,s.F,s.C,s.L,s.U,s.W)]
rej=lambda a,b,cerr=False:np.array([t for i in range(a-1) for j in range(b if cerr else b-1) for t in((i*b+j,i*b+(j+1)%b,(i+1)*b+j),(i*b+(j+1)%b,(i+1)*b+(j+1)%b,(i+1)*b+j))])
def tubo(P,R,n=10,tapa=True,arr=None):
    P=np.asarray(P,float); m=len(P); R=np.broadcast_to(np.asarray(R,float),(m,)) if np.ndim(R)<2 else R; T=n_(np.gradient(P,axis=0)); u=n_(np.cross(T[0],A(0,0,1) if abs(T[0][2])<.9 else A(1,0,0))); Us=[]
    for t in T: u=n_(u-t*(u@t)); Us.append(u)
    U=np.array(Us); W=np.cross(T,U); a=np.linspace(0,2*np.pi,n,endpoint=False); V=P[:,None]+(U[:,None]*np.cos(a)[None,:,None]+W[:,None]*np.sin(a)[None,:,None])*R[:,None,None]; F=rej(m,n,True); V=V.reshape(-1,3)
    if tapa: V=np.r_[V,P[:1],P[-1:]]; k=m*n; F=np.r_[F,[(k,(j+1)%n,j) for j in range(n)],[(k+1,k-n+j,k-n+(j+1)%n) for j in range(n)]]
    return V,F,np.r_[np.repeat(np.linspace(0,1,m),n),[0,1]] if tapa else np.repeat(np.linspace(0,1,m),n)
# ---- plumas: lente fina con raquis, punta redonda y barbas abiertas
def forma(nu,nv,L,W,caida=.10,comba=.10,punta=.62,rotas=2,asim=0.,riz=0.,g=.012,r=None):
    r=r or rng; u=np.linspace(0,1,nu)**.92; v=np.linspace(-1,1,nv); an=np.minimum(.30+1.05*ss(0,.28,u),1.)*np.sqrt(np.clip(1-np.clip((u-punta)/(1-punta),0,1)**2.3,0,1)); an[0]=.10; an[-1]=.0
    lado=np.ones((nu,2))
    for k in range(rotas):
        q=r.uniform(.35,.9); j=r.integers(2); lado[:,j]*=1-r.uniform(.25,.6)*np.exp(-((u-q)/.030)**2)
    X=np.zeros((nu,nv,3)); w=W/2*an[:,None]*v[None]*np.where(v<0,lado[:,:1]*(1+asim),lado[:,1:]*(1-asim)); X[...,0]=w; X[...,1]=L*u[:,None]-abs(v)[None]**2*W*.32*an[:,None]; X[...,2]=-caida*L*(u**2)[:,None]-comba*W*(v**2)[None]*an[:,None]+riz*L*(u**3)[:,None]; esp=g*(1-abs(v))[None]*(1-.75*u)[:,None]; a=X.copy(); a[...,2]+=esp; b=X[:,1:-1].copy(); b[...,2]-=esp[:,1:-1]*.8
    ia=np.arange(nu*nv).reshape(nu,nv); ib=ia.copy(); ib[:,1:-1]=nu*nv+np.arange(nu*(nv-2)).reshape(nu,nv-2); f=lambda i,inv:np.array([t[::-1] if inv else t for p in range(nu-1) for q in range(nv-1) for t in((i[p,q],i[p,q+1],i[p+1,q]),(i[p,q+1],i[p+1,q+1],i[p+1,q]))]); uu=np.repeat(u,nv).reshape(nu,nv); vv=np.tile(v,(nu,1)); return np.r_[a.reshape(-1,3),b.reshape(-1,3)],np.r_[f(ia,False),f(ib,True)],np.r_[uu.ravel(),uu[:,1:-1].ravel()],np.r_[vv.ravel(),vv[:,1:-1].ravel()]
def coloca(V,base,d,n): d=n_(d); n=n_(n-d*(n@d)); x=np.cross(d,n); return base+V[:,:1]*x+V[:,1:2]*d+V[:,2:]*n
NEG,GRI,AZU=A(.020,.023,.038),A(.135,.155,.215),A(.055,.080,.155); BLA,MAR,GR2=A(.84,.85,.83),A(.70,.68,.62),A(.030,.032,.040)
def tinte(u,v,s,vena=0.,punta_n=0.,cuello=0.):
    """color maldito y color liberado de una pluma. vena: brasa por el raquis; punta_n: punta negra al liberarse"""
    q=ss(.45,1,u)*.55+ss(.55,1,abs(v))*.45; c=mix(NEG*(1+.5*s),mix(GRI,AZU,.5+.5*s),q*.85); e=np.exp(-(v/.11)**2)*ss(.02,.2,u)*ss(.95,.45,u)*vena*.8; c=c+(A(.62,.026,.016)-c)*e[:,None]
    l=mix(BLA*(.93+.10*s),MAR,ss(.5,0,u)*.5); l=l*(1-.10*np.exp(-(v/.10)**2))[:,None]; k=np.clip(punta_n,0,1); l=l+(GR2-l)*(k*np.ones(len(u)))[:,None]; return c,np.c_[l,e]
UV=lambda u,v,k=1.:np.c_[u*2.0*k-abs(v)*.7,u]
def ala(M,s):
    k="L" if s>0 else "R"; E=A(s,1,1)
    def una(b,d,L,W,hu,W_,vena,pn,nu=15,nv=7,caida=.05,z=0,**kw):
        V,F,u,v=forma(nu,nv,L,W,caida=caida,asim=kw.pop("asim",0)*s,**kw); V=coloca(V,b*E,d*E,A(0,0,1)); V[:,2]+=z; F=F if s>0 else F
        c,l=tinte(u,v,hu,vena,pn(u) if callable(pn) else pn); M.pon(V,F,c,l,UV(u,v,L/.8),W_)
    for i,(b,d,L,W) in enumerate(PRI): una(b,d,L,W,rng.uniform(-1,1),[("pr%d%s"%(i,k),1)],.75 if i%2==0 else .25,lambda u:1.,nu=22,caida=.05,comba=.12,punta=.72,rotas=3,asim=.28,g=.018)
    for i,(b,d,L,W) in enumerate(SEC): una(b,d,L,W,rng.uniform(-1,1),[("se%d%s"%(i,k),1)],.6 if i%3==0 else .15,lambda u:1.,nu=18,caida=.08,comba=.14,punta=.60,rotas=3,g=.016)
    for i,(b,d,L,W) in enumerate(TER): una(b,d,L,W,rng.uniform(-1,1),[("te%d%s"%(i,k),1)],.35 if i%2 else .1,lambda u:.98,nu=20,caida=.20,comba=.18,punta=.45,rotas=4,g=.016,z=.03+.012*i)
    # coberteras: filas que tapan el nacimiento de las grandes, por arriba y por abajo
    eje=[A(*HU),A(*CO),A(*MU),A(*PU)]; Lg=np.cumsum([0]+[np.linalg.norm(eje[i+1]-eje[i]) for i in range(3)]); Lg/=Lg[-1]
    def punto(t): i=min(2,int(np.searchsorted(Lg,t,"right")-1)); i=max(i,0); f=(t-Lg[i])/(Lg[i+1]-Lg[i]); return mix(eje[i],eje[i+1],f),i,f
    todas=[("te%d"%i,b,d) for i,(b,d,_,_) in enumerate(TER)]+[("se%d"%i,b,d) for i,(b,d,_,_) in enumerate(SEC)]+[("pr%d"%i,b,d) for i,(b,d,_,_) in enumerate(PRI)]; KT=cKDTree([x[1] for x in todas]); hueso=["brazo","ante","mano"]
    for arr in(1,-1):
        for fila,(n,L,W,y0,z0,lig) in enumerate([(33,.98,.30,.02,.035,.75),(37,.66,.25,-.02,.062,.50),(41,.44,.20,-.07,.082,.25),(45,.32,.165,-.12,.088,.1),(47,.24,.14,-.165,.075,0)] if arr>0 else [(31,.80,.29,.02,.030,.75),(37,.48,.22,-.04,.055,.35),(41,.30,.17,-.11,.062,0)]):
            for j in range(n):
                t=(j+.5+rng.uniform(-.25,.25))/n; p,i,f=punto(t*.985); _,q=KT.query(p); nm,_,d=todas[q]; q2=min(q+1,len(todas)-1); d=n_(d+todas[q2][2]*.4); lon=L*(1+.25*ss(.65,.95,t))*rng.uniform(.88,1.12); H=[(hueso[i]+k,1-lig)]+([(nm+k,lig)] if lig else []); V,F,u,v=forma(9 if fila<2 else 7,5,lon,W*rng.uniform(.9,1.1),caida=.10,comba=.20,punta=.5,rotas=1 if fila<2 else 0,g=.012); V[:,2]+=V[:,1]*-.05
                V=coloca(V,(p+A(0,y0,0))*E,(d+A(rng.uniform(-.06,.06),0,0))*E,A(0,-.12,1)*arr); V[:,2]+=arr*z0; c,l=tinte(u,v,rng.uniform(-1,1)+(.6 if fila>1 else 0),.0 if rng.random()>.06 else .8,0); M.pon(V,F,c,l,UV(u,v,lon/.8),H)
def sdf_cuerpo(P):
    d=np.full(len(P),9.); k=.16
    def une(a,b): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
    def elip(c,r,ax=0.):
        q=P-A(*c); y=q[:,1]*math.cos(ax)-q[:,2]*math.sin(ax); z=q[:,1]*math.sin(ax)+q[:,2]*math.cos(ax); q=np.c_[q[:,0],y,z]/A(*r); l=np.linalg.norm(q,axis=1); return (l-1)*min(r)
    for c,r,ax in(((0,.12,2.42),(.44,.86,.46),.10),((0,-.42,2.56),(.42,.52,.47),.55),((0,.78,2.36),(.22,.42,.17),.0),((.24,.06,2.10),(.21,.27,.36),-.5),((-.24,.06,2.10),(.21,.27,.36),-.5),((.29,-.12,1.88),(.13,.15,.30),-.2),((-.29,-.12,1.88),(.13,.15,.30),-.2),((.29,.05,1.55),(.085,.09,.36),.42),((-.29,.05,1.55),(.085,.09,.36),.42),((.40,-.36,2.80),(.20,.26,.20),0),((-.40,-.36,2.80),(.20,.26,.20),0)): d=une(d,elip(c,r,ax))
    C=curva(NUCA,40); i=cKDTree(C).query(P)[1]; t=i/39; r=.185-.085*ss(0,.45,t)-.016*ss(.5,1,t); return une(d,np.linalg.norm(P-C[i],axis=1)-r)
def pesos_cuerpo(P):
    """mezcla suave de huesos para un punto de la piel"""
    W=np.zeros((len(P),len(NOM))); C=curva(NUCA,60); D,i=cKDTree(C).query(P); t=i/59*5; cu=ss(.42,.18,D)*ss(2.60,2.85,P[:,2])*(P[:,1]<-.5)
    for k in range(5): W[:,IX["cuello%d"%(k+1)]]=cu*np.clip(1-abs(t-.5-k),0,1)
    W[:,IX["cuello1"]]+=cu*np.clip(.5-t,0,1)*.6; W[:,IX["cuello5"]]+=cu*np.clip(t-4.5,0,1); W[:,IX["pecho"]]+=cu*np.clip(.5-t,0,1)*.4
    r=1-cu; pi=ss(2.18,1.98,P[:,2])*(abs(P[:,0])>.08); ro=ss(1.98,1.74,P[:,2]); pe=ss(.15,-.35,P[:,1]); co=ss(.72,1.0,P[:,1])
    for s,k in((1,"L"),(-1,"R")): m=(P[:,0]*s>0); W[:,IX["muslo"+k]]+=r*pi*(1-ro)*m; W[:,IX["pierna"+k]]+=r*pi*ro*m
    q=r*(1-pi*(abs(P[:,0])>0)); W[:,IX["pecho"]]+=q*pe; W[:,IX["cola"]]+=q*(1-pe)*co; W[:,IX["cuerpo"]]+=q*(1-pe)*(1-co); return W/np.maximum(W.sum(1,keepdims=True),1e-6)
def cuerpo(M):
    from skimage.measure import marching_cubes
    lo,hi=A(-.75,-1.6,1.0),A(.75,1.4,4.7); h=.036; G=[np.arange(a,b,h) for a,b in zip(lo,hi)]; X=np.stack(np.meshgrid(*G,indexing="ij"),-1); D=np.concatenate([sdf_cuerpo(x) for x in np.array_split(X.reshape(-1,3),30)]).reshape(X.shape[:3]); V,F,N,_=marching_cubes(D,0,spacing=(h,)*3); V=V+lo; F=F[:,::-1] if np.einsum("ij,ij->",np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),V[F[:,0]]-A(0,0,2.4))<0 else F
    e=1e-3; N=n_(np.stack([sdf_cuerpo(V+A(*x)*e)-sdf_cuerpo(V-A(*x)*e) for x in np.eye(3)],1)); V2=V-N*.014; W=pesos_cuerpo(V); M.V.append(V2); M.F.append(F+M.n); M.C.append(np.tile(NEG*.8,(len(V),1))); M.L.append(np.tile(np.r_[MAR*.8,0],(len(V),1))); M.U.append(np.zeros((len(V),2))); M.W.append(W.astype("f")); M.n+=len(V)
    # siembra de plumas
    T=V[F]; ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); q=rng.choice(len(F),60000,p=ar/ar.sum()); b=rng.dirichlet((1,1,1),60000); P=np.einsum("ij,ijk->ik",b,T[q]); Nn=n_(np.einsum("ij,ijk->ik",b,N[F[q]])); C=curva(NUCA,80); Dn,ic=cKDTree(C).query(P); tn=ic/79; esc=(Dn<.25)&(P[:,2]>2.86)&(P[:,1]<-.7); pierna=(P[:,2]<2.0)
    L=np.where(esc,.24-.12*ss(0,.8,tn),np.where(pierna,.20-.05*ss(1.7,1.3,P[:,2]),.30+.16*ss(-.6,.6,P[:,1]))); vivo=np.ones(len(P),bool); K=cKDTree(P); S=[]
    for i in range(len(P)):
        if not vivo[i]: continue
        S.append(i); vivo[K.query_ball_point(P[i],L[i]*.30)]=False
    Tc=n_(np.gradient(C,axis=0))
    for i in S:
        n=Nn[i]; d=-Tc[ic[i]] if esc[i] else (A(0,.25,-1) if pierna[i] else A(P[i][0]*.35,1,-.18-.25*ss(-.1,-.7,P[i][1]))); d=n_(d-n*(n@d)); l=L[i]*rng.uniform(.88,1.18); V1,F1,u,v=forma(6,5,l,l*(.52 if esc[i] else .60),caida=.02,comba=.30,punta=.42,rotas=0,g=.010); d=n_(d+n*.16+np.cross(n,d)*rng.uniform(-.14,.14)); V1=coloca(V1,P[i],d,n); osc=ss(.12,.5,tn[i])*ss(1.02,.86,tn[i])*(.5+.5*ss(-.02,.02,abs(P[i][0])*0+(-P[i][1]-1.05))) if esc[i] else 0.
        c,lb=tinte(u,v,rng.uniform(-1,1)*.8+ruido(P[i][None],2.2)[0]*1.2-.4,0.,osc*.92); w=pesos_cuerpo(P[i][None])[0]; M.pon(V1,F1,c,lb,UV(u,v,.6),[(NOM[j],w[j]) for j in np.nonzero(w>.03)[0]])
    # cola corta y penacho largo de la nuca
    for j in range(9): a=(j-4)/4; V1,F1,u,v=forma(12,5,.95-.12*abs(a),.24,caida=.10,comba=.2,rotas=2); V1=coloca(V1,A(a*.12,.98,2.34-.02*abs(a)),A(a*.38,1,-.16),A(0,.1,1)); c,lb=tinte(u,v,a,.4*(j%2),0); M.pon(V1,F1,c,lb,UV(u,v,1),[("cola",1)])
    for j in range(9): a=(j-4)/4; l=.95-.35*abs(a)+rng.uniform(-.08,.08); V1,F1,u,v=forma(14,3,l,.075,caida=.34,comba=.2,punta=.35,rotas=0,g=.010); V1=coloca(V1,A(a*.055,-1.10+.02*abs(a),4.60-.02*abs(a)),A(a*.42,1,.30-.1*(j%3)),A(0,-.3,1)); c,lb=tinte(u,v,a,.55*ss(0,1,1-abs(a)),1.); M.pon(V1,F1,c,lb,UV(u,v,1),[("penacho",1)])
def piel(M):
    HUE,HOR,OLI=A(.075,.060,.058),A(.20,.155,.125),A(.33,.30,.17); CO0,CO1=A(.42,.020,.012),A(.66,.030,.018)
    # cabeza: secciones a lo largo de su eje
    y=np.linspace(0,1,16); P=np.c_[y*0,-1.02-.52*y,4.50+.035*np.sin(y*3.1)-.03*y]; r=.150*np.sin(np.pi*np.clip(y*.93+.07,0,1))**.62*(1-.42*y); V,F,u=tubo(P,np.maximum(r,.012),18); V[:,0]*=.88; q=ss(.0,.09,V[:,2]-4.50+.06)*ss(.98,.8,u)*ss(.02,.2,u); b=ruido(V,38)*.5+ruido(V,75)*.5; V=V+n_(V-A(0,-1.25,4.47))*(q*.022*b)[:,None]; e=(q*ss(.52,.66,b)*.8)[:,None]; c=mix(NEG*1.5,CO0*.8,q); c=c+(A(.86,.060,.018)-c)*e*.85; l=mix(BLA*.95,CO1*(.8+.5*b[:,None]),q); ca=ss(.0,-.08,V[:,2]-4.50)*(1-q); l=l+(GR2-l)*ca[:,None]*.9; M.pon(V,F,c,np.c_[l,e[:,0]*.9],[0,0],[("cabeza",1)])
    # pico: dos valas largas, con arista y vetas
    for arriba in(1,0):
        t=np.linspace(0,1,24); L=1.12 if arriba else 1.04; z=(4.475 if arriba else 4.425)-.12*t-.035*t**3+(.012*np.sin(t*3.1) if arriba else -.02*np.sin(t*3.1)); hh=(.066 if arriba else .046)*(1-t)**.72+.003; ww=.058*(1-t)**.8+.003; n=12; a=np.linspace(0,2*np.pi,n,endpoint=False); X=np.stack([np.outer(ww,np.cos(a)),np.repeat(((-1.42 if arriba else -1.30)-(L if arriba else L+.12)*t)[:,None],n,1),z[:,None]+np.outer(hh,np.sin(a))*np.where(np.sin(a)>0,1. if arriba else .22,.22 if arriba else 1.)],-1).reshape(-1,3); F=rej(24,n,True); ti=np.repeat(t,n); ve=ruido(X*A(9,2.2,16),2.)*.6+ruido(X*A(20,5,40),2.)*.4; gr=ss(.66,.70,ve)*ss(.85,.3,ti)*.8; c=mix(HUE,HOR,ti*.8)*(.7+.6*ve[:,None]); c=c+(A(.9,.12,.03)-c)*gr[:,None]; l=mix(OLI*.8,OLI*1.35,ti)*(.8+.35*ve[:,None]); M.pon(X,np.r_[F,[(23*n+j,23*n+(j+1)%n,23*n+(j+n//2)%n) for j in range(n//2)]],c,np.c_[l,gr],[0,0],[("cabeza" if arriba else "mandibula",1)])
    for s in(1,-1): # ojos
        a,b=np.meshgrid(np.linspace(0,np.pi,10),np.linspace(0,2*np.pi,14,endpoint=False),indexing="ij"); X=np.stack([np.cos(a)*s,np.sin(a)*np.cos(b),np.sin(a)*np.sin(b)],-1).reshape(-1,3); r=np.sin(a).ravel(); V=A(.096*s,-1.36,4.508)+X*A(.028,.044,.041); pu=ss(.50,.42,r); c=mix(A(1.,.42,.06),A(.02,.0,.0),pu); l=mix(A(.62,.36,.06),A(.01,.01,.012),pu); M.pon(V,rej(10,14,True)[:, ::s],c,np.c_[l,ss(.4,.6,r)*.0+(1-pu)],[0,0],[("cabeza",1)])
        a=np.linspace(0,2*np.pi,30); C=np.c_[np.full(30,.108*s),-1.36+np.cos(a)*.050,4.510+np.sin(a)*.045]; V,F,_=tubo(C,.0125*(1+.7*ss(0,1,np.sin(a))),6,False); M.pon(V,F,A(.010,.008,.012),A(.018,.016,.018,0),[0,0],[("cabeza",1)])
        C=curva([(.075*s,-1.27,4.585),(.112*s,-1.36,4.570),(.075*s,-1.46,4.520)],12); V,F,u=tubo(C,.016*np.sin(np.linspace(.3,2.9,12)),7); M.pon(V,F,CO0*.35,np.r_[CO0*.8,0],[0,0],[("cabeza",1)])
    for s,k in((1,"L"),(-1,"R")): # patas: placas, articulación nudosa, dedos y uñas
        P=curva([(.285,.02,1.62),(.278,.10,1.32),(.27,.13,1.13),(.27,.085,.80),(.27,.04,.45),(.27,.0,.12)],70)*A(s,1,1); z=P[:,2]; r=.050+.030*np.exp(-((z-1.13)/.085)**2)+.016*np.exp(-((z-.12)/.08)**2)+.010*ss(1.3,1.6,z); r=r*(1+.055*np.abs(np.sin(z*52))**.5); V,F,u=tubo(P,r,12); w=ss(1.20,1.06,V[:,2]); pl=np.abs(np.sin(V[:,2]*52)); c=mix(A(.022,.020,.026),A(.095,.085,.100),pl**.5); l=np.c_[mix(A(.030,.032,.040),A(.12,.12,.13),pl**.5),0*pl]; M.pon(V,F,c,l,[0,0],[("pierna"+k,1-w),("tarso"+k,w)])
        for j,(ang,L) in enumerate(((-28,.52),(0,.60),(28,.52),(180,.24))):
            a=math.radians(ang); d=A(math.sin(a)*1,-math.cos(a),0); b=A(.27*s,.0,.10); Q=curva([b,b+d*L*.30+A(0,0,.015),b+d*L*.62+A(0,0,-.045),b+d*L*.88+A(0,0,-.055)],16); rr=np.linspace(.044,.026,16)*(1+.16*np.abs(np.sin(np.linspace(0,9.4,16)))); V,F,u=tubo(Q,rr,8); w=ss(0,.25,u); M.pon(V,F,A(.05,.045,.055),A(.06,.06,.068,0),[0,0],[("tarso"+k,1-w),("dedos"+k,w)]); U=curva([Q[-1]-d*.02,Q[-1]+d*.07+A(0,0,.012),Q[-1]+d*.16+A(0,0,-.035)],7); V,F,u=tubo(U,np.linspace(.026,.003,7),7); M.pon(V,F,A(.10,.085,.08),A(.10,.09,.08,0),[0,0],[("dedos"+k,1)])
def adornos(M):
    # collar trenzado de santuario con cascabeles y papeles, y cinta en la pata
    PA,PO,ROJ,ORO,PAP=A(.47,.36,.19),A(.30,.21,.10),A(.42,.030,.022),A(.62,.40,.10),A(.80,.77,.68)
    a=np.linspace(0,2*np.pi,90); c0=A(0,-.80,2.80); ax=n_(A(0,-.80,.62)); x=A(1,0,0); y=np.cross(ax,x); C=c0+np.outer(np.cos(a)*.31,x)+np.outer(np.sin(a)*.33,y); N_=n_(C-c0)
    for h in range(3): f=a*13+h*2.094; P=C+N_*(np.cos(f)*.038)[:,None]+ax*(np.sin(f)*.038)[:,None]; V,F,u=tubo(P,.044,8,False); q=ruido(V,40)[:,None]; M.pon(V,F,mix(PO,PA,q[:,0]),np.c_[mix(PO,PA*1.15,q[:,0]),q*0],[0,0],[("pecho",.75),("cuello1",.25)])
    for n,p,r in(("cascabelC",(0,-1.10,2.62),.105),("cascabelL",(.30,-.98,2.68),.080),("cascabelR",(-.30,-.98,2.68),.080)):
        p=A(*p); V,F,u=tubo([p+A(0,0,.06),p-A(0,0,.10)],.012,6); M.pon(V,F,ROJ,np.r_[ROJ,0],[0,0],[(n,1)]); th,ph=np.meshgrid(np.linspace(0,np.pi,14),np.linspace(0,2*np.pi,20,endpoint=False),indexing="ij"); X=np.stack([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)],-1).reshape(-1,3); ce=np.exp(-(X[:,2]/.10)**2); ra=ss(-.35,-.55,X[:,2])*np.exp(-(X[:,0]/.16)**2); V=p-A(0,0,.10+r)+X*(r*(1+.09*ce))[:,None]; c=mix(ORO*.55,ORO*1.2,ruido(V,22)); c=c*(1-.9*ra)[:,None]; M.pon(V,rej(14,20,True),c,np.c_[c*1.15,ra*0],[0,0],[(n,1)])
    for j,sx in enumerate((-.19,.19,-.42,.42)):
        b=c0+A(sx,0,0)+y*(math.sqrt(max(.0,.33**2-sx**2*.9))*(1 if y[2]<0 else -1))+N_[0]*0; b[1]-=.03; q=[]; F=[]
        for m in range(4):
            o=A((m%2)*.05-.02,0,-.13*m); q+=[b+o+A(-.05,-.01*m,0),b+o+A(.05,-.01*m,0),b+o+A(.05,-.012*m,-.15),b+o+A(-.05,-.012*m,-.15)]; i=m*8; q+=[v+A(0,.004,0) for v in q[-4:]]; F+=[(i,i+1,i+2),(i,i+2,i+3),(i+6,i+5,i+4),(i+7,i+6,i+4)]
        V=np.array(q); M.pon(V,F,PAP*.75,np.r_[PAP,0],np.c_[np.zeros(len(V)),ss(0,-.5,V[:,2]-b[2])],[("pecho",1)])
    P=A(.27,.05,.86); th=np.linspace(0,2*np.pi,26); C=P+np.c_[np.cos(th)*.078,np.sin(th)*.078,.02*np.sin(th*2)]; V,F,u=tubo(C,.028,7,False); M.pon(V,F,ROJ,np.r_[ROJ*1.2,0],[0,0],[("tarsoL",1)])
    for sx in(-1,1): t=np.linspace(0,1,14); X=np.stack([np.stack([P[0]+.03*sx+sx*.10*t+w*.035,P[1]-.08-.03*np.sin(t*5),P[2]-.42*t],-1) for w in(-1,0,1)],1); X[:,1,1]-=.012; X2=X.copy(); X2[...,1]+=.006; V=np.r_[X.reshape(-1,3),X2.reshape(-1,3)]; F=rej(14,3); M.pon(V,np.r_[F,F[:,::-1]+42],ROJ,np.r_[ROJ*1.2,0],np.c_[np.zeros(84),np.tile(np.repeat(t,3),2)],[("cintaL",1)])
def zarza(M,P,R,H,sem,esp=9.,punzas=1.):
    """rama espinosa alrededor de una guía. H: función puntos->pesos"""
    r=np.random.default_rng(abs(sem)+50*(sem<0)); n=len(P); T=n_(np.gradient(P,axis=0)); re=R*(1+.35*np.sin(np.linspace(0,n*.5,n))*.4+.25*(ruido(P,9)-.5)); re[:4]*=np.linspace(.2,1,4); re[-4:]*=np.linspace(1,.15,4); V,F,u=tubo(P,re,8); g=ruido(V,11)*.5+ruido(V,26)*.5; e=ss(.63,.70,g)*(.55+.45*ss(.70,.80,g)); c=mix(A(.014,.007,.012),A(.085,.022,.030),g); c=c+(A(.86,.060,.018)-c)*e[:,None]; M.pon(V,F,c,np.c_[c,e],[0,0],H(V))
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    for q in np.arange(.06,L[-1]-.05,1/esp):
        i=int(np.searchsorted(L,q+r.uniform(-.02,.02))); i=min(max(i,1),n-2); a=r.uniform(0,6.28); x=n_(np.cross(T[i],A(.3,.5,.8))); y=np.cross(T[i],x); d=n_(x*math.cos(a)+y*math.sin(a)+T[i]*.35); l=r.uniform(.09,.20)*punzas*(R/.045)**.6; Q=curva([P[i],P[i]+d*l*.6,P[i]+d*l+T[i]*l*.35],6); V,F,u=tubo(Q,np.linspace(R*.62,.002,6),6); e=ss(.72,1,u)*.8; c=mix(A(.035,.012,.016),A(.86,.07,.02),e); M.pon(V,F,c,np.c_[c,e],[0,0],H(V))
def maldicion():
    O=[]; pc=lambda V:[(NOM[j],w) for w,j in((pesos_cuerpo(V)[:,j],j) for j in range(len(NOM))) if w.max()>.02]
    M=Malla(); C=curva(NUCA,200) # cuello: dos ramas que suben en espiral
    for h,(v,R,s) in enumerate(((4.2,.046,1),(3.1,.034,2),(5.3,.022,7))): t=np.linspace(.03,.93,170); i=(t*199).astype(int); T=n_(np.gradient(C,axis=0))[i]; x=A(1,0,0); y=np.cross(T,x); a=t*6.28*v*(1 if h!=1 else -1)+h*2; r=(.185-.085*ss(0,.45,t)-.016*ss(.5,1,t)+.040+.02*ruido(C[i],5))[:,None]; zarza(M,C[i]+(x*np.cos(a)[:,None]+y*np.sin(a)[:,None])*r,R,pc,s)
    O.append(M); M=Malla() # alas: aprietan los dos brazos
    for s,k in((1,"L"),(-1,"R")):
        G=curva([HU,CO,MU,PU],240)*A(s,1,1); Lg=[np.linalg.norm(A(*b)-A(*a)) for a,b in((HU,CO),(CO,MU),(MU,PU))]; f=np.cumsum(Lg)/sum(Lg)
        def H(V,k=k,G=G,f=f): t=cKDTree(G).query(V)[1]/239; a=ss(f[0]-.05,f[0]+.05,t); b=ss(f[1]-.05,f[1]+.05,t); return[("brazo"+k,1-a),("ante"+k,a*(1-b)),("mano"+k,b)]
        for h,(v,R,q) in enumerate(((7,.042,3),(5,.030,4),(9,.020,8))): t=np.linspace(.04,.97 if h else .90,230); i=(t*239).astype(int); T=n_(np.gradient(G,axis=0))[i]; z=A(0,0,1); y=np.cross(T,z); a=t*6.28*v*(-1 if h==1 else 1)+h; r=.150-.05*t; zarza(M,G[i]+z*(np.sin(a)*(r*.95))[:,None]+y*(np.cos(a)*(r*1.25))[:,None],R,H,q+10*s)
    O.append(M); M=Malla() # pecho, lomo y pata derecha
    for h,(yc,rx,rz,inc,R,q) in enumerate(((-.35,.52,.56,.5,.050,5),(.05,.53,.55,-.35,.044,6),(.42,.44,.46,.25,.036,9),(.18,.52,.54,.9,.026,12))): a=np.linspace(0,6.28*1.02,150); X=np.c_[np.cos(a)*rx,yc+np.sin(a)*inc*.5+.05*np.sin(a*3),2.45+np.sin(a)*rz+(-.35-yc)*-.10]; d=sdf_cuerpo(X); G=n_(np.stack([sdf_cuerpo(X+A(*e)*.01)-sdf_cuerpo(X-A(*e)*.01) for e in np.eye(3)],1)); X=X-G*(d-.05)[:,None]; zarza(M,X,R,pc,q,punzas=1.25)
    t=np.linspace(0,1,120); a=t*6.28*4.5; P=curva([(-.285,.02,1.62),(-.278,.10,1.32),(-.27,.13,1.13),(-.27,.085,.80),(-.27,.04,.45)],120); w=lambda V:[("piernaR",ss(1.06,1.20,V[:,2])),("tarsoR",ss(1.20,1.06,V[:,2]))]; zarza(M,P+np.c_[np.cos(a),np.sin(a),a*0]*.095,.024,w,13,punzas=.8); O.append(M); return O
def construye():
    P=Malla(); ala(P,1); ala(P,-1); cuerpo(P); K=Malla(); piel(K); adornos(K); Z=maldicion(); return{"plumas":P,"piel":K,"maldicion0":Z[0],"maldicion1":Z[1],"maldicion2":Z[2]}
