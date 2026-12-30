
from boss_b import *
from mathutils import Matrix, Euler
rc_=np.random.default_rng(21)
def sup(c,d,lo=.3,hi=3.0):
    """punto de la piel saliendo de c en dirección d"""
    c=np.array(c,float);d=np.array(d,float);d/=np.linalg.norm(d); a,b=lo,hi
    for _ in range(26):
        m=(a+b)/2
        if sdf((c+d*m)[None])[0]<0: a=m
        else: b=m
    return Vector(c+d*a)
def supv(C,D,lo=.3,hi=3.0):
    C=np.asarray(C,dtype=np.float32); D=np.asarray(D,dtype=np.float32); D=D/np.linalg.norm(D,axis=-1,keepdims=True); a=np.full(len(C),lo,np.float32); b=np.full(len(C),hi,np.float32)
    for _ in range(20): m=(a+b)/2; i=sdf(C+D*m[:,None])<0; a=np.where(i,m,a); b=np.where(i,b,m)
    return C+D*a[:,None]
def nv(p): return Vector(nrm(np.array(p)[None])[0])
def flat(o): o.data.polygons.foreach_set("use_smooth",[False]*len(o.data.polygons)); o.data.update(); return o
def cajas(name,L,c="Santuario",j=.006):
    """maderas: L=[(centro,X,Y,Z)] con semiejes; cantos matados y algo irregulares"""
    v=[];f=[]
    for ce,X,Y,Z in L:
        k=len(v); e=.86
        for sz in(-1,1):
            for (a,b) in((-1,-e),(-e,-1),(e,-1),(1,-e),(1,e),(e,1),(-e,1),(-1,e)): v.append(Vector(ce)+Vector(X)*a+Vector(Y)*b+Vector(Z)*sz+Vector(rc_.normal(0,j*.5,3)))
        f+= [tuple(k+i for i in range(7,-1,-1)),tuple(k+8+i for i in range(8))]+[(k+i,k+(i+1)%8,k+8+(i+1)%8,k+8+i) for i in range(8)]
    o=flat(mesh(name,v,f,c)); attr(o.data,"tono",np.repeat(rc_.uniform(0,1,len(L))**2*.8,16)); return o
def viga(a,b,w,h,up=(0,0,1)):
    a,b=Vector(a),Vector(b); Z=(b-a)/2; t=Z.normalized(); X=t.cross(Vector(up)); X=X.normalized() if X.length>.05 else Vector((1,0,0)); Y=X.cross(t); return ((a+b)/2,X*w/2,Y*h/2,Z)
TS=Matrix.Translation((.05,.50,3.70))@Euler((R(-5),R(7),R(6))).to_matrix().to_4x4()
def molino(name,p,r,ax,mats):
    """molinillo de madera y tela: gira con el viento"""
    p=Vector(p);ax=Vector(ax).normalized(); u=ax.orthogonal().normalized(); w=ax.cross(u); o=[]
    for q in range(6):
        a=2*math.pi*q/6; d=u*math.cos(a)+w*math.sin(a); s_=ax.cross(d); rows=[]
        for i in range(9):
            k=i/8; rr=r*(.12+.88*k); W=r*.36*math.sin(math.pi*min(k*.8+.18,1))
            rows.append([p+d*rr+s_*(W*(j/4))+ax*(-.30*r*(j/4)**1.6*(.3+.7*k)) for j in range(5)])
        o.append(grid(name+"%d~"%q,rows,c="Santuario"))
    b_=join(name,o,"Santuario"); mat(b_,mats,(.6,.2,.15)); return b_
def santuario():
    W=[];O=[];RO=[]
    # base, suelo, barandilla
    for x in(-.62,.62): W.append(viga((x,-.86,.10),(x,.86,.10),.17,.20))
    for y in(-.62,0,.62): W.append(viga((-.78,y,.26),(.78,y,.26),.13,.13))
    for q in range(13): y=-.80+q*.133; W.append(viga((-.80+rc_.normal(0,.02),y,.355),(.80+rc_.normal(0,.02),y,.355),.122,.055))
    for x in(-.52,.52):
        for y in(-.45,.52): W.append(viga((x,y,.36),(x,y,1.42),.115,.115,(0,1,0)))
    for y in(-.45,.52): W.append(viga((-.70,y,1.40),(.70,y,1.40),.11,.13)); W.append(viga((-.58,y,.60),(.58,y,.60),.07,.08))
    for x in(-.52,.52): W.append(viga((x,-.66,1.48),(x,.74,1.48),.11,.13)); W.append(viga((x,-.45,.60),(x,.52,.60),.07,.08))
    # paredes de tablas, con huecos
    for x in(-.52,.52):
        for q in range(7):
            if (x>0 and q==3): continue
            y=-.36+q*.128; W.append(((x,y,1.0),(.016,0,0),(0,.058,0),(0,.01,.39-(.12 if q==5 else 0))))
    for q in range(7): W.append(((-.41+q*.137,.52,1.0),(.062,0,0),(0,.016,0),(0,0,.39)))
    for y in(-.47,.54): # frontones
        for q in range(9): x=-.52+q*.13; hh=max(.05,.44-abs(x)*.62); W.append(((x,y,1.46+hh/2),(.060,0,0),(0,.014,0),(0,0,hh/2+.03)))
    # puerta de celosía: una cerrada, la otra descolgada
    def puerta(M,L):
        for a,b in(((0,0,0),(0,0,.74)),((.44,0,0),(.44,0,.74)),((0,0,0),(.44,0,0)),((0,0,.74),(.44,0,.74)),((0,0,.37),(.44,0,.37))): L.append(viga(M@Vector(a),M@Vector(b),.042,.042,(0,1,0) if a[2]!=b[2] else (0,0,1)))
        for q in range(1,6): L.append(viga(M@Vector((.44*q/6,0,.02)),M@Vector((.44*q/6,0,.72)),.016,.020,(0,1,0)))
        for q in range(1,9): L.append(viga(M@Vector((.02,.008,.74*q/9)),M@Vector((.42,.008,.74*q/9)),.016,.020))
    puerta(Matrix.Translation((-.455,-.45,.63)),W); puerta(Matrix.Translation((.47,-.47,.60))@Euler((R(4),R(9),R(-108+180))).to_matrix().to_4x4()@Matrix.Translation((-.44,0,0)) if False else Matrix.Translation((.47,-.47,.58))@Euler((R(-5),R(7),R(-62))).to_matrix().to_4x4(),W)
    # fondo oscuro, piedra guardada dentro y dos velas
    O.append(cajas("ih~",[((0,.08,1.0),(.49,0,0),(0,.40,0),(0,0,.39))])); 
    st=[]; 
    for i in range(12): k=i/11; r=.17*math.sin(math.pi*min(.16+k*.86,1))**.6; st.append([Vector((r*math.cos(a)*(1+.10*noise.noise(Vector((a,k*3,1)))),-.36+r*.8*math.sin(a),.62+.44*k)) for a in [2*math.pi*j/22 for j in range(22)]])
    pi_=grid("PIEDRA",st,closeu=True,c="Santuario"); RO.append(rope("ro0~",[Vector((.175*math.cos(a),-.36+.145*math.sin(a),.86)) for a in [2*math.pi*j/34 for j in range(34)]],.022,12,3,c="Santuario",closed=True))
    # tejado: dos faldones curvos de tablillas en capas, con aleros vueltos hacia arriba
    prof=lambda t:(.03+1.12*t, 1.86-.86*t+.34*t*t) # x,z
    TJ=[]
    for s in(1,-1):
        for r_ in range(9):
            t=(r_+.6)/9; x,z=prof(t); x2,z2=prof(min(t+.10,1.06)); dz=(z2-z)/(x2-x); T=Vector((s,0,dz)).normalized(); 
            for q in range(17):
                y=-1.02+q*.1275+(.06 if r_%2 else 0); up=.20*(abs(y)/1.05)**3*(.35+.65*t)
                if rc_.random()<.055 or (s>0 and r_>5 and 11<q<15): continue
                yw=Vector((0,1,.55*(1 if y>0 else -1)*(abs(y)/1.05)**2*.6)).normalized(); n_=T.cross(yw)*s; tl=rc_.normal(0,.035); TT=(T+n_*(.10+tl)).normalized()
                TJ.append((Vector((s*x,y,z+up+.02+.012*(r_%2)))+Vector(rc_.normal(0,.006,3)),TT*.098*rc_.uniform(.9,1.15),yw*.060,TT.cross(yw)*.013))
    tj=cajas("TEJADO",TJ,j=.008)
    # tablero bajo las tablillas, cumbrera y remates cruzados como astas
    for s in(1,-1):
        rows=[]
        for i in range(12):
            t=i/11; x,z=prof(t); rows.append([Vector((s*x,-1.0+2.0*j/16,z-.03+.20*(abs(-1.0+2.0*j/16)/1.05)**3*(.35+.65*t))) for j in range(17)])
        g_=grid("tb%d~"%s,rows,c="Santuario"); m_=g_.modifiers.new("S","SOLIDIFY"); m_.thickness=.045; m_.offset=-1; bpy.context.view_layer.update(); g_.data=bpy.data.meshes.new_from_object(g_.evaluated_get(bpy.context.evaluated_depsgraph_get())); g_.modifiers.clear(); attr(g_.data,"tono",np.full(len(g_.data.vertices),.7)); O.append(g_)
    cb=catmull([(0,-1.20,2.12),(0,-.7,1.95),(0,0,1.90),(0,.7,1.95),(0,1.20,2.12)],24)
    for q in range(23): W.append(viga(cb[q],cb[q+1],.17,.13))
    for y,sg in((-1.02,-1),(1.02,1)):
        for s in(1,-1):
            P=catmull([(s*-.12,y,1.84),(s*.10,y+sg*.04,2.16),(s*.29,y+sg*.10,2.42),(s*.33,y+sg*.12,2.66)],9)
            for q in range(8): W.append(viga(P[q],P[q+1],.10-.008*q,.075-.004*q,(0,1,0)))
        for s in(1,-1):
            P=[Vector((s*prof(t)[0],y,prof(t)[1]-.05+.20*(.35+.65*t)*(abs(y)/1.05)**3)) for t in np.linspace(0,1.04,9)]
            for q in range(8): W.append(viga(P[q],P[q+1],.06,.15,(0,1,0)))
    # postes con molinillos
    for q,(x,y,h_) in enumerate(((.74,-.72,1.25),(-.76,.74,1.55),(-.72,-.76,.95))): W.append(viga((x,y,.34),(x+.05*math.copysign(1,x),y,.34+h_),.045,.045,(0,1,0)))
    md=cajas("MADERA",W)
    ml=[molino("ML%d"%q,(x+.05*math.copysign(1,x),y-.07,.34+h_-.04),r,(0,-1,.12),"tela_roja") for q,(x,y,h_,r) in enumerate(((.74,-.72,1.25,.24),(-.76,.74,1.55,.27),(-.72,-.76,.95,.20)))]
    # campanas en los aleros, soga con tiras delante
    be=[]
    for q,(sx,y) in enumerate(((1,-1.0),(-1,-1.0),(1,1.0),(-1,1.0))):
        x,z=prof(1.0); a=Vector((sx*x,y,z+.16)); b_=a+Vector((0,0,-.24-.05*(q%2))); RO.append(rope("rb%d~"%q,[a,a.lerp(b_,.5),b_],.016,5,2,c="Santuario")); be.append(campana("bs%d"%q,b_-Vector((0,0,.03)),.26,"Santuario"))
    a=Vector((0,-.62,1.42)); RO.append(rope("rb9~",[a,a+Vector((0,-.02,-.10)),a+Vector((0,-.02,-.16))],.022,3,2,c="Santuario")); be.append(campana("bs9",a+Vector((0,-.02,-.20)),.34,"Santuario"))
    P=[Vector((-.72+1.44*k,-.60-.03*math.sin(k*3.1),1.44-.17*math.sin(math.pi*k))) for k in np.linspace(0,1,60)]; RO.append(rope("rc~",P,.045,13,3,c="Santuario",sides=7))
    ti=[tira("ts%d~"%q,P[i]-Vector((0,.02,.03)),L,.10,q*2.1+1,c="Santuario") for q,(i,L) in enumerate(((8,.34),(19,.46),(41,.42),(52,.30)))]
    ro=join("SOGAS_SANT",RO,"Santuario"); mat(ro,"soga",(.7,.57,.38)); be=join("CAMPANAS_SANT",be,"Santuario"); mat(be,"bronce",(.58,.47,.27)); ti=join("TIRAS_SANT",ti,"Santuario"); mat(ti,"tela_vieja",(.84,.75,.57)); hu=O.pop(0); hu.name="HUECO"; mt=join("TABLERO",O,"Santuario")
    for o in(md,tj,ro,be,ti,hu,mt,pi_,*ml): o.data.transform(TS); o.data.update()
NA=900
def anillo(y0,tilt,off,n=900):
    a=np.linspace(0,2*math.pi,n,endpoint=False); P=supv(np.stack([a*0,y0+tilt*np.cos(a),a*0+2.75],1),np.stack([np.sin(a),a*0,np.cos(a)],1)); return [Vector(q) for q in P+nrm(P)*off]
def arreos():
    # manta de silla, bajo el santuario
    nu,nv_=64,90; rows=[]; ys=np.linspace(-.52,1.46,nu); arc=np.linspace(-1.95,1.95,nv_)
    Q=[]
    for y in ys:
        an=np.linspace(-2.4,2.4,140); S=supv(np.tile([0,y,2.75],(140,1)),np.stack([np.sin(an),an*0,np.cos(an)],1)); S=[Vector(q) for q in S+nrm(S)*.17]; L=[0]
        for i in range(1,140): L.append(L[-1]+(S[i]-S[i-1]).length)
        L=np.array(L)-L[70]; lim=1+.07*noise.noise(Vector((y*3,1,0))); X=np.stack([np.interp(arc*lim,L,[p[k] for p in S]) for k in range(3)],1); Q.append(X)
    Q=np.array(Q); wr=np.array([[.020*math.sin(ys[i]*14+arc[j]*2.2)*abs(arc[j])/1.9+.03*noise.noise(Vector((ys[i]*2.5,arc[j]*2.5,3))) for j in range(nv_)] for i in range(nu)]); sg=np.sign(arc)*np.minimum(np.abs(arc)/1.2,1); Q[:,:,0]+=wr*sg[None]
    ed=np.abs(arc)>1.80
    for i in range(nu):
        for j in np.nonzero(ed)[0]: Q[i,j,2]-=.16*abs(noise.noise(Vector((i*.45,arc[j]*.2,5))))*(abs(arc[j])-1.80)/.15
    o=grid("MANTA",[[Vector(q) for q in r] for r in Q],c="Santuario"); u=np.repeat((ys-ys[0])/(ys[-1]-ys[0]),nv_); v=np.tile(np.abs(arc)/1.95,nu); d=np.minimum(np.minimum(u,1-u)*1.98,(1-v)*1.95); attr(o.data,"borde",d); attr(o.data,"arco",np.where(np.minimum(u,1-u)*1.98<(1-v)*1.95,v*1.95,u*1.98)+.0)
    fl=[]
    for s,j in((1,nv_-1),(-1,0)):
        for q in range(34):
            p=Vector(Q[int(q/33*(nu-1)),j]); L=rc_.uniform(.16,.26); fl.append(rope("fl%d%d~"%(s,q),[p+Vector((0,0,.03)),p+Vector((s*.02,rc_.normal(0,.01),-L*.5)),p+Vector((s*.02+rc_.normal(0,.015),rc_.normal(0,.02),-L))],.017,3,2,c="Santuario",sides=5))
    mat(join("FLECOS",fl,"Santuario"),"soga",(.7,.57,.38))
    # sogas gruesas que rodean el cuerpo
    G=[(-.40,.10,.24),(.20,-.05,.25),(1.30,.08,.24)]; S=[]; PG=[]
    for q,(y,t,off) in enumerate(G): P=anillo(y,t,off); PG.append(P); S.append(rope("sg%d~"%q,P,.075,62,3,c="Santuario",closed=True,sides=8))
    # cruzada entre sogas por los costados
    for s in(1,-1):
        P=catmull([PG[0][int((.25 if s>0 else .75)*NA)],Vector(sup((0,.10,2.75),(s,0,-.10)))+Vector((s*.27,0,0)),PG[1][int((.29 if s>0 else .71)*NA)],Vector(sup((0,.8,2.75),(s,0,.12)))+Vector((s*.27,0,0)),PG[2][int((.22 if s>0 else .78)*NA)]],330); S.append(rope("sx%d~"%s,P,.045,26,3,c="Santuario"))
    TI=[];TB=[];CO=[];BE=[]
    for q,(g,f,L,w) in enumerate(((0,.20,.95,.16),(0,.24,.62,.13),(0,.29,.80,.14),(1,.22,.70,.13),(1,.27,1.0,.15),(2,.21,.85,.15),(2,.26,.60,.13),(0,.78,.90,.16),(0,.73,.65,.13),(1,.77,.95,.14),(1,.72,.70,.13),(2,.79,.75,.14),(2,.74,1.0,.15))):
        p=PG[g][int(f*NA)]; n_=nv(p); TI.append(tira("ti%d~"%q,p+n_*.06,L,w,q*1.3,c="Santuario",side=(0,1,0)))
    tm=[]
    for q,(g,f) in enumerate(((0,.265),(1,.245),(2,.235),(0,.755),(1,.745),(2,.765))): # tablillas votivas con techo a dos aguas
        p=PG[g][int(f*NA)]+nv(PG[g][int(f*NA)])*.10; b_=p-Vector((0,0,.22)); CO.append(rope("ct%d~"%q,[p,p.lerp(b_,.5),b_],.013,5,2,c="Santuario")); n_=nv(p); n_.z=0; n_.normalize(); u=n_.cross(Vector((0,0,1))); c_=b_-Vector((0,0,.13)); tm.append((c_,u*.13,Vector((0,0,.10)),n_*.014))
        for k in(1,-1): tm.append((c_+Vector((0,0,.125))+u*(k*.065),(u*.085+Vector((0,0,-k*.040))),Vector((0,0,.018)),n_*.026))
    cajas("TABLILLAS",tm)
    for q,(g,f,s) in enumerate(((1,.305,.38),(1,.695,.38),(0,.33,.30),(2,.68,.30))): p=PG[g][int(f*NA)]+nv(PG[g][int(f*NA)])*.10; b_=p-Vector((0,0,.20)); CO.append(rope("cb%d~"%q,[p,p.lerp(b_,.5),b_],.018,4,2,c="Santuario")); BE.append(campana("bg%d"%q,b_,s,"Santuario"))
    mat(join("SOGAS_CUERPO",S+CO,"Santuario"),"soga",(.7,.57,.38)); mat(join("TIRAS_CUERPO",TI,"Santuario"),"tela_vieja",(.84,.75,.57)); mat(join("CAMPANAS_CUERPO",BE,"Santuario"),"bronce",(.58,.47,.27))
EST=[((0,-1.25,2.75),(1,-.12,.52),"HOMBRO"),((0,1.55,2.75),(-1,.10,.38),"COSTADO"),((0,-1.95,2.75),(.12,-.10,1),"NUCA")]
def costra(name,c,n_,Ra,seed,off=.17,cel=.115,alto=.07,res=(300,124)):
    """placas agrietadas (Voronoi) que se hunden en el pelo por el borde"""
    r_=np.random.default_rng(seed); n_=Vector(n_).normalized(); u=n_.orthogonal().normalized(); w=n_.cross(u); nt,nr=res; m=int((2.4*Ra/cel)**2); s_=r_.uniform(-1.2*Ra,1.2*Ra,(m,2)); hs=r_.uniform(.35,1.25,m); T,Rr=np.meshgrid(np.linspace(0,2*math.pi,nt,endpoint=False),np.linspace(0,1,nr)); lim=np.array([Ra*(.72+.55*noise.noise(Vector((math.cos(t)*1.5,math.sin(t)*1.5,seed)))+.22*noise.noise(Vector((math.cos(t)*5,math.sin(t)*5,seed+3)))) for t in T[0]]); rr=Rr*lim[None]; X=rr*np.cos(T);Y=rr*np.sin(T)
    wx=X+.03*np.sin(Y*23+seed); wy=Y+.03*np.sin(X*21+seed*2); D=np.sqrt((wx[...,None]-s_[:,0])**2+(wy[...,None]-s_[:,1])**2); idx=np.argsort(D,-1)[...,:2]; d1=np.take_along_axis(D,idx[...,:1],-1)[...,0]; d2=np.take_along_axis(D,idx[...,1:],-1)[...,0]; e=d2-d1; pl=ss(.002,.017,e); H=pl*alto*hs[idx[...,0]]*(1+.6*(1-Rr))
    P=np.array(c)[None,None]+X[...,None]*np.array(u)+Y[...,None]*np.array(w); P=P.reshape(-1,3)
    for _ in range(5): s=sdf(P); P=P-nrm(P)*(s-0.0)[:,None]*.9
    N=nrm(P); edge=ss(1.0,.80,Rr).ravel(); P=P+N*((off-.16)+.16*edge+(H.ravel())*(.25+.75*edge))[:,None]
    o=grid(name,[[Vector(q) for q in r] for r in P.reshape(nr,nt,3)],closeu=True,c="Maldicion"); attr(o.data,"grieta",(1-ss(.0025,.0125,e)).ravel()*ss(.95,.45,Rr).ravel()); attr(o.data,"calor",ss(.42,.05,Rr).ravel()); attr(o.data,"tono",hs[idx[...,0]].ravel()*.45); return o
def maldicion():
    ESq=[];HI_=[];CU=[];PA=[];CR=[]
    for q,(c,d,nm) in enumerate(EST):
        p=sup(c,d); n_=nv(p); CR.append(costra("co%d~"%q,p,n_,(.92,.95,.80)[q],q*7+3)); ax=(n_*.86+Vector(((.10,-.30,.25),(-.12,.28,.35),(.18,.22,.1))[q])).normalized(); L=(1.35,1.45,1.25)[q]; b_=p-ax*.35; u=ax.orthogonal().normalized(); w=ax.cross(u); rows=[]
        for i in range(34): # estaca de ocho caras con muescas en espiral
            k=i/33; r=.150-.030*k+.006*noise.noise(Vector((i*.6,q,1))); r*=(.80 if i in(9,10,24,25) else 1); r=r if i<32 else r*(.9-.25*(i-32)); rows.append([b_+ax*((L+.35)*k)+(u*math.cos(a)+w*math.sin(a))*r*(1+.05*noise.noise(Vector((j*.8,i*.3,q)))-(.09 if (j*2+i)%16<2 and 10<i<24 else 0)) for j,a in enumerate([2*math.pi*j/24 for j in range(24)])])
        rows.append([sum(rows[-1],Vector())/24]*24); e=grid("es%d~"%q,rows,closeu=True,c="Maldicion"); attr(e.data,"calor",np.clip(1-(np.repeat(np.linspace(0,1,35),24)-.12)/.22,0,1)); attr(e.data,"talla",[float(((j*2+i)%16<3) and 11<i<24) for i in range(35) for j in range(24)]); ESq.append(e)
        for k in(.36,.93): 
            ce=b_+ax*((L+.35)*k); r=.150-.030*k; HI_.append(grid("hi%d%d~"%(q,int(k*100)),[[ce+ax*z+(u*math.cos(a)+w*math.sin(a))*(r+dr) for a in [2*math.pi*j/28 for j in range(28)]] for z,dr in((-.055,0),(-.05,.022),(0,.028),(.05,.022),(.055,0))],closeu=True,c="Maldicion"))
            for j in range(6): a=2*math.pi*j/6; cc=ce+(u*math.cos(a)+w*math.sin(a))*(r+.030); dd=(cc-ce).normalized(); e1=dd.orthogonal().normalized(); e2=dd.cross(e1); HI_.append(grid("rm%d%d%d~"%(q,int(k*100),j),[[cc+dd*(.018*math.cos(t))+(e1*math.cos(b)+e2*math.sin(b))*(.020*math.sin(t)) for b in [2*math.pi*v/8 for v in range(8)]] for t in(0,.6,1.1,1.57)],closeu=True,c="Maldicion"))
        ce=b_+ax*((L+.35)*.74); CU.append(rope("ce%d~"%q,[ce+ax*(-.07+.14*i/120)+(u*math.cos(i*.21)+w*math.sin(i*.21))*.158 for i in range(121)],.026,30,3,c="Maldicion"))
        for j in range(3): a=j*2.1+.4; PA.append(tira("se%d%d~"%(q,j),ce+(u*math.cos(a)+w*math.sin(a))*.17,(.62,.48,.55)[j],.13,q*3+j,c="Maldicion",side=(math.cos(j+q),math.sin(j+q),0)))
        for j in range(17): # esquirlas alrededor de la herida
            a=2*math.pi*j/17+rc_.normal(0,.12); rr=rc_.uniform(.20,.46); bb=Vector(p)+(n_.orthogonal().normalized()*math.cos(a)+n_.cross(n_.orthogonal().normalized())*math.sin(a))*rr; bb=bb-nv(bb)*float(sdf(np.array(bb)[None])[0])+nv(bb)*.12; dr=(nv(bb)*.8+(bb-Vector(p)).normalized()*rc_.uniform(.35,.9)).normalized(); h=rc_.uniform(.16,.44)*(1.25-rr); r=h*rc_.uniform(.16,.24); e1=dr.orthogonal().normalized(); e2=dr.cross(e1); s_=flat(grid("eq%d_%d~"%(q,j),[[bb+dr*(h*k-.05)+(e1*math.cos(b)+e2*math.sin(b))*r*f*(1+.2*noise.noise(Vector((b,k,j)))) for b in [2*math.pi*v/5+j for v in range(5)]] for k,f in((0,1),(.45,.82),(.8,.45),(1,.02))],closeu=True,c="Maldicion")); attr(s_.data,"calor",np.repeat([.9,.35,0,0],5)); attr(s_.data,"grieta",np.repeat([.8,0,0,0],5)); attr(s_.data,"tono",np.full(20,rc_.random()*.5)); CR.append(s_)
    # la maldición le sube por la cara, en el lado del cuerno roto
    fp=Vector(HF((-.40,-3.02,3.02))); CR.append(costra("cf~",fp,nv(fp),.46,41,off=.075,cel=.075,alto=.04,res=(210,80))); fp=Vector(HF((-.33,-3.36,2.50))); CR.append(costra("cg~",fp,nv(fp),.27,52,off=.050,cel=.06,alto=.03,res=(150,56)))
    for q,(c,d,r_) in enumerate((((0,-1.2,2.4),(1,-.55,-.15),.42),((0,1.9,2.4),(-1,.5,-.2),.44),((0,-1.5,2.9),(-1,-.2,.5),.46))): p=sup(c,d); CR.append(costra("ch%d~"%q,p,nv(p),r_,60+q,off=.15,cel=.09,alto=.05,res=(200,78)))
    join("COSTRA",CR,"Maldicion"); join("ESTACAS",ESq,"Maldicion"); mat(join("HIERROS",HI_,"Maldicion"),"hierro",(.25,.24,.26)); mat(join("SOGAS_ESTACA",CU,"Maldicion"),"soga",(.7,.57,.38)); mat(join("SELLOS",PA,"Maldicion"),"tela_vieja",(.84,.75,.57))
def verde():
    a,h=masas(); x=np.abs(a[:,0]); y,z=a[:,1],a[:,2]; N=nrm(a.astype(np.float32)); ns=np.array([noise.noise(Vector((float(q[0])*1.3+4,float(q[1])*1.3,float(q[2])*1.3))) for q in a]); silla=(y>-.62)&(y<1.5)&(z>2.6)
    near_st=np.zeros(len(a),bool)
    for c,d,_ in EST: near_st|=((a-np.array(sup(c,d)))**2).sum(1)<.75**2
    m=(N[:,2]>.18)&(z>2.7)&(ns>.02)&(y>-2.35)&~near_st&~silla
    # musgo: bultos por encima del pelo
    b=bpy.data.objects["BUEY"].data; bm=bmesh.new(); bm.from_mesh(b); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not m[v.index]],context="VERTS"); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context="VERTS"); me=bpy.data.meshes.new("MUSGO"); bm.to_mesh(me); bm.free(); vk.kill("MUSGO"); o=bpy.data.objects.new("MUSGO",me); vk.put(o,"Verde"); A=cos(me); n2=nrm(A.astype(np.float32)); bd=boundary(me); D=np.zeros(len(A)); e=edges(me); K=np.where(bd,0.0,1.0)[:,None]; K=smooth(K,e,22,~bd); k=np.clip(K[:,0]*1.25,0,1)
    bu=np.array([abs(noise.noise(Vector((float(q[0])*7,float(q[1])*7,float(q[2])*7))))+.5*abs(noise.noise(Vector((float(q[0])*17,float(q[1])*17,float(q[2])*17)))) for q in A]); setcos(me,A+n2*((-.04+.17*k**.6+.13*bu*k))[:,None]); shade(o); attr(me,"tono",np.clip(bu*1.3,0,1)); me.attributes.remove(me.attributes["cana"]) if me.attributes.get("cana") else None
    # hierba, flores cerradas y hongos
    nn=(m)&(ns>.06); i=siembra(a,np.full(len(a),.060),nn); f=N[i]+rc_.normal(0,.35,(len(i),3)); g=mechones("HIERBA",a[i]+N[i]*.10,rg.uniform(.16,.42,len(i)),rg.uniform(.009,.016,len(i)),f+np.array([0,.4,.3]),n=7,off=.14,lift=2.4,grav=.45,curl=.12,th=.25,c="Verde")
    i=siembra(a,np.full(len(a),.34),nn&(ns>.10)); FL=[];TA=[]
    for q,j in enumerate(i):
        p=Vector(a[j])+Vector(N[j])*.13; u=(Vector(N[j])*.6+Vector((rc_.normal(0,.25),rc_.normal(0,.25),1))).normalized(); L=rc_.uniform(.16,.32); t=p+u*L; TA.append(rope("ta%d~"%q,[p,p+u*L*.5+Vector((.01,0,0)),t],.008,.5,1,c="Verde",sides=4)); e1=u.orthogonal().normalized(); e2=u.cross(e1)
        for w in range(5):
            b_=2*math.pi*w/5; d=e1*math.cos(b_)+e2*math.sin(b_); s_=u.cross(d); r=.060; FL.append(grid("fl%d%d~"%(q,w),[[t+(d*math.sin(k*.95)*.55+u*(k*.95))*r*1.15+s_*(r*.42*math.sin(math.pi*min(k*.85+.12,1))*v) for v in(-1,0,1)] for k in np.linspace(0,1,5)],c="Verde"))
    mat(join("FLORES",FL,"Verde"),"flor",(.93,.88,.80)); mat(join("TALLOS",TA,"Verde"),"hierba",(.35,.5,.25))
    i=siembra(a,np.full(len(a),.5),(ns>.0)&(N[:,2]>.0)&(z>2.3)&~near_st&(y>1.45)); HO=[]
    for q,j in enumerate(i[:7]):
        for w in range(3):
            n_=Vector(N[j]); p=Vector(a[j])+n_*.12+Vector(rc_.normal(0,.09,3)); r=rc_.uniform(.06,.13); u=(n_*.7+Vector((0,0,.7))).normalized(); e1=u.orthogonal().normalized(); e2=u.cross(e1); HO.append(grid("ho%d%d~"%(q,w),[[p+u*(h_*r*2.0)+(e1*math.cos(b_)+e2*math.sin(b_))*r*f for b_ in [2*math.pi*v/16 for v in range(16)]] for h_,f in((0,.25),(.55,.20),(.60,.95),(.68,1.0),(.86,.80),(1.0,.40),(1.03,.02))],closeu=True,c="Verde"))
    mat(join("HONGOS",HO,"Verde"),"hongo",(.72,.55,.38)); 
    # enredaderas que caen por los costados
    VI=[];HJ=[]
    for q,(yy,s,L) in enumerate(((-1.55,1,1.7),(-.75,-1,2.0),(1.75,1,1.6),(2.0,-1,1.0),(-1.75,-1,1.3))):
        p=np.array(sup((0,yy,2.75),(s*.45,0,1))); P=[]
        for i_ in range(46): n_=nrm(p[None])[0]; d=np.array([s*.2,.10*math.sin(i_*.35+q),-1]); d-=n_*(d@n_); d/=np.linalg.norm(d); p=p+d*L/46; p=p-nrm(p[None])[0]*float(sdf(p[None])[0]); P.append(Vector(p+nrm(p[None])[0]*.20))
        VI.append(rope("vi%d~"%q,P,.014,8,2,c="Verde",sides=5))
        for i_ in range(3,46,2):
            n_=nv(P[i_]); d=(Vector((0,math.sin(i_*2.4),-.55))+n_*.35).normalized(); s_=d.cross(n_).normalized(); r=rc_.uniform(.055,.095); HJ.append(grid("hj%d_%d~"%(q,i_),[[P[i_]+n_*(.02-.02*abs(v))+d*(k*r*1.7)+s_*(v*r*.62*math.sin(math.pi*min(k*.80+.16,1))**.8) for v in(-1,-.5,0,.5,1)] for k in np.linspace(0,1,6)],c="Verde"))
    mat(join("ENREDADERA",VI,"Verde"),"tallo",(.30,.30,.18)); mat(join("HOJAS",HJ,"Verde"),"hoja",(.33,.48,.24)); return len(FL)//5
def brillo(name,at,colr,power=1.0,calor=True):
    """hace que un atributo emita luz propia sobre el material pintado"""
    m=bpy.data.materials[name]; T=m.node_tree; N=T.nodes.new; K=T.links.new; em=T.nodes["TOON"]; src=em.inputs[0].links[0].from_socket; a=N("ShaderNodeAttribute"); a.attribute_name=at; x=N("ShaderNodeMix"); x.data_type="RGBA"; r=N("ShaderNodeMix"); r.data_type="RGBA"; r.inputs[6].default_value=(*colr[0],1); r.inputs[7].default_value=(*colr[1],1); c=N("ShaderNodeAttribute"); c.attribute_name="calor"; K(c.outputs["Fac"],r.inputs[0]); K(a.outputs["Fac"],x.inputs[0]); K(src,x.inputs[6]); K(r.outputs[2],x.inputs[7]); K(x.outputs[2],em.inputs[0])
def pintura2():
    S=dict(shade=(.57,.52,.66),deep=(.34,.29,.44),aodist=.16,scale=5)
    pintar("madera",(.50,.40,.32),var=.30,streak=(1,1,1),brush=.14,mascaras=(("tono",(.27,.22,.22)),),**S); pintar("teja",(.42,.36,.33),var=.26,brush=.14,mascaras=(("tono",(.30,.36,.24)),),**S)
    pintar("manta",(.56,.20,.17),var=.22,brush=.14,trim=(.085,(.80,.58,.28)),motif=(.19,.030,19,(.90,.74,.44)),esc=6.5,**S); pintar("tela_roja",(.72,.24,.18),var=.16,**S); pintar("piedra",(.52,.52,.50),var=.2,**S); pintar("hueco",(.07,.05,.07),var=.1,**S)
    pintar("costra",(.115,.085,.105),var=.30,brush=.16,mascaras=(("tono",(.20,.15,.18)),),spec=.25,**dict(S,scale=7)); brillo("costra","grieta",((.26,.004,.010),(.86,.075,.025))); pintar("estaca",(.34,.25,.21),var=.30,mascaras=(("talla",(.50,.09,.08)),),**S); brillo("estaca","calor",((.10,.02,.02),(.42,.015,.015))); pintar("hierro",(.24,.23,.26),var=.24,spec=.6,**S)
    G=dict(shade=(.50,.58,.62),deep=(.26,.33,.40),aodist=.12,scale=8); pintar("musgo",(.31,.37,.22),var=.26,brush=.2,mascaras=(("tono",(.45,.50,.28)),),**G); pintar("hierba",(.35,.44,.25),var=.16,mascaras=(("punta",(.60,.64,.36)),),**G); pintar("hoja",(.30,.40,.24),var=.2,**G); pintar("tallo",(.33,.32,.19),var=.2,**G); pintar("flor",(.95,.91,.84),var=.06,**S); pintar("hongo",(.76,.56,.38),var=.16,**S)
    for o,m in(("MADERA","madera"),("TABLILLAS","madera"),("TABLERO","madera"),("TEJADO","teja"),("MANTA","manta"),("ML0","tela_roja"),("ML1","tela_roja"),("ML2","tela_roja"),("PIEDRA","piedra"),("HUECO","hueco"),("COSTRA","costra"),("ESTACAS","estaca"),("MUSGO","musgo"),("HIERBA","hierba"),("TALLOS","hierba"),("HOJAS","hoja"),("ENREDADERA","tallo"),("FLORES","flor"),("HONGOS","hongo")): setm(bpy.data.objects[o],m)
def lineas2():
    T={"SOGAS_CUERPO":.006,"SOGAS_SANT":.004,"HIERBA":.0025,"MUSGO":.007,"FLORES":.003,"TALLOS":.002,"FLECOS":.003,"HOJAS":.004,"COSTRA":.007,"ESTACAS":.009,"MANTA":.009}
    SO={"MANTA":.02,"HOJAS":.003,"FLORES":.003,"ML0":.008,"ML1":.008,"ML2":.008,"TIRAS_SANT":.005,"TIRAS_CUERPO":.005,"SELLOS":.005}
    for cn in("Santuario","Maldicion","Verde"):
        for o in bpy.data.collections[cn].objects:
            if o.type=="MESH" and o.name not in("HUECO",): contorno(o,T.get(o.name,.0055),SO.get(o.name,0))
