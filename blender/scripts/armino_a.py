"""El armiño de la nevada (kamaitachi): cuerpo largo, pelaje, cara, hoces atadas, cadena con peso y maldición. Todo por código (numpy). Mira hacia -Y."""
import numpy as np, math
from scipy.spatial import cKDTree
import grulla_a as G0
from grulla_a import A,n_,ss,mix,ruido,curva,rej,tubo,forma,coloca,UV
rng=np.random.default_rng(77)
# ---- esqueleto en reposo
ESP=[(0,2.75,2.02),(0,1.86,2.34),(0,.90,2.52),(0,-.20,2.46),(0,-1.25,2.24),(0,-1.98,2.36),(0,-2.52,2.70),(0,-2.98,3.02)]
B={"root":((0,0,0),(0,.4,0),None),"cuerpo":(ESP[0],ESP[1],"root")}
NE=["lomo1","lomo2","lomo3","pecho","cuello1","cuello2"]
for i,n in enumerate(NE): B[n]=(ESP[i+1],ESP[i+2],"cuerpo" if i==0 else NE[i-1])
B["cabeza"]=(ESP[7],(0,-3.62,2.98),"cuello2"); B["mandibula"]=((0,-3.16,2.80),(0,-3.86,2.66),"cabeza")
for s,k in((1,"L"),(-1,"R")): B["parpado"+k]=((.262*s,-3.60,3.06),(.262*s,-3.75,3.06),"cabeza"); B["oreja"+k]=((.33*s,-2.99,3.18),(.50*s,-2.95,3.40),"cabeza")
COL=[(0,3.20,1.98),(0,3.86,1.84),(0,4.52,1.80),(0,5.18,1.88),(0,5.80,2.06),(0,6.36,2.32)]
for i in range(5): B["cola%d"%(i+1)]=(COL[i],COL[i+1],"cuerpo" if i==0 else "cola%d"%i)
NCAD=9; LCAD=.36
for i in range(NCAD): B["cadena%d"%i]=((0,6.28+LCAD*i,2.28),(0,6.28+LCAD*(i+1),2.28),"cola5" if i==0 else "cadena%d"%(i-1))
PF=dict(hombro=(.46,-1.42,2.02),codo=(.58,-.98,1.26),muneca=(.54,-1.34,.50),mano=(.54,-1.52,.12),punta=(.54,-1.98,.07))
PT=dict(cadera=(.46,2.66,1.84),rodilla=(.62,2.00,1.28),corva=(.56,2.78,.72),pie=(.56,2.60,.12),punta=(.56,2.10,.07))
m_=lambda p,s:tuple(A(*p)*A(s,1,1))
for s,k in((1,"L"),(-1,"R")):
    q=lambda d,n:m_(d[n],s)
    B["brazo"+k]=(q(PF,"hombro"),q(PF,"codo"),"pecho"); B["ante"+k]=(q(PF,"codo"),q(PF,"muneca"),"brazo"+k); B["carpo"+k]=(q(PF,"muneca"),q(PF,"mano"),"ante"+k); B["mano"+k]=(q(PF,"mano"),q(PF,"punta"),"carpo"+k)
    B["muslo"+k]=(q(PT,"cadera"),q(PT,"rodilla"),"cuerpo"); B["pierna"+k]=(q(PT,"rodilla"),q(PT,"corva"),"muslo"+k); B["tarso"+k]=(q(PT,"corva"),q(PT,"pie"),"pierna"+k); B["pie"+k]=(q(PT,"pie"),q(PT,"punta"),"tarso"+k)
    B["hoz"+k]=(m_((.74,-1.26,.66),s),m_((.94,-.10,2.0),s),"ante"+k)
NOM=list(B); IX={n:i for i,n in enumerate(NOM)}
class Malla(G0.Malla):
    def pon(s,V,F,C,L,U,W):
        n=len(V); s.V.append(np.asarray(V,float)); s.F.append(np.asarray(F)+s.n); b=lambda x,k:np.broadcast_to(np.asarray(x,float),(n,k)); s.C.append(b(C,3)); s.L.append(b(L,4)); s.U.append(b(U,2)); w=np.zeros((n,len(NOM)),"f")
        if isinstance(W,np.ndarray): w=w+W
        else:
            for k,v in W: w[:,IX[k]]+=v
        s.W.append(w/np.maximum(w.sum(1,keepdims=True),1e-6)); s.n+=n
# ---- volumen: un tubo con músculo, más las patas
LINEA=curva([COL[5],COL[4],COL[3],COL[2],COL[1],COL[0]]+[ESP[i] for i in range(8)],260)
KL=cKDTree(LINEA); tl=np.linspace(0,1,260)
RAD=[.05,.14,.165,.17,.21,.35,.56,.55,.47,.48,.60,.60,.475,.44]; NUD=[COL[5],COL[4],COL[3],COL[2],COL[1],COL[0]]+ESP; TN=np.array([KL.query(A(*p))[1]/259 for p in NUD]); tl=np.interp(np.linspace(0,1,260),TN,np.arange(14)/13.) # 0 punta de la cola, 1 nuca
def radio(t):
    """grosor del cuerpo a lo largo: cola fina, grupa, cintura, caja, cuello largo"""
    return np.interp(t,np.arange(14)/13.,RAD)
def capsula(P,a,b,ra,rb): a,b=A(*a),A(*b); d=b-a; h=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-h[:,None]*d,axis=1)-(ra+(rb-ra)*h)
def une(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def elip(P,c,r,rx=0.,rz=0.):
    q=P-A(*c); c1,s1=math.cos(rx),math.sin(rx); y=q[:,1]*c1-q[:,2]*s1; z=q[:,1]*s1+q[:,2]*c1; x=q[:,0]
    if rz: c2,s2=math.cos(rz),math.sin(rz); x,y=x*c2-y*s2,x*s2+y*c2
    k0=np.linalg.norm(np.c_[x,y,z]/A(*r),axis=1); k1=np.linalg.norm(np.c_[x,y,z]/(A(*r)**2),axis=1); return k0*(k0-1)/np.maximum(k1,1e-6)
def sdf(P):
    D,i=KL.query(P); q=P-LINEA[i]; t=tl[i]; r=radio(t); d=np.linalg.norm(q*A(1.08,1,1),axis=1)-r*(1-.05*np.sin(np.pi*np.clip((t-.45)/.4,0,1))*(q[:,2]<0))
    X=np.c_[abs(P[:,0]),P[:,1:]]
    # hombro, brazo, antebrazo, mano
    f=PF; d=une(d,elip(X,(.44,-1.32,2.02),(.30,.44,.52),.35),.16); d=une(d,capsula(X,f["hombro"],f["codo"],.27,.20),.12); d=une(d,capsula(X,f["codo"],f["muneca"],.195,.135),.07); d=une(d,capsula(X,f["muneca"],f["mano"],.13,.155),.07); d=une(d,elip(X,(.54,-1.68,.15),(.20,.32,.14)),.07)
    for j,x in enumerate((-.13,-.045,.045,.13)): d=une(d,elip(X,(.54+x,-1.93+abs(x)*.55,.11),(.062,.13,.085)),.035)
    f=PT; d=une(d,elip(X,(.42,2.52,1.86),(.30,.54,.54),-.35),.16); d=une(d,capsula(X,f["cadera"],f["rodilla"],.33,.215),.12); d=une(d,capsula(X,f["rodilla"],f["corva"],.20,.115),.07); d=une(d,capsula(X,f["corva"],f["pie"],.112,.125),.05); d=une(d,elip(X,(.56,2.36,.13),(.175,.42,.12)),.07)
    for j,x in enumerate((-.12,-.04,.04,.12)): d=une(d,elip(X,(.56+x,2.02+abs(x)*.5,.10),(.056,.12,.078)),.035)
    return d
def grad(f,V,e=2e-3): return n_(np.stack([f(V+A(*x)*e)-f(V-A(*x)*e) for x in np.eye(3)],1))
def iso(f,lo,hi,h):
    from skimage.measure import marching_cubes
    g=[np.arange(a,b,h) for a,b in zip(lo,hi)]; X=np.stack(np.meshgrid(*g,indexing="ij"),-1); D=np.concatenate([f(x) for x in np.array_split(X.reshape(-1,3),40)]).reshape(X.shape[:3]); V,F,_,_=marching_cubes(D,0,spacing=(h,)*3); V=V+lo; N=grad(f,V); T=V[F]; c=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); mal=np.einsum("ij,ij->i",c,N[F[:,0]]).sum()<0; return V,(F[:,::-1] if mal else F),N
SEG=[("cola5",0,1),("cola4",1,2),("cola3",2,3),("cola2",3,4),("cola1",4,5),("cuerpo",5,6.5),("lomo1",7,8),("lomo2",8,9),("lomo3",9,10),("pecho",10,11),("cuello1",11,12),("cuello2",12,13)]
def pesos(P):
    W=np.zeros((len(P),len(NOM))); D,i=KL.query(P); t=tl[i]*13 # posición en nudos
    cen={"cola5":.5,"cola4":1.5,"cola3":2.5,"cola2":3.5,"cola1":4.5,"cuerpo":6.,"lomo1":7.5,"lomo2":8.5,"lomo3":9.5,"pecho":10.5,"cuello1":11.5,"cuello2":12.5}; ks=list(cen); cs=np.array([cen[k] for k in ks])
    for j,k in enumerate(ks):
        a=cs[j]-cs[j-1] if j else 1; b=cs[j+1]-cs[j] if j<len(ks)-1 else 1; w=np.where(t<cs[j],1-(cs[j]-t)/a if j else 1.,1-(t-cs[j])/b if j<len(ks)-1 else 1.); W[:,IX[k]]=np.clip(w,0,1)
    # patas: cuanto más lejos del tronco, más mandan
    X=np.c_[abs(P[:,0]),P[:,1:]]; r=radio(tl[i])
    for f,hs,hh in((PF,("hombro","codo","muneca","mano","punta"),("brazo","ante","carpo","mano")),(PT,("cadera","rodilla","corva","pie","punta"),("muslo","pierna","tarso","pie"))):
        d=np.stack([capsula(X,f[a],f[b],0,0) for a,b in zip(hs,hs[1:])],1); fr=ss(.16,.0,D-r-.02+.0*D); m=ss(1.9,1.5,P[:,2])*0+np.clip(1-ss(-.10,.16,-(D-r)+.0),0,1); de=(P[:,1]<.2) if f is PF else (P[:,1]>.2); m=np.where(de&(d.min(1)<.62)&(P[:,2]<2.35),ss(.02,.26,D-r*.80),0)*ss(.02,.22,X[:,0]); m=np.maximum(m,np.where(de&(P[:,2]<1.25)&(D>r*1.02),1.,0))
        g=np.exp(-(d/.13)**2*1.)+1e-9; g=g/g.sum(1,keepdims=True); W*=(1-m)[:,None]
        for s,k in((1,"L"),(-1,"R")):
            for j,n in enumerate(hh): W[:,IX[n+k]]+=m*g[:,j]*(P[:,0]*s>0)
    return W/np.maximum(W.sum(1,keepdims=True),1e-6)
# ---- color: lomo de hollín, costado rojizo, vientre ocre sucio; blanco de invierno al liberarse
HOL,ROJ,OCR=A(.016,.013,.018),A(.150,.052,.026),A(.43,.300,.165); BLA,CRE,NEG=A(.90,.91,.93),A(.80,.74,.62),A(.020,.020,.026); BRA=A(.95,.12,.022)
def tono(P,N=None):
    """0 vientre, 1 lomo; más t a lo largo del cuerpo"""
    D,i=KL.query(P); q=P-LINEA[i]; z=q[:,2]/np.maximum(np.linalg.norm(q,axis=1),1e-6); t=tl[i]; pata=(P[:,2]<1.45)&(t>.35); k=ss(-.62,.75,z+.22*(ruido(P,1.7)-.5)); k=np.where(pata,.62+.38*ss(.75,.25,P[:,2])-.25*ss(.0,.3,.54-abs(P[:,0])),k); return k,t
def pelaje(k,t,u,v,s):
    c=mix(OCR,ROJ,ss(.12,.44,k)); c=mix(c,HOL,ss(.52,.86,k)); c=c*(1+.16*s); pn=ss(.15,.105,t); c=mix(c,HOL*.8,pn); c=c*(.72+.55*ss(.1,1.,u))[:,None]; c=mix(c,c*1.7+A(.012,.006,.004),ss(.75,1,u)*.6)
    l=mix(CRE,BLA,ss(.02,.35,k)); l=l*(.90+.10*s*.5); l=mix(l*A(.80,.85,.95),l,ss(.0,.55,u)); l=mix(l,NEG*(1+.8*ss(.5,1,u))[:,None],ss(.165,.125,t)); return c,l
UVP=lambda u,v,s:np.c_[v*.34+u*.10+s,u] # hebras a lo largo del mechón
def cuerpo(M):
    V,F,N=iso(sdf,A(-1.12,-3.05,.0),A(1.12,6.5,3.35),.052); V2=V-N*.02; W=pesos(V); k,t=tono(V); c,l=pelaje(k,t,np.full(len(V),.05),0,0); M.pon(V2,F,c*.8,np.c_[l*.86,l[:,0]*0],[0,0],W)
    # siembra: mechones que siguen el cuerpo hacia atrás y bajan por las patas
    T=V[F]; ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); n=170000; q=rng.choice(len(F),n,p=ar/ar.sum()); b=rng.dirichlet((1,1,1),n); P=np.einsum("ij,ijk->ik",b,T[q]); Nn=n_(np.einsum("ij,ijk->ik",b,N[F[q]])); D,i=KL.query(P); t=tl[i]; Tg=-n_(np.gradient(LINEA,axis=0))[i]; X=abs(P[:,0]); k,_=tono(P)
    pata=((P[:,2]<1.55)&(t>.35)&(D>radio(t)*1.0)); dedo=P[:,2]<.30
    L=np.where(pata,.25-.10*ss(1.2,.4,P[:,2]),np.interp(t,[0,.03,.16,.30,.40,.55,.72,.80,.90,1],[.62,.74,.66,.52,.46,.42,.46,.56,.50,.32])); L=np.where(~pata&(k<.3),L*1.22,L); L=np.where(dedo,.115,L); L=np.where(P[:,1]<-2.86,L*.8,L)
    vivo=np.ones(n,bool); K=cKDTree(P); S=[]; den=np.where(dedo,.40,np.where(pata,.27,.205))
    for j in range(n):
        if not vivo[j]: continue
        S.append(j); vivo[K.query_ball_point(P[j],L[j]*den[j])]=False
    Wp=pesos(P[S])
    for j,w in zip(S,Wp):
        nn=Nn[j]; d=Tg[j]*1.+A(P[j][0]*.10,0,-.24*(1-k[j])) if not pata[j] else A(0,.35 if P[j][2]>.5 else (.0),-1.) if not dedo[j] else A(0,-1.,-.25); d=n_(d-nn*(nn@d)); l=L[j]*rng.uniform(.80,1.24); an=.24 if not dedo[j] else .50; V1,F1,u,v=forma(5,3,l,l*an,caida=.10,comba=.34,punta=.16,rotas=0,g=.010,r=rng); al=.30 if not pata[j] else .20; al=al+.10*rng.random(); d=n_(d+nn*al+np.cross(nn,d)*rng.uniform(-.24,.24)); V1=coloca(V1,P[j]-nn*.01,d,nn); m=len(u); s=rng.uniform(-1,1)
        c,lb=pelaje(np.full(m,np.clip(k[j]+rng.uniform(-.06,.06),0,1)),np.full(m,t[j]),u,v,s); M.pon(V1,F1,c,np.c_[lb,u*0],UVP(u,v,s),w)
    # escarcha y remate de la cola: mechón largo
    for j in range(44): a=rng.uniform(0,6.283); r=rng.random()**.5*.10; l=rng.uniform(.55,.95); V1,F1,u,v=forma(7,3,l,.12,caida=.10,comba=.3,punta=.25,rotas=0,g=.010,r=rng); o=A(math.cos(a)*r,0,math.sin(a)*r); V1=coloca(V1,A(0,6.14,2.24)+o,A(o[0]*3.2,1,o[2]*3.2+.30),A(o[0],.0,o[2]+.02)); c,lb=pelaje(np.full(len(u),1.),np.zeros(len(u)),u,v,rng.uniform(-1,1)); M.pon(V1,F1,c,np.c_[lb,u*0],UVP(u,v,0),[("cola5",1)])
# ---- cabeza: cuña ancha y chata, mejillas llenas, hocico corto. Se esculpe aparte, con más finura
CZ=A(0,-3.30,3.00)
def sdf_cabeza(P):
    X=np.c_[abs(P[:,0]),P[:,1:]]; d=elip(P,(0,-3.10,3.02),(.43,.50,.375),.05); d=une(d,elip(X,(.24,-3.30,2.92),(.225,.33,.245),.05),.12); d=une(d,elip(P,(0,-3.72,2.91),(.225,.42,.175),.13),.15); d=une(d,elip(X,(.095,-3.98,2.865),(.125,.17,.115),.1),.06); d=une(d,elip(P,(0,-4.06,2.955),(.105,.11,.085),.2),.05)
    d=une(d,elip(X,(.185,-3.56,3.155),(.115,.20,.070),.28,.25),.07) # ceja
    d=-une(-d,elip(X,(.255,-3.60,3.045),(.085,.135,.075),.22,.35),.035) # cuenca del ojo
    d=np.maximum(d,-(np.maximum(elip(P,(0,-3.80,2.705),(.21,.52,.088),.10),0*d-9))) # paladar
    d=une(d,np.linalg.norm((P-A(0,-2.80,2.93))*A(1.05,1,1),axis=1)-.42,.14); return d
def sdf_mand(P):
    X=np.c_[abs(P[:,0]),P[:,1:]]; d=elip(P,(0,-3.60,2.715),(.180,.42,.080),.10); d=une(d,elip(P,(0,-3.89,2.715),(.108,.13,.066),.1),.05); d=une(d,elip(X,(.20,-3.26,2.76),(.12,.24,.13),0),.10); return np.maximum(d,-elip(P,(0,-3.72,2.775),(.125,.40,.060),.10))
def cara(M):
    PIEL,ROS,BOC=A(.020,.012,.014),A(.055,.020,.024),A(.20,.030,.035)
    V,F,N=iso(sdf_cabeza,A(-.62,-4.25,2.45),A(.62,-2.55,3.55),.022); y=V[:,1]; z=V[:,2]; X=abs(V[:,0]); k=ss(2.80,2.98,z+.10*ss(-3.5,-4.1,y)+.06*(ruido(V,6)-.5)); boca=ss(2.80,2.73,z)*ss(.22,.17,X)*(y<-3.36)*(N[:,2]<-.25); an=ss(.17,.05,np.linalg.norm((V-np.c_[np.sign(V[:,0])*.26,np.full(len(V),-3.62),np.full(len(V),3.045)])*A(1,.62,1.25),axis=1)); hoc=ss(-3.86,-4.10,y)*.55
    c=mix(OCR*.85,ROJ*.62,k); c=mix(c,HOL*1.15,ss(.35,1.,k*ss(-3.95,-3.2,y)+.15)); c=mix(c,HOL*.6,an); c=mix(c,ROJ*.5,hoc*(1-k)); c=mix(c,BOC*.55,boca); c=c*(.86+.28*ruido(V*A(1,.45,1),34))[:,None]; l=mix(BLA*.97,BLA,k); l=mix(l,A(.10,.09,.10),an*.85); l=mix(l,A(.60,.22,.22),boca); l=l*(.93+.12*ruido(V*A(1,.45,1),34))[:,None]
    W=np.zeros((len(V),len(NOM))); w=ss(-2.98,-2.70,y); W[:,IX["cabeza"]]=1-w; W[:,IX["cuello2"]]=w; M.pon(V,F,c,np.c_[l,y*0],[0,0],W)
    V,F,N=iso(sdf_mand,A(-.42,-4.22,2.48),A(.42,-2.95,2.95),.020); d=ss(.3,.8,N[:,2])*ss(.20,.15,abs(V[:,0]))*(V[:,1]<-3.3); c=mix(OCR*.80,BOC*.5,d)*(.86+.28*ruido(V,30))[:,None]; l=mix(BLA*.95,A(.60,.22,.22),d); M.pon(V,F,c,np.c_[l,d*0],[0,0],[("mandibula",1)])
    # trufa con sus dos orificios
    def nariz(P): X=np.c_[abs(P[:,0]),P[:,1:]]; d=une(elip(P,(0,-4.135,2.985),(.080,.058,.052),.25),elip(X,(.050,-4.135,2.965),(.045,.055,.042)),.03); return -une(-d,elip(X,(.044,-4.185,2.962),(.018,.030,.016),0,.5),.012)
    V,F,N=iso(nariz,A(-.13,-4.24,2.88),A(.13,-4.03,3.08),.0085); M.pon(V,F,mix(ROS*.4,ROS*1.3,ruido(V,60)),np.r_[A(.42,.13,.14),0],[0,0],[("cabeza",1)])
    for s in(1,-1):
        # ojo rasgado con brasa, pupila vertical y párpado
        E=A(.268*s,-3.625,3.048); fr=n_(A(.80*s,-.58,.12)); la=n_(np.cross(A(0,0,1),fr)); up=np.cross(fr,la); a,b=np.meshgrid(np.linspace(0,np.pi*.62,14),np.linspace(0,2*np.pi,22,endpoint=False),indexing="ij"); x=(np.sin(a)*np.cos(b)).ravel(); y=(np.sin(a)*np.sin(b)).ravel(); f=np.cos(a).ravel(); V=E+x[:,None]*la*.098+y[:,None]*up*.066+f[:,None]*fr*.050; r=np.hypot(x,y); pu=ss(.20,.13,np.hypot(x*1.,y*.36)); c=mix(A(.85,.10,.015),A(1.,.62,.12),ss(.75,.15,r)); c=mix(c,A(.03,.0,.0),pu); br=np.exp(-((x-.25*s)**2+(y-.42)**2)/.012); l=mix(A(.030,.020,.022),A(.12,.07,.055),ss(.4,.9,r)); l=l+br[:,None]*.95; M.pon(V,rej(14,22,True)[:,::-s],c,np.c_[l,(1-pu)*.95],[0,0],[("cabeza",1)])
        th=np.linspace(0,2*np.pi,40); C=E+np.outer(np.cos(th)*.108,la)+np.outer(np.sin(th)*.072-.012*np.cos(th)*s*0,up)+fr*.014; V,F,_=tubo(C,.0145*(1+1.1*ss(-.1,1,np.sin(th))),7,False); M.pon(V,F,A(.006,.004,.006),A(.012,.010,.014,0),[0,0],[("cabeza",1)])
        a2,b2=np.meshgrid(np.linspace(0,1,7),np.linspace(-1,1,18),indexing='ij'); xx=b2.ravel()*.122; cae=.026-.050*(-xx*s/.122)*1.; yy=(.088-(.088-cae)*a2.ravel()); ff=.052*np.sqrt(np.clip(1-(xx/.128)**2,0,1))+.030*np.sin(a2.ravel()*np.pi*.55)+.010; V=E+xx[:,None]*la+yy[:,None]*up+ff[:,None]*fr; F=rej(7,18); F=np.r_[F,F[:,::-1]+len(V)]; V=np.r_[V,V-fr*.014]; M.pon(V,F,mix(ROJ*.8,HOL,np.tile(a2.ravel(),2)),np.c_[np.tile(BLA*.93,(len(V),1)),np.zeros(len(V))],[0,0],[('parpado'+('L' if s>0 else 'R'),1)])
        # marca de brasa que baja del ojo (se apaga al liberarse)
        C=curva([E-la*s*.02-up*.075+fr*.02,(.262*s,-3.70,2.93),(.235*s,-3.78,2.84),(.215*s,-3.80,2.77)],14); G=grad(sdf_cabeza,C); C=C-G*(sdf_cabeza(C)-.004)[:,None]; V,F,u=tubo(C,.017*np.sin(np.linspace(.5,3.05,14)),6); M.pon(V,F,BRA*.9,np.c_[np.tile(BLA*.95,(len(V),1)),np.ones(len(V))*.8],[0,0],[("cabeza",1)])
        # oreja: concha redonda, gruesa, con interior
        o=A(.345*s,-2.99,3.185); ej=n_(A(.80*s,.16,1)); fr2=n_(A(.30*s,-1,.12)); fr2=n_(fr2-ej*(fr2@ej)); sd=np.cross(ej,fr2)*s; u,v=np.meshgrid(np.linspace(0,1,12),np.linspace(-1,1,15),indexing="ij"); an_=np.sqrt(np.clip(1-(u*1.0-.42)**2/.36,0,1)); an_[0]*=.86; X=lambda g:(o+(u*.255)[...,None]*ej+(v*an_*.175)[...,None]*sd+((v**2*.13*an_+u*.02-.05)*1.+g*(1-abs(v)**3))[...,None]*fr2).reshape(-1,3); 
        for g,inv in((.0,0),(-.045,1)):
            V=X(g); F=rej(12,15); F=F if (inv==0)==(s>0) else F[:,::-1]; uu,vv=u.ravel(),v.ravel(); bo=ss(.62,.95,np.maximum(abs(vv),uu)); c=mix(A(.17,.050,.045)*.8,HOL*1.3,bo) if not inv else mix(ROJ*.45,HOL,uu*.8); l=mix(A(.70,.45,.42),BLA*.95,bo) if not inv else np.tile(BLA*.94,(len(V),1)); M.pon(V,F,c,np.c_[l,uu*0],[0,0],[("oreja"+("L" if s>0 else "R"),1)])
        # colmillos y muelas
        for (px,py,pz),L,r,h in [((.108,-3.985,2.815),.205,.036,"cabeza"),((.150,-3.80,2.80),.075,.024,"cabeza"),((.165,-3.68,2.80),.085,.028,"cabeza"),((.172,-3.55,2.80),.080,.030,"cabeza"),((.090,-3.945,2.735),-.155,.030,"mandibula"),((.125,-3.78,2.73),-.070,.022,"mandibula"),((.138,-3.64,2.73),-.075,.026,"mandibula")]:
            C=curva([(px*s,py,pz),(px*s*1.04,py-.012,pz-L*.5),(px*s*1.0,py+.030*(L>.1),pz-L)],8); V,F,u=tubo(C,r*(1-np.linspace(0,1,8)**1.5)+.002,8); M.pon(V,F,mix(A(.42,.33,.20),A(.80,.74,.60),u),np.c_[np.tile(A(.92,.90,.84),(len(V),1)),u*0],[0,0],[(h,1)])
        for j in range(3): V,F,u=tubo([(s*(.018+.034*j),-4.075+.012*j,2.825),(s*(.018+.034*j),-4.09+.012*j,2.775)],[.015,.004],6); M.pon(V,F,A(.70,.62,.46),A(.92,.90,.84,0),[0,0],[("cabeza",1)])
        for j in range(8): # bigotes
            b=A(s*(.150+.012*(j%3)),-3.96+.035*(j//3),2.895-.030*(j%3)); G=grad(sdf_cabeza,b[None])[0]; b=b-G*(sdf_cabeza(b[None])[0]+.01); d=n_(A(s*1.,-.05+.28*(j//3),.22-.20*(j%3))); C=curva([b,b+d*.32,b+d*.62+A(0,.10,-.06)],9); V,F,u=tubo(C,np.linspace(.0062,.0012,9),4); M.pon(V,F,A(.09,.075,.075),A(.86,.86,.88,0),[0,0],[("cabeza",1)])
    # lengua
    u,v=np.meshgrid(np.linspace(0,1,12),np.linspace(-1,1,7),indexing="ij"); V=np.stack([v*.085*(1-u**4*.6),-3.42-.50*u,2.755+.02*np.sin(u*3)-.030*v**2*1-.018*(1-abs(v))],-1).reshape(-1,3); F=rej(12,7); M.pon(np.r_[V,V-A(0,0,.02)],np.r_[F,F[:,::-1]+84],A(.36,.050,.060),A(.75,.32,.34,0),[0,0],[("mandibula",1)])
def pelo_cara(M):
    """pelo corto de la cara y golilla de las mejillas"""
    V,F,N=iso(sdf_cabeza,A(-.62,-4.25,2.45),A(.62,-2.55,3.55),.045); T=V[F]; ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); n=52000; q=rng.choice(len(F),n,p=ar/ar.sum()); b=rng.dirichlet((1,1,1),n); P=np.einsum("ij,ijk->ik",b,T[q]); G=grad(sdf_cabeza,P); P=P-G*sdf_cabeza(P)[:,None]; X=abs(P[:,0]); y=P[:,1]
    ojo=(np.linalg.norm((np.c_[X,P[:,1:]]-A(.262,-3.625,3.045))*A(1,.72,1.1),axis=1)<.150)|(np.linalg.norm((np.c_[X,P[:,1:]]-A(.20,-3.62,3.16))*A(1,.6,1.),axis=1)<.10); no=ojo|(y<-3.98)|((P[:,2]<2.79)&(X<.20)&(y<-3.3)); L=np.interp(y,[-4.,-3.7,-3.3,-3.0,-2.7],[.075,.11,.20,.30,.36]); L=L*(1+.55*ss(.26,.42,X)*ss(-3.55,-3.1,y)); vivo=~no; K=cKDTree(P)
    for j in range(n):
        if not vivo[j]: continue
        vivo[K.query_ball_point(P[j],L[j]*.235)]=False; nn=G[j]; d=A(np.sign(P[j][0])*.35*ss(.1,.35,X[j]),1,-.10-.30*ss(3.0,2.8,P[j][2])); d=n_(d-nn*(nn@d)); l=L[j]*rng.uniform(.85,1.2); V1,F1,u,v=forma(4,3,l,l*.27,caida=.06,comba=.30,punta=.16,rotas=0,g=.006,r=rng); V1=coloca(V1,P[j]-nn*.006,n_(d+nn*(.16+.14*rng.random())+np.cross(nn,d)*rng.uniform(-.15,.15)),nn); m=len(u); z=P[j][2]; k=float(ss(2.80,2.98,z+.10*ss(-3.5,-4.1,y[j])+.05*rng.normal())); kk=k*float(ss(-3.95,-3.2,y[j]))+.12
        s=rng.uniform(-1,1); c=mix(OCR*.85,ROJ*.62,k); c=mix(c,HOL*1.15,float(ss(.35,1.,kk))); mj=float(ss(.12,.40,X[j]-.02)*ss(3.02,2.86,z)); c=mix(c,OCR*1.12,mj*.85); c=np.tile(c,(m,1))*(1+.18*s)*(.75+.5*u)[:,None]; l_=np.tile(mix(BLA*.97,BLA,k),(m,1))*(1+.03*s); l_=mix(l_*A(.82,.87,.95),l_,ss(0,.5,u)); w=np.zeros((1,len(NOM))); wy=float(ss(-2.98,-2.70,y[j])); w[0,IX["cabeza"]]=1-wy; w[0,IX["cuello2"]]=wy; M.pon(V1,F1,c,np.c_[l_,u*0],UVP(u,v,s),np.repeat(w,m,0))
def garras(M):
    for s,k in((1,"L"),(-1,"R")):
        for d,h,xs,z0 in((PF,"mano",(-.13,-.045,.045,.13),.11),(PT,"pie",(-.12,-.04,.04,.12),.10)):
            y0=-2.02 if h=="mano" else 1.93; x0=d["punta"][0]
            for x in xs: b=A((x0+x)*s,y0+abs(x)*.55,z0+.02); C=curva([b+A(0,.05,0),b+A(0,-.09,.02),b+A(0,-.19,-.065)],8); V,F,u=tubo(C,np.linspace(.034,.003,8),7); M.pon(V,F,mix(A(.11,.085,.075),A(.020,.015,.016),u),np.c_[mix(A(.30,.24,.22),A(.10,.08,.08),u),u*0],[0,0],[(h+k,1)])
# ---- hierro: hoces, cadenas y peso. Van aparte para darles otro trato
HIE,OXI,FIL=A(.060,.062,.074),A(.170,.062,.028),A(.62,.66,.70)
def eslabon(M,c,d,n,L,r,W,lib=(.40,.41,.44)):
    """un anillo alargado: eje d, plano con normal n"""
    d=n_(d); n=n_(n-d*(n@d)); e=np.cross(d,n); a=np.linspace(0,2*np.pi,18,endpoint=False); C=c+np.outer(np.cos(a)*L*.60+np.sign(np.cos(a))*0,d)+np.outer(np.sin(a)*L*.36,e); C=np.r_[C,C[:1]]; V,F,u=tubo(C,r,7,False); g=ruido(V,24); M.pon(V,F,mix(HIE,OXI,ss(.50,.72,g)*.8)*(.8+.5*g[:,None]),np.c_[mix(A(*lib)*.6,A(*lib),g),g*0],[0,0],W)
def hoces(M):
    for s,k in((1,"L"),(-1,"R")):
        # espiga y hoja: arco de media luna, lomo grueso y filo claro
        a=A(.74*s,-1.26,.66); C=curva([a,a+A(.10*s,.36,.80),a+A(.20*s,1.06,1.40),a+A(.24*s,1.98,1.36),a+A(.16*s,2.74,.74)],64); T=n_(np.gradient(C,axis=0)); lat=n_(A(1.*s,0,.0)); nr=n_(np.cross(T,lat)); nr=nr*np.sign((nr@A(0,.3,-1)).mean()); u=np.linspace(0,1,64); an=.30*np.sin(np.pi*np.clip(u*.90+.10,0,1))**.55*(1-u**5*.4)*ss(0,.10,u)+.045; dent=1-.10*(ruido(np.c_[u*60,u*0,u*0],1.,3)>.80); pr=[(-.32,.018),(-.10,.030),(.18,.026),(.55,.012),(1.,.0015)]; sec=[]
        for q,e in pr: sec.append(C+nr*(an*q*(dent if q>.9 else 1))[:,None]+lat*e)
        for q,e in pr[::-1]: sec.append(C+nr*(an*q*(dent if q>.9 else 1))[:,None]-lat*e)
        V=np.stack(sec,1); m=V.shape[1]; V=V.reshape(-1,3); F=rej(64,m,True); F=F if s<0 else F[:,::-1]; q=np.tile([x for x,_ in pr]+[x for x,_ in pr[::-1]],64); uu=np.repeat(u,m); g=ruido(V,9)*.6+ruido(V,31)*.4; c=mix(HIE*1.2,OXI*.9,ss(.50,.74,g)*(1-ss(.3,.7,q))); c=mix(c,FIL,ss(.50,.66,q+.10*(g-.5))); e=np.exp(-((q-.42+.08*np.sin(uu*40))/.055)**2)*.9*ss(.06,.2,uu); c=mix(c,BRA,e); M.pon(V,F,c,np.c_[c,e],[0,0],[("hoz"+k,1)])
def ataduras(M):
    CU,CP=A(.36,.25,.125),A(.17,.105,.055)
    for s,k in((1,"L"),(-1,"R")):
        a,b=A(*PF["codo"])*A(s,1,1),A(*PF["muneca"])*A(s,1,1); d=n_(b-a); x=n_(np.cross(d,A(1,0,0))); y=np.cross(d,x)
        for j in range(7): t=.34+.085*j+rng.uniform(-.01,.01); th=np.linspace(0,2*np.pi,34); r=.195-.055*t+.055; C=a+(b-a)*t+np.outer(np.cos(th)*r,x)+np.outer(np.sin(th)*r,y)+d*(.03*np.sin(th+j))[:,None]; V,F,u=tubo(C,.036,7,False); g=ruido(V*A(1,1,3),26); M.pon(V,F,mix(CP,CU,g),np.c_[mix(CP,CU,g)*1.1,g*0],[0,0],[("ante"+k,1)])
        o=a+(b-a)*.62+A(.24*s,0,0)
        for j,(dx,dz,L) in enumerate(((.10,-.30,.50),(.02,-.36,.40))): C=curva([o,o+A(dx*s*.6,.06,dz*.4),o+A(dx*s,.10+.05*j,dz)],10); V,F,u=tubo(C,np.linspace(.030,.022,10),6); M.pon(V,F,mix(CP,CU,ruido(V,26)),np.r_[CU*1.1,0],[0,0],[("ante"+k,1)])
        V,F,u=tubo([A(.62*s,-1.30,.56),A(.86*s,-1.24,.74)],.052,8); M.pon(V,F,HIE,np.r_[HIE,0],[0,0],[("ante"+k,.5),("hoz"+k,.5)])
def cadena(M):
    n=NCAD*2
    for j in range(n):
        y=6.28+LCAD*(j+.5)/2; b=j//2; eslabon(M,A(0,y,2.28),A(0,1,0),A(1,0,0) if j%2 else A(0,0,1),.155,.030,[("cadena%d"%b,1)])
    # el peso: hierro facetado con argolla y un papel sagrado quemado
    c=A(0,6.28+LCAD*NCAD+.26,2.28); th,ph=np.meshgrid(np.linspace(0,np.pi,15),np.linspace(0,2*np.pi,20,endpoint=False),indexing="ij"); X=np.stack([np.sin(th)*np.cos(ph),-np.cos(th),np.sin(th)*np.sin(ph)],-1).reshape(-1,3); f=np.max(np.abs(X@np.array([[1,0,0],[0,1,0],[0,0,1],[.62,.5,.62],[-.62,.5,.62],[.62,-.5,.62],[-.62,-.5,.62]]).T),1); V=c+X/(f[:,None])*.27*A(1,1.12,1); g=ruido(V,14); e=ss(.62,.68,ruido(V,8,5)); col=mix(HIE*1.1,OXI,ss(.45,.75,g)*.8); col=mix(col,BRA,e*.8); M.pon(V,rej(15,20,True)[:,::-1],col,np.c_[mix(HIE*2,A(.35,.35,.38),g),e],[0,0],[("cadena%d"%(NCAD-1),1)])
def adornos(M):
    # collar de santuario: soga trenzada con un cascabel grande y papeles
    PA,PO,ROJ_,ORO,PAP=A(.47,.36,.19),A(.26,.18,.09),A(.42,.030,.022),A(.62,.40,.10),A(.80,.77,.68); c0=A(0,-2.22,2.50); ax=n_(A(0,-.52,.42)); x=A(1,0,0); y=np.cross(ax,x); a=np.linspace(0,2*np.pi,110); R=.70; C=c0+np.outer(np.cos(a)*R*.95,x)+np.outer(np.sin(a)*R,y); N_=n_(C-c0)
    for h in range(3): f=a*17+h*2.094; Pp=C+N_*(np.cos(f)*.080)[:,None]+ax*(np.sin(f)*.080)[:,None]; V,F,u=tubo(Pp,.066,9,False); q=ruido(V*A(1,1,1),34); M.pon(V,F,mix(PO,PA,q),np.c_[mix(PO,PA*1.2,q),q*0],[0,0],[("cuello1",.8),("pecho",.2)])
    b=C[np.argmin(C[:,2])]; p=b+A(0,-.04,-.06); th,ph=np.meshgrid(np.linspace(0,np.pi,16),np.linspace(0,2*np.pi,24,endpoint=False),indexing="ij"); X=np.stack([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)],-1).reshape(-1,3); ce=np.exp(-(X[:,2]/.10)**2); ra=ss(-.35,-.55,X[:,2])*np.exp(-(X[:,0]/.14)**2); V=p-A(0,0,.20)+X*(.165*(1+.09*ce))[:,None]; c=mix(ORO*.5,ORO*1.2,ruido(V,20))*(1-.9*ra)[:,None]; M.pon(V,rej(16,24,True),c,np.c_[c*1.2,ra*0],[0,0],[("cuello1",.8),("pecho",.2)])
    for sx in(-.42,-.22,.22,.42):
        i=np.argmin(np.linalg.norm(np.c_[C[:,0]-sx,(C[:,2]>c0[2])*9.],axis=1)); b=C[i]+N_[i]*.10; q=[]; F=[]
        for m in range(4):
            o=A((m%2)*.09-.045,-.02*m,-.20*m-.05); q+=[b+o+A(-.085,0,0),b+o+A(.085,0,0),b+o+A(.085,-.01,-.24),b+o+A(-.085,-.01,-.24)]; i_=m*8; q+=[v+A(0,.006,0) for v in q[-4:]]; F+=[(i_,i_+1,i_+2),(i_,i_+2,i_+3),(i_+6,i_+5,i_+4),(i_+7,i_+6,i_+4)]
        V=np.array(q); M.pon(V,F,PAP*.72,np.r_[PAP*1.1,0],np.c_[np.zeros(len(V)),ss(0,-.8,V[:,2]-b[2])],[("cuello1",.8),("pecho",.2)])
# ---- maldición: cadenas apretadas y esquirlas de hielo negro que brotan de la carne
def esquirla(M,b,d,L,r,W,sem):
    g=np.random.default_rng(sem); d=n_(d); x=n_(np.cross(d,A(.3,.2,.9))); y=np.cross(d,x); n=6; a=np.linspace(0,2*np.pi,n,endpoint=False)+g.random(); rr=g.uniform(.75,1.2,n); P=[]
    for u,k in((-.12,.8),(.0,1.),(.62,.72)): P+=[b+d*L*u+(x*math.cos(t)+y*math.sin(t))*r*k*q for t,q in zip(a,rr)]
    P.append(b+d*L+x*r*.2); V=np.array(P); F=[t for i in range(2) for j in range(n) for t in((i*n+j,i*n+(j+1)%n,(i+1)*n+j),(i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))]+[(12+j,12+(j+1)%n,18) for j in range(n)]
    # caras planas: vértices sin compartir
    F=np.array(F); V=V[F.ravel()]; F=np.arange(len(V)).reshape(-1,3); h=(V-b)@d/L; c=mix(A(.012,.010,.022),A(.070,.085,.16),ss(.1,1,h)); e=ss(.13,-.10,h)*.75; c=c*(.7+.7*ruido(V*A(1,1,.4),9))[:,None]+A(.05,.07,.12)*ss(.55,1.,h)[:,None]; c=mix(c,BRA,e*.8); M.pon(V,F,c,np.c_[c,e],[0,0],W(V) if callable(W) else W)
def lomera(V):
    """pesos solo de la columna: lo que rodea el tronco no debe irse con una pata"""
    W=pesos(V); j=[IX[n+k] for n in("brazo","ante","carpo","mano","muslo","pierna","tarso","pie") for k in"LR"]; W=np.array(W); W[:,j]=0; v=W.sum(1)<1e-3; W[v,IX["pecho"]]=1; return W/W.sum(1,keepdims=True)
def aprieta(M,C,W,L=.20,r=.036):
    """cadena que sigue una curva cerrada"""
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; n=int(s[-1]/(L*.80)); T=n_(np.gradient(C,axis=0))
    for j in range(n): q=(j+.5)/n*s[-1]; p=np.array([np.interp(q,s,C[:,k]) for k in range(3)]); t=n_(np.array([np.interp(q,s,T[:,k]) for k in range(3)])); o=grad(sdf,p[None])[0]; eslabon(M,p,t,o if j%2 else np.cross(t,o),L,r,W(p[None]) if callable(W) else W,(.30,.31,.34))
def aro(t,inc,ph,ext=.02,n=120):
    """curva que rodea el cuerpo a la altura t, inclinada, pegada a la piel"""
    i=int(np.argmin(abs(tl-t))); c=LINEA[i]; ax=n_(LINEA[min(i+4,259)]-LINEA[i-4]); x=A(1,0,0); y=np.cross(ax,x); a=np.linspace(0,2*np.pi,n); r=radio(t); C=c+np.outer(np.cos(a)*r,x)+np.outer(np.sin(a)*r,y)+np.outer(np.cos(a+ph)*inc,ax)
    for _ in range(4): C=C-grad(sdf,C)*(sdf(C)-ext)[:,None]*.9
    return C
def _rep(w,V): return np.repeat(w,len(V),0) if len(w)==1 else w
def maldicion():
    O=[]; WP=lomera
    class Mm(Malla):
        def pon(s,V,F,C,L,U,W): Malla.pon(s,V,F,C,L,U,_rep(W,V) if isinstance(W,np.ndarray) else W)
    def brotes(M,sel,n,sem,L0,L1,arriba=.2):
        g=np.random.default_rng(sem); V,F,N=CAPA; k=np.nonzero(sel(V)&(N[:,2]>arriba))[0]; k=g.choice(k,n*6,replace=False); K=[]; 
        for i in k:
            if len(K)>=n: break
            if all(np.linalg.norm(V[i]-V[j])>.26 for j in K): K.append(i)
        for m,i in enumerate(K):
            w=lomera(V[i][None]); q=g.integers(2,5)
            for h in range(q): d=n_(N[i]+A(g.uniform(-.5,.5),g.uniform(.0,.9),g.uniform(-.1,.5))); L=g.uniform(L0,L1)*(1 if h==0 else .55); esquirla(M,V[i]+A(g.uniform(-.1,.1),g.uniform(-.1,.1),-.02)*(h>0)-N[i]*.05,d,L,L*.17+.02,w,int(sem*100+m*7+h))
    M=Mm() # 0: lomo y grupa
    for t,inc,ph in((.50,.30,.4),(.605,-.34,1.),(.70,.26,2.2)): aprieta(M,aro(t,inc,ph,.13),WP,.25,.046)
    brotes(M,lambda V:(V[:,1]>-.9)&(V[:,1]<3.1)&(V[:,2]>2.2),30,3,.45,1.0,.45); O.append(M)
    M=Mm() # 1: cuello, hombros y nuca
    for t,inc,ph in((.850,.14,.2),(.905,-.12,1.4)): aprieta(M,aro(t,inc,ph,.13),WP,.22,.042)
    brotes(M,lambda V:(V[:,1]<-1.15)&(V[:,1]>-2.75)&(V[:,2]>2.25),22,5,.40,.85,.25); O.append(M)
    M=Mm(); hoces(M); # 2: las hoces, su hierro y la cadena de la cola
    for s,k in((1,"L"),(-1,"R")):
        a,b=A(*PF["codo"])*A(s,1,1),A(*PF["muneca"])*A(s,1,1)
        for j,t in enumerate((.10,.24)): th=np.linspace(0,2*np.pi,40); d=n_(b-a); x=n_(np.cross(d,A(1,0,0))); y=np.cross(d,x); C=a+(b-a)*t+np.outer(np.cos(th)*.25,x)+np.outer(np.sin(th)*.25,y); aprieta(M,C,[("ante"+k,1)],.15,.028)
        for j in range(4): esquirla(M,a+(b-a)*(.0+.10*j)+A(.17*s,.10,0),A(.8*s,.7,.5-.2*j),.32-.04*j,.055,[("ante"+k,1)],70+j)
    ataduras(M); cadena(M); O.append(M); return O
CAPA=None
def construye():
    global CAPA
    CAPA=iso(sdf,A(-1.12,-3.05,.0),A(1.12,6.5,3.35),.07); P=Malla(); cuerpo(P); pelo_cara(P); K=Malla(); cara(K); garras(K); adornos(K); Z=maldicion(); return{"pelaje":P,"piel":K,"maldicion0":Z[0],"maldicion1":Z[1],"maldicion2":Z[2]}
if __name__=="__main__":
    import time; t=time.time()
    for n,M in construye().items(): print(n,M.n,sum(len(f) for f in M.F),round(time.time()-t,1))
