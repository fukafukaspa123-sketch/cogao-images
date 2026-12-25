# 最初の画面の寸法検査。使い方: python3 check.py 設定.json → 幅390/375/360×高さ550で検査し、合格の時だけ画像を出す
# 設定例 {"url":"file:///…/index.html","text":["#fv p","#fv h1","#fv .hd"],"head":[".hd b"],"big":".y","button":".btn","next":"h2","face":"i.face","words":["集合写真は","いつも後ろ"],"skip_face":[".wt"],"num":[".y"]}
import json,sys
from playwright.sync_api import sync_playwright
c=json.load(open(sys.argv[1])); ng=[]
JS='''c=>{const q=s=>[...document.querySelectorAll(s)].filter(e=>e.getClientRects().length),W=innerWidth,H=innerHeight,o=[];
const T=[...new Set(c.text.flatMap(q))],box=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect()},
px=e=>{const r=e.getBoundingClientRect();return parseFloat(getComputedStyle(e).fontSize)*(e.offsetHeight?r.height/e.offsetHeight:1)};
if(document.documentElement.scrollWidth>W)o.push('横にはみ出す');
const leaf=[];T.forEach(e=>{const w=document.createTreeWalker(e,4);let n;while(n=w.nextNode())if(n.data.trim()){const r=document.createRange();r.selectNodeContents(n);const b=r.getBoundingClientRect();if(b.width)leaf.push({p:n.parentElement,b,t:n.data.trim(),n})}});
leaf.forEach(l=>{const s=px(l.p);if(s<11)o.push('11px未満: '+l.t+' '+s.toFixed(1));if(l.b.left<c_m||l.b.right>W-c_m)o.push('左右の余裕'+c_m+'px未満: '+l.t+' '+Math.round(l.b.left)+'/'+Math.round(W-l.b.right))});
(c.head||[]).flatMap(q).forEach(e=>{const r=document.createRange();r.selectNodeContents(e);let n=0,y=-99;[...r.getClientRects()].filter(x=>x.width>4).map(x=>x.bottom).sort((a,b)=>a-b).forEach(t=>{if(t-y>px(e)*.7){n++;y=t}});if(n>2)o.push('見出しが3行以上: '+e.innerText)});
(c.words||[]).forEach(w=>{let hit=0;leaf.forEach(l=>{const i=l.n.data.indexOf(w);if(i<0)return;hit=1;const r=document.createRange();r.setStart(l.n,i);r.setEnd(l.n,i+w.length);const t=new Set([...r.getClientRects()].map(x=>Math.round(x.top)));if(t.size>1)o.push('言葉が途中で改行: '+w)});if(!hit)o.push('言葉が1かたまりで見つからない: '+w)});
const F=q(c.face||'x-none').map(e=>e.getBoundingClientRect()),sk=(c.skip_face||[]).flatMap(q);leaf.forEach(l=>{if(sk.some(s=>s.contains(l.p)))return;F.forEach(f=>{if(l.b.left<f.right&&l.b.right>f.left&&l.b.top<f.bottom&&l.b.bottom>f.top)o.push('顔に文字: '+l.t)})});
const nm=(c.num||[]).flatMap(q),S=[...new Set(leaf.filter(l=>l.b.top<H&&!nm.some(n=>n.contains(l.p))).map(l=>Math.round(px(l.p)*10)/10))].sort((a,b)=>b-a);if(S[1]&&S[0]/S[1]<1.4)o.push('一番大きい字が次の1.4倍未満: '+S.slice(0,3).join(' / '));
const B=q(c.button)[0];if(!B||B.getBoundingClientRect().bottom>H)o.push('ボタンが最初の画面に入らない');else if(B.getBoundingClientRect().height<44)o.push('ボタンが44px未満');
const N=q(c.next)[0];if(!N||N.getBoundingClientRect().top>H-12)o.push('次の見出しが見えない');return [...new Set(o)]}'''.replace('c_m',str(c.get('margin',28)))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=c.get('chrome','/usr/bin/google-chrome'))
    for w in (390,375,360):
        g=b.new_page(viewport={'width':w,'height':550},device_scale_factor=2); g.goto(c['url']); g.wait_for_timeout(900)
        r=g.evaluate(JS,c); ng+=r; print(w,'合格' if not r else r)
        if not r: g.screenshot(path=f"{c.get('out','fv')}_{w}.png")
    b.close()
sys.exit(1 if ng else 0)
