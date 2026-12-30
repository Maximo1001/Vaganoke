
import bpy, math, os
from mathutils import Vector
ROOT = r"E:\Proyectos\Juego Vaganoke"
def col(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c
def put(o, c):
    for k in list(o.users_collection): k.objects.unlink(o)
    col(c).objects.link(o); return o
def kill(prefix):
    for o in [o for o in bpy.data.objects if o.name.startswith(prefix)]: bpy.data.objects.remove(o)
def shot(name, az=0, el=4, dist=6, target=(0,0,0.95), lens=70, w=900, h=1200, samples=32):
    s = bpy.context.scene
    cam = bpy.data.objects.get("CAM") or bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM"))
    if cam.name not in col("Estudio").objects: put(cam, "Estudio")
    a, e = math.radians(az), math.radians(el); t = Vector(target)
    cam.location = t + dist*Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
    cam.rotation_euler = (t-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens = lens; s.camera = cam
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.eevee.taa_render_samples = samples
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = os.path.join(ROOT, "capturas", name+".png")
    bpy.ops.render.render(write_still=True)
    return s.render.filepath
def sheet(name, views, w=600, h=900, **k):
    import numpy as np
    out=[]
    for i,v in enumerate(views):
        kk=dict(k); kk.update(v); p=shot("_tmp%d"%i, w=w, h=h, **kk)
        im=bpy.data.images.load(p, check_existing=False); a=np.empty(w*h*4,dtype="f"); im.pixels.foreach_get(a); out.append(a.reshape(h,w,4)); bpy.data.images.remove(im); os.remove(p)
    a=np.concatenate(out,axis=1); im=bpy.data.images.new("_sheet",a.shape[1],h); im.pixels.foreach_set(a.ravel()); im.filepath_raw=os.path.join(ROOT,"capturas",name+".png"); im.file_format="PNG"; im.save(); bpy.data.images.remove(im)
    return "ok"

def job(name, fns, gap=0.05):
    import json, traceback, time
    p=os.path.join(ROOT,"blender","scripts","_job.json"); st={"name":name,"done":[],"state":"run"}; t0=time.time()
    def w(): json.dump(st,open(p,"w"))
    w(); it=list(fns)
    def tick():
        if not it: st["state"]="ok"; st["t"]=time.time()-t0; w(); return None
        f=it.pop(0)
        try: st["done"].append([f.__name__,round(time.time()-t0,1),str(f())]); w()
        except Exception: st["state"]="err"; st["err"]=traceback.format_exc()[-1500:]; w(); return None
        return gap
    bpy.app.timers.register(tick, first_interval=0.05)
