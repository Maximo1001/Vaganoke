
from boss_c import *
import boss_b, os
JB=vk.ROOT+r"\\blender\\jefe_buey_juego.blend"
def ctx():
    w=bpy.context.window_manager.windows[0]; ar=next(a for a in w.screen.areas if a.type=="VIEW_3D"); return dict(window=w,area=ar,region=next(r for r in ar.regions if r.type=="WINDOW"))
def solo(o,*ex):
    for x in bpy.context.view_layer.objects: x.select_set(False)
    for x in(o,*ex): x.hide_set(False); x.select_set(True)
    bpy.context.view_layer.objects.active=o
CS=("Cuerpo","Cuernos","Santuario","Maldicion","Verde","Pelo")
def todos(cs=CS): return [o for c in cs for o in bpy.data.collections[c].objects if o.type=="MESH"]
def abrir(): bpy.ops.wm.save_as_mainfile(filepath=JB)
# ---- pelo ligero: se vuelve a generar con menos secciones ----
P3=[(-1,0),(-.05,.95),(1,0)]; P4=[(-1,0),(-.35,.85),(.45,.70),(1,0)]
LOD={"PELO_CUERPO":(6,P4,1.0,1.10),"PELO_HEBRAS":(5,P3,.50,1.35),"PELO_FINO":(6,P3,.8,1.2),"CRIN":(7,P3,.8,1.15),"PELO_CARA":(4,P3,.45,1.5),"PELO_PATAS":(4,P3,.62,1.35),"PELO_CASCOS":(4,P3,.75,1.25),"FLEQUILLO":(8,P4,.85,1.1),"BARBA":(6,P3,.75,1.2),"MEJILLAS":(6,P3,.75,1.2),"HIERBA":(4,P3,.8,1.2)}
def pelo_ligero():
    _m,_p=boss_b.mechones,boss_b.PROF; r_=np.random.default_rng(3)
    def lod(name,p0,L,w,flow,n=13,**k):
        n2,pr,fr,wd=LOD[name]; i=np.nonzero(r_.random(len(p0))<fr)[0]; boss_b.PROF=pr; o=_m(name,p0[i],L[i],w[i]*wd,flow[i],n=n2,**k); o["n"]=n2; o["S"]=len(pr); return o
    try:
        boss_b.mechones=lod; r=boss_b.pelaje(); boss_b.PROF=P3
        # cola con menos secciones
        o=bpy.data.objects["PELO_COLA"]; a=cos(o.data).reshape(-1,13,8,3); c=(a[:,:,0]+a[:,:,6])/2; ix=[0,2,4,6,8,10,12]; w=np.linalg.norm(a[:,4,0]-a[:,4,6],axis=1)/2; N=(a[:,:,3]-c); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-6; o=boss_b.tubos("PELO_COLA",c[:,ix],N[:,ix],w*1.15); o["n"]=7; o["S"]=3
        for nm,n_,S in(("BIGOTES",9,8),("PELO_OREJAS",7,8)): bpy.data.objects[nm]["n"]=n_; bpy.data.objects[nm]["S"]=S
        return r
    finally: boss_b.mechones=_m; boss_b.PROF=_p
def nv3(P,s,seed=0):
    """ruido de valor vectorizado, 0..1"""
    q=P*s+seed*7.13; i=np.floor(q).astype(np.int64); f=q-i; f=f*f*(3-2*f); h=lambda x,y,z:(np.sin((x*127.1+y*311.7+z*74.7)%6283.0)*43758.5453)%1.0; r=0
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1): r=r+h(i[:,0]+dx,i[:,1]+dy,i[:,2]+dz)*np.abs(1-dx-f[:,0])*np.abs(1-dy-f[:,1])*np.abs(1-dz-f[:,2])
    return r
# nombre: (color, variación, máscaras, color liberado, máscaras liberadas)
PIEL=("cuero",)
COL={"cuero":((.20,.215,.25),.16,(("cana",(.17,.175,.21)),("morro",(.36,.30,.33)),("trufa",(.17,.14,.17)),("arruga",(.12,.09,.11)),("ojera",(.13,.10,.14))),(.80,.73,.61),(("cana",(.62,.54,.45)),("morro",(.80,.62,.54)),("trufa",(.42,.29,.28)),("arruga",(.52,.37,.34)),("ojera",(.52,.40,.34)))),
"pelo_buey":(PB,.14,(("punta",PT),("tono",(.20,.19,.215))),(.80,.72,.58),(("punta",(.98,.95,.86)),("tono",(.74,.62,.46)))),
"cuerno":((.24,.20,.20),.22,(("punta",(.86,.77,.60)),("surco",(.13,.10,.11))),None,()),"pezuna":((.16,.14,.17),.2,(("punta",(.36,.31,.30)),),(.34,.26,.23),(("punta",(.56,.46,.38)),)),
"soga":((.70,.57,.38),.16,(),None,()),"tela_vieja":((.84,.75,.57),.14,(),(.95,.89,.74),()),"bronce":((.60,.48,.27),.24,(),(.74,.58,.30),()),"madera":((.50,.40,.32),.30,(("tono",(.27,.22,.22)),),(.60,.47,.35),(("tono",(.40,.31,.25)),)),"teja":((.42,.36,.33),.26,(("tono",(.30,.36,.24)),),(.46,.40,.34),(("tono",(.38,.50,.26)),)),
"tela_roja":((.72,.24,.18),.16,(),(.86,.30,.20),()),"piedra":((.52,.52,.50),.2,(),None,()),"hueco":((.07,.05,.07),.1,(),None,()),"costra":((.115,.085,.105),.30,(("tono",(.20,.15,.18)),),None,()),"estaca":((.34,.25,.21),.30,(("talla",(.50,.09,.08)),),None,()),"hierro":((.24,.23,.26),.24,(),None,()),
"musgo":((.31,.37,.22),.26,(("tono",(.45,.50,.28)),),(.38,.52,.24),(("tono",(.60,.70,.32)),)),"hierba":((.35,.44,.25),.16,(("punta",(.60,.64,.36)),),(.42,.60,.27),(("punta",(.74,.82,.40)),)),"hoja":((.30,.40,.24),.2,(),(.40,.58,.26),()),"tallo":((.33,.32,.19),.2,(),None,()),"flor":((.95,.91,.84),.06,(),(1,.96,.90),()),"hongo":((.76,.56,.38),.16,(),None,())}
def ga(me,n):
    t=me.attributes.get(n)
    if not t or t.domain!="POINT" or t.data_type!="FLOAT": return None
    v=np.empty(len(me.vertices),dtype="f"); t.data.foreach_get("value",v); return v
lin=lambda c:np.maximum(np.asarray(c,float),0)**2.2
def colores():
    for o in todos():
        me=o.data; a=cos(me); m=next((x.name.split(".")[0] for x in me.materials if x and x.name!="tinta"),"cuero"); luz=np.zeros(len(a)); [o.modifiers.remove(x) for x in list(o.modifiers)]
        if m=="ojo":
            i,p=ga(me,"iris"),ga(me,"pupila"); f=lambda e0,e1,e2,pp:np.where(p[:,None]>.5,lin(pp),np.where(i[:,None]<.45,lin(e0)+(lin(e1)-lin(e0))*(np.clip(i,0,.45)/.45)[:,None],lin(e1)+(lin(e2)-lin(e1))*(np.clip((i-.45)/.5,0,1))[:,None])); A=f((.36,.06,.06),(.82,.22,.10),(1,.70,.32),(.18,.02,.03)); Bc=f((.12,.07,.06),(.30,.17,.10),(.62,.40,.20),(.04,.03,.03)); luz[:]=1
        elif m=="manta": A=Bc=np.ones((len(a),3))
        else:
            c,var,ms,cl,ml=COL[m]; k=1+var*(1.2*(nv3(a,1.3)-.5)+.9*(nv3(a*np.array([1,1,.4]),7,1)-.5)+.5*(nv3(a,26,2)-.5))
            def mk(c,ms):
                q=np.tile(lin(c),(len(a),1))
                for n,cc in ms:
                    v=ga(me,n)
                    if v is not None: q=q+(lin(cc)-q)*np.clip(v,0,1)[:,None]
                return q*k[:,None]
            A=mk(c,ms); Bc=mk(cl,ml) if cl else A.copy()
            g=ga(me,"grieta"); h=ga(me,"calor"); h=np.zeros(len(a)) if h is None else np.clip(h,0,1)
            if m=="costra" and g is not None: e=np.array([.26,.004,.010])+(np.array([.86,.075,.025])-np.array([.26,.004,.010]))*h[:,None]; g=np.clip(g,0,1); A=A+(e-A)*g[:,None]; luz=g
            if m=="estaca": e=np.array([.42,.015,.015]); A=A+(e-A)*(h*.9)[:,None]; luz=h*.8
        # sombra pintada en las raíces del pelo
        pu=ga(me,"punta")
        if m=="pelo_buey" and pu is not None: s=(.58+.42*ss(0,.45,pu))[:,None]; A=A*s; Bc=Bc*(.30+.70*s)
        for n in[x.name for x in me.color_attributes]: me.color_attributes.remove(me.color_attributes[n])
        c1=me.color_attributes.new("Col","FLOAT_COLOR","POINT"); c1.data.foreach_set("color",np.c_[np.clip(A,0,1),np.ones(len(a))].astype("f").ravel()); c2=me.color_attributes.new("_LIBRE","FLOAT_COLOR","POINT"); c2.data.foreach_set("color",np.c_[np.clip(Bc,0,1),luz].astype("f").ravel()); me.color_attributes.active_color=me.color_attributes["Col"]; o["mat"]=m
TOPE={"BUEY":20000,"COSTRA":25000,"HIERBA":6000,"CUERNOS":7000,"SOGAS_CUERPO":11000,"SOGAS_SANT":4500,"CUERDAS_CUERNO":5500,"SOGA_NARIZ":1200,"FLECOS":3000,"CAMPANAS_CUERPO":3200,"CAMPANAS_SANT":3800,"CAMPANAS_CUERNO":2000,"PEZUNAS":4000,"OREJAS":700,"PARPADOS":900,"OJOS":2400,"ARGOLLA":400,"COLA":500,"MUSGO":6000,"TALLOS":600,"HONGOS":2500,"ENREDADERA":1500,"HOJAS":4000,"ESTACAS":2400,"HIERROS":1800,"SOGAS_ESTACA":3500,"MANTA":5000,"TABLERO":1500,"PIEDRA":300,"PELO_OREJAS":3000,"BIGOTES":600,"SELLOS":900,"TIRAS_CUERPO":1600,"TIRAS_CUERNO":1200,"TIRAS_SANT":500}
def aligerar():
    # la costra se separa por estaca, para romperlas una a una
    c=bpy.data.objects["COSTRA"]
    for o in todos():
        me=o.data; n=sum(len(p.vertices)-2 for p in me.polygons); q=TOPE.get(o.name)
        if q and n>q:
            m=o.modifiers.new("D","DECIMATE"); m.ratio=q/n; m.use_collapse_triangulate=True; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); nm=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); o.modifiers.clear(); o.data=nm
            if "n" in o: del o["n"]
            if o.name not in("TABLERO",): shade(o)
    t={o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in todos()}; return sum(t.values()),sorted(t.items(),key=lambda k:-k[1])[:12]
def flores():
    """las flores se abren y brotan otras nuevas al liberarlo (forma 'florecer')"""
    o=bpy.data.objects["FLORES"]; a=cos(o.data); nf=len(a)//75; F=a.reshape(nf,5,5,3,3); C=F.mean(3); t=C[:,:,0].mean(1); tip=C[:,:,4].mean(1); u=tip-t; h=np.linalg.norm(u,axis=1,keepdims=True); u/=h
    def petal(t,u,d,r):
        k=np.linspace(0,1,5)[:,None,None]; v=np.array([-1,0,1.0])[None,:,None]; s=np.cross(u,d); return t+(d*np.sin(k*1.5)*1.15+u*(.42*k-.30*k*k))*r*1.5+s*(r*.62*np.sin(np.pi*np.minimum(k*.80+.12,1))*v)+u*(np.abs(v)*r*.10)
    op=np.empty_like(F)
    for i in range(nf):
        for j in range(5): d=C[i,j,4]-tip[i]; d-=u[i]*(d@u[i]); d/=np.linalg.norm(d)+1e-9; op[i,j]=petal(t[i],u[i],d,.078)
    # nuevas
    b=bpy.data.objects["BUEY"].data; A=cos(b); N=nrm(A.astype(np.float32)); m=(N[:,2]>.05)&(A[:,2]>2.2)&(A[:,1]>-2.4)&~((A[:,1]>-.5)&(A[:,1]<1.45)); r_=np.random.default_rng(5); i=r_.choice(np.nonzero(m)[0],110,replace=False); hr=[]
    for q in i:
        uu=N[q]*.7+np.array([r_.normal(0,.25),r_.normal(0,.25),.6]); uu/=np.linalg.norm(uu); tt=A[q]+N[q]*r_.uniform(.20,.30); e1=np.cross(uu,[.3,.9,.2]); e1/=np.linalg.norm(e1); e2=np.cross(uu,e1); r=r_.uniform(.060,.105); ph=r_.uniform(0,6)
        hr.append(np.stack([petal(tt,uu,e1*math.cos(ph+1.2566*j)+e2*math.sin(ph+1.2566*j),r) for j in range(5)]))
    H=np.array(hr); base0=np.broadcast_to(H.mean((1,2,3),keepdims=True),H.shape); B0=np.concatenate([F,base0]).reshape(-1,3); B1=np.concatenate([op,H]).reshape(-1,3); np_=len(B0)//15; f=[(p*15+i_*3+j,p*15+i_*3+j+1,p*15+(i_+1)*3+j+1,p*15+(i_+1)*3+j) for p in range(np_) for i_ in range(4) for j in range(2)]
    me=bpy.data.meshes.new("FLORES"); me.from_pydata(B0.tolist(),[],f); me.materials.append(bpy.data.materials["flor"]); o.data=me; shade(o); k=np.tile(np.repeat(np.linspace(0,1,5),3),np_)[:,None]; tint=np.repeat(np.arange(np_//5)%3,75)[:,None]; c=lin((.95,.90,.80))*(k)+lin((.93,.72,.42))*(1-k); c2=np.where(tint==0,lin((1,.95,.86)),np.where(tint==1,lin((.98,.74,.62)),lin((.99,.86,.46))))*k**.6+lin((.95,.66,.22))*(1-k**.6)
    for n,cc,al in(("Col",c,1.0),("_LIBRE",c2,.0)): x=me.color_attributes.new(n,"FLOAT_COLOR","POINT"); x.data.foreach_set("color",np.c_[cc,np.full(len(cc),al)].astype("f").ravel())
    me.color_attributes.active_color=me.color_attributes["Col"]; o["mat"]="flor"; o.shape_key_add(name="Basis"); s=o.shape_key_add(name="florecer"); s.value=0; s.data.foreach_set("co",B1.astype("f").ravel()); return nf,len(i)
def manta_tex():
    """la manta lleva su dibujo en textura"""
    W,H=2048,1024; v,u=np.meshgrid(np.linspace(-1,1,W),np.linspace(0,1,H)); arc=v*1.95; ds=np.minimum(u,1-u)*1.98; dv=(1-np.abs(v))*1.95; bd=np.minimum(ds,dv); ar=np.where(ds<dv,np.abs(arc),u*1.98); P=np.stack([arc,u*1.98,0*u],-1).reshape(-1,3); n=nv3(P,3,1).reshape(H,W); n2=nv3(P*np.array([1,3,1]),24,2).reshape(H,W)
    def col(red,och):
        c=np.tile(lin(red),(H,W,1))*(1+.5*(n-.5)+.35*(n2-.5))[...,None]; t=(bd+.012*(n2-.5)<.085); c=np.where(t[...,None],lin(och)*(1+.4*(n2-.5))[...,None],c); d=(np.abs(bd-.061)<.0055)&(np.sin(ar*95)>-.2); c=np.where(d[...,None],lin((.96,.90,.72)),c)
        for q,(o,th) in enumerate(((0,.0130),(.062,.0088),(.112,.0058))): wv=.032*np.sin(ar*19+q*.55); dd=np.abs(bd-(.19+o+wv)); tt=(np.sin(ar*9.5+q)+1.25)*th*.75; c=np.where((dd<tt)[...,None],lin((.90,.74,.44)),c)
        return np.clip(c,0,1)
    im=bpy.data.images.get("manta") or bpy.data.images.new("manta",W,H); c=col((.56,.20,.17),(.80,.58,.28))**(1/2.2); im.pixels.foreach_set(np.concatenate([c,np.ones((H,W,1))],-1).astype("f").ravel()); im.filepath_raw=vk.ROOT+r"\\export\\manta.png"; im.file_format="PNG"; im.save(); im.pack()
    o=bpy.data.objects["MANTA"]; me=o.data; nu,nv_=64,90; [me.uv_layers.remove(l) for l in list(me.uv_layers)]; L=me.uv_layers.new(name="UV"); li=np.empty(len(me.loops),dtype=np.int32); me.loops.foreach_get("vertex_index",li); uv=np.c_[np.tile(np.linspace(0,1,nv_),nu),np.repeat(np.linspace(0,1,nu),nv_)]; L.data.foreach_set("uv",uv[li].astype("f").ravel())
def uv_pelo():
    for o in todos():
        me=o.data; n,S=o.get("n"),o.get("S")
        if not n: continue
        N=len(me.vertices)//(n*S); x=np.tile(np.linspace(0,1,S),N*n); y=np.tile(np.repeat(np.linspace(0,1,n),S),N); [me.uv_layers.remove(l) for l in list(me.uv_layers)]; L=me.uv_layers.new(name="UV"); li=np.empty(len(me.loops),dtype=np.int32); me.loops.foreach_get("vertex_index",li); L.data.foreach_set("uv",np.c_[x,y][li].astype("f").ravel())
