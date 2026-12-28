# Prepara las imágenes de las fichas en medios/vinos/ a partir de Assets/ y de fuente/fotogramas/ (fotogramas de los videos de la marca).
# Solo hace falta repetirlo si cambia una fotografía. Uso: python3 fuente/recursos_fichas.py (necesita Pillow)
import glob,io,os,re,sys,zlib
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageEnhance,ImageFilter
H=os.path.dirname(os.path.abspath(__file__));A=H+"/../Assets/";O=H+"/../medios/vinos/";Q=H+"/fotogramas/";P="anthony-vino-frizzante-";Z=Image.LANCZOS
os.makedirs(O,exist_ok=True)
F=A+"Fotografía/"
def blanco(): # la botella de Blanco solo existe dentro del catálogo 2026 (PDF): se extrae sin retocar
    d=open(glob.glob(A+"Cat*/*.pdf")[0],"rb").read();ob={int(m[1]):m[2] for m in re.finditer(rb"(\d+) 0 obj(.*?)endobj",d,re.S)}
    def raw(k):
        o=ob[k];i=o.find(b"stream");s=o[i+6:];return o[:i],s[2:] if s[:2]==b"\r\n" else s[1:]
    h,s=raw(372);im=Image.open(io.BytesIO(s)).convert("RGB");w,H_=im.size
    h,s=raw(int(re.search(rb"/SMask (\d+)",h)[1]));z=zlib.decompressobj(-15).decompress(s[2:])
    if len(z)>=H_*(w+1):
        out=bytearray();prev=bytearray(w)
        for r in range(H_):
            t=z[r*(w+1)];row=bytearray(z[r*(w+1)+1:(r+1)*(w+1)])
            for x in range(w):
                a=row[x-1] if x else 0;b=prev[x];c=prev[x-1] if x else 0
                if t==1:q=a
                elif t==2:q=b
                elif t==3:q=(a+b)>>1
                elif t==4:
                    p=a+b-c;pa,pb,pc=abs(p-a),abs(p-b),abs(p-c);q=a if pa<=pb and pa<=pc else b if pb<=pc else c
                else:break
                row[x]=(row[x]+q)&255
            out+=row;prev=row
        z=bytes(out)
    im.putalpha(Image.frombytes("L",(w,H_),z[:w*H_]));return im
def recorta(a,lo=0):
    a=a.convert("RGBA");al=a.getchannel("A")
    if lo: al=al.point(lambda v:max(0,min(255,int((v-lo)*255/(255-lo)))));a.putalpha(al)
    return a.crop(al.point(lambda v:255*(v>200)).getbbox())
def alto(a,h): return a.resize((round(a.width*h/a.height),h),Z)
def envase(t):
    src,k,h,lo,liq=t;a=recorta(blanco() if src=="blanco" else Image.open(src),lo)
    alto(a,min(h,a.height)).save(O+k+".webp",quality=88,method=5);alto(a,900).save(O+k+"-s.webp",quality=86,method=5)
    if not k.endswith("-1500"): alto(a,min(2300 if "botella-750" in k else 1800,a.height)).save(O+k+"-d.webp",quality=84,method=5) # plano detalle
    pid=re.sub(r"-(botella|lata)-.*","",k);w,H_=a.size;b=Image.new("RGBA",a.size,(236,232,226,255));b.alpha_composite(a);b=b.convert("RGB")
    if k.endswith(("botella-750","light-lata-250")): # detalle de la etiqueta, a tamaño real del original
        y0,y1=(.62,.93) if "lata" not in k else (.44,.93)
        if pid=="celebration": y0,y1=.40,.93
        c=b.crop((int(w*.045),int(H_*y0),int(w*.955),int(H_*y1)));c.thumbnail((1300,1700),Z);c.save(O+pid+"-etiqueta.webp",quality=86,method=5)
    if liq: # primer plano del vino a través del vidrio
        c=b.crop((int(w*.17),int(H_*.44),int(w*.83),int(H_*.625)));c=ImageEnhance.Brightness(c).enhance({"frambuesa":1.7,"mora":1.25}.get(pid,1)).filter(ImageFilter.GaussianBlur(3));c=c.resize((1600,round(c.height*1600/c.width)),Image.BICUBIC);c.save(O+pid+"-vino.webp",quality=80,method=5)
    return k,a.size
def foto(t):
    src,k,caja,w,luz=t;a=Image.open(src).convert("RGB")
    if caja: a=a.crop(tuple(int(v*(a.width if i%2==0 else a.height)) for i,v in enumerate(caja)))
    if luz!=1: a=ImageEnhance.Brightness(a).enhance(luz)
    if a.width>w: a=a.resize((w,round(a.height*w/a.width)),Z)
    a.save(O+k+".webp",quality=82,method=5);return k,a.size
def frambuesa(): # foto vertical: en pantallas anchas el jardín se prolonga a la izquierda, desenfocado, con la propia fotografía; botellas y manos no se tocan
    a=Image.open(F+"secundaria/"+P+"botellas-mesa-tabla-quesos.webp").convert("RGB");W,H_=2000,1200;y=330;p=a.crop((0,y,1281,y+H_));x=W-1281;L=Image.new("RGB",(W,H_))
    m=p.crop((0,0,230,H_)).transpose(Image.FLIP_LEFT_RIGHT).resize((x,H_),Z);L.paste(m,(0,0));L.paste(p,(x,0));b=L.filter(ImageFilter.GaussianBlur(30))
    s=lambda t:(lambda u:u*u*(3-2*u))(max(0,min(1,t)));g=Image.new("L",(W,1));g.putdata([int(255*s((i-x+60)/230)) for i in range(W)]);b.paste(L,(0,0),g.resize((W,H_)))
    b.save(O+"momento-frambuesa.webp",quality=82,method=5);v=a.crop((60,250,1261,1918));v.resize((1000,round(v.height/1.201)),Z).save(O+"momento-frambuesa-v.webp",quality=82,method=5);return "momento-frambuesa",L.size
if __name__=="__main__":
    E=[]
    for p in sorted(glob.glob(A+"Botellas/*.png")):
        k,ml=re.search(P+r"(.+?)-(\d[\d-]*)ml",p).groups();E.append((p,f"{k}-botella-{ml}",1700,170 if k=="celebration" else 0,ml=="750" and k!="celebration"))
    E.append(("blanco","blanco-botella-750",1700,0,True))
    for p in sorted(glob.glob(A+"Latas/*.png")):
        k=re.search(r"lata-(.+)-250ml",p)[1]
        E.append((p,f"{k}-lata-250",1500,60 if k=="durazno" else 0,False)) # la foto de Durazno trae un velo casi transparente en el fondo
    s=lambda n:F+"secundaria/"+P+n+".webp";f=lambda n:F+P+n+".webp";q=lambda n:Q+n+".jpg"
    X=[(s("botella-mora-750ml-mano"),"mora-foto-1",None,1281,1),(s("mano-lata-mora-picnic"),"mora-foto-2",None,1281,1),(s("mujer-gafas-naranjas-lata-fresa"),"fresa-foto-1",None,1281,1),(s("mujer-sombrero-lata-fresa"),"frambuesa-foto-1",None,1281,1),(s("canasta-picnic-lata-uvas"),"sangria-foto-1",None,1281,1),(s("mano-botella-rose-750ml"),"rose-foto-1",None,1281,1),(s("amigas-dj-musica-terraza"),"celebration-foto-1",(.3,0,1,1),1400,1),
       (q("copa-mora"),"mora-frio",(0,.22,1,1),1080,1),(q("botella-gotas-roja"),"fresa-frio",None,1080,1),(q("frambuesa-espuma"),"frambuesa-frio",(.2,0,.78,1),1100,1),(q("copa-servida"),"sangria-frio",(0,.08,1,1),1080,1),(q("burbujas-ambar"),"durazno-frio",(0,.55,1,1),1080,1),(q("rose-gotas"),"rose-frio",(.14,0,.78,1),1200,1.04),(q("botella-gotas-rosada"),"fruit-punch-frio",(.19,0,.8,1),1200,1.08),(q("espuma-verde"),"manzana-frio",(0,.54,1,1),1080,1),(q("gotas-verde"),"blanco-frio",(0,0,1,.55),1080,1),(q("mango-mesa"),"mango-frio",(0,0,1,1),1080,1),(q("espuma-verde"),"celebration-vino",(.0,.0,1,.46),1080,1)]
    M=[("mora",s("amigas-brindis-sofa-terraza"),.42,1),("mora-light",f("amigas-bar-terraza-copas"),.24,1.1),("fresa",f("amigas-picnic-latas-250ml"),.36,1.1),("durazno",f("picnic-lago-atardecer-amigas"),.42,1.12),("sangria",s("amigas-caminando-picnic-campo"),.26,1),("manzana",s("amigas-picnic-reflejo-lago"),.52,1),("blanco",f("botellas-velas-atardecer-amigas"),.415,1.1),("rose",f("mujer-picnic-lago-atardecer"),.3,1.1),("mango",f("dj-fiesta-terraza-botellas"),.4,1.08),("fruit-punch",f("latas-picnic-frutas"),.36,1.1),("celebration",s("brindis-dj-terraza"),.6,1)]
    for k,p,c,l in M:
        w,h=Image.open(p).size;m=h*.72/w/2;c=max(m,min(1-m,c));X+=[(p,"momento-"+k,None,1920,l),(p,f"momento-{k}-v",(c-m,0,c+m,1),1000,l)]
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(envase,E): print(*r)
        for r in ex.map(foto,X): print(*r)
    c=recorta(Image.open(A+"Botellas/"+P+"celebration-750ml.png"),170);b=Image.new("RGBA",c.size,(236,232,226,255));b.alpha_composite(c);w,h=c.size;b.convert("RGB").crop((int(w*.06),int(h*.40),int(w*.94),int(h*.73))).save(O+"celebration-frio.webp",quality=88,method=5)
    print(*frambuesa())
