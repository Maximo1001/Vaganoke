"""El ciempiés de las dunas (ōmukade): cabeza con cuernos de yelmo, anillo del cuerpo, pata, pinza, cola y las lanzas de la maldición. Sale a web/public/modelos/cp_*.bin. Mira a +Z, arriba +Y, en metros."""
import numpy as np, sys
_g=open('dragon.py').read(); exec(_g[:_g.index("X=lambda P")]); 
i=_g.index("def tubo("); exec(_g[i:_g.index("for s in (1,-1):")]); i=_g.index("def guarda("); exec(_g[i:_g.index('guarda("dragon")')])
X=lambda P:np.c_[abs(P[:,0]),P[:,1:]]
def tope(P,y,k=.05): return y-P[:,1]
def corta(d,e): return np.maximum(d,e)
esf=lambda c,r,z,u=0:None
def bola(c,r,z,u=0.,n=9):
    t=np.linspace(0,np.pi,n); p=np.linspace(0,2*np.pi,n+4); g=np.stack([np.sin(t)[:,None]*np.cos(p),np.cos(t)[:,None]*np.ones(n+4),np.sin(t)[:,None]*np.sin(p)],-1).reshape(-1,3); F=[]
    for a in range(n-1):
        for b in range(n+3): q=a*(n+4)+b; F+=[(q,q+1,q+n+4),(q+1,q+n+5,q+n+4)]
    F=np.array(F); T3=g[F]; c0=np.cross(T3[:,1]-T3[:,0],T3[:,2]-T3[:,0]); F=F[:,::-1] if np.einsum("ij,ij->i",c0,g[F[:,0]]).sum()<0 else F; pon(g*A(*r)+A(*c),F,g,z,np.clip(1-np.hypot(g[:,1]-.1,g[:,2]-.45)*1.5,0,1) if z==3 else u)
# ---- anillo: placa de laca que se solapa hacia atrás, vientre blando
def placa(P):
    q=X(P); z=P[:,2]; ens=1+.13*np.clip(-z/.6,-1,1); d=elip(q/np.c_[ens,ens,np.ones(len(P))],(0,.02,-.04),(1.06,.66,.80)); d=corta(d,-(P[:,1]+.10+.10*np.cos(q[:,0]*2.2))); d=une(d,capsula(q,(.30,.60,.42),(.36,.66,-.66),.075,.10),.10); d=une(d,capsula(q,(.80,.32,.36),(.92,.34,-.62),.06,.10),.10); return -une(-d,elip(q,(0,-.12,0),(.86,.52,1.2)),.03)
V,F,N=iso(placa,A(-1.5,-.4,-1.1),A(1.5,1.0,.95),.062); pon(V,F,N,0,np.clip((.7-V[:,2])/1.4,0,1))
vien=lambda P: une(elip(X(P),(0,-.10,0),(.80,.44,.66)),elip(X(P),(.55,-.10,.1),(.30,.26,.30)),.1)
V,F,N=iso(vien,A(-1.2,-.8,-.9),A(1.2,.6,.9),.085); pon(V,F,N,1,np.clip((V[:,2]+.6)/1.2,0,1))
for s in (1,-1):
    tubo([(.86*s,.12,-.2),(1.22*s,.16,-.55),(1.42*s,.32,-1.02)],[.19,.13,.01],4,n=6,s=8,pl=.55); tubo([(.33*s,.62,-.45),(.36*s,.86,-.80),(.38*s,.98,-1.22)],[.13,.09,.01],4,n=6,s=8,pl=.7)
guarda("cp_anillo")
# ---- pata: cuatro tramos y uña
tubo([(0,0,0),(.30,.18,.02),(.62,.34,.06)],[.17,.16,.12],2,n=7,s=7); tubo([(.58,.35,.06),(.95,.30,.12),(1.26,.02,.18)],[.10,.135,.09],2,n=7,s=8); tubo([(1.24,.05,.18),(1.50,-.28,.24),(1.60,-.66,.30)],[.075,.095,.055],2,n=7,s=8); tubo([(1.60,-.62,.30),(1.66,-.92,.36),(1.60,-1.22,.44)],[.05,.045,.004],4,n=6,s=7); tubo([(.95,.36,.10),(1.02,.56,.0),(1.10,.70,-.16)],[.045,.03,.004],4,n=5,s=5)
guarda("cp_pata")
# ---- cabeza
def cab(P):
    q=X(P); d=elip(q,(0,.10,.10),(1.12,.60,1.12)); d=corta(d,-(P[:,1]+.16)); d=une(d,capsula(q,(.25,.50,.72),(.80,.36,.92),.16,.12),.12); d=une(d,capsula(q,(0,.62,-.8),(0,.52,1.0),.12,.10),.12); d=une(d,capsula(q,(.70,.40,.2),(1.02,.22,-.9),.13,.16),.12); d=-une(-d,elip(q,(.60,.22,1.02),(.24,.17,.22)),.05); return -une(-d,elip(q,(0,-.10,.1),(.92,.42,1.3)),.03)
V,F,N=iso(cab,A(-1.5,-.4,-1.3),A(1.5,1.0,1.5),.062); pon(V,F,N,0,np.clip((V[:,2]+1)/2.2,0,1))
boca=lambda P: une(elip(X(P),(0,-.14,.25),(.78,.36,.90)),elip(X(P),(.30,-.22,.95),(.26,.20,.30)),.12)
V,F,N=iso(boca,A(-1.1,-.7,-.9),A(1.1,.4,1.5),.08); pon(V,F,N,1,np.clip((V[:,2]+.6)/1.8,0,1))
for s in (1,-1):
    m=lambda L:[(x*s,y,z) for x,y,z in L]
    bola((.60*s,.22,1.04),(.17,.13,.16),3); bola((.86*s,.16,.72),(.085,.075,.09),3); bola((.36*s,.36,1.10),(.075,.065,.07),3)
    # kuwagata: los cuernos planos del yelmo
    tubo(m([(.20,.48,.78),(.52,1.05,.72),(1.05,1.75,.42),(1.22,2.55,-.05),(.98,3.15,-.50)]),[.17,.20,.19,.13,.008],4,n=8,s=22,pl=.42); tubo(m([(1.10,1.90,.36),(1.45,2.15,.30),(1.68,2.55,.10)]),[.10,.07,.006],4,n=6,s=8,pl=.5)
    tubo(m([(.40,.30,1.10),(.80,.75,1.75),(1.55,1.25,2.35),(2.35,1.15,2.55),(3.05,.65,2.30),(3.55,.75,1.75)]),[.065,.055,.045,.038,.03,.006],5,n=6,s=40)
    for a,b in ((.35,.5),(.62,.85)): tubo(m([(a,-.36,.95),(a+.05,-.62,1.25),(b*.55,-.70,1.62)]),[.09,.07,.005],2,n=6,s=7)
    tubo(m([(1.00,.10,-.5),(1.50,.20,-.95),(1.80,.45,-1.55)]),[.20,.13,.01],4,n=6,s=9,pl=.55)
guarda("cp_cabeza")
# ---- pinza derecha (+X): se abre y se cierra aparte
tubo([(0,0,0),(.42,-.02,.42),(.56,-.05,1.02),(.36,-.08,1.60),(-.10,-.10,1.96)],[.22,.25,.20,.13,.006],4,n=9,s=20,pl=.7)
for z,x in ((.72,.36),(1.05,.34),(1.35,.26)): tubo([(x+.06,-.05,z),(x-.10,-.06,z+.05),(x-.24,-.07,z+.12)],[.075,.05,.004],2,n=5,s=5)
guarda("cp_pinza")
for s in (1,-1): tubo([(.30*s,.05,0),(.62*s,.16,-.9),(.80*s,.10,-1.9),(.62*s,.32,-2.9)],[.19,.17,.11,.006],2,n=7,s=18); tubo([(.70*s,.16,-1.2),(1.05*s,.22,-1.55),(1.2*s,.40,-2.0)],[.07,.05,.004],4,n=5,s=6)
guarda("cp_cola")
# ---- maldición: lanzas clavadas con jirones y papeles
for k,(x,z,dx,dz,l) in enumerate(((.22,.05,.30,-.25,2.5),(-.42,-.2,-.62,.10,2.0),(.62,-.25,.95,-.35,1.6))):
    a=A(x,.35,z); d=n_(A(dx,1.35,dz)); b=a+d*l; tubo([a-d*.3,a+d*l*.5,b],[.05,.045,.04],6,n=6,s=6); tubo([b,b+d*.22,b+d*.62],[.05,.13,.004],8,n=6,s=7,pl=.35); w=b-d*.25
    tubo([w,w+A(-.10,-.25,-.35),w+A(.05,-.60,-.75),w+A(-.05,-.75,-1.25)],[.03,.16,.20,.05],7,n=6,s=16,pl=.10)
guarda("cp_lanzas")
# ---- soga sagrada alrededor de un anillo
t=np.linspace(-2.35,2.35,60); tubo([(1.20*np.sin(a),.10+.78*np.cos(a),.0) for a in t],[.13]*60,6,n=8,s=90)
for s in (1,-1):
    for a in (.55,1.25): x=1.26*np.sin(a)*s; y=.10+.84*np.cos(a); tubo([(x,y,.02),(x*1.10,y-.28,.05),(x*1.06,y-.55,.02),(x*1.12,y-.82,.06)],[.10,.12,.10,.12],9,n=4,s=8,pl=.12)
guarda("cp_soga")
