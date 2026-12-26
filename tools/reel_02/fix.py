import cv2,numpy as np
from PIL import Image
L='/home/claude/cogao-do/Cogao堂/yoyaku/img/lp/'
# p2: 画面の黒い欠けを塗る
a=cv2.imread('p2.png'); S=4
poly=np.array([(368,367),(400,374),(440,384),(480,394),(515,403),(531,409),(537,418),(536,432),(372,432)],np.int32)
m=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(m,[poly*8],255,cv2.LINE_AA,3)
u=a.copy(); lum=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
col=np.median(a[440:470,400:500].reshape(-1,3),0)
# 欠けの下の画面の色を各列で上へのばす
f=a.astype(np.float32); base=cv2.GaussianBlur(a[434:446,360:545],(0,0),6).mean(0)
for i,x in enumerate(range(360,545)): u[330:434,x]=base[i]
dark=cv2.dilate(((lum<62)&(m>0)).astype(np.uint8)*255,np.ones((5,5),np.uint8))
w=cv2.GaussianBlur(cv2.min(dark,m),(0,0),.9)[...,None]/255.
r=f*(1-w)+u*w+np.random.default_rng(1).normal(0,1.2,f.shape)*w
cv2.imwrite('p2f.png',np.clip(r,0,255).astype(np.uint8))
# p1: 奥の店内を大きくぼかす
b=cv2.imread('p1.png'); H,W=b.shape[:2]
ph=np.array([(276,373),(300,371),(535,392),(550,402),(557,418),(548,545),(500,549),(280,519),(268,505),(266,490)],np.int32)
ycc=cv2.cvtColor(b,cv2.COLOR_BGR2YCrCb); hs=np.zeros((H,W),np.uint8)
for q in ([(300,345),(262,372),(215,400),(185,440),(140,520),(85,600),(85,660),(170,650),(270,570),(340,535),(330,500),(278,500),(272,395),(300,372)],[(522,362),(545,362),(590,395),(618,460),(625,530),(618,660),(480,660),(480,560),(425,560),(425,535),(545,540),(552,400)]): cv2.fillPoly(hs,[np.array(q,np.int32)],255)
sk=((ycc[...,1]>143)&(ycc[...,0]>45)&(hs>0)).astype(np.uint8)
g=np.where(sk>0,1,0).astype(np.uint8); g[(hs>0)&(sk==0)]=cv2.GC_PR_BGD; cv2.fillPoly(g,[ph],1)
z=(np.zeros((1,65)),np.zeros((1,65))); cv2.grabCut(b,g,None,*z,4,cv2.GC_INIT_WITH_MASK)
fg=((g==1)|(g==3)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(fg); 
for k in range(1,n):
    if st[k,4]<300: fg[lab==k]=0
fg=cv2.morphologyEx(fg*255,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); cv2.fillPoly(fg,[ph],255)
add=np.zeros((H,W),np.uint8)
for q in ([(533,393),(527,384),(526,374),(529,368),(534,366),(542,369),(552,374),(568,383),(582,397),(596,413),(604,432),(606,470),(590,470),(570,430),(556,405),(540,392)],[(431,555),(436,547),(452,542),(500,548),(505,574),(470,571),(444,569),(435,564)]): cv2.fillPoly(add,[np.array(q,np.int32)],255)
fg=cv2.bitwise_or(fg,add)
F=b.astype(np.float32); bgw=1-cv2.dilate(fg,np.ones((5,5),np.uint8))/255.
def nb(sg): return cv2.GaussianBlur(F*bgw[...,None],(0,0),sg)/(cv2.GaussianBlur(bgw,(0,0),sg)[...,None]+1e-3)
B=nb(20); al=cv2.GaussianBlur(cv2.dilate(fg,np.ones((3,3),np.uint8),iterations=2),(0,0),1.)/255.
ramp=np.clip((640-np.arange(H))/110,0,1)[:,None]
k=((1-al)*ramp)[...,None]; o=F*(1-k)+B*k+np.random.default_rng(2).normal(0,1.5,F.shape)*k
cv2.imwrite('p1f.png',np.clip(o,0,255).astype(np.uint8)); cv2.imwrite('/tmp/m.jpg',np.clip(o,0,255).astype(np.uint8))
# p_treat
t=cv2.cvtColor(np.array(Image.open(L+'p_treat.webp').convert('RGB')),cv2.COLOR_RGB2BGR)
m=np.zeros(t.shape[:2],np.uint8); cv2.ellipse(m,(349,621),(9,6),0,0,360,255,-1); m[626:]=0; cv2.ellipse(m,(448,748),(13,8),-15,0,360,255,-1)
t=cv2.inpaint(t,m,4,cv2.INPAINT_TELEA); cv2.imwrite('tr.png',t)
v=lambda im,x,y,w,h,s:cv2.resize(im[y:y+h,x:x+w],(int(w*s),int(h*s)),interpolation=cv2.INTER_CUBIC)
q=v(t,320,590,300,200,3); 
for i in range(0,300,50):cv2.putText(q,str(320+i),(i*3,12),0,.45,(0,0,255),1)
for i in range(0,200,50):cv2.putText(q,str(590+i),(0,i*3+12),0,.45,(255,0,0),1)
cv2.imwrite('/tmp/v.jpg',np.vstack([np.hstack([q,v(cv2.imread('p2f.png'),330,320,300,200,3)]),np.hstack([v(cv2.imread('/tmp/m.jpg'),0,0,756,900,.6667),np.full((600,1296,3),255,np.uint8)])]))

o=cv2.imread('p1.png');n=cv2.imread('p1f.png')
c=lambda i,x,y:v(i,x,y,200,130,4)
mm=cv2.cvtColor(np.array(Image.open(L+'p_mirror.webp').convert('RGB')),cv2.COLOR_RGB2BGR)
qq=v(mm,300,330,200,130,8)
for i in range(0,200,20):cv2.putText(qq,str(300+i),(i*8,12),0,.45,(0,0,255),1)
for i in range(0,130,20):cv2.putText(qq,str(330+i),(0,i*8+12),0,.45,(255,0,0),1)
cv2.imwrite('/tmp/k.jpg',qq)
cv2.imwrite('/tmp/h.jpg',np.vstack([np.hstack([c(o,440,350),c(n,440,350)]),np.hstack([c(o,420,490),c(n,420,490)]),np.hstack([c(o,130,340),c(n,130,340)])]))
# 場面2：あごの下に残った指先の跡を消す
F=mm.astype(np.float32); hh,ww=F.shape[:2]
px=np.array([300,318,326,336,346,356,364]); py=np.array([385,404,413,422,429,434,437])
m=np.zeros((hh,ww),np.uint8); cv2.fillPoly(m,[np.array([(322,410),(328,406),(345,410),(354,414),(359,428),(362,437),(352,440),(336,436),(326,428),(321,418)],np.int32)],255)
X=np.arange(ww); line=np.interp(X,px,py)
face=np.zeros_like(F); neck=np.zeros_like(F)
A=F[398:405,360:372].mean((0,1)); A2=F[398:404,326:338].mean((0,1)); A3=F[425:432,364:376].mean((0,1)); N=F[442:452,325:350].mean((0,1)); N0=F[424:432,306:318].mean((0,1))
for y in range(400,445):
    for x in range(316,368):
        u=(x-326)/38; w=np.clip((y-404)/28,0,1); face[y,x]=(A2*(1-u)+A*u)*(1-w)+A3*w
        s=np.clip((x-314)/20,0,1); neck[y,x]=N0*(1-s)+N*s
d=np.clip((np.arange(hh)[:,None]-line[None,:])/2.6+.5,0,1)[...,None]
G=face*(1-d)+neck*d+np.random.default_rng(3).normal(0,1,F.shape)
k=cv2.GaussianBlur(m,(0,0),2.2)[...,None]/255.
mir=np.clip(F*(1-k)+G*k,0,255).astype(np.uint8); cv2.imwrite('mir.png',mir)
cv2.imwrite('/tmp/k.jpg',np.hstack([v(mm,250,230,230,260,4),v(mir,250,230,230,260,4)]))
# 髪の間の肌色のすき間を髪の色にする
q=np.array([(326,258),(331,262),(318,287),(309,305),(299,314),(290,308),(296,292),(306,272),(316,260)],np.int32)
m=np.zeros((hh,ww),np.uint8); cv2.fillPoly(m,[q],255)
M=mir.astype(np.float32); src=M[(np.arange(hh)-4)%hh][:,(np.arange(ww)-34)%ww]  # 左上の髪を写す
k=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),np.uint8)),(0,0),2.)[...,None]/255.
mir=np.clip(M*(1-k)+src*k,0,255).astype(np.uint8); cv2.imwrite('mir.png',mir); cv2.imwrite('/tmp/k.jpg',v(mir,200,180,280,280,4))
