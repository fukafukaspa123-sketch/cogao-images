from playwright.sync_api import sync_playwright
F='file:///home/claude/post/node_modules/@fontsource/'
CSS=f'''@import url("{F}shippori-mincho/800.css");@import url("{F}zen-kaku-gothic-new/700.css");
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:1920px;background:transparent;font-feature-settings:"palt";color:#22344A;position:relative}}
.tag{{position:absolute;left:50%;top:276px;transform:translateX(-50%);background:#22344A;color:#fff;font:700 34px/1 "Zen Kaku Gothic New";padding:15px 34px 17px;letter-spacing:.06em;white-space:nowrap}}
.t{{position:absolute;left:50%;transform:translateX(-50%);background:#FBF8F3;border-top:5px solid #B79655;border-bottom:5px solid #B79655;padding:26px 40px 30px;text-align:center;white-space:nowrap;font:800 84px/1.32 "Shippori Mincho";letter-spacing:.01em}}
.d{{background:#22344A;color:#fff}}.r{{color:#A9402A}}.s{{font:700 40px/1.5 "Zen Kaku Gothic New"}}'''
T={'tag':'<div class="tag">池袋｜小顔矯正</div>',
'1':('集合写真、<br>いつも後ろ',1125,108),'2':('本当は、<br>前で写りたい',1125,96),'3':('顔の大きさは、<br>骨だけとは限りません',1125,68),
'4':('耳の下に指。<br>奥歯を軽く噛む',1125,92),'5':('ここが、噛む筋肉',1125,84),'6':('Cogao堂は、ここと<br>頭の横を手でほぐす',1125,76),
'7':('施術の前と後を、',1125,86),'7b':('施術の前と後を、<br>写真で見比べる',1125,86),'6b':('Cogao堂は、ここと<br><span class="r">頭の横</span>を手でほぐす',1125,76),
'8':('<div class="s">初回</div><span class="r" style="font-size:190px;line-height:1.05">1,980<span style="font-size:80px">円</span></span><div class="s">税込</div><div class="s" style="border-top:2px dotted #CDB987;margin-top:16px;padding-top:12px;font-size:36px">通常9,800円（税込）</div>',560,84),
'9':('空いている日は、<br>プロフィールから',1125,86)}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');g=b.new_page(viewport={'width':1080,'height':1920})
    for k,v in T.items():
        h=v if isinstance(v,str) else f'<div class="t{" d" if k in ("1","2","5","7","7b","9") else ""}" style="top:{v[1]}px;font-size:{v[2]}px">{v[0]}</div>'
        open('o.html','w').write(f'<meta charset=utf-8><style>{CSS}</style><body>{h}');g.goto('file:///home/claude/reel/o.html');g.evaluate('document.fonts.ready');g.wait_for_timeout(150)
        r=g.evaluate("(()=>{let b=document.querySelector('.t,.tag').getBoundingClientRect();return [b.left,b.top,b.right,b.bottom].map(Math.round)})()");print(k,r)
        g.screenshot(path=f'o_{k}.png',omit_background=True)
    b.close()
