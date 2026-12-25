# 表紙：1場面目の写真＋文字＋大きめの「池袋の小顔矯正」。python3 cover.py → cover.jpg
import sys;sys.argv=['x','sheet']
exec(open('build.py').read().split('T=sum(')[0])
from playwright.sync_api import sync_playwright
f=prnt(grp,850,600,-2.2,False,False)(0.,1.)
put(f,'1')
css=open('ov.py').read().split("CSS=f'''")[1].split("'''")[0].replace('{{','{').replace('}}','}').replace('{F}','file:///home/claude/post/node_modules/@fontsource/')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_page(viewport={'width':1080,'height':1920})
    open('o.html','w').write(f'<meta charset=utf-8><style>{css}</style><body><div class="t" style="top:1352px;font-size:86px;padding:16px 40px 20px">池袋の小顔矯正</div>');g.goto('file:///home/claude/reel/o.html');g.evaluate('document.fonts.ready');g.wait_for_timeout(200)
    g.screenshot(path='o_cv.png',omit_background=True);b.close()
O['cv']=png('cv');put(f,'cv');print(O['1'][1:],O['1'][0].shape,O['cv'][1:],O['cv'][0].shape)
cv2.imwrite('cover.jpg',f,[1,94]); g=f[240:1680]
s=np.full((960,1200,3),240,np.uint8); s[:960,:540]=cv2.resize(f,(540,960),interpolation=3); s[:640,560:1040]=cv2.resize(g,(480,640),interpolation=3); s[700:872,560:689]=cv2.resize(g,(129,172),interpolation=3); cv2.imwrite('cv.jpg',s)
