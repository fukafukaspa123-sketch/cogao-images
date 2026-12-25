import cv2,numpy as np,subprocess,sys,json
W,H,FPS=1080,1920,30; I='/home/claude/cogao-do/Cogao堂/yoyaku/img/'
D=json.load(open('dur.json')) # 場面ごとの秒数
rd=lambda p:cv2.imread(p) if p.isascii() else cv2.imdecode(np.fromfile(p,np.uint8),1)
def png(k):
    o=cv2.imread(f'o_{k}.png',-1); ys,xs=np.where(o[...,3]>0); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    return o[y0:y1,x0:x1],x0,y0
O={k:png(k) for k in ['tag']+list('123456789')+['6b','7b']}
def put(f,k,a=1.,dy=0):
    o,x,y=O[k]; y+=int(dy); h,w=o.shape[:2]; r=f[y:y+h,x:x+w]; al=(o[...,3:4].astype(np.uint16)*int(a*255))//255
    r[:]=((r.astype(np.uint16)*(255-al)+o[...,:3].astype(np.uint16)*al)//255).astype(np.uint8)
def warp(im,s,tx,ty,b=cv2.BORDER_REPLICATE): return cv2.warpAffine(im,np.float32([[s,0,tx],[0,s,ty]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=b)
def still(im,s,ox,oy,cx,cy,z0,z1):  # s倍して(ox,oy)ずらし、(cx,cy)を中心に寄る
    def f(p,t):
        z=z0+(z1-z0)*p; return warp(im,s*z,cx+(ox-cx)*z,cy+(oy-cy)*z)
    return f
class Clip:
    def __init__(s,n,off,sc,tx,ty,sp=1.): s.c=cv2.VideoCapture(n+'.mp4'); s.fps=s.c.get(5); s.off=off; s.a=(sc,tx,ty); s.sp=sp; s.i=-1; s.f=None; s.n=0
    def __call__(s,p,t):
        k=int((s.off+t*s.sp)*s.fps)
        while s.i<k:
            ok,f=s.c.read(); s.i+=1
            if not ok: break
            s.f=f
        z=1+.05*p; sc,tx,ty=s.a; return warp(s.f,sc*z,z*tx+(1-z)*W/2,z*ty+(1-z)*H/2,cv2.BORDER_REFLECT)
tex=cv2.resize(rd(I+'lp3/t_silk.webp'),(W,H))
def prnt(im,w,cy,rot,flash=False,drop=True):
    h=int(im.shape[0]*w/im.shape[1]); b=22; c=np.full((h+2*b,w+2*b,3),255,np.uint8); c[b:b+h,b:b+w]=cv2.resize(im,(w,h),interpolation=cv2.INTER_CUBIC)
    m=np.full(c.shape[:2],255,np.uint8); hh,ww=c.shape[:2]
    def f(p,t):
        e=1-(1-min(1,t/.28))**3 if drop else 1; z=(1.18-.18*e)*(1+.045*p); r=rot*e+(1-e)*-7*np.sign(rot)
        M=cv2.getRotationMatrix2D((ww/2,hh/2),r,z); M[0,2]+=W/2-ww/2; M[1,2]+=cy-hh/2
        a=tex.copy(); S=M.copy(); S[0,2]+=12; S[1,2]+=18; sh=cv2.warpAffine(m,S,(W,H)); a[sh>127]=(a[sh>127]*.80).astype(np.uint8)
        q=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_CUBIC); mm=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR)[...,None].astype(np.uint16)
        a=((a.astype(np.uint16)*(255-mm)+q.astype(np.uint16)*mm)//255).astype(np.uint8)
        if flash and t>.42 and t<.72: a=cv2.addWeighted(a,1-(1-(t-.42)/.3)*.85,np.full_like(a,255),(1-(t-.42)/.3)*.85,0)
        return a
    return f
jaw=cv2.imread('jaw.png')
def pan(im,ww,w,cy,rot):
    base=[None]
    def f(p,t):
        e=np.clip((t-.45)/1.5,0,1); e=e*e*(3-2*e); x=e*(im.shape[1]-ww)
        q=cv2.warpAffine(im,np.float32([[1,0,-x],[0,1,0]]),(ww,im.shape[0]),flags=1)
        return prnt(q,w,cy,rot)(p,t)
    return f
def ring(base,x,y):
    def f(p,t):
        a=base(p,t); z=1+.06*p
        X=int(540+(x-540)*z);Y=int(960+(y-960)*z)
        for d in (0,.55):
            u=((t-.3-d)%1.1)/1.1
            if t>.3+d: 
                o=a.copy(); cv2.circle(o,(X,Y),int(46+95*u),(255,255,255),9,cv2.LINE_AA); a=cv2.addWeighted(o,1-u,a,u,0)
        return a
    return f
an=rd(I+'lp3/anat.webp')[:, :412]; g=cv2.cvtColor(cv2.cvtColor(an,6),8)
def anat(p,t):
    k=np.clip((t-.25)/.5,0,1); im=cv2.addWeighted(an,k,g,1-k,0); im=np.minimum(im,255)
    if t>.75: # 色が付いた所を軽く明滅
        hs=cv2.cvtColor(an,40); mk=((hs[...,1]>60)&(hs[...,0]>15)&(hs[...,0]<35)).astype(np.float32); mk=cv2.GaussianBlur(mk,(0,0),2)[...,None]*(.16+.16*np.sin((t-.75)*7))
        im=(im*(1-mk)+np.array([20,140,215])*mk).astype(np.uint8)
    c=np.full((H,W,3),255,np.uint8); s=1.55*(1+.03*p); r=cv2.warpAffine(im,np.float32([[s,0,540-196*s],[0,s,668-215*s]]),(W,H),dst=c,flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_TRANSPARENT); r[1050:]=255; return r
def soft(base,yb,dk=.5): # 画像の下が足りない所を、同じ色のぼかしでつなぐ
    m=np.clip((np.arange(H,dtype=np.float32)-(yb-330))/310,0,1)[:,None,None]
    m=m*m*(3-2*m); g=1-dk*np.clip((np.arange(H,dtype=np.float32)-(yb-330))/(H-yb+330),0,1)[:,None,None]
    def f(p,t):
        a=base(p,t); q=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//12,H//12),interpolation=3),(0,0),14),(W,H),interpolation=cv2.INTER_CUBIC)
        return ((a*(1-m)+q*m)*g).astype(np.uint8)
    return f
def lab(c):
    m=np.zeros((H,W),np.float32); cv2.ellipse(m,(560,1130),(150,130),0,0,360,1,-1); m=cv2.GaussianBlur(m,(0,0),25)[...,None]
    def f(p,t): a=c(p,t); return (a*(1-m)+cv2.GaussianBlur(a,(0,0),14)*m).astype(np.uint8)
    return f
grp=rd(I+'lp3/grp4.webp')[330:1068]; mb=rd(I+'lp2/mirror_before.webp')[:, 110:700]; fm=rd(I+'lp3/f_mirror.webp')[40:, :560]; fb=rd(I+'lp3/fvB.webp'); mg=rd(I+'lp3/fv_model_g.webp')
SC=[(D[0],prnt(grp,780,630,-2.2,True),'1'),(D[1],prnt(mb[int(mb.shape[0]*.14):int(mb.shape[0]*.94)],740,640,2),'2'),(D[2],Clip('05',.6,1.3,-183,-560),'3'),
(D[3]*.5,ring(soft(still(jaw,1.7,-90,-578,505,782,1,1.04),1707),505,793),'4'),(D[3]*.5,ring(soft(still(jaw,2.05,-215,-888,502,752,1,1.04),1867),502,765),'4'),
(D[4],anat,'5'),
(D[5]*.67,soft(still(fb,2.0,-528,-626,540,800,1,1.04),1678),'6'),(D[5]*.33,Clip('12',.8,1.3,-325,-500),'6b'),
(D[6]*.33,Clip('06',.8,1.3,-176,-560),'7'),(D[6]*.67,pan(fm[:int(fm.shape[0]*.84)],430,655,630,-1.6),'7b'),
(D[7],lab(Clip('55',0,1.02,-10,-10,.8)),'8'),(D[8]*.42,Clip('08',1.55,1.3,-176,-575),'9'),(D[8]*.58,soft(still(mg,1.5,-6,22,540,700,1,1.04),1822,.12),'9')]
T=sum(s[0] for s in SC); sheet='sheet' in sys.argv
out=None if sheet else subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-movflags','+faststart','pic.mp4'],stdin=subprocess.PIPE)
t0=0;prev=None;th=[]
for i,(d,fn,k) in enumerate(SC):
    a0=round(t0*FPS);a1=round((t0+d)*FPS);n=a1-a0; pick=[int(n*.12),int(n*.6)] if sheet else range(n)
    for j in pick:
        t=j/FPS; f=fn(j/n,t).copy()
        if k in('6b','7b') and prev==k[0]: put(f,prev); put(f,k,min(1,t/.14),0)  # 箱は出したまま、変わる所だけ重ねる
        elif k=='1' and t<.0001 or k!=prev and k not in '18': a=min(1,t/.14) if k!='1' else 1; put(f,k,a,(1-a)*26)
        else: put(f,k)
        if k in '128': put(f,'tag')
        if sheet: q=cv2.resize(f,(270,480),interpolation=3); cv2.putText(q,f'{i+1} {t0+t:.1f}',(4,475),0,.6,(0,0,255),2); th.append(q)
        else: out.stdin.write(f.tobytes())
    prev=k;t0+=d
print('秒',round(T,1))
if sheet: th+= [np.zeros_like(th[0])]*(-len(th)%8); cv2.imwrite('sheet.jpg',np.vstack([np.hstack(th[i:i+8]) for i in range(0,len(th),8)]))
else: out.stdin.close();out.wait()
