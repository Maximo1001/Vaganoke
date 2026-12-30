# Piezas de la HUD: espada, soga sagrada, papeles, abanico, retratos y las tiras de aliento.
import sys, os, numpy as np
from PIL import Image, ImageFont, ImageDraw
from pincel import *; from iconos import *; from fontTools.ttLib import TTFont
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
@pz
def retratos():
    k=2.6; h=hoja(400,100,k)
    def en(x,g): z=Hoja(int(100*k),int(100*k),k); g(z); i=int(x*k); s=z.a; h.rgb[:,i:i+z.w]=z.rgb; h.a[:,i:i+z.w]=s
    def heroe(z):
        z.disco(50,50,47,'#d9c9a4'); z.mancha(arc(50,50,45,0,360,14),'#9db7a0',.8,irr=.6); z.disco(66,30,13,R,.9)
        z.relleno([(8,99),(18,84),(36,74),(64,74),(82,84),(92,99)],'#8a6242'); z.relleno([(50,76),(64,74),(82,84),(92,99),(52,99)],'#5f4230'); z.trazo([(8,99),(18,84),(36,74)],[1.6,3,2],liso=True); z.trazo([(64,74),(82,84),(92,99)],[2,3,1.6],liso=True)
        z.relleno([(30,46),(28,62),(33,78),(44,86),(58,86),(68,78),(72,62),(70,46)],'#2b201b')
        for a,b,c in ((28,24,20),(33,30,27),(38,36,37),(66,68,64),(71,75,79),(62,62,60)): z.trazo([(a,46),(b,66),(c,88)],[4.4,5.6,1],'#5d4030',.4); z.trazo([(a+.8,47),(b+1,64),(c+1,82)],[.8,1.6,.4],'#a07850',0,liso=True)
        z.relleno([(26,78),(40,70),(60,70),(75,78),(72,90),(56,95),(40,94),(27,89)],'#e2ad3c',suave=True); z.mancha([(34,88),(52,84),(72,80),(70,90),(54,95),(40,93)],'#a8701f',.8,irr=.5); z.trazo([(26,79),(40,71),(60,71),(75,78),(72,90),(55,95),(38,94),(26,88),(26,79)],[1.6,2.6,1.4],liso=True); z.trazo([(32,82),(50,84),(70,79)],[.5,1.8,.5],liso=True); z.trazo([(72,84),(84,80),(94,86),(99,80)],[8,7,5,2],T,.1); z.trazo([(72,84),(84,80),(94,86),(98,81)],[5.6,4.8,3,1],'#e2ad3c',0,liso=True)
        C=[(3,55),(16,40),(34,22),(50,11),(66,22),(84,40),(97,55),(80,60),(50,64),(20,60)]; z.relleno(C,'#e0bd79'); z.relleno([(50,11),(66,22),(84,40),(97,55),(80,60),(56,63)],'#b98c4c',.8)
        for u in np.linspace(-1,1,17): z.trazo([(50+u*2,12),(50+u*26,38),(50+u*46,56+6*(1-u*u))],[.4,.9,.7],'#7d5a2c',0,liso=True)
        for s in (.35,.6,.82): z.trazo([(50-47*s,12+43*s),(50,12+51*s),(50+47*s,12+43*s)],[.6,1.1,.6],'#7d5a2c',0,liso=True)
        z.trazo([(3,55),(16,40),(34,22),(50,11),(66,22),(84,40),(97,55)],[1.4,2.6,3.2,2.6,1.4],liso=True); z.trazo([(3,55),(20,60.5),(50,64.5),(80,60.5),(97,55)],[1.4,3.6,4.4,3.6,1.4],liso=True)
        z.disco(50,50,47.5,T,0)
    def buey(z):
        z.disco(50,50,47,'#d9c9a4'); z.mancha(arc(50,50,45,0,360,14),'#a9b98a',.8,irr=.6)
        for m in (-1,1):
            q=lambda L:[(50+m*x,y) for x,y in L]; z.trazo(q([(16,36),(32,38),(43,28),(41,10),(34,4)]),[14,13,10,6,1.5],T,.1); z.trazo(q([(16,36),(32,38),(43,28),(41,10),(35,5)]),[10,9.4,6.6,3,.6],'#b99a6c',0,liso=True); z.trazo(q([(18,39),(33,41),(45,30)]),[1,2.4,.6],'#7d6038',0,liso=True); [z.trazo(q([(x,y-6),(x+2,y+7)]),1.8,'#d8b878',0,liso=True) for x,y in((21,37),(25,38))]; z.relleno(q([(20,46),(36,48),(44,56),(32,57),(20,54)]),'#3d4660'); z.trazo(q([(20,46),(36,48),(44,56),(32,57),(20,54)]),2,liso=True)
        P=[(26,30),(38,20),(50,17),(62,20),(74,30),(72,52),(66,72),(60,88),(50,92),(40,88),(34,72),(28,52)]; z.relleno(P,'#4b5675',suave=True); z.mancha(P,'#262c44',.8,irr=.6); r=rng(5)
        for i in range(52): x=r.uniform(-1,1); y=r.uniform(20,62); X=50+x*(24-.12*(y-20)); z.trazo([(X,y),(X+x*2.5,y+7),(X+x*5+r.uniform(-1,1),y+r.uniform(12,17))],[.8,2.1,.3],r.choice([T,'#6b7899','#38415e','#8593b2']),0,liso=True)
        z.relleno([(38,72),(50,68),(62,72),(63,84),(56,93),(44,93),(37,84)],'#5e4a52',suave=True); z.trazo([(37,84),(38,73),(50,68),(62,73),(63,84),(56,93),(44,93),(37,84)],[1.6,2.2,1.6],liso=True); z.trazo([(42,79),(45,82)],3,liso=True); z.trazo([(58,79),(55,82)],3,liso=True); z.trazo(arc(50,88,5.4,-10,190),1.7,'#c9922f',0,liso=True)
        for m in (-1,1): z.relleno([(50+m*8,52),(50+m*20,45),(50+m*19,54),(50+m*11,57)],T); z.relleno([(50+m*10,52.4),(50+m*18,48),(50+m*17,53),(50+m*12,55)],'#e2391f'); z.disco(50+m*14,52,1.3,'#ffe0a8')
        for x,y,a in ((36,26,3),(64,27,3.4),(50,22,4)): z.disco(x,y,a,'#6e0f12'); z.disco(x-1,y-1,a*.4,'#d23a2a')
    def grulla(z):
        z.disco(50,50,47,'#dfbf98'); z.mancha(arc(50,50,45,0,360,14),'#b98aa0',.7,irr=.6); z.disco(33,40,17,R,.85)
        N=[(30,98),(40,82),(58,72),(66,56),(58,40)]; z.trazo(N,[30,21,16,15,16],T,.1); z.trazo(N,[25,16,11,10,11],'#2c2338',0,liso=True); r=rng(8)
        for i in range(24): u=r.uniform(.05,.9); c=curva(N,100)[int(u*99)]; w=(13-8*u); o=r.uniform(-1,1); z.trazo([(c[0]+o*w*.6,c[1]+o*2),(c[0]+o*w+1,c[1]+6),(c[0]+o*w+r.uniform(-2,3),c[1]+11)],[.5,1.9,.3],r.choice(['#54456b','#1a1424','#6e5c86']),0,liso=True)
        H_=[(47,38),(50,27),(60,22),(71,27),(74,37),(67,46),(55,47)]; z.relleno(H_,'#2c2338',suave=True); z.trazo(H_+[H_[0]],[1.6,2.4,1.6],liso=True)
        z.relleno([(52,26),(60,18),(70,22),(73,29),(62,28)],'#c62b1c',suave=True); z.trazo([(52,26),(60,18),(70,22),(73,29)],[1,2,1],liso=True); K_=[(50,31),(28,37),(3,50),(27,45),(51,42)]; z.relleno(K_,'#8a8578'); z.relleno([(50,37),(26,42),(3,50),(27,45),(51,42)],'#4b463f'); z.trazo(K_[:3],[2.4,1.8,.8],liso=True); z.trazo([(3,50),(27,45),(51,42)],[.8,1.8,2.2],liso=True)
        z.disco(58.5,33.5,4.2,T); z.disco(58.5,33.5,3,'#ff5a30'); z.disco(58,33,1.1,'#ffe9b8'); 
        for p in ([(68,24),(82,16),(94,20)],[(71,28),(86,26),(97,33)],[(70,33),(82,37),(90,46)]): z.trazo(p,[4,3.4,.4],T,.3)
        for a in (.30,.52,.74): c=curva(N,100)[int(a*99)]; z.trazo([(c[0]-11,c[1]+3),(c[0],c[1]-1),(c[0]+11,c[1]-3)],[1.4,3.4,1.4],'#7a1512',.1); [z.trazo([(c[0]+x,c[1]-x*.25),(c[0]+x+s*1.5,c[1]-6-x*.25)],[2.2,.3],'#7a1512',0,liso=True) for x,s in((-7,-1),(1,1),(8,-1))]
    def armino(z):
        z.disco(50,50,47,'#c3cbd6'); z.mancha(arc(50,50,45,0,360,14),'#6f86ad',.85,irr=.6); z.disco(70,27,14,'#f3ecd6'); r=rng(15)
        for m in (-1,1): # hoces cruzadas detrás
            q=lambda L:[(50+m*x,y) for x,y in L]; z.trazo(q([(-6,96),(22,82),(40,54),(38,24),(20,6)]),[7,11,12,9,.8],T,.1); z.trazo(q([(-6,95),(22,81),(39.5,54),(37.5,25),(21,8)]),[4,7.4,8,5.6,.4],'#7d8797',0,liso=True); z.trazo(q([(16,83),(35,54),(33.5,27),(21,10)]),[1,2.6,2.2,.3],'#eef3f5',0,liso=True); z.trazo(q([(20,78),(38,50),(37,28)]),[.5,1.6,.5],'#d2401f',0,liso=True)
        for x,y,a,l in ((24,38,-132,19),(76,38,-48,19),(35,27,-112,20),(65,27,-68,20),(50,24,-90,21)): cristal(z,x,y,l,9,a,'#3a466f')
        P=[(22,42),(30,27),(42,20),(50,19),(58,20),(70,27),(78,42),(76,60),(66,76),(58,88),(50,91),(42,88),(34,76),(24,60)]; z.relleno(P,'#5b3626',suave=True); z.mancha(P,'#241319',.75,irr=.6)
        z.relleno([(24,58),(34,58),(44,70),(50,72),(56,70),(66,58),(76,58),(70,74),(58,89),(50,92),(42,89),(30,74)],'#cfa574',suave=True)
        for i in range(46): x=r.uniform(-1,1); y=r.uniform(22,42); X=50+x*24; z.trazo([(X,y),(X+x*3,y+6),(X+x*6+r.uniform(-1,1),y+12)],[.7,1.9,.3],r.choice([T,'#7a4a33','#3a2028','#8d5a3e']),0,liso=True)
        for i in range(26): m=r.choice([-1,1]); X=50+m*r.uniform(14,25); y=r.uniform(58,76); z.trazo([(X,y),(X+m*3,y+5),(X+m*4,y+10)],[.6,1.7,.3],r.choice(['#a87a4e','#e2c092','#8d6540']),0,liso=True)
        for m in (-1,1):
            q=lambda L:[(50+m*x,y) for x,y in L]; z.relleno(q([(17,30),(20,20),(28,19),(31,27),(26,35)]),'#2c1a1c',suave=True); z.relleno(q([(20,29),(22,23),(27,23),(28,28),(24,32)]),'#8a4a44',suave=True); z.trazo(q([(16,31),(20,20),(28,19),(31,27),(26,36)]),[1.4,2.2,1.4],liso=True)
            z.relleno(q([(7,51),(14,45),(24,42),(23,53),(14,57)]),T); z.relleno(q([(9.5,51.5),(15,48.5),(21.5,47),(20,52.6),(14,55)]),'#ff8a1f'); z.disco(50+m*15.4,51,1.9,T); z.trazo(q([(5,50),(13,43.5),(26,39)]),[1.6,4.2,1.2],T,0,liso=True); z.trazo(q([(16,57),(18,63),(17,68)]),[2.2,1.8,.4],'#e2391f',0,liso=True)
            for j in range(3): z.trazo(q([(11,72+j*2.4),(26,68+j*5),(40,68+j*8)]),[1.1,.8,.2],T,0,liso=True)
            z.relleno(q([(4.5,80),(9.5,80),(7.4,91)]),'#fbf4e2'); z.trazo(q([(4.5,80),(7.4,91),(9.5,80)]),1.1,liso=True)
        z.relleno([(38,66),(50,60),(62,66),(60,77),(50,81),(40,77)],'#7a4a33',suave=True); z.relleno([(44,65),(50,63),(56,65),(53,70),(50,71.5),(47,70)],'#2a1416',suave=True); z.trazo([(50,71),(50,77)],1.5,liso=True); z.trazo([(39,77),(45,80),(50,77),(55,80),(61,77)],[1,2.2,1.6,2.2,1],liso=True); z.trazo(P+[P[0]],[1.6,2.6,1.6,2.2],liso=True)
    en(0,heroe); en(100,buey); en(200,grulla); en(300,armino); m=np.zeros_like(h.a); yy,xx=np.mgrid[0:h.h,0:h.w]
    for c in (50,150,250,350): m=np.maximum(m,np.clip(47.5*k-np.hypot(xx-c*k,yy-50*k),0,1))
    h.a*=m; guarda(h,'retratos',90)
@pz
def iconos():
    N=NOM; c=7; t=168; im=Image.new('RGBA',(c*t,((len(N)+c-1)//c)*t))
    for i,n in enumerate(N): h=Hoja(); I[n](h); im.paste(Image.fromarray(h.png(),'RGBA').resize((t-8,t-8),Image.LANCZOS),(i%c*t+4,i//c*t+4))
    im.save(D+'iconos.webp',quality=88,method=6,alpha_quality=92); open('../web/src/iconos.js','w').write('// Lo escribe arte/hud.py: orden de las estampas en hud/iconos.webp\nexport const COLUMNAS = %d, LADO = %d, ORDEN = %s;\n'%(c,t,str(N)))
if __name__=='__main__':
    for n in sys.argv[1:] or P: P[n]()
