from playwright.sync_api import sync_playwright
F='file:///home/claude/post/node_modules/@fontsource/'
CSS=f'''@import url("{F}shippori-mincho/800.css");@import url("{F}zen-kaku-gothic-new/700.css");
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1920px;background:transparent;font-feature-settings:"palt";color:#22344A;position:relative}}
.tag{{position:absolute;left:50%;top:276px;transform:translateX(-50%);background:#22344A;color:#fff;font:700 34px/1 "Zen Kaku Gothic New";padding:15px 34px 17px;letter-spacing:.06em;white-space:nowrap}}
.t{{position:absolute;left:50%;transform:translateX(-50%);background:#FBF8F3;border-top:5px solid #B79655;border-bottom:5px solid #B79655;padding:26px 40px 30px;text-align:center;white-space:nowrap;font:800 84px/1.32 "Shippori Mincho";letter-spacing:.01em}}
.d{{background:#22344A;color:#fff}}.r{{color:#A9402A}}.s{{font:700 40px/1.5 "Zen Kaku Gothic New"}}'''
T={'tag':'<div class="tag">池袋｜小顔矯正</div>',
'1':('写真は、<br>いつも撮る側',950,108),'2':('顔の大きさが<br>気になる方へ',950,98),
'3':('<div class="s" style="font-size:42px">お客様の感想（読み上げ）</div>練馬区・30代',950,92),
'4':('「行事のたびに、<br>撮影係をやっていました」',950,68),
'5':('「3回通って、初めて自分から<br>『撮って』と言えました」<div class="s" style="font-size:36px;margin-top:14px;color:#22344A">個人の感想です。感じ方には個人差があります</div>',940,66),
'6':('いつも撮る側の、<br>あなたへ',950,100),
'7':('施術は、<br>約45分<div class="s" style="font-size:42px;margin-top:10px">初回のご滞在は約90分</div>',950,92),
'8':('<div class="s">初回</div><span class="r" style="font-size:190px;line-height:1.05">1,980<span style="font-size:80px">円</span></span><div class="s">税込</div><div class="s" style="border-top:2px dotted #CDB987;margin-top:16px;padding-top:12px;font-size:36px">通常9,800円（税込）</div>',620,84),
'9':('予約の空きは、<br>プロフィールから',950,88)}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_page(viewport={'width':1080,'height':1920})
    for k,v in T.items():
        h=v if isinstance(v,str) else f'<div class="t{" d" if k in ("1","2","6","9") else ""}" style="top:{v[1]}px;font-size:{v[2]}px">{v[0]}</div>'+('<div class="t d" style="top:1122px;font-size:72px;padding:18px 48px 24px;letter-spacing:.06em">回数券なし</div>' if k=='8' else '')
        open('o.html','w').write(f'<meta charset=utf-8><style>{CSS}</style><body>{h}');g.goto('file:///home/claude/reel2/o.html');g.evaluate('document.fonts.ready');g.wait_for_timeout(150)
        r=g.evaluate("(()=>{let b=document.querySelector('.t,.tag').getBoundingClientRect();return [b.left,b.top,b.right,b.bottom].map(Math.round)})()");print(k,r)
        g.screenshot(path=f'o_{k}.png',omit_background=True)
    CAM='<svg width="760" height="600" viewBox="0 0 760 600"><rect x="250" y="60" width="260" height="110" rx="26" fill="#1B2B3E"/><rect x="60" y="130" width="640" height="410" rx="52" fill="#22344A"/><rect x="60" y="250" width="640" height="150" fill="#E8D9BD"/><rect x="580" y="172" width="76" height="46" rx="12" fill="#FBF8F3"/><rect x="104" y="172" width="58" height="34" rx="10" fill="#B79655"/><circle cx="380" cy="330" r="172" fill="#FBF8F3"/><circle cx="380" cy="330" r="146" fill="#1B2B3E"/><circle cx="380" cy="330" r="106" fill="#3C5F86"/><circle cx="380" cy="330" r="62" fill="#1B2B3E"/><circle cx="338" cy="284" r="26" fill="#fff" opacity=".85"/><circle cx="424" cy="378" r="11" fill="#fff" opacity=".5"/></svg>'
    def card(bg,ps): return '<svg width="300" height="350" viewBox="0 0 300 350"><rect width="300" height="350" rx="6" fill="#fff" stroke="#D9CFBE" stroke-width="3"/><rect x="20" y="20" width="260" height="250" fill="%s"/>%s</svg>'%(bg,''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#22344A"/><path d="M{x-r*1.5} 270 Q{x-r*1.5} {y+r*1.25} {x} {y+r*1.25} Q{x+r*1.5} {y+r*1.25} {x+r*1.5} 270Z" fill="{c}"/>' for x,y,r,c in ps))
    IM={'cam':CAM,'c1':card('#F3D9D0',[(95,150,30,'#C98A6B'),(205,150,30,'#7C93AE')]),'c2':card('#D6E6F2',[(75,165,25,'#B79655'),(150,140,30,'#A9402A'),(225,165,25,'#6F8F7A')]),'c3':card('#EFE6CF',[(150,140,36,'#7C93AE')])}
    for k,v in IM.items():
        g.set_content('<body style="margin:0;background:transparent">'+v);g.locator('svg').screenshot(path=f'i_{k}.png',omit_background=True)
    b.close()
