
import sys, importlib
def carga(*extra):
    m=None
    for n in ("vk","ropa","piezas","pers_a","pers_b","pers_c")+extra:
        m=importlib.reload(sys.modules[n]) if n in sys.modules else importlib.import_module(n)
    return m
