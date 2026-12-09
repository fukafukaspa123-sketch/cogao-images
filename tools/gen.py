from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json, os, re
G='/home/claude/fonts/gf/ofl/mplusrounded1c/'
def F(w,s): return ImageFont.truetype(G+'MPLUSRounded1c-%s.ttf'%w, s)
CH='/home/claude/cogao-images/'
W,H=1080,1350
CARD=(40,40,1040,1310)
def ch(name,h,flip=False):
    im=Image.open(CH+'char-%s.png'%name).convert('RGBA')
    r=h/im.height; im=im.resize((int(im.width*r),h),Image.LANCZOS)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
def base(th):
    im=Image.new('RGB',(W,H),th['bg']); d=ImageDraw.Draw(im)
    # soft shadow
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.rounded_rectangle((CARD[0],CARD[1]+6,CARD[2],CARD[3]+6),36,fill=(0,0,0,22))
    sh=sh.filter(ImageFilter.GaussianBlur(10)); im.paste(sh,(0,0),sh)
    d=ImageDraw.Draw(im); d.rounded_rectangle(CARD,36,fill=(254,253,251))
    return im,d
def tw(d,t,f): return d.textlength(t,font=f)
def rich_line(d,y,parts,f,th,cx=540,mark=True):
    # parts: list of (text,hl)
    tot=sum(tw(d,t,f) for t,_ in parts); x=cx-tot/2
    asc,desc=f.getmetrics()
    for t,hl in parts:
        w=tw(d,t,f)
        if hl and mark:
            d.rectangle((x-4,y+asc*0.62,x+w+4,y+asc+desc*0.4),fill=th['mk'])
        d.text((x,y),t,font=f,fill=th['ac'] if hl else th['ink'])
        x+=w
def parse(s):
    # **x** = highlight
    out=[];
    for i,seg in enumerate(re.split(r'\*\*',s)):
        if seg: out.append((seg,i%2==1))
    return out
def title(d,y,text,th,size=64,gap=1.45):
    f=F('ExtraBold',size)
    for i,ln in enumerate(text.split('\n')):
        rich_line(d,y+i*size*gap,parse(ln),f,th)
    return y+len(text.split('\n'))*size*gap
def wrap(d,text,f,maxw):
    lines=[]
    for para in text.split('\n'):
        cur=''
        for c in para:
            if tw(d,cur+c,f)>maxw and cur:
                # kinsoku: don't start line with punctuation
                if c in '、。」）！？ー':
                    cur+=c; continue
                lines.append(cur); cur=c
            else: cur+=c
        lines.append(cur)
    return lines
def body(d,y,text,th,size=36,maxw=820,gap=1.75,color=None):
    f=F('Medium',size)
    for ln in wrap(d,text,f,maxw):
        d.text((540-tw(d,ln,f)/2,y),ln,font=f,fill=color or th['sub']); y+=size*gap
    return y
def blob(im,cx,cy,r,col):
    d=ImageDraw.Draw(im); d.ellipse((cx-r,cy-r*0.92,cx+r,cy+r*0.92),fill=col)
def sparkle(d,x,y,s,col):
    d.polygon([(x,y-s),(x+s*0.25,y-s*0.25),(x+s,y),(x+s*0.25,y+s*0.25),(x,y+s),(x-s*0.25,y+s*0.25),(x-s,y),(x-s*0.25,y-s*0.25)],fill=col)
def paste_char(im,name,cx,bottom,h,flip=False):
    c=ch(name,h,flip); im.paste(c,(int(cx-c.width/2),int(bottom-c.height)),c)
def label(d,text,th,y=95,x=100):
    d.text((x,y),text,font=F('Bold',27),fill=th['ac'])
def pageno(d,n,N,th):
    t='%d / %d'%(n,N); f=F('Medium',24); d.text((960-tw(d,t,f),1240),t,font=f,fill=(170,170,170))
def footer(d):
    t='Cogao堂 ｜ 池袋'; f=F('Medium',26); d.text((540-tw(d,t,f)/2,1225),t,font=f,fill=(165,160,155))
def cover(th,lab,ttl,charname,flip=False):
    im,d=base(th)
    if charname=='full_cheek_wink':
        blob(im,540,330,230,th['soft']); d=ImageDraw.Draw(im)
        c=ch(charname,620); c=c.crop((0,0,c.width,int(c.height*0.52)))
        im.paste(c,(int(540-c.width/2),560-c.height),c)
    else:
        blob(im,540,330,210,th['soft']); d=ImageDraw.Draw(im)
        paste_char(im,charname,540,540,380,flip)
    sparkle(d,300,190,18,th['ac']); sparkle(d,800,470,12,th['ac'])
    d.text((540-tw(d,lab,F('Bold',32))/2,640),lab,font=F('Bold',32),fill=th['ac'])
    n=len(ttl.split('\n')); size=76
    title(d,720 if n==3 else 760,ttl,th,size=size,gap=1.38)
    footer(d); return im
def content(th,n,N,lab,ttl,charname,txt,flip=False,note=None):
    im,d=base(th); label(d,lab,th)
    f=F('Medium',38); lines=wrap(d,txt,f,880)
    nt=len(ttl.split('\n')); th_h=nt*58*1.45
    blk=th_h+40+400+50+len(lines)*38*1.8
    y0=170+max(0,(1180-170-blk)/2)
    y=title(d,y0,ttl,th,size=58,gap=1.45)
    cy=y+40+200
    blob(im,540,cy,200,th['soft']); d=ImageDraw.Draw(im)
    paste_char(im,charname,540,cy+195,370,flip)
    sparkle(d,730,cy-150,16,th['ac']); sparkle(d,360,cy+120,10,th['ac'])
    yb=cy+200+50
    for ln in lines:
        d.text((540-tw(d,ln,f)/2,yb),ln,font=f,fill=th['sub']); yb+=38*1.8
    pageno(d,n,N,th); return im
def listpage(th,n,N,lab,ttl,items,charname=None,flip=False,foot=None):
    im,d=base(th); label(d,lab,th)
    nums='①②③④⑤'
    rowh=150 if len(items)<=3 else 128
    nt=len(ttl.split('\n'))
    blk=nt*58*1.45+60+len(items)*rowh+300
    y0=170+max(0,(1200-170-blk)/2)
    y=title(d,y0,ttl,th,size=58,gap=1.45)+60
    fn=F('ExtraBold',60); fi=F('Bold',44)
    for i,it in enumerate(items):
        yy=y+i*rowh; hgt=rowh-26
        d.rounded_rectangle((110,yy,970,yy+hgt),hgt//2,fill=th['soft'])
        d.text((150,yy+(hgt-78)/2),nums[i],font=fn,fill=th['ac'])
        d.text((240,yy+(hgt-62)/2),it,font=fi,fill=th['ink'])
    ye=y+len(items)*rowh
    if charname:
        paste_char(im,charname,540,min(1215,ye+300),280,flip)
    pageno(d,n,N,th); return im
def bars(th,n,N,lab,ttl,rows,note,charname):
    im,d=base(th); label(d,lab,th)
    y=title(d,170,ttl,th,size=58,gap=1.45)+50
    mx=max(v for _,v,_ in rows)
    fl=F('Bold',34); fv=F('ExtraBold',36)
    for i,(k,v,txt) in enumerate(rows):
        yy=y+i*92; last=i==len(rows)-1
        d.text((330-tw(d,k,fl),yy+4),k,font=fl,fill=th['ac'] if last else th['sub'])
        d.rounded_rectangle((360,yy+6,760,yy+46),20,fill=th['soft'])
        d.rounded_rectangle((360,yy+6,360+max(40,400*v/mx),yy+46),20,fill=th['ac'] if last else th['mid'])
        d.text((780,yy),txt,font=fv,fill=th['ac'] if last else th['ink'])
    yy=y+len(rows)*92+20
    f=F('Regular',24); d.text((540-tw(d,note,f)/2,yy),note,font=f,fill=(160,160,160))
    paste_char(im,charname,540,1200,250)
    pageno(d,n,N,th); return im
