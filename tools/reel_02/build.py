import cv2,numpy as np,subprocess,sys,json
W,H,FPS=1080,1920,30; I='/home/claude/cogao-do/Cogao堂/yoyaku/img/'
D=json.load(open('dur.json')) # 場面ごとの秒数
rd=lambda p:cv2.imread(p) if p.isascii() else cv2.imdecode(np.fromfile(p,np.uint8),1)
def png(k):
    o=cv2.imread(f'o_{k}.png',-1); ys,xs=np.where(o[...,3]>0); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    return o[y0:y1,x0:x1],x0,y0
O={k:png(k) for k in ['tag']+list('123456789')}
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
def soft(base,yb,dk=.5): # 画像の下が足りない所を、同じ色のぼかしでつなぐ
    m=np.clip((np.arange(H,dtype=np.float32)-(yb-330))/310,0,1)[:,None,None]
    m=m*m*(3-2*m); g=1-dk*np.clip((np.arange(H,dtype=np.float32)-(yb-330))/(H-yb+330),0,1)[:,None,None]
    def f(p,t):
        a=base(p,t); q=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//12,H//12),interpolation=3),(0,0),14),(W,H),interpolation=cv2.INTER_CUBIC)
        return ((a*(1-m)+q*m)*g).astype(np.uint8)
    return f
p1=cv2.imread('p1f.png'); p2=cv2.imread('p2f.png'); mir=cv2.imread('mir2.png'); tr=cv2.imread('tr.png'); stt=rd(I+'lp/p_street.webp')
wat=cv2.resize(rd(I+'lp3/t_water.webp')[:1387],(W,H)); IC={k:cv2.imread(f'i_{k}.png',-1) for k in('cam','c1','c2','c3')}
def stamp(f,k,cx,cy,s,rot=0.,a=1.):
    o=IC[k]; h,w=o.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),rot,s); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2
    q=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_AREA if s<1 else 1); al=(q[...,3:4].astype(np.uint16)*int(a*255))//255
    if k!='cam': sh=np.roll(al,(12,8),(0,1))*2//10; f[:]=(f.astype(np.uint16)*(255-sh)//255).astype(np.uint8)
    f[:]=((f.astype(np.uint16)*(255-al)+q[...,:3].astype(np.uint16)*al)//255).astype(np.uint8)
def eo(x): x=np.clip(x,0,1); return 1-(1-x)**3
def cam1(p,t):
    f=warp(wat,1+.05*p,-27*p,-48*p).copy(); e=eo(t/.35); stamp(f,'cam',540,640,.82*(.85+.15*e)*(1+.05*p),0,min(1,t/.15)); return f
def cam2(p,t): # シャッターのたびに写真が1枚ずつ増える
    f=warp(wat,1.05+.03*p,-27-16*p,-48-29*p).copy()
    for k,t0,x,y,r in(('c1',.35,215,475,9),('c2',1.05,540,400,-3),('c3',1.75,865,480,-9)):
        if t>t0: e=eo((t-t0)/.35); stamp(f,k,540+(x-540)*e,640+(y-640)*e,.35+.6*e,r*e)
    stamp(f,'cam',540,740,.62)
    for t0 in(.3,1.,1.7):
        if t0<=t<t0+.16: u=(t-t0)/.16; f=cv2.addWeighted(f,1-.45*(1-u),np.full_like(f,255),.45*(1-u),0)
    return f
SC=[(D[0],still(p1,1.62,-125,-170,560,570,1,1.05),'1'),
(D[1],soft(still(mir,1.5,-264,-130,540,560,1,1.05),1670,.15),'2'),
(D[2]*.55,Clip('53',.0,1.0,0,-215,.8),'3'),(D[2]*.45,cam1,'3'),(D[3],cam2,'4'),
(D[4]*.6,still(p2,1.46,-20,-10,571,620,1,1.06),'5'),(D[4]*.4,still(p2,2.05,-270,-280,560,600,1,1.05),'5'),
(D[5],still(p1,2.3,-420,-440,535,600,1.05,1),'6'),
(D[6]*.5,soft(still(tr,1.72,0,-480,450,640,1,1.05),1500,.25),'7'),(D[6]*.5,Clip('10',.8,1.45,-270,-520),'7'),
(D[7],lambda p,t:warp(tex,1+.06*p,-32*p,-57*p),'8'),
(D[8],Clip('54',.0,1.1,-54,-192),'9')]
T=sum(s[0] for s in SC); sheet='sheet' in sys.argv
out=None if sheet else subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-movflags','+faststart','pic.mp4'],stdin=subprocess.PIPE)
t0=0;prev=None;th=[]
for i,(d,fn,k) in enumerate(SC):
    a0=round(t0*FPS);a1=round((t0+d)*FPS);n=a1-a0; pick=[int(n*.12),int(n*.6)] if sheet else range(n)
    for j in pick:
        t=j/FPS; f=fn(j/n,t).copy()
        if False: pass
        elif k=='1' and t<.0001 or k!=prev and k not in '18': a=min(1,t/.14) if k not in '12' else 1; put(f,k,a,(1-a)*26)
        else: put(f,k)
        if k in '138': put(f,'tag')
        if sheet: q=cv2.resize(f,(270,480),interpolation=3); cv2.putText(q,f'{i+1} {t0+t:.1f}',(4,475),0,.6,(0,0,255),2); th.append(q)
        else: out.stdin.write(f.tobytes())
    prev=k;t0+=d
print('秒',round(T,1))
if sheet: th+= [np.zeros_like(th[0])]*(-len(th)%8); cv2.imwrite('sheet.jpg',np.vstack([np.hstack(th[i:i+8]) for i in range(0,len(th),8)]))
else: out.stdin.close();out.wait()
