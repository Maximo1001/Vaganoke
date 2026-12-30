
import bpy, bmesh, math, numpy as np
from mathutils import Vector
import vk
ARM=[(0.155,0.0,1.375),(0.285,0.015,1.155),(0.385,-0.085,0.935)]
LEG=[(0.09,-0.02,0.855),(0.135,0.0,0.48),(0.17,0.06,0.107)]
def ss(a,b,v):
    t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
def near(p,pts):
    pts=np.array(pts,float); bd=np.full(len(p),9.0); bc=np.zeros_like(p); bt=np.zeros(len(p))
    for i in range(len(pts)-1):
        A,B=pts[i],pts[i+1]; d=B-A; t=np.clip(((p-A)@d)/(d@d),0,1); c=A+t[:,None]*d; q=np.linalg.norm(p-c,axis=1); m=q<bd; bd[m]=q[m]; bc[m]=c[m]; bt[m]=i+t[m]
    return bd,bc,bt
def cos(me):
    a=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",a); return a.reshape(-1,3)
def setcos(me,a): me.vertices.foreach_set("co",np.asarray(a).ravel()); me.update()
def edges(me):
    e=np.empty(len(me.edges)*2,dtype=np.int32); me.edges.foreach_get("vertices",e); return e.reshape(-1,2)
def smooth(a,e,n,mask=None,f=0.5):
    d=np.bincount(e.ravel(),minlength=len(a)).astype(float); d[d==0]=1
    for _ in range(n):
        s=np.zeros_like(a)
        for k in range(a.shape[1]): s[:,k]=np.bincount(e[:,0],a[e[:,1],k],len(a))+np.bincount(e[:,1],a[e[:,0],k],len(a))
        b=a+(s/d[:,None]-a)*f
        a=b if mask is None else np.where(mask[:,None],b,a)
    return a
def boundary(me):
    c=np.zeros(len(me.edges),int); l=np.empty(len(me.loops),dtype=np.int32); me.loops.foreach_get("edge_index",l); c=np.bincount(l,minlength=len(me.edges)); e=edges(me)[c==1]; b=np.zeros(len(me.vertices),bool); b[e.ravel()]=True; return b
def mesh(name,v,f,c="Ropa"):
    vk.kill(name); me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,x)) for x in v],[],f); me.validate(); me.update()
    o=bpy.data.objects.new(name,me); vk.put(o,c); shade(o); return o
def shade(o):
    o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); o.data.update()
def bodylvl(l):
    b=bpy.data.objects["CUERPO"]; m=b.modifiers[0]; k=m.levels; m.levels=l; dg=bpy.context.evaluated_depsgraph_get(); dg.update()
    me=bpy.data.meshes.new_from_object(b.evaluated_get(dg)); m.levels=k; return me
def region(name,l,keep,c="Ropa"):
    me=bodylvl(l); a=cos(me); m=keep(a); bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not m[v.index]],context="VERTS"); 
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context="VERTS")
    vk.kill(name); n=bpy.data.meshes.new(name); bm.to_mesh(n); bm.free(); bpy.data.meshes.remove(me); n.materials.clear()
    o=bpy.data.objects.new(name,n); vk.put(o,c); shade(o); return o
def collider(name="COL_cuerpo",thick=0.004):
    o=bpy.data.objects.get(name)
    if name=="COL_cuerpo" and not o:
        o=bpy.data.objects.new(name,bodylvl(1)); vk.put(o,"Colision"); o.hide_render=True
    if not any(m.type=="COLLISION" for m in o.modifiers): o.modifiers.new("Collision","COLLISION")
    o.collision.thickness_outer=thick; o.collision.thickness_inner=0.02; o.collision.cloth_friction=12; return o
def sim(o,pin,frames=45,shrink=0.0,quality=7,mass=0.25,bend=0.4,stiff=12,selfc=False,grav=1.0,cols=("COL_cuerpo",),dist=0.004,keepcol=False):
    s=bpy.context.scene
    for k in list(bpy.data.objects):
        for m in [m for m in k.modifiers if m.type=="COLLISION"]:
            if k.name not in cols: k.modifiers.remove(m)
    for n in cols: collider(n)
    g=o.vertex_groups.get("pin") or o.vertex_groups.new(name="pin")
    for i,w in enumerate(pin): 
        if w>0.001: g.add([i],float(w),"REPLACE")
    m=o.modifiers.new("Cloth","CLOTH"); c=m.settings; c.quality=quality; c.mass=mass; c.vertex_group_mass="pin"; c.tension_stiffness=stiff; c.compression_stiffness=stiff; c.shear_stiffness=5; c.bending_stiffness=bend; c.shrink_min=shrink; c.effector_weights.gravity=grav; c.air_damping=2
    q=m.collision_settings; q.distance_min=dist; q.collision_quality=3; q.use_self_collision=selfc; q.self_distance_min=0.004
    s.frame_start=1; s.frame_end=frames; m.point_cache.frame_start=1; m.point_cache.frame_end=frames
    for f in range(1,frames+1): s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); a=cos(ev.data).copy(); o.modifiers.remove(m); setcos(o.data,a); s.frame_set(1); return o
def mat(o,name,rgb):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes.get("Principled BSDF"); 
    if b: b.inputs["Base Color"].default_value=(*[c**2.2 for c in rgb],1); b.inputs["Roughness"].default_value=0.9
    m.diffuse_color=(*rgb,1)
    o.data.materials.clear(); o.data.materials.append(m)
