# Iconos y retratos: fotos hechas dentro del juego (fotos/*.jpg), recortadas en papel y cerradas con un trazo de pincel.
import sys, os, glob, re, numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from scipy.ndimage import gaussian_filter as gf
from pincel import Hoja, ruido, rng
D='../web/public/hud/'; O=eval(re.search(r'ORDEN = (\[.*\])',open('../web/src/iconos.js').read()).group(1)); T=192; C=7
def aro(n,sem,ancho,seco=.55,col='#17120f'):
    h=Hoja(n,n,n/100); h.n=sem*13; r=rng(sem); a0=r.uniform(-2.6,-1.2); P=[(50+(44.2+.7*np.sin(3*a+sem))*np.cos(a),50+(44.2+.7*np.cos(2*a+sem))*np.sin(a)) for a in a0+np.linspace(0,6.05,60)]; h.trazo(P,[ancho*.55,ancho*1.15,ancho,ancho*.8,ancho*.35],col,seco); return Image.fromarray(h.png(),'RGBA')
E={'fuego_tormenta':(.52,.42,2.5),'aire_c_desenvaine':(.30,.45,1.55),'tierra_c_ascenso':(.5,.66,1.45),'aire_viento':(.30,.52,1.35),'aire_desenvaine':(.52,.5,1.3),'aire_c_viento':(.36,.40,1.3),'aire_c_ascenso':(.5,.42,1.15),'fuego_viento':(.70,.45,1.45),'agua_viento':(.70,.42,1.5),'agua_tormenta':(.66,.52,1.15),'agua_palma':(.6,.5,1.15),'aire_palma':(.66,.5,1.3),'fuego_palma':(.6,.5,1.1),'agua_bloquea':(.45,.5,1.0),'tierra_viento':(.62,.55,1.3),'tierra_desenvaine':(.5,.5,1.15),'aire_tormenta':(.5,.42,1.15),'fuego_c_ascenso':(.55,.5,1.12)}
def disco(f,n,sem,ancho=6.4,sat=1.16):
    cx,cy,zoom=E.get(os.path.basename(f)[:-4],(.5,.5,1.0))
    im=Image.open(f).convert('RGB'); w=im.width; L=w/zoom; x=min(max(cx*w-L/2,0),w-L); y=min(max(cy*w-L/2,0),w-L); im=im.crop((int(x),int(y),int(x+L),int(y+L))).resize((n,n),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,90,2)); im=ImageEnhance.Color(im).enhance(sat); a=np.asarray(im)/255.; g=ruido(n,5,sem)*.5+ruido(n,22,sem+5)*.5; a=a*(.93+.10*g)[...,None]; y,x=np.mgrid[0:n,0:n]/(n/100.)-50; q=np.hypot(x,y); a*=(1-.30*np.clip((q-26)/22,0,1)**2)[...,None]
    m=np.clip((45.6+1.4*(ruido(n,9,sem+2)-.5)-q)*n/100,0,1); o=Image.fromarray((np.dstack([np.clip(a,0,1),m])*255).astype('u1'),'RGBA'); o.alpha_composite(aro(n,sem,ancho)); return o
if __name__=='__main__':
    A=Image.new('RGBA',(C*T,-(-len(O)//C)*T))
    for i,n in enumerate(O): A.paste(disco(f'fotos/{n}.jpg',T-4,i+3),(i%C*T+2,i//C*T+2))
    A.save(D+'iconos.webp',quality=90,method=6,alpha_quality=95)
    J=['buey','grulla','armino','ciempies']; n=300; R=Image.new('RGBA',(n*len(J),n))
    for i,j in enumerate(J):
        if os.path.exists(f'fotos/J_{j}.jpg'): R.paste(disco(f'fotos/J_{j}.jpg',n,i+40,4.2,1.1),(i*n,0))
    R.save(D+'retratos.webp',quality=91,method=6,alpha_quality=95)
