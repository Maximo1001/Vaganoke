
from ropa import *
from mathutils import noise
from mathutils.bvhtree import BVHTree
R=math.radians
def bvh(*names):
    v=[];f=[]
    for n in names:
        me=bpy.data.objects[n].data; k=len(v); v+=[tuple(c.co) for c in me.vertices]; f+=[tuple(i+k for i in p.vertices) for p in me.polygons]
    return BVHTree.FromPolygons(v,f)
def out(tree,c,d,far=0.6,miss=0.05):
    c=Vector(c); d=Vector(d).normalized(); h=tree.ray_cast(c+d*far,-d,far)
    return (h[0]-c).length if h[0] else miss
def catmull(P,n):
    P=[Vector(p) for p in P]; Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; o=[]; m=len(P)-1
    for i in range(n):
        t=i/(n-1)*m; k=min(int(t),m-1); u=t-k; a,b,c,d=Q[k:k+4]
        o.append(0.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return o
def grid(name,rows,closeu=False,closev=False,c="Ropa"):
    nv=len(rows);nu=len(rows[0]); v=[p for r in rows for p in r]; f=[]
    for j in range(nv if closev else nv-1):
        for i in range(nu if closeu else nu-1):
            a=j*nu+i;b=j*nu+(i+1)%nu;k=(j+1)%nv; f.append((a,b,k*nu+(i+1)%nu,k*nu+i))
    return mesh(name,v,f,c)
def ribbon(name,path,normals,width,th,c="Ropa",prof=None,waves=0.0):
    """cinta con grosor: sección cerrada de 8 puntos"""
    rows=[]; n=len(path)
    prof=prof or [(-1,0),(-1,0.7),(-0.8,1),(0,1.08),(0.8,1),(1,0.7),(1,0),(0,-0.1)]
    for i,p in enumerate(path):
        t=(path[min(i+1,n-1)]-path[max(i-1,0)]).normalized(); N=Vector(normals[i]); N=(N-t*N.dot(t)).normalized(); B=t.cross(N)
        W=(width(i/(n-1)) if callable(width) else width)/2; o=waves*math.sin(i*0.9)
        rows.append([p+B*(a*W)+N*(b*th+o) for a,b in prof])
    o=grid(name,rows,closeu=True,c=c); bm=bmesh.new(); bm.from_mesh(o.data); 
    bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); shade(o); return o
def rope(name,path,r,turns,strands=3,c="Ropa",closed=False,sides=7):
    n=len(path); v=[];f=[]
    N=None; fr=[]
    for i,p in enumerate(path):
        t=((path[(i+1)%n]-path[i-1]) if closed else (path[min(i+1,n-1)]-path[max(i-1,0)])).normalized()
        if N is None: N=t.orthogonal().normalized()
        N=(N-t*N.dot(t)).normalized(); fr.append((N.copy(),t.cross(N)))
    for s in range(strands):
        k0=len(v)
        for i,p in enumerate(path):
            N,B=fr[i]; a=2*math.pi*(s/strands+turns*i/(n if closed else n-1)); q=p+(N*math.cos(a)+B*math.sin(a))*r*0.52
            for j in range(sides):
                b=2*math.pi*j/sides; v.append(q+(N*math.cos(b)+B*math.sin(b))*r*0.55)
        for i in range(n if closed else n-1):
            for j in range(sides):
                m=(i+1)%n; f.append((k0+i*sides+j,k0+i*sides+(j+1)%sides,k0+m*sides+(j+1)%sides,k0+m*sides+j))
    return mesh(name,v,f,c)
def join(name,obs,c="Ropa"):
    vk.kill(name+"~"); 
    for o in bpy.context.selected_objects: o.select_set(False)
    old=bpy.data.objects.get(name)
    if old and old not in obs: bpy.data.objects.remove(old)
    with bpy.context.temp_override(active_object=obs[0],object=obs[0],selected_editable_objects=obs,selected_objects=obs): bpy.ops.object.join()
    obs[0].name=name; return obs[0]
def limb(pts,t):
    i=min(int(t),len(pts)-2); a,b=Vector(pts[i]),Vector(pts[i+1]); return a.lerp(b,t-i)
def wrap(name,tree,pts,t0,t1,turns,h,sx,th=0.0022,gap=0.002,fray=0.0015,seed=0,per=44):
    """venda en espiral que se solapa: borde alto metido, borde bajo por fuera"""
    n=int(turns*per); rows=[]
    for i in range(n+1):
        k=i/n; c=limb(pts,t0+(t1-t0)*k); ax=(limb(pts,min(t0+(t1-t0)*k+0.06,len(pts)-1))-limb(pts,max(t0+(t1-t0)*k-0.06,0))).normalized()
        c=Vector((c.x*sx,c.y,c.z)); ax=Vector((ax.x*sx,ax.y,ax.z))
        X=ax.cross(Vector((0,1,0))).normalized(); Y=ax.cross(X); a=2*math.pi*turns*k*sx+seed; d=X*math.cos(a)+Y*math.sin(a); row=[]
        wob=noise.noise(Vector((k*turns*1.7,seed,0)))
        for q,o in [(-0.5,0.0),(-0.5,0.8),(-0.3,1.0),(0,1.05),(0.35,1.5),(0.5,1.9),(0.5,1.0)]:
            p=c+ax*(q*h*(1+0.18*wob)+fray*noise.noise(Vector((i*0.7,q*3,seed)))*(abs(q)>0.45)); r=out(tree,p,d,0.12,0.045); row.append(p+d*(r+gap+th*o))
        rows.append(row)
    return grid(name,rows)
