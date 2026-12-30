# Piezas de la HUD: espada, soga sagrada, papeles, abanico, retratos y las tiras de aliento.
import sys, os, numpy as np
from PIL import Image, ImageFont, ImageDraw
from pincel import *; from fontTools.ttLib import TTFont
T='#17120f'; B='#fffaf0'
A1,A2,A3='#8fcac4','#4f9a98','#d9f1ec'; V1,V2,V3='#c79a5e','#8d6a45','#7f9a4a'; W1,W2,W3='#3f86a6','#1f4f78','#a9d8de'; H1='#8cc3dc'; R='#b5281b'
def esp(cx,cy,r0,r1,v,a0=0,n=40,ex=1,ey=1): return [(cx+(r0+(r1-r0)*t)*np.cos(a0+v*6.283*t)*ex, cy+(r0+(r1-r0)*t)*np.sin(a0+v*6.283*t)*ey) for t in np.linspace(0,1,n)]
def arc(cx,cy,r,a,b,n=24,ey=1): return [(cx+r*np.cos(np.radians(t)),cy+r*ey*np.sin(np.radians(t))) for t in np.linspace(a,b,n)]
D='../web/public/hud/'; os.makedirs(D,exist_ok=True)
f=TTFont('../web/public/letras/kanji.woff2'); f.flavor=None; f.save('/tmp/kanji.ttf')
def glifo(h,c,x,y,t,col,al=1):
    im=Image.new('L',(h.w,h.h)); ImageDraw.Draw(im).text((x*h.k,y*h.k),c,font=ImageFont.truetype('/tmp/kanji.ttf',int(t*h.k)),fill=255,anchor='mm'); h.capa(col,np.array(im)/255.*al)
def guarda(h,n,q=88): Image.fromarray(h.png(),'RGBA').save(D+n+'.webp',quality=q,method=6,alpha_quality=92)
P={}
def pz(g): P[g.__name__]=g; return g
def hoja(a,b,k): return Hoja(int(a*k),int(b*k),k)
# ---- la soga: cordeles torcidos con hebras; las unidades son de 10 en 10 de alto ----
@pz
def soga():
    L=300; h=hoja(L,26,5); r=rng(4); y0=13; paso=9.2
    for i in range(-1,int(L/paso)+1):
        x=i*paso; g=1+.05*np.sin(i*.7); H=8.6*g; Q=[(x-1,y0+H*.92),(x+paso*.32,y0+H*.2),(x+paso*1.02,y0-H*.62),(x+paso*1.75,y0-H*.96),(x+paso*2.08,y0-H*.30),(x+paso*1.30,y0+H*.50),(x+paso*.62,y0+H*1.0)]
        h.relleno(Q,'#b2331f',suave=True); h.mancha(Q,'#7c1710',.75,True,.6,.3); c=curva(Q,60,True)
        for k in range(5): u=(k+.5)/5; a=np.array(Q[0])*(1-u)+np.array(Q[6])*u; m=np.array(Q[1])*(1-u)+np.array(Q[5])*u; e=np.array(Q[3])*(1-u)+np.array(Q[4])*u; h.trazo([tuple(a),tuple(m),tuple(e)],[.2,r.uniform(.4,.8),.2],['#e8805a','#5a0f0b','#f0a878','#5a0f0b','#4a0c09'][k],0,liso=True)
        h.trazo(Q+[Q[0]],[.8,1.25,.8,1.1],liso=True)
        if r.random()<.5: s=r.choice([-1,1]); xx=x+paso*r.uniform(.4,1.2); h.trazo([(xx,y0+s*7),(xx+r.uniform(-1,3),y0+s*10),(xx+r.uniform(1,5),y0+s*r.uniform(11,12.6))],[.7,.5,.2],'#7c1710',0,liso=True)
    guarda(h,'soga')
@pz
def soga_rota():
    # punta deshilachada que acompaña al final de la vida
    h=hoja(34,40,5); r=rng(9)
    for i in range(26): y=20+r.uniform(-7,7); a=r.uniform(-1,1); h.trazo([(0,y),(r.uniform(6,12),y+a*3),(r.uniform(14,32),20+a*17+r.uniform(-3,3))],[1.3,1,.25],r.choice(['#b2331f','#7c1710','#d96a48','#17120f','#5a0f0b']),0,liso=True)
    guarda(h,'soga_rota')
@pz
def ofuda():
    h=hoja(40,92,5); Q=[(5,4),(35,3),(35.5,86),(31,83),(27,88),(21,84),(15,89),(10,85),(4.6,87)]; h.relleno(Q,'#efe4c8'); h.mancha(Q,'#cbb487',.55,False,.8,.6); h.trazo(Q+[Q[0]],[1,1.5,1,1.3],liso=True,recto=True); h.trazo([(8.5,8),(31.5,7.6)],1.2,R,0,liso=True); h.trazo([(8.5,11),(31.5,10.6)],.7,R,0,liso=True); glifo(h,'鎮',20,33,29,T); h.trazo([(20,50),(17,56),(23,60),(17,65),(22,71)],[1,2.6,1.4,2.4,.8],T,.3); h.relleno([(24,70),(33,69.6),(33,79),(24,79.4)],R,.92); glifo(h,'神',28.5,74.6,8,'#efe4c8'); guarda(h,'ofuda')
# ---- la espada: vida del guerrero ----
def filo(h,muerta=False):
    X=np.linspace(0,1,80); arco=lambda x:-7*(x*(1-x))*1.0
    lomo=[(2+246*x,10+arco(x)+1.4*x) for x in X]; corte=[(2+238*x,21+arco(x)-1.0*x) for x in X]; punta=[(249,11.6),(246,16),(240,20)]
    Q=lomo+punta+corte[::-1]
    if muerta: h.relleno(Q,'#14100f',.78); h.trazo(corte,[.5,.8,.5],'#6d645a',0,liso=True); h.trazo(Q+[Q[0]],.9,liso=True,recto=True); return
    h.relleno(Q,'#dfe6e6'); mit=[(x,y+4.2) for x,y in lomo]; h.relleno(lomo+mit[::-1],'#7f8d94'); h.relleno([(x,y+2.6) for x,y in lomo]+mit[::-1],'#a9b6ba')
    r=rng(3); ham=[(2+238*x,21+arco(x)-1.0*x-3.3-1.3*np.sin(x*88)*(.6+.4*np.sin(x*23))-.7*np.sin(x*41)) for x in np.linspace(0,1,400)]; h.relleno(ham+[(244,16)]+corte[::-1],'#fbfdf8'); h.trazo(ham,[.5,.7,.5],'#9fb2b6',0,liso=True,recto=True)
    for i in range(46): x=r.random()*.94; l=r.uniform(.01,.05); h.trazo([(2+240*x,15.5+arco(x)+r.uniform(-1,1.6)),(2+240*(x+l),15.5+arco(x+l))],[.1,.4,.1],'#c3cfd1' if i%2 else '#ffffff',0,liso=True)
    h.trazo([(239,20),(241.5,15),(241,11.5)],.6,'#7f8d94',liso=True); h.trazo(lomo+[punta[0]],[1.7,1.5,1.2],liso=True); h.trazo([punta[0],punta[1],punta[2]],1.1,liso=True); h.trazo(corte,[1.2,1,.9],liso=True)
@pz
def espada(): h=hoja(252,28,6); filo(h); guarda(h,'espada',92)
@pz
def espada_fondo(): h=hoja(252,28,6); filo(h,True); guarda(h,'espada_fondo')
@pz
def empunadura():
    h=hoja(46,46,6); cy=23
    # tsuka con cruces de cordón, habaki y tsuba de perfil algo girada
    Q=[(0,16.5),(28,17.5),(28,29.5),(0,30.5)]; h.relleno(Q,'#efe6cf'); 
    for i in range(5):
        x=i*6.2-3; h.relleno([(x,16),(x+3.6,16.4),(x+7.4,30),(x+3.8,30.4)],'#5d3a24'); h.relleno([(x+3.8,16),(x+7.4,16.4),(x+3.6,30),(x,30.4)],'#7a4e30'); h.trazo([(x,16),(x+3.8,30.4)],.7,liso=True); h.trazo([(x+3.6,16.4),(x+7.4,30)],.7,liso=True); h.trazo([(x+3.8,16),(x,30.4)],.7,liso=True); h.trazo([(x+7.4,16.4),(x+3.6,30)],.7,liso=True)
    h.trazo([(0,16.5),(28,17.3)],1.5,liso=True); h.trazo([(0,30.5),(28,29.7)],1.8,liso=True)
    h.relleno([(37,18),(45,18.4),(45,29),(37,29.4)],'#d9a441'); h.trazo([(37,18),(45,18.4),(45,29),(37,29.4)],1.1,liso=True,recto=True)
    E=[(33+4.6*np.cos(a)*(1+.10*np.cos(4*a)),cy+19*np.sin(a)*(1+.05*np.cos(4*a))) for a in np.linspace(0,6.283,70)]; h.relleno(E,'#3b3330'); h.mancha(E,'#1b1614',.8,False,.6,.3); h.trazo([(33+3*np.cos(a),cy+15.5*np.sin(a)) for a in np.linspace(1.7,4.6,20)],[.3,1.1,.3],'#d9a441',0,liso=True); h.disco(33,cy-10.5,1.7,'#0f0c0b'); h.disco(33,cy+10.5,1.7,'#0f0c0b'); h.trazo(E,[1.4,1.9,1.2,1.6],liso=True); guarda(h,'empunadura')
# ---- tiras de aliento ----
@pz
def aliento_aire():
    h=hoja(220,20,6)
    for a,w,c,f in ((0,7,A2,0),(1.5,5.4,A1,.9),(2.8,3,'#eefcf8',1.7)): h.trazo([(x,10+3.2*np.sin(x*.075+a)+f*.6*np.sin(x*.2)) for x in np.linspace(2,218,44)],[1,w,w*.9,w,w*.8,w,.8],c,.5 if w<6 else .2)
    for x,s in ((34,1),(78,-1),(122,1),(166,-1),(204,1)): h.trazo([(a,10+(b-10)*s) for a,b in esp(x,8.6,.8,5.6,1.1,1.2)],[.6,1.9,1.5,.5],T,0,liso=True)
    h.trazo([(x,16+1.6*np.sin(x*.09)) for x in np.linspace(4,214,30)],[.3,1.1,.5,1.2,.3],T,.2); guarda(h,'aliento_aire')
@pz
def aliento_tierra():
    h=hoja(220,20,6); r=rng(12); h.trazo([(0,10.4),(110,9.6),(220,10.4)],2.2,'#5a2a1c',0,liso=True)
    for i in range(12):
        x=9.5+i*18.3; n=9; a0=r.random(); Q=[(x+(8.2+r.uniform(-1,.8))*np.cos(a),10+(7.6+r.uniform(-1.1,.6))*np.sin(a)) for a in np.linspace(0,6.283,n+1)[:-1]+a0]; c=['#c79a5e','#b58a56','#d3ab72'][i%3]; h.relleno(Q,B); h.mancha(Q,c,1,False,.5,.3); h.relleno([q for q in Q if q[1]>10.5] and sorted([q for q in Q if q[1]>9.6],key=lambda q:q[0])+[(x+3,12)],V2,.5); h.trazo(Q+[Q[0]],[1.1,1.6,1],liso=True,recto=True); h.trazo([(x-4,6.6),(x,5),(x+3,5.6)],[.3,1.1,.3],'#fff1d2',0,liso=True); g=r.uniform(0,6.28); h.trazo([(x+3.6*np.cos(g+j),10+3*np.sin(g+j*1.3)) for j in(0,1.1,2.5)] if i%3 else [(x-3,12.4),(x+2,13.6)],.6,liso=True,recto=True)
    guarda(h,'aliento_tierra')
@pz
def aliento_agua():
    h=hoja(220,20,6); Q=[(2,16)]+[(x,8.4+2.4*np.sin(x*.171+.5)) for x in np.linspace(2,218,120)]+[(218,16),(214,18.6),(6,18.6)]; h.relleno(Q,W1); h.mancha(Q,W2,.8,False,.5,.3); 
    for i in range(6):
        x=6+i*36.7; h.trazo([(x,15),(x+9,9),(x+17,4.6),(x+24,4.4),(x+27.5,8.2),(x+24.4,10.6),(x+22,8.8)],[.8,2.4,3.4,3,2,1.4,.8],'#f3fbf8',0,liso=True); h.trazo([(x-1,14),(x+8.5,7.6),(x+17,2.7),(x+25,2.4),(x+29.6,7.6),(x+26,12.4)],[.6,1.3,1.6,1.5,1.2,.5],liso=True); h.trazo([(x+4,16.4),(x+14,13.6),(x+26,15.8),(x+36,16)],[.3,1.3,1.2,.3],W3,0,liso=True)
    h.trazo([(3,18.4),(110,19),(217,18.4)],[.6,1.5,.6],liso=True); guarda(h,'aliento_agua')
@pz
def aliento_fuego(n='aliento_fuego',A='#ef7f26',C='#b02a17',D='#ffd666',E='#fff3c9'):
    h=hoja(220,20,3); h.trazo([(3,15.4),(60,16),(130,15),(216,15.8)],[1.2,4.6,4.2,1],T,.15); r=rng(9)
    for i in range(33):
        x=6+i*6.4+r.uniform(-1.4,1.4); l=r.uniform(7,14.5)*(1-.25*abs(i-14)/18); w=r.uniform(4.4,6.4); g=r.uniform(1.4,4.2); P=[(x-w*.5,16),(x-w*.46,16-l*.36),(x-w*.1+g*.3,16-l*.62),(x+g,16-l),(x+w*.26+g*.4,16-l*.55),(x+w*.5,16-l*.26),(x+w*.46,16)]
        h.relleno(P,A,suave=True); h.trazo(P,[.8,1.5,1.0,.7,1.2,1.3,.8],T,0,liso=True); h.relleno([(x-w*.26,16),(x-w*.18,16-l*.30),(x+g*.34,16-l*.62),(x+w*.24,16-l*.24),(x+w*.26,16)],D,suave=True)
    h.trazo([(4,16),(70,16.6),(150,15.8),(215,16.2)],[.6,2.6,2.4,.5],C,0,liso=True); h.trazo([(8,15.2),(90,15.6),(206,15.2)],[.3,1.1,.3],E,0,liso=True); guarda(h,n)
@pz
def aliento_azul(): aliento_fuego('aliento_azul','#2f8df0','#173a9c','#9fe2ff','#f2fdff')
# ---- abanico: cinco láminas y el clavillo. El vértice está en (0,0), la lámina mira hacia arriba ----
@pz
def lamina():
    n=5; k=4.2; an=np.radians(18.6/2); R0,R1=62,152; W=2*R1*np.sin(an)+8; Hh=160; h=hoja(W*n*2,Hh,k)
    for v in range(2):
        for i in range(n):
            cx=W*(i+.5+n*v); cy=Hh-2; q=lambda r,a:(cx+r*np.sin(a),cy-r*np.cos(a)); arcP=lambda r,a,b,m=12:[q(r,t) for t in np.linspace(a,b,m)]
            # varilla de bambú
            for a,w in ((-an*.0,2.6),): Q=[q(4,-.02),q(R1-3,-.012),q(R1-3,.012),q(4,.02)]; h.relleno(Q,'#8a5a34'); h.trazo(Q+[Q[0]],.6,liso=True,recto=True)
            med=arcP(R0,-an,0,6)+arcP(R1,0,-an,6); der=arcP(R0,0,an,6)+arcP(R1,an,0,6); todo=arcP(R0,-an,an)+arcP(R1,an,-an); pap='#efe4c9' if v==0 else '#dcb75c'
            h.relleno(todo,pap); h.relleno(der,'#c9b488' if v==0 else '#a67c26',.30); h.mancha(todo,'#c4a76d' if v==0 else '#a8781f',.36,False,.8,.5)
            if v:
                r=rng(i+40); z=Hoja(h.w,h.h,h.k); z.n=i*31
                for _ in range(9): t=r.uniform(-an*.9,an*.9); e=r.uniform(R0+4,R1-10); X,Y=q(e,t); l=r.uniform(4,9); z.mancha([(X-l,Y-l),(X+l,Y-l*.9),(X+l*.9,Y+l),(X-l*.95,Y+l)],r.choice(['#fbe6a4','#b98524','#f3d684']),.75,False,.2,.8)
                h.capa(z.rgb,z.a*.55*h.tela(lambda c:(lambda p:(p.moveTo(*todo[0]),[p.lineTo(*x) for x in todo[1:]],p.close(),c.drawPath(p,skia.Paint(AntiAlias=True,Color=0xff000000))))(skia.Path())))
            h.relleno(arcP(R1-5.5,-an,an)+arcP(R1,an,-an),R if v==0 else T); h.trazo(arcP(R1-7.4,-an,an),.7,'#c9922f' if v==0 else R,liso=True); h.relleno(arcP(R0,-an,an)+arcP(R0+2.4,an,-an),R if v==0 else T,.9)
            h.trazo(arcP(R1,-an,an),1.7,liso=True); h.trazo(arcP(R0,-an,an),1.4,liso=True); h.trazo([q(R0,-an),q(R1,-an)],1.2,liso=True); h.trazo([q(R0,an),q(R1,an)],1.2,liso=True); h.trazo([q(R0,0),q(R1-6,0)],.45,'#7d6338',liso=True)
    guarda(h,'laminas',86); print('lamina W',W,'H',Hh,'k',k,h.w,h.h)
# ---- retratos ----
if __name__=='__main__':
    for n in sys.argv[1:] or P: P[n]()
