"""Las piedras que levanta el guerrero: columnas, muros de lajas, peñascos, monolitos, lascas y cascotes. Se esculpen con volúmenes y se pintan por vértice."""
import bpy, os, math, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from skimage.measure import marching_cubes
RAIZ=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def rej(lo,hi,h):
    ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)]; return np.stack(np.meshgrid(*ax,indexing="ij"),-1).astype("f")
smax=lambda a,b,k:np.maximum(a,b)+np.maximum(k-np.abs(a-b),0)**2/(4*k); smin=lambda a,b,k:-smax(-a,-b,k)
def ruido(P,f,s):
    r=np.random.default_rng(s); G=r.random((24,24,24)); q=(P*f+r.random(3)*20)%23; return map_coordinates(G,q.reshape(-1,3).T,order=1,mode="wrap").reshape(P.shape[:-1])*2-1
def prisma(P,c,r,h0,h1,lados,rng,giro=(0,0,0),k=.035,achata=1.,tapa=.12):
    """columna poligonal irregular, con la cara de arriba inclinada; y es la altura"""
    q=P-np.array(c,"f"); a,b=math.radians(giro[0]),math.radians(giro[2]); y=q[...,1]; x=q[...,0]-y*math.tan(b); z=q[...,2]-y*math.tan(a); d=None; of=rng.random()*6.28
    for i in range(lados):
        t=of+(i+rng.uniform(-.28,.28))/lados*2*math.pi; e=(x*math.cos(t)+z*math.sin(t)/achata)*(1 if achata==1 else 1)-r*rng.uniform(.82,1.04)+(y-h0)*rng.uniform(.02,.07); d=e if d is None else smax(d,e,k)
    n=rng.uniform(-tapa,tapa,2); d=smax(d,y-h1+x*n[0]+z*n[1],k); d=smax(d,h0-y,k); return d
def convexo(P,c,r,n,rng,ap=1.,k=.05):
    q=(P-np.array(c,"f"))/np.array((1,ap,1),"f"); d=None; N=[]
    i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=math.pi*(1+5**.5)*i
    for a,b in zip(ph,th):
        v=np.array((math.sin(a)*math.cos(b),math.cos(a),math.sin(a)*math.sin(b)))+rng.normal(0,.22,3); v/=np.linalg.norm(v); e=q@v.astype("f")-r*rng.uniform(.80,1.03); d=e if d is None else smax(d,e,k)
    return d*min(1,ap)
def grietas(P,d,n,rng,w=.022,prof=.05,vert=False):
    for _ in range(n):
        v=rng.normal(0,1,3); v[1]*=.25 if vert else 2.; v/=np.linalg.norm(v); c=rng.uniform(-.6,.6); m=np.abs(P@v.astype("f")-c+.05*ruido(P,2.2,rng.integers(999)))/w; mas=np.clip(ruido(P,1.1,rng.integers(999))*3+.6,0,1); d=d+prof*np.exp(-m*m)*mas
    return d
def malla(nom,P,d,h,caras,cesped=None,tinte=(.315,.250,.180),rng=None,escala=(1,1,1),centro=(0,0,0),bandas=None):
    v,f,_,_=marching_cubes(d,0,spacing=(h,h,h)); v=v+P[0,0,0]
    me=bpy.data.meshes.new(nom); me.from_pydata(v.tolist(),[],f.tolist()); o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o
    m=o.modifiers.new("d","DECIMATE"); m.ratio=min(1,caras/len(f)); dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg).to_mesh(); V=np.empty(len(e.vertices)*3,"f"); e.vertices.foreach_get("co",V); V=V.reshape(-1,3); F=np.array([p.vertices[:] for p in e.polygons]); bpy.data.objects.remove(o)
    s=lambda G:map_coordinates(G,((V-P[0,0,0])/h).T,order=1,mode="nearest")
    g=np.stack(np.gradient(gaussian_filter(d,1.0),h),-1); N=np.stack([s(g[...,i]) for i in range(3)],1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-6
    cur=s(gaussian_filter(d,2.2))/(2.2*h)-s(d)/(2.2*h); cav=s(gaussian_filter(d,6))/(6*h)-s(d)/(6*h)
    y=V[:,1]; y0,y1=y.min(),y.max(); q=ruido(V,2.6,5)*.5+ruido(V,7.,6)*.5; es=np.sin(y*15+ruido(V,1.6,9)*3.2)
    C=np.array(tinte)*(1+.16*q[:,None]+.07*np.clip(es*2.5,-1,1)[:,None]); 
    if bandas is not None: C*=s(bandas)[:,None]
    C*=np.clip(1+1.35*np.clip(cav,-.42,.0),.42,1)[:,None]; C=C+(np.array((.64,.53,.38))-C)*(np.clip((cur-.055)*7,0,1)*.62*(ruido(V,5,3)*.5+.75))[:,None]; C=C+(np.array((.10,.075,.06))-C)*np.clip((-cur-.05)*8,0,.85)[:,None]
    b=np.clip(1-(y-y0)/(.16*(y1-y0))+q*.4,0,1); C=C+(np.array((.19,.125,.08))-C)*(b*.75)[:,None]
    if cesped is not None:
        t=np.clip((N[:,1]-.62)*5,0,1)*np.clip((y-cesped)*9+q*1.2,0,1); C=C+(np.array((.215,.36,.085))*(1+.35*q[:,None])-C)*t[:,None]; bb=np.clip((y-cesped+.02)*9+q,0,1)*(1-t)*np.clip(1-N[:,1]*1.4,0,1)*np.clip((y-(y1-.55))*4,0,1); C=C+(np.array((.21,.135,.08))-C)*(bb*.8)[:,None]
    V=(V-np.array(centro))*np.array(escala); N=N/np.array(escala); N/=np.linalg.norm(N,axis=1,keepdims=True)
    me=bpy.data.meshes.new(nom); B=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1); me.from_pydata(B(V).tolist(),[],F.tolist()); c=me.color_attributes.new("Col","FLOAT_COLOR","POINT"); c.data.foreach_set("color",np.c_[np.clip(C,0,1),np.ones(len(V))].astype("f").ravel()); me.color_attributes.active_color=c
    for p in me.polygons: p.use_smooth=True
    me.normals_split_custom_set_from_vertices(B(N).tolist()); o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o); mt=bpy.data.materials.get("m") or bpy.data.materials.new("m"); me.materials.append(mt); print(nom,len(F))
def columna(nom,s,H,h,caras,n=5,r0=.62,bajo=5):
    """haz de columnas de alturas parecidas, con lajas caídas al pie y césped arriba"""
    r=np.random.default_rng(s); P=rej((-1.3,-H/2-.1,-1.3),(1.3,H/2+.25,1.3),h); d=None; ban=np.ones(P.shape[:-1],"f"); L=[(0,0,r0,H/2)]+[(math.cos(a)*.50,math.sin(a)*.50,r.uniform(.36,.5),H/2-abs(r.uniform(0,.22))) for a in [i/n*6.28+r.uniform(-.3,.3) for i in range(n)]]
    for x,z,R,t in L:
        e=prisma(P,(x,0,z),R,-H/2,t,int(r.integers(5,7)),r,(r.uniform(-1.5,1.5),0,r.uniform(-1.5,1.5)),tapa=.10); 
        for yy in np.sort(r.uniform(-H/2,H/2,2)): e=e+.045*np.exp(-((P[...,1]-yy+.12*P[...,0]*r.uniform(-1,1))/.028)**2)
        if d is None: d=e
        else: ban=np.where(e<d,r.uniform(.72,1.22),ban); d=smin(d,e,.03)
    for i in range(bajo):
        a=i/bajo*6.28+r.uniform(-.4,.4); e=prisma(P,(math.cos(a)*.82,0,math.sin(a)*.82),r.uniform(.17,.30),-H/2,-H/2+r.uniform(.14,.42)*H,5,r,(math.sin(a)*-9,0,math.cos(a)*-9)); ban=np.where(e<d,r.uniform(.78,1.05),ban); d=smin(d,e,.03)
    d=grietas(P,d,4,r,vert=True)+.030*ruido(P,3.2,s)+.014*ruido(P,8,s+1); malla(nom,P,d,h,caras,cesped=H/2-.42,escala=(1,1/H,1),rng=r,bandas=gaussian_filter(ban,1))
def muro(nom,s,h=.042,caras=5200):
    """lajas hincadas, unas delante de otras; ancho 2, alto 1.3 y fondo .36 (se escala en el juego)"""
    r=np.random.default_rng(s); AX,AY=1.7,2.25; P=rej((-AX-.12,-AY/2-.05,-.5),(AX+.12,AY/2+.22,.5),h); d=None; ban=np.ones(P.shape[:-1],"f"); x=-AX+.30; i=0
    while x<AX-.1:
        w=r.uniform(.27,.44); alt=AY/2-.10*abs(x)**1.5-r.uniform(0,.30); q=P-np.array((x,0,r.uniform(-.07,.07)+(.05 if i%2 else -.05)),"f"); t=math.tan(math.radians(r.uniform(-6,6))); X=q[...,0]-(q[...,1]+AY/2)*t; f=r.uniform(.17,.25); e=smax(np.abs(X)-w-.03*(q[...,1]<0),np.abs(q[...,2]+X*r.uniform(-.12,.12))-f+(q[...,1]+AY/2)*.035,.05); e=smax(e,q[...,1]-alt+X*r.uniform(-.55,.55),.05); e=smax(e,X*r.choice((-1,1))*.7+q[...,1]*.7-alt*.7-w*.38,.04); e=smax(e,-AY/2-q[...,1],.03)
        if d is None: d=e
        else: ban=np.where(e<d,r.uniform(.68,1.22),ban); d=smin(d,e,.02)
        x+=w*1.45; i+=1
    for k in range(8): e=convexo(P,(r.uniform(-AX,AX),-AY/2+.08,r.choice((-1,1))*r.uniform(.22,.34)),r.uniform(.12,.24),9,r); ban=np.where(e<d,r.uniform(.75,1.),ban); d=smin(d,e,.02)
    d=grietas(P,d,6,r,vert=True)+.022*ruido(P,3.4,s)+.012*ruido(P,9,s+1); malla(nom,P,d,h,caras,cesped=AY/2-.62,escala=(1/AX,1/AY,1/.62),rng=r,bandas=gaussian_filter(ban,1))
def penasco(nom,s,h=.03,caras=3600,cesp=True,n=17,g=5):
    r=np.random.default_rng(s); P=rej((-.72,)*3,(.72,)*3,h); d=convexo(P,(0,0,0),.52,n,r,k=.035)
    for _ in range(3): v=r.normal(0,1,3); v/=np.linalg.norm(v); d=smin(d,convexo(P,v*.24,.30,11,r,k=.03),.02)
    d=grietas(P,d,g,r,w=.016,prof=.035)+.016*ruido(P,4.5,s)+.008*ruido(P,11,s+1); malla(nom,P,d,h,caras,cesped=.30 if cesp else None,rng=r)
def lasca(nom,s,h=.022,caras=520):
    r=np.random.default_rng(s); P=rej((-.42,-.06,-.42),(.42,1.06,.42),h); d=None
    for i in range(3):
        a=i*2.1+r.random(); c=(math.cos(a)*.10*(i>0),0,math.sin(a)*.10*(i>0)); R=(.23,.16,.13)[i]; H=(1.,.66,.44)[i]; q=P-np.array(c,"f"); y=q[...,1]; e=None; of=r.random()*6; tl=(r.uniform(-.10,.10),r.uniform(-.10,.10)); x=q[...,0]-y*tl[0]; z=q[...,2]-y*tl[1]
        for j in range(5): t=of+(j+r.uniform(-.25,.25))/5*6.28; u=x*math.cos(t)+z*math.sin(t)-R*r.uniform(.8,1.05)+y/H*R*(.45+.55*(y/H)); e=u if e is None else smax(e,u,.02)
        e=smax(e,y-H,.02); e=smax(e,-y,.02); d=e if d is None else smin(d,e,.012)
    d=d+.010*ruido(P,6,s); malla(nom,P,d,h,caras,rng=r)
def casco(nom,s): r=np.random.default_rng(s); P=rej((-1.2,)*3,(1.2,)*3,.09); d=convexo(P,(0,0,0),.92,11,r,k=.06); malla(nom,P,d,.09,170,rng=r)
def bloque(nom,s,dim,caras,h=.03,punta=0):
    """pieza de mano de piedra: caja tallada, algo más fina en la punta (hacia +y)"""
    r=np.random.default_rng(s); X,Y,Z=dim; P=rej((-X-.1,-.1,-Z-.1),(X+.1,Y+.1,Z+.1),h); u=np.clip(P[...,1]/Y,0,1); w=1-punta*u; d=smax(np.abs(P[...,0])-X*w,np.abs(P[...,2])-Z*w,.07); d=smax(d,np.abs(P[...,1]-Y/2)-Y/2,.07)
    for _ in range(7): v=r.normal(0,1,3); v/=np.linalg.norm(v); e=(P-np.array((0,Y/2,0),"f"))@v.astype("f")-np.abs(v)@np.array((X,Y/2,Z))*r.uniform(.80,.93); d=smax(d,e,.03)
    d=grietas(P,d,3,r,w=.018,prof=.04)+.018*ruido(P,4,s)+.009*ruido(P,10,s+1); malla(nom,P,d,h,caras,rng=r)
def disco(nom,s):
    r=np.random.default_rng(s); P=rej((-1.15,-.35,-1.15),(1.15,.35,1.15),.036); q=np.hypot(P[...,0],P[...,2]); a=np.arctan2(P[...,2],P[...,0]); d=smax(q-1-.05*np.sin(a*5+s)-.03*np.sin(a*11),np.abs(P[...,1])-.19-.05*np.exp(-((q-.86)/.09)**2),.05); d=d+.05*np.exp(-((q-.62)/.035)**2)+.04*np.exp(-((q-.26)/.03)**2); d=grietas(P,d,3,r,w=.02,prof=.05)+.016*ruido(P,4,s); malla(nom,P,d,.036,2600,rng=r)
def cristal(nom,s,n,caras,h=.022):
    """racimo de agujas de hielo: prismas de seis caras con punta tallada"""
    r=np.random.default_rng(s); P=rej((-.62,-.06,-.62),(.62,1.12,.62),h); d=None
    for i in range(n):
        a=i*2.4; k=0 if i==0 else r.uniform(.10,.26); c=(math.cos(a)*k,0,math.sin(a)*k); H=1.06 if i==0 else r.uniform(.42,.82); R=.17 if i==0 else r.uniform(.08,.13); tx,tz=(r.uniform(-.05,.05),r.uniform(-.05,.05)) if i==0 else (math.cos(a)*r.uniform(.15,.42),math.sin(a)*r.uniform(.15,.42)); q=P-np.array(c,"f"); y=q[...,1]; x=q[...,0]-y*tx; z=q[...,2]-y*tz; e=None; of=r.random()*6
        for j in range(6):
            t=of+j/6*6.283; u=x*math.cos(t)+z*math.sin(t); f=smax(u-R*r.uniform(.86,1.04)*(1.0-.15*y/H),(u*.94+(y-H)*.34)-r.uniform(-.02,.02),.004); e=f if e is None else smax(e,f,.004)
        e=smax(e,-y,.01); d=e if d is None else smin(d,e,.006)
    v,f,_,_=marching_cubes(d+.004*ruido(P,9,s),0,spacing=(h,h,h)); v=v+P[0,0,0]*0+np.array((-.62,-.06,-.62))
    me=bpy.data.meshes.new(nom); me.from_pydata(v.tolist(),[],f.tolist()); o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new("d","DECIMATE"); m.ratio=min(1,caras/len(f)); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V=np.array([q.co[:] for q in e.vertices],"f"); F=np.array([p.vertices[:] for p in e.polygons]); bpy.data.objects.remove(o)
    g=np.stack(np.gradient(d,h),-1); s_=lambda G:map_coordinates(G,((V-np.array((-.62,-.06,-.62)))/h).T,order=1,mode="nearest"); N=np.stack([s_(g[...,i]) for i in range(3)],1); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-6; cur=s_(gaussian_filter(d,2.4))/(2.4*h)-s_(d)/(2.4*h); y=np.clip(V[:,1],0,1)
    C=np.array((.035,.190,.330))+(np.array((.300,.640,.780))-np.array((.035,.190,.330)))*(y**1.1)[:,None]; C=C*(.86+.28*np.clip(np.sin(V[:,1]*21+ruido(V,5,3)*4)*1.5,-1,1)*.5+.0)[:,None]; C=C+(np.array((.86,.98,1.))-C)*(np.clip((cur-np.percentile(cur,72))/(np.percentile(cur,97)-np.percentile(cur,72)+1e-6),0,1)*.8)[:,None]; C=C*(1-np.clip(-cur*2.2,0,.5))[:,None]
    B=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1); me=bpy.data.meshes.new(nom); me.from_pydata(B(V).tolist(),[],F.tolist()); c=me.color_attributes.new("Col","FLOAT_COLOR","POINT"); c.data.foreach_set("color",np.c_[np.clip(C,0,1),np.ones(len(V))].astype("f").ravel()); me.color_attributes.active_color=c
    for p in me.polygons: p.use_smooth=True
    me.normals_split_custom_set_from_vertices(B(N).tolist()); o=bpy.data.objects.new(nom,me); bpy.context.scene.collection.objects.link(o); me.materials.append(bpy.data.materials.get("m") or bpy.data.materials.new("m")); print(nom,len(F))
bpy.ops.wm.read_factory_settings(use_empty=True)
for i,s in enumerate((3,14,29)): columna(f"pilar{i}",s,3.2,.046,6200)
for i,s in enumerate((4,21)): muro(f"muro{i}",s)
for i,s in enumerate((5,23,61)): penasco(f"bola{i}",s)
for i,s in enumerate((77,41)): columna(f"monolito{i}",s,3.9,.052,7800,n=6,r0=.58,bajo=7)
for i,s in enumerate((2,9,15)): lasca(f"lasca{i}",s)
for i,s in enumerate((1,8,17)): casco(f"casco{i}",s)
bloque("palma0",31,(.78,1.35,.34),3600,h=.036); bloque("brazo0",32,(.62,1.5,.46),3200,h=.04,punta=-.12)
for i,d in enumerate(((.185,.62,.20),(.175,.50,.185),(.165,.44,.17))): bloque(f"dedo{i}",40+i,d,900,h=.026,punta=.10)
disco("disco0",7)
for i,(s,n,c) in enumerate(((5,7,1500),(16,5,1200),(27,1,420),(38,4,900))): cristal(f"hielo{i}",s,n,c)
f=RAIZ+"/export/rocas.glb"; bpy.ops.object.select_all(action="SELECT"); bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_format="GLB",export_vertex_color="ACTIVE",export_yup=True,export_materials="EXPORT")
