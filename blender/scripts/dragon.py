"""Cabeza del dragón de fuego. Sale a web/public/modelos/dragon.bin. Ejes del juego: mira a +Z, arriba +Y, el cuello mide 1."""
import numpy as np, struct
from armino_a import capsula,une,elip,iso,A,n_
from grulla_a import curva
V_,N_,Z_,F_=[],[],[],[]; tot=0
def pon(V,F,N,z,u):
    global tot; n=len(V); V_.append(V); N_.append(n_(N)); Z_.append(np.c_[np.full(n,z),np.broadcast_to(u,(n,))]); F_.append(np.asarray(F)+tot); tot+=n
X=lambda P:np.c_[abs(P[:,0]),P[:,1:]]
def craneo(P):
    q=X(P); d=elip(q,(0,.12,.15),(.98,.86,1.15)); d=une(d,capsula(q,(0,0,-1.7),(0,.02,.1),.86,.92),.3); d=une(d,capsula(q,(0,.10,1.0),(0,-.06,2.75),.66,.44),.34); d=une(d,elip(q,(.26,.16,2.92),(.21,.20,.32),-.3),.14); d=une(d,capsula(q,(.36,.66,.55),(.62,.60,1.62),.24,.13),.13); d=une(d,elip(q,(.76,-.18,.45),(.36,.44,.70)),.22); d=une(d,capsula(q,(.40,-.26,.9),(.27,-.42,2.9),.18,.10),.12)
    d=une(d,capsula(q,(0,.52,1.1),(0,.36,2.6),.17,.09),.14); d=-une(-d,elip(q,(.62,.34,1.34),(.20,.19,.28)),.05); d=-une(-d,elip(q,(.33,.24,3.17),(.07,.06,.10)),.04); return d
def quijada(P):
    q=X(P); d=capsula(q,(.44,-.52,.35),(.16,-1.42,2.34),.26,.17); d=une(d,capsula(q,(0,-.72,.5),(0,-1.46,2.3),.30,.17),.2); return une(d,elip(q,(0,-1.44,2.46),(.26,.15,.24)),.12)
for f,lo,hi in ((craneo,(-1.4,-1.1,-1.75),(1.4,1.3,3.5)),(quijada,(-1,-2,-.2),(1,-.1,2.9))): V,F,N=iso(f,A(*lo),A(*hi),.085); pon(V,F,N,0,np.clip((V[:,2]+1.7)/5,0,1))
def tubo(P,R,z,n=7,s=14,pl=1.):
    c=curva([A(*p) for p in P],s); T=n_(np.gradient(c,axis=0)); u=np.linspace(0,1,s); r=np.interp(u,np.linspace(0,1,len(R)),R); up=A(0,0,1) if abs(T[0][1])>.8 else A(0,1,0); a=n_(np.cross(T,up)); b=np.cross(T,a); t=np.linspace(0,2*np.pi,n,endpoint=False); V=(c[:,None]+r[:,None,None]*(np.cos(t)[None,:,None]*a[:,None]+pl*np.sin(t)[None,:,None]*b[:,None])).reshape(-1,3); N=(np.cos(t)[None,:,None]*a[:,None]*pl+np.sin(t)[None,:,None]*b[:,None]).reshape(-1,3); F=[]
    for i in range(s-1):
        for j in range(n): p,q=i*n+j,i*n+(j+1)%n; F+=[(p,p+n,q),(q,p+n,q+n)]
    F=np.array(F); T3=V[F]; c0=np.cross(T3[:,1]-T3[:,0],T3[:,2]-T3[:,0]); F=F[:,::-1] if np.einsum("ij,ij->i",c0,N[F[:,0]]).sum()<0 else F; pon(V,F,N,z,np.repeat(u,n))
for s in (1,-1):
    m=lambda L:[(x*s,y,z) for x,y,z in L]
    tubo(m([(.42,.72,.05),(.66,1.25,-.75),(.92,1.42,-1.9),(1.02,1.95,-3.1)]),[.23,.19,.13,.015],1); tubo(m([(.72,1.30,-.95),(.98,1.75,-1.15),(1.10,2.15,-1.65)]),[.14,.09,.012],1,s=9)
    for a,b,c in (((.86,.05,.1),(1.75,.35,-.9),(2.2,.95,-2.0)),((.92,-.25,.1),(1.9,-.25,-.9),(2.65,.15,-1.9)),((.80,-.52,.2),(1.55,-.85,-.7),(2.1,-.85,-1.7)),((.55,.72,-.4),(1.0,1.0,-1.5),(1.35,.95,-2.5))): tubo(m([a,b,c]),[.26,.22,.012],4,pl=.3)
    tubo(m([(.34,.06,3.0),(.95,.42,3.35),(1.55,.30,2.4),(1.95,-.15,.9),(2.45,.35,-.7)]),[.085,.065,.05,.035,.008],5,n=5,s=26)
    tubo(m([(.33,-.42,2.72),(.36,-.72,2.80),(.33,-1.02,2.72)]),[.10,.075,.008],2,n=6,s=7); tubo(m([(.19,-1.34,2.42),(.24,-1.08,2.52),(.24,-.86,2.52)]),[.085,.06,.008],2,n=6,s=7)
    for i,z in enumerate((1.25,1.6,1.95,2.3)): tubo(m([(.40-i*.02,-.34-i*.02,z),(.41-i*.02,-.60-i*.02,z+.02)]),[.075,.006],2,n=5,s=4); tubo(m([(.36-i*.045,-.62-i*.155,z-.1),(.37-i*.045,-.42-i*.155,z-.06)]),[.065,.006],2,n=5,s=4)
    t=np.linspace(0,np.pi,9); p=np.linspace(0,2*np.pi,13); g=np.stack([np.sin(t)[:,None]*np.cos(p),np.cos(t)[:,None]*np.ones(13),np.sin(t)[:,None]*np.sin(p)],-1).reshape(-1,3); F=[]
    for i in range(8):
        for j in range(12): a=i*13+j; F+=[(a,a+1,a+13),(a+1,a+14,a+13)]
    F=np.array(F); T3=g[F]; c0=np.cross(T3[:,1]-T3[:,0],T3[:,2]-T3[:,0]); F=F[:,::-1] if np.einsum("ij,ij->i",c0,g[F[:,0]]).sum()<0 else F; pon(g*A(.17,.17,.24)+A(.60*s,.34,1.34),F,g,3,np.clip(1-np.hypot(g[:,1]*0,g[:,2]*1.0-.25)*1.6,0,1))
for z,y,l in ((.6,.92,1.0),(-.2,.95,1.25),(-1.0,.88,1.3)): tubo([(0,y-.15,z),(0,y+l*.45,z-l*.5),(0,y+l*.6,z-l*1.2)],[.22,.17,.01],4,pl=.3) if 0 else tubo([(0,y-.15,z),(.0,y+l*.45,z-l*.5),(.0,y+l*.6,z-l*1.2)],[.10,.09,.01],4,pl=2.0)
for x in (-.2,0,.2): tubo([(x,-1.5,2.4),(x*1.6,-1.95,2.2),(x*2,-2.35,1.6)],[.11,.09,.008],4,pl=.6,s=9)
tubo([(0,-.72,.7),(0,-1.05,1.7),(0,-1.02,2.5),(.05,-.86,3.0)],[.16,.15,.10,.02],6,pl=.5)
def guarda(n):
    global tot
    V=np.concatenate(V_).astype("f4"); N=np.concatenate(N_); Z=np.concatenate(Z_); F=np.concatenate(F_).astype("u2"); assert len(V)<65536
    b=struct.pack("<II",len(V),len(F)*3)+V.tobytes()+np.c_[np.round(N*127),np.zeros(len(N))].astype("i1").tobytes()+np.c_[Z[:,0]*30,Z[:,1]*255].astype("u1").tobytes()+F.tobytes(); open("/home/claude/vaganoke/web/public/modelos/%s.bin"%n,"wb").write(b); print(n,len(V),len(F),len(b)//1024,"KB"); V_.clear();N_.clear();Z_.clear();F_.clear(); tot=0
guarda("dragon")
# garra: nace en el costado (+X), cuelga y se abre hacia delante
def pata(P): d=capsula(P,(.0,.0,.0),(.72,-.42,-.55),.40,.25); d=une(d,capsula(P,(.72,-.42,-.55),(.92,-1.15,.10),.24,.15),.12); return une(d,elip(P,(.94,-1.24,.24),(.24,.15,.27)),.12)
V,F,N=iso(pata,A(-.6,-1.6,-1.1),A(1.5,.6,.8),.075); pon(V,F,N,0,np.clip(-V[:,1]/1.4,0,1))
for a,x in ((-.55,.78),(-.05,.94),(.45,1.10),(2.9,.94)):
    d=A(np.sin(a),0,np.cos(a)); p=A(x,-1.24,.30 if a<2 else .05); q=[p,p+d*.30+A(0,.05,0),p+d*.52+A(0,-.10,0),p+d*.60+A(0,-.40,0)]; tubo(q,[.13,.11,.085,.006],1,n=6,s=9)
tubo([(.72,-.40,-.62),(.80,-.10,-1.15),(1.0,.25,-1.75)],[.16,.13,.01],4,pl=.4,s=9); tubo([(.80,-.62,-.45),(.95,-.55,-.95),(1.2,-.35,-1.4)],[.11,.09,.01],4,pl=.4,s=9)
guarda("garra")
# púa del lomo: una llama plana, curvada hacia atrás
tubo([(0,-.15,.12),(0,.42,-.02),(0,.86,-.38),(0,1.05,-.95)],[.30,.27,.15,.006],4,n=6,s=12,pl=.22) if 0 else tubo([(0,-.15,.12),(0,.42,-.02),(0,.86,-.38),(0,1.05,-.95)],[.075,.07,.045,.005],4,n=8,s=12,pl=4.2)
guarda("pua")
