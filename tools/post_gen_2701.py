# 投稿画像づくり（Google投稿1200x900・インスタ1080x1350）。python3 gen.py → out/
import json,os,sys
from playwright.sync_api import sync_playwright
P='file:///home/claude/cogao-do/Cogao堂/yoyaku/img/'
F='file:///home/claude/post/node_modules/@fontsource/'
css='''
@import url("%sshippori-mincho/700.css");@import url("%sshippori-mincho/800.css");
@import url("%szen-kaku-gothic-new/500.css");@import url("%szen-kaku-gothic-new/700.css");
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"Zen Kaku Gothic New";font-weight:500;color:#22344A;font-feature-settings:"palt"}
.s{position:relative;overflow:hidden;background:#FBF8F3 center/cover}
.m{font-family:"Shippori Mincho";font-weight:800;line-height:1.38;letter-spacing:.02em}
.r{color:#A9402A}.abs{position:absolute}.ph{position:absolute;background-repeat:no-repeat;background-color:#fff;background-size:cover}
.lab{display:inline-block;border-top:2px solid #B79655;border-bottom:2px solid #B79655;color:#7C602B;font-weight:700;letter-spacing:.08em}
/* google */
.g{width:1200px;height:900px}.g .ph{overflow:hidden;right:0;top:0;width:520px;height:900px;border-radius:260px 0 0 0;box-shadow:-10px 0 0 #E9DCC2}
.g .t{left:150px;top:190px;width:560px}.g .lab{font-size:27px;padding:8px 6px}
.g .m{font-size:58px;margin:36px 0 26px;white-space:nowrap}.g .sub{font-size:31px;line-height:1.65}
.g .ft{left:150px;bottom:92px;font-size:27px;line-height:1.6}.g .ft b{font-family:"Shippori Mincho";font-size:40px;display:block}
/* insta */
.i{width:1080px;height:1350px}
.i .top{left:0;right:0;top:0;height:78px;background:#22344A;color:#fff;font-weight:700;font-size:30px;line-height:78px;text-align:center;letter-spacing:.06em}
.i .no{right:66px;bottom:44px;font-size:26px;color:#7C602B;font-weight:700}
.i .big{white-space:nowrap}
.card{background:#fff;border:2px solid #D9C393;box-shadow:12px 12px 0 rgba(183,150,85,.20)}
.li{display:flex;align-items:center;gap:30px;padding:30px 0;border-bottom:2px dotted #CDB987;font-size:44px;font-weight:700}
.li:last-child{border:0}.li i{flex:none;font-style:normal;width:68px;height:68px;border-radius:50%%;background:#22344A;color:#fff;text-align:center;line-height:66px;font-size:34px;font-family:"Shippori Mincho"}
.body{font-size:42px;line-height:1.75}
'''%(F,F,F,F)
def bg(p,pos='center',size='cover'): return f"background-image:url('{P}{p}.webp');background-position:{pos};background-size:{size}"
def google(lab,t,sub,p,pos='center',size='cover'):
    two=''.join(f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:430px;{bg(p,q,"860px auto")}"></div>' for x,y,w,q in ((70,60,430,'0 30%'),(85,465,390,'100% 30%'))) if size=='two' else ''
    if size=='two': size='0 0'
    return f'''<div class="s g" style="{bg('lp3/t_silk')}"><div class="ph" style="{bg(p,pos,size)}">{two}</div>
<div class="abs t"><span class="lab">{lab}</span><div class="m">{t}</div><div class="sub">{sub}</div></div>
<div class="abs ft"><b>Cogao堂</b>小顔矯正｜池袋駅C6出口 徒歩4分</div></div>'''
TOP='<div class="abs top">池袋｜エラ張り専門の小顔矯正</div>'
def no(n,N): return f'<div class="abs no">{n} / {N}</div>'
def cover(t,sub,p,pos,size='cover',fs=112,gh=640):
    return f'''<div class="s i"><div class="ph" style="left:0;top:78px;width:1080px;height:1272px;{bg(p,pos,size)}"></div>
<div class="abs" style="left:0;right:0;bottom:0;height:{gh}px;background:linear-gradient(to top,#FBF8F3 62%,rgba(251,248,243,0))"></div>{TOP}
<div class="abs" style="left:70px;right:40px;bottom:104px"><div class="m big" style="font-size:{fs}px;line-height:1.28">{t}</div><div class="body" style="margin-top:22px">{sub}</div></div></div>'''
def half(t,body,p,pos,n,N,fs=78,h=600,size='cover',tex='lp3/t_silk',flt='none'):
    return f'''<div class="s i" style="{bg(tex)}">{TOP}<div class="ph" style="left:0;top:78px;width:1080px;height:{h}px;border-radius:0 0 0 200px;filter:{flt};{bg(p,pos,size)}"></div>
<div class="abs" style="left:80px;right:60px;top:{h+130}px"><div class="m big" style="font-size:{fs}px">{t}</div><div class="body" style="margin-top:28px">{body}</div></div>{no(n,N)}</div>'''
def lst(lab,t,items,note,n,N,tex='lp3/t_water',num=True,p=None,pos='center'):
    li=''.join(f'<div class="li"><i>{k+1 if num else "✓"}</i><span>{x}</span></div>' for k,x in enumerate(items))
    ph=f'<div class="ph" style="right:0;top:78px;width:400px;height:330px;border-radius:0 0 0 165px;{bg(p,pos)}"></div>' if p else ''
    return f'''<div class="s i" style="{bg(tex)}">{ph}{TOP}<div class="abs" style="left:80px;right:80px;top:170px"><span class="lab" style="font-size:32px;padding:8px 6px">{lab}</span>
<div class="m big" style="font-size:76px;margin:34px 0 56px">{t}</div><div class="card" style="padding:24px 50px">{li}</div><div class="body" style="margin-top:48px">{note}</div></div>{no(n,N)}</div>'''
def say(small,big,body,n,N,fs=78,tex='lp3/t_silk'):
    return f'''<div class="s i" style="{bg(tex)}">{TOP}<div class="abs card" style="left:80px;right:80px;top:230px;padding:90px 50px 84px;text-align:center"><div style="font-size:52px;font-weight:700;line-height:1.55">{small}</div>
<div class="m big" style="font-size:{fs}px;line-height:1.25;margin-top:24px">{big}</div></div><div class="abs body" style="left:80px;right:80px;top:950px;text-align:center">{body}</div>{no(n,N)}</div>'''
def cta(n,N,p,pos,lead,size='cover'):
    return f'''<div class="s i" style="{bg('lp3/t_silk')}">{TOP}<div class="ph" style="left:0;top:78px;width:1080px;height:600px;{bg(p,pos,size)}"></div>
<div class="abs card" style="left:70px;right:70px;top:592px;padding:44px 40px 38px;text-align:center"><div class="m" style="font-size:58px">{lead}</div>
<div style="margin-top:34px;font-size:40px;font-weight:700">初回 <span class="r" style="font-family:'Shippori Mincho';font-weight:800;font-size:124px;line-height:1.1">1,980</span>円<span style="font-size:30px">（税込）</span></div>
<div style="font-size:32px;margin-top:4px">通常9,800円（税込）／ご滞在 約90分</div>
<div style="margin-top:26px;font-size:38px;font-weight:700;line-height:1.6">空いている日は、<br>プロフィールのリンクから</div></div>
<div class="abs" style="left:0;right:0;bottom:48px;text-align:center;font-size:30px">Cogao堂　池袋駅C6出口から徒歩4分</div>{no(n,N)}</div>'''
G=[
('gbp-2701-02','初めての方へ','初回に払うのは、<br><span class="r">1,980円</span>だけ','税込です。当日、ほかに<br>かかる料金はありません','lp2/fvA','60% 20%'),
('gbp-2701-03','輪郭の見比べ方','左右の輪郭、<br>どう見比べる？','家でできる、<br>そろえたい4つのこと','lp2/mirror_before','57% 50%'),
('gbp-2701-04','よくあるご質問','1回で<br>変わりますか？','感じ方には個人差があります。<br>前と後を写真で見比べます','lp3/selfcheck','45% 50%'),
('gbp-2701-05','写真の自分','鏡の顔は平気、<br>写真の顔は苦手','左右の向きが<br>違うからかもしれません','lp3/g3','62% 50%'),
('gbp-2701-06','よくあるご質問','小顔矯正って、<br>痛そう？','強さは、途中で<br>変えられます','lp3/fvB','35% 70%'),
('gbp-2701-07','施術の中身','骨を動かすの？','骨の形は変えません。<br>触れるのは顔と頭です','lp3/anat','50% 50%','contain'),
('gbp-2701-08','前に小顔矯正を受けた方へ','ほかのお店では、<br>変化が分からず','施術の前と後を<br>写真で見比べます','lp3/f_mirror','80% 50%'),
('gbp-2701-09','通い方','次に来る日は、<br>自分で決める','回数券はありません。<br>帰ってから考えられます','lp2/mirror_after','55% 50%')]
I={
'2701-01':[
 cover('初回に払うのは、<br><span class="r">1,980円</span>だけ。','税込です。追加料金は、ありません。','lp2/fvA','50% 0','1080px auto'),
 half('行ってみたら、<br>結局いくらになる？','初めてのお店で、気になるのに<br>聞きにくいことだと思います。<br>先に、全部お伝えします。','lp/f_phone','50% 30%',2,7,size='1130px auto'),
 lst('1,980円の中身','ここまで、<br>全部入っています',['カウンセリング','前と後の写真撮影','顔と頭の施術 約45分'],'着替えはいりません。<br>そのままの服で受けられます。',3,7,num=False,p='lp3/p_talk3',pos='50% 60%'),
 say('当日の追加料金は','<span class="r">0円</span>','お会計は、1,980円（税込）のままです。',4,7,fs=300),
 half('その場で、<br>決めなくて大丈夫','終わったあとに、通い方のご提案はします。<br>でも、お家に帰ってから考えてください。<br>回数券はありません。','lp/f_walk','50% 30%',5,7),
 lst('知っておくと安心','お会計のこと',['初回　1,980円（税込）','通常　9,800円（税込）','お支払いは 現金かPayPay'],'ご滞在は、カウンセリングから<br>お会計まで約90分です。',6,7,num=False),
 cta(7,7,'lp2/mirror_after','38% 0','まずは1回、<br>ご自分の顔で','1190px auto')],
'2701-02':[
 cover('1回で、<br>変わりますか？','聞きにくい質問に、正直に答えます。','lp3/selfcheck','50% -56px','1080px auto',gh=560),
 half('感じ方には、<br>個人差があります','続く長さも、人によって違います。<br>だから初回から、施術の前と後を<br>写真に撮って、一緒に見比べます。','lp3/selfie','50% 25%',2,7),
 say('<div class="m" style="font-size:100px;line-height:1.28">ほかのお店を<br>やめた理由</div>','<div style="font:700 54px/1.6 \'Zen Kaku Gothic New\'">いちばん多かったのは<br>「効果を感じなかった」</div>','ご来店時のアンケート（10人）より。<br>だから、確かめられる形にしました。',3,7,fs=84),
 lst('写真で見比べる','確かめ方は、<br>決めています',['施術の前に、写真を撮る','終わったあとにも撮る','加工せず、並べて見る'],'その場で一緒に見比べます。',4,7,p='lp3/v1',pos='50% 50%'),
 half('感じたままを、<br>聞かせてください','どう見えたかを決めるのは、<br>ご自分の目です。','lp3/f_mirror','40% 40%',5,7,fs=74),
 half('初回の1,980円は、<br>確かめるための料金','続けるかどうかは、写真を見たあと、<br>お家に帰ってから考えてください。','lp3/fv_model_g','50% 20%',6,7),
 cta(7,7,'lp2/fvA','50% 20%','ご自分の顔で、<br>確かめてください')],
'2701-03':[
 cover('小顔矯正って、<br>痛そう？','予約の前に、手が止まる方へ。','lp3/fvB','50% 100%','1080px auto'),
 half('感じ方は、<br>人によって違います','押されて、痛みを感じる方もいます。<br>同じ方でも、その日によって違います。','lp3/profile2','50% 50%',2,7),
 lst('だから','強さは、途中で<br>変えられます',['弱くしてほしい','このままがいい','いったん止めてほしい'],'思った時に、ひと言ください。',3,7,num=False),
 half('こちらからも、<br>途中でうかがいます','強ければよい、とは考えていません。<br>がまんせずに受けてください。','lp2/flow','50% 60%',4,7,flt='brightness(1.17) saturate(.85)'),
 half('触れるのは、<br>顔と頭です','頬からエラにかけてと、<br>こめかみから頭の横。<br>骨の形は変えません。','lp3/anat','50% 40%',5,7,size='contain'),
 half('服を着たまま、<br>横になるだけ','顔と頭の施術は、約45分。<br>手だけで行います。','lp/f_spa','20% 50%',6,7,size='1130px auto'),
 cta(7,7,'lp2/mirror_after','38% 0','気になることは、<br>始める前に聞けます','1190px auto')]}
if __name__=='__main__':
    os.makedirs('out',exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1200,'height':1350})
        def shot(name,h,ext):
            open('t.html','w').write(f'<meta charset=utf-8><style>{css}</style>{h}'); pg.goto('file:///home/claude/post/t.html'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
            bad=pg.evaluate('''()=>{let s=document.querySelector('.s').getBoundingClientRect(),o=[];document.querySelectorAll('.big,.g .m,.body,.sub,.li span,.ft').forEach(e=>{let r=document.createRange();r.selectNodeContents(e);let b=r.getBoundingClientRect();if(b.right>s.right-34||b.bottom>s.bottom-30)o.push(e.innerText.slice(0,16)+' '+Math.round(b.right)+','+Math.round(b.bottom))});return o}''')
            if bad: print('はみ出し',name,bad)
            pg.query_selector('.s').screenshot(path=f'out/{name}.{ext}',**({'type':'jpeg','quality':92} if ext=='jpg' else {}))
        for g in G: shot(g[0],google(*g[1:]),'png')
        for k,v in I.items():
            for n,h in enumerate(v): shot(f'{k}-{n+1}',h,'jpg')
        b.close()
