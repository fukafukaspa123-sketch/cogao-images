import cv2,numpy as np
from PIL import Image
L='/home/claude/cogao-do/Cogao堂/yoyaku/img/lp/'
a=cv2.cvtColor(np.array(Image.open(L+'model.webp').convert('RGB')),cv2.COLOR_RGB2BGR); H,W=a.shape[:2]
lum=cv2.cvtColor(a,6).astype(np.float32)
P=[(300,1200),(306,1165),(315,1145),(314,1110),(317,1080),(326,1060),(343,1035),(352,1000),(357,965),(356,935),(362,905),(373,875),(384,850),(400,825),(418,813),(470,800),(530,806),(580,812),(640,790),(720,770),(757,745),(759,716),(772,714),(784,727),(797,740),(815,755),(838,782),(858,803),(868,818),(876,845),(882,890),(885,950),(890,1010),(888,1040),(880,1090),(866,1125),(850,1165),(840,1200)]
m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.array(P,np.int32)],255)
k=cv2.GaussianBlur(m,(0,0),2.0)/255.
k=k[...,None]
w=np.zeros((H,W),np.uint8); cv2.fillPoly(w,[np.array([(866,806),(895,806),(895,834),(877,834),(868,822)],np.int32)],255)
sh=np.roll(a,46,0); f=cv2.GaussianBlur(cv2.dilate(w,np.ones((5,5),np.uint8)),(0,0),2)[...,None]/255.; a=(a*(1-f)+sh*f).astype(np.uint8); lum=np.where(w>0,175,lum).astype(np.float32)
l=(lum/255.)[...,None]**1.35; c=np.array([140,112,90.])*l*1.12+8
ht=np.clip((lum-72)/50,0,1); ht[865:]=1; ht=ht[...,None]
c=c*ht+np.array([30,28,33.])*(1-ht)
lo=np.clip((np.arange(W)-745)/10,0,1)[None,:,None]  # 文字の箱より右の肩だけ
o=a*(1-k)+c*k
o=np.clip(o,0,255).astype(np.uint8); cv2.imwrite('mir2.png',o); cv2.imwrite('/tmp/k.jpg',o)
