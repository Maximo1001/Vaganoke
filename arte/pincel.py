# Pincel sumi-e: cerdas con tinta, manchas de acuarela y salpicaduras. Coordenadas 0..100 en cada estampa.
import skia, numpy as np
from scipy.ndimage import gaussian_filter as gf, map_coordinates
from skimage.draw import polygon
S = 384; K = S / 100
def rng(s): return np.random.default_rng(s)
def ruido(n, esc, s, w=None):
    r = rng(s); w = w or n; o = np.zeros((n, w))
    for k, a in ((1, 1), (2, .5), (4, .25), (8, .13)):
        g = r.random((int(n / esc * k) + 4, int(w / esc * k) + 4)); y, x = np.mgrid[0:n, 0:w] / esc * k; o += a * map_coordinates(g, [y, x], order=1, mode='wrap')
    return (o - o.min()) / (o.max() - o.min())
def curva(p, n=160, cerr=False, recto=False):
    p = np.array(p, float)
    if recto: l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, l[-1], n); return np.stack([np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])], 1)
    if len(p) == 2: t = np.linspace(0, 1, n)[:, None]; return p[0] * (1 - t) + p[1] * t
    q = np.vstack([p[-1], p, p[0], p[1]]) if cerr else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); m = len(q) - 3; o = []
    for u in np.linspace(0, m - 1e-6, n):
        i = int(u); t = u - i; a, b, c, d = q[i:i + 4]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)
def hexa(c): c = c.lstrip('#'); return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
class Hoja:
    def __init__(s, w=S, h=S, k=K): s.w, s.h, s.k = w, h, k; s.rgb = np.zeros((h, w, 3)); s.a = np.zeros((h, w)); s.n = 0
    def sem(s): s.n += 1; return s.n * 7919 + 13
    def capa(s, col, a, borra=False):
        a = np.clip(a, 0, 1)
        if borra: s.a *= 1 - a; return
        c = hexa(col) if isinstance(col, str) else col; na = a + s.a * (1 - a); s.rgb = np.where(na[..., None] > 1e-5, (c * a[..., None] + s.rgb * (s.a * (1 - a))[..., None]) / np.maximum(na, 1e-5)[..., None], s.rgb); s.a = na
    def tela(s, f):
        sf = skia.Surface(s.w, s.h); c = sf.getCanvas(); c.clear(0); c.scale(s.k, s.k); f(c); return np.array(sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[..., 3] / 255.
    # un trazo: w = ancho en cada tramo (lista), seco 0..1
    def trazo(s, p, w, col='#17120f', seco=.25, al=1, cerr=False, liso=False, borra=False, recto=False):
        r = rng(s.sem()); c = curva(p, 200, cerr, recto); d = np.gradient(c, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; nx = np.stack([-d[:, 1], d[:, 0]], 1); t = np.linspace(0, 1, 200)
        w = np.interp(t, np.linspace(0, 1, len(np.atleast_1d(w))), np.atleast_1d(w)) if np.ndim(w) else np.full(200, w); N = 1 if liso else int(max(9, min(70, w.max() * 3.4)))
        def f(cv):
            # cuerpo del trazo, un pelo más estrecho, y cerdas por encima
            q = skia.Path(); a = c + nx * (w * .43)[:, None]; b = (c - nx * (w * .43)[:, None])[::-1]; q.moveTo(*a[0]); [q.lineTo(*x) for x in a[1:]]; [q.lineTo(*x) for x in b]; q.close(); cv.drawPath(q, skia.Paint(AntiAlias=True, Color=0xff000000))
            if liso: return
            for i in range(N):
                o = (i + .5) / N * 2 - 1; ini = r.random() * .02 + .03 * o * o; fin = 1 - r.random() ** 2 * .10 * (1 + seco) - .04 * o * o; m = (t >= ini) & (t <= fin); z = c + nx * (w * .5 * o + np.sin(t * 9 + r.random() * 6) * .12)[:, None]; z = z[m]; 
                if len(z) < 2: continue
                q = skia.Path(); q.moveTo(*z[0]); [q.lineTo(*x) for x in z[1:]]; cv.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=float(w.max() / N * r.uniform(1., 2.)), StrokeCap=skia.Paint.kRound_Cap, Color=0xff000000))
        A = s.tela(f)
        if seco > 0 and not liso:
            def g(cv):
                for i in range(int(N * .9)):
                    o = r.uniform(-.95, .95); i0 = max(.12, 1 - r.random() ** .7 * (.35 + .75 * seco)); m = t >= i0; z = (c + nx * (w * .5 * o)[:, None])[m]
                    if len(z) < 2 or r.random() > .25 + seco: continue
                    q = skia.Path(); q.moveTo(*z[0]); [q.lineTo(*x) for x in z[1:]]; cv.drawPath(q, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=float(w.max() / N * r.uniform(.5, 1.7)), Color=0xff000000))
            A = A * (1 - s.tela(g) * .9)
        gr = ruido(s.h, 5, s.sem(), s.w); A = A * np.clip(1.25 - .35 * gr, 0, 1); s.capa(col, A * al, borra); return s
    def relleno(s, p, col, al=1, cerr=True, suave=False, borra=False):
        c = curva(p, 240, True) if suave else np.array(p, float)
        def f(cv): q = skia.Path(); q.moveTo(*c[0]); [q.lineTo(*x) for x in c[1:]]; q.close(); cv.drawPath(q, skia.Paint(AntiAlias=True, Color=0xff000000))
        s.capa(col, s.tela(f) * al, borra); return s
    # acuarela: borde irregular, pigmento que se acumula en el canto y granulado del papel
    def mancha(s, p, col, al=.85, suave=True, canto=.45, irr=1.6):
        c = curva(p, 240, True) if suave else np.array(p, float)
        def f(cv): q = skia.Path(); q.moveTo(*c[0]); [q.lineTo(*x) for x in c[1:]]; q.close(); cv.drawPath(q, skia.Paint(AntiAlias=True, Color=0xff000000))
        A = gf(s.tela(f), irr * s.k); n = ruido(s.h, 26, s.sem(), s.w) * .6 + ruido(s.h, 7, s.sem(), s.w) * .4; v = A + (n - .5) * .55; M = np.clip((v - .46) / .06, 0, 1); den = gf(M, 2.6 * s.k); ed = np.clip((1 - den) * 1.7, 0, 1) * M; ag = ruido(s.h, 34, s.sem(), s.w)
        s.capa(col, M * al * np.clip(.42 + .42 * ag + canto * ed, 0, 1)); return s
    def gotas(s, x, y, r, n, col='#17120f', t=(.5, 1.6), al=1):
        g = rng(s.sem())
        def f(cv):
            for _ in range(n): a = g.random() * 6.283; d = r * g.random() ** .5; cv.drawCircle(x + np.cos(a) * d, y + np.sin(a) * d, float(g.uniform(*t)), skia.Paint(AntiAlias=True, Color=0xff000000))
        s.capa(col, s.tela(f) * al); return s
    def disco(s, x, y, r, col, al=1, borra=False): return s.relleno([(x + r * np.cos(a), y + r * np.sin(a)) for a in np.linspace(0, 6.283, 60)], col, al, borra=borra)
    def png(s): return (np.clip(np.dstack([s.rgb, s.a]), 0, 1) * 255 + .5).astype('u1')
