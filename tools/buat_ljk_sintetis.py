# Membuat foto LJK sintetis (silang, lingkaran, coretan, ganda, miring/terbalik) dari scan lembar kosong.
# Pemakaian: python3 tools/buat_ljk_sintetis.py <seed> <putar_derajat> <perspektif> <keluaran_tanpa_ekstensi>
# Menghasilkan <keluaran>.jpg, <keluaran>.pgm (untuk tools/uji_web.js) dan <keluaran>.txt (kunci kebenaran).
import sys, math, random, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
XL=[[33.30,46.02,58.76,70.48,81.16,93.09],[123.97,135.62,147.56,159.21,171.14,182.98]]
YT=[91.0,90.8]; YB=[251.3,251.3]
seed=int(sys.argv[1]); rot=int(sys.argv[2]); persp=float(sys.argv[3]); out=sys.argv[4]
# opsional: lengkung kertas (bagian dari lebar/tinggi) dan potong bagian atas foto (bagian dari tinggi)
bend=float(sys.argv[5]) if len(sys.argv)>5 else 0.0; cut=float(sys.argv[6]) if len(sys.argv)>6 else 0.0
random.seed(seed); np.random.seed(seed)
base=Image.open(os.path.join(os.path.dirname(__file__), '..', 'docs', 'contoh-ljk', 'ljk-kosong.jpg')).convert('RGB')
SC=1.6; im=base.resize((int(base.width*SC),int(base.height*SC)),Image.LANCZOS)
S=im.width/210.0; SY=im.height/297.0
d=ImageDraw.Draw(im)
col=random.choice([(20,20,90),(15,15,15),(95,95,100)]); w=random.choice([3,4,5])
def cell(q,o):
    t=q//25; r=q%25; rh=(YB[t]-YT[t])/25
    return ((XL[t][o]+XL[t][o+1])/2*S, (YT[t]+(r+.5)*rh)*SY, (XL[t][o+1]-XL[t][o])*S, rh*SY)
def j(a): return random.uniform(-a,a)
def X(q,o):
    cx,cy,cw,ch=cell(q,o); cx+=j(cw*.08); cy+=j(ch*.08)
    hw=random.uniform(.2,.34)*cw; hh=random.uniform(.38,.55)*ch
    d.line([(cx-hw+j(3),cy-hh+j(3)),(cx+hw+j(3),cy+hh+j(3))],fill=col,width=w)
    d.line([(cx-hw+j(3),cy+hh+j(3)),(cx+hw+j(3),cy-hh+j(3))],fill=col,width=w)
def O(q,o):
    cx,cy,cw,ch=cell(q,o); r=random.uniform(.36,.46)*ch; rx=r*random.uniform(1,1.5)
    d.ellipse([cx-rx,cy-r,cx+rx,cy+r],outline=col,width=w)
def STRIKE(q,o):
    cx,cy,cw,ch=cell(q,o); L=random.uniform(.45,.6)*cw
    for k in range(random.choice([1,1,2])):
        y=cy+j(ch*.15); s=j(ch*.12)
        d.line([(cx-L+j(4),y-s),(cx+L+j(4),y+s)],fill=col,width=w)
truth=[]
for q in range(50):
    r=random.random(); a=random.randint(0,4)
    if r<.55: X(q,a); truth.append((a,'ok'))
    elif r<.67: O(q,a); truth.append((a,'ok'))
    elif r<.80:
        o=(a+random.randint(1,4))%5; X(q,o); STRIKE(q,o); (X if random.random()<.8 else O)(q,a); truth.append((a,'ok'))
    elif r<.88:
        o=(a+random.randint(1,4))%5; X(q,o); X(q,a); truth.append((None,'ganda'))
    elif r<.92:
        X(q,a); STRIKE(q,a); truth.append((None,'kosong'))
    else: truth.append((None,'kosong'))
# tulisan nama + tanda guru di luar tabel
d.line([(380*SC,330*SC),(520*SC,318*SC)],fill=col,width=w)
for q in range(0,50,3):
    cx,cy,cw,ch=cell(q,4); d.line([(cx+cw*.7,cy),(cx+cw*.8,cy+ch*.3),(cx+cw*1.1,cy-ch*.4)],fill=(200,30,30),width=w)
# lengkung kertas: garis tegak membusur & melebar di tengah, garis mendatar sedikit membusur
W,H=im.size
if bend:
    from scipy.ndimage import map_coordinates
    yy,xx=np.mgrid[0:H,0:W].astype(float)
    sy=np.sin(np.pi*yy/H); sx=np.sin(np.pi*xx/W)
    dx=bend*W*sy*(0.6+0.8*xx/W); dy=0.4*bend*H*sx*(yy/H)
    src=np.asarray(im).astype(float)
    im=Image.fromarray(np.dstack([map_coordinates(src[...,c],[yy-dy,xx-dx],order=1,mode='nearest') for c in range(3)]).astype(np.uint8))
bgc=random.choice([(90,70,50),(200,200,195),(40,40,45)])
bg=Image.new('RGB',(int(W*1.25),int(H*1.2)),bgc); ow,oh=bg.size
dx=lambda:random.uniform(-persp,persp)*W
quad=[(0.1*ow+dx(),0.08*oh+dx()),(0.9*ow+dx(),0.09*oh+dx()),(0.89*ow+dx(),0.93*oh+dx()),(0.11*ow+dx(),0.92*oh+dx())]
def coeffs(dst,src):
    A=[];b=[]
    for (x,y),(u,v) in zip(dst,src):
        A.append([x,y,1,0,0,0,-u*x,-u*y]); b.append(u); A.append([0,0,0,x,y,1,-v*x,-v*y]); b.append(v)
    return np.linalg.solve(np.array(A),np.array(b))
c=coeffs(quad,[(0,0),(W,0),(W,H),(0,H)])
warped=im.transform(bg.size,Image.PERSPECTIVE,tuple(c),Image.BICUBIC)
mask=Image.new('L',(W,H),255).transform(bg.size,Image.PERSPECTIVE,tuple(c),Image.BILINEAR)
bg.paste(warped,(0,0),mask)
arr=np.asarray(bg).astype(float); yy,xx=np.mgrid[0:oh,0:ow]
g=0.62+0.3*(xx/ow)+0.2*(yy/oh)
arr=arr*np.clip(g,0,1.1)[...,None]+np.random.normal(0,5,arr.shape)
o=Image.fromarray(np.clip(arr,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)).rotate(rot,expand=True,fillcolor=bgc)
if cut: o=o.crop((0,int(o.height*cut),o.width,o.height))
m=max(o.size)
if m>2000: o=o.resize((o.width*2000//m,o.height*2000//m),Image.LANCZOS)
o.save(out+'.jpg',quality=82); o.convert('L').save(out+'.pgm')
open(out+'.txt','w').write('\n'.join(f"{'-' if a is None else 'ABCDE'[a]} {s}" for a,s in truth)+'\n')
