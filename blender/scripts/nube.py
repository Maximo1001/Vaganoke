"""Hornea y exporta sin abrir la ventana de Blender (con el módulo bpy): python nube.py prota|jefe"""
import sys, os
os.environ.setdefault("VAGANOKE", os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, types
try: import openvdb
except ImportError: sys.modules['openvdb']=types.ModuleType('openvdb') # solo hace falta para volver a esculpir
R=os.environ["VAGANOKE"]; os.makedirs(R+"/export",exist_ok=True); q=sys.argv[1]
f=R+"/blender/"+{"prota":"protagonista_juego","jefe":"jefe_buey_juego"}[q]+".blend"; bpy.ops.wm.open_mainfile(filepath=f)
for i in bpy.data.images: # las texturas viajan con el repositorio
    t=R+"/blender/texturas/"+os.path.basename(i.filepath.replace("\\","/")) if i.filepath else ""
    if t and os.path.exists(t): i.filepath=t; i.reload()
if q=="prota":
    import prota_anim as m, prota_tierra as pt, prota_agua as pa, prota_fuego as pf; m.CLIPS+=pt.CLIPS_T+pa.CLIPS_A+pf.CLIPS_F; print(m.hornea(), m.exporta())
else:
    import carga; m=carga.carga("boss_a","boss_b","boss_c","boss_d","boss_e"); print(m.animar()); print(m.suelo()); print(m.exportar())
if "guarda" in sys.argv:
    for i in bpy.data.images:
        if i.filepath and os.path.exists(bpy.path.abspath(i.filepath)): i.filepath="//texturas/"+os.path.basename(i.filepath); i.pack()
    bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_mainfile(filepath=f,compress=True)
