from PIL import Image, ImageDraw, ImageFont
import datetime, math, os, random, re

S=2; W,H=1236,1648; M=110
ND="/usr/share/fonts/opentype/noto/"
_fc={}
def F(name,size,want="TC"):
    k=(name,size)
    if k in _fc: return _fc[k]
    p=ND+name
    for i in range(12):
        try:
            f=ImageFont.truetype(p,size*S,index=i)
            if want in " ".join(f.getname()): _fc[k]=f; return f
        except Exception: break
    _fc[k]=ImageFont.truetype(p,size*S); return _fc[k]
SANS=lambda s:F("NotoSansCJK-Regular.ttc",s); MED=lambda s:F("NotoSansCJK-Medium.ttc",s)
BOLD=lambda s:F("NotoSansCJK-Bold.ttc",s); BLACK=lambda s:F("NotoSansCJK-Black.ttc",s)
SERIF=lambda s:F("NotoSerifCJK-Bold.ttc",s)
WD="一二三四五六日"; MON="一二三四五六七八九十"
INK=0; LIGHT=236; MID=170; DARK=90

class C:
    def __init__(s): s.im=Image.new("L",(W*S,H*S),255); s.d=ImageDraw.Draw(s.im)
    def P(s,*v): return [int(x*S) for x in v]
    def ell(s,cx,cy,rx,ry=None,**k):
        ry=rx if ry is None else ry
        if "width" in k: k["width"]=int(k["width"]*S)
        s.d.ellipse(s.P(cx-rx,cy-ry,cx+rx,cy+ry),**k)
    def rect(s,x0,y0,x1,y1,r=0,**k):
        if "width" in k: k["width"]=int(k["width"]*S)
        s.d.rounded_rectangle(s.P(x0,y0,x1,y1),radius=int(r*S),**k)
    def poly(s,pts,**k): s.d.polygon([(int(x*S),int(y*S)) for x,y in pts],**k)
    def line(s,pts,w,fill=INK):
        s.d.line([(int(x*S),int(y*S)) for x,y in pts],fill=fill,width=int(w*S),joint="curve")
        for x,y in (pts[0],pts[-1]): s.ell(x,y,w/2,fill=fill)
    def tw(s,t,f): return s.d.textlength(t,font=f)/S
    def text(s,x,y,t,f,fill=INK): s.d.text((x*S,y*S),t,font=f,fill=fill)
    def center(s,y,t,f,fill=INK,cx=W/2): s.text(cx-s.tw(t,f)/2,y,t,f,fill)
    def out(s): return s.im.resize((W,H),Image.LANCZOS)

# ---------- pop-art elements ----------
def halftone(c,cx,cy,R,step=26,maxr=11,fill=MID):
    y=cy-R
    while y<=cy+R:
        x=cx-R+((y-cy)//step%2)*step/2
        while x<=cx+R:
            dist=math.hypot(x-cx,y-cy)
            if dist<R:
                r=maxr*(1-dist/R)**0.8
                if r>1.2: c.ell(x,y,r,fill=fill)
            x+=step
        y+=step

def squiggle(c,x0,x1,y,amp=12,waves=5,w=7,fill=INK):
    pts=[(x0+(x1-x0)*t/200, y+amp*math.sin(t/200*waves*2*math.pi)) for t in range(201)]
    c.line(pts,w,fill)

def blob(c,cx,cy,rx,ry,fill=LIGHT,seed=1):
    rnd=random.Random(seed); n=7; ph=[rnd.uniform(0,6.28) for _ in range(3)]
    pts=[]
    for i in range(240):
        a=i/240*2*math.pi
        k=1+0.06*math.sin(3*a+ph[0])+0.04*math.sin(5*a+ph[1])+0.03*math.sin(2*a+ph[2])
        pts.append((cx+rx*k*math.cos(a),cy+ry*k*math.sin(a)))
    c.poly(pts,fill=fill)

def chip(c,x,y,t,size=34,inv=True):
    f=BOLD(size); w=c.tw(t,f)+size*1.2; h=size*1.75
    c.rect(x,y,x+w,y+h,r=h/2,fill=INK if inv else 255,outline=INK,width=4)
    c.text(x+size*0.6,y+size*0.18,t,f,fill=255 if inv else INK); return w

# ---------- illustrations (box x,y,size) ----------
def spots(c,cx,cy,rx,ry,n,seed,rmin=.06,rmax=.11,fill=INK,clip=None):
    rnd=random.Random(seed); placed=0; tries=0
    while placed<n and tries<500:
        tries+=1; a=rnd.uniform(0,6.28); d=math.sqrt(rnd.random())*0.8
        x=cx+rx*d*math.cos(a); y=cy+ry*d*math.sin(a)
        if clip and not clip(x,y): continue
        r=rnd.uniform(rmin,rmax)*min(rx,ry)*2
        c.ell(x,y,r,r*rnd.uniform(.75,1.1),fill=fill); placed+=1

def octopus(c,x,y,s):
    cx=x+s/2
    for i,dx in enumerate([-.32,-.13,.13,.32]):
        bx=cx+dx*s; pts=[(bx+ .06*s*math.sin(t/20*3+i), y+.5*s+t/20*.42*s) for t in range(21)]
        c.line(pts,.085*s,fill=DARK)
    c.ell(cx,y+.38*s,.33*s,.3*s,fill=MID)
    spots(c,cx,y+.3*s,.28*s,.18*s,6,3,fill=DARK)
    for ex in (-.12,.12):
        c.ell(cx+ex*s,y+.45*s,.075*s,fill=255); c.ell(cx+ex*s+.015*s,y+.46*s,.04*s,fill=INK)
    c.ell(cx,y+.56*s,.05*s,.025*s,fill=INK)

def bird(c,x,y,s):
    cx,cy=x+.48*s,y+.55*s
    c.poly([(cx-.25*s,cy),(x+.02*s,cy+.18*s),(x+.06*s,cy-.04*s)],fill=DARK)          # tail
    c.ell(cx,cy,.27*s,.22*s,fill=MID)                                                    # body
    c.ell(cx+.2*s,cy-.2*s,.15*s,fill=MID)                                                # head
    c.poly([(cx+.32*s,cy-.22*s),(x+.98*s,cy-.3*s),(cx+.33*s,cy-.16*s)],fill=INK)       # long beak
    c.ell(cx+.24*s,cy-.23*s,.035*s,fill=INK)
    c.poly([(cx-.12*s,cy-.05*s),(cx+.1*s,cy-.05*s),(cx-.05*s,cy-.42*s)],fill=INK)      # wing up
    c.poly([(cx-.05*s,cy-.05*s),(cx+.12*s,cy-.05*s),(cx+.02*s,cy-.32*s)],fill=255)
    halftone(c,cx-.02*s,cy+.08*s,.16*s,step=.045*s,maxr=.014*s,fill=INK)

def clock(c,x,y,s):
    cx,cy,r=x+s/2,y+.56*s,.36*s
    for sx in (-1,1):
        c.ell(cx+sx*.26*s,cy-.36*s,.12*s,fill=INK)
    c.line([(cx-.3*s,cy+.32*s),(cx-.38*s,cy+.42*s)],.05*s); c.line([(cx+.3*s,cy+.32*s),(cx+.38*s,cy+.42*s)],.05*s)
    c.ell(cx,cy,r,fill=INK); c.ell(cx,cy,r*.82,fill=255)
    for i in range(12):
        a=i/12*2*math.pi; c.ell(cx+.68*r*math.sin(a),cy-.68*r*math.cos(a),.025*s if i%3 else .04*s,fill=INK)
    c.line([(cx,cy),(cx,cy-.5*r)],.045*s); c.line([(cx,cy),(cx+.4*r,cy+.15*r)],.045*s)
    c.ell(cx,cy,.04*s,fill=INK)

def sky(c,x,y,s):
    cx,cy=x+.62*s,y+.38*s
    for i in range(12):
        a=i/12*2*math.pi; r0,r1=.24*s,.36*s
        c.poly([(cx+r0*math.cos(a-.12),cy+r0*math.sin(a-.12)),(cx+r1*math.cos(a),cy+r1*math.sin(a)),(cx+r0*math.cos(a+.12),cy+r0*math.sin(a+.12))],fill=INK)
    c.ell(cx,cy,.2*s,fill=INK)
    for bx,by,br in [(.22,.68,.14),(.4,.6,.19),(.6,.68,.15),(.75,.72,.1)]:
        c.ell(x+bx*s,y+by*s,br*s,fill=LIGHT)
    c.rect(x+.1*s,y+.68*s,x+.85*s,y+.82*s,r=.07*s,fill=LIGHT)
    halftone(c,x+.42*s,y+.72*s,.2*s,step=.05*s,maxr=.012*s,fill=MID)

def giraffe(c,x,y,s):
    hx=x+.62*s
    c.rect(hx-.09*s,y+.25*s,hx+.07*s,y+1.0*s,r=.05*s,fill=MID)           # neck
    c.rect(hx-.07*s,y+.06*s,hx-.045*s,y+.2*s,fill=INK); c.rect(hx+.02*s,y+.06*s,hx+.045*s,y+.2*s,fill=INK)
    c.ell(hx-.055*s,y+.06*s,.035*s,fill=INK); c.ell(hx+.035*s,y+.06*s,.035*s,fill=INK)
    c.ell(hx-.04*s,y+.25*s,.14*s,.11*s,fill=MID)                       # head
    c.ell(hx-.2*s,y+.29*s,.1*s,.07*s,fill=LIGHT)                       # snout
    c.ell(hx-.02*s,y+.22*s,.025*s,fill=INK); c.ell(hx-.24*s,y+.28*s,.015*s,fill=INK)
    c.poly([(hx+.08*s,y+.2*s),(hx+.2*s,y+.16*s),(hx+.1*s,y+.27*s)],fill=DARK)  # ear
    for i,yy in enumerate([.42,.55,.68,.81,.94]):
        c.rect(hx-.07*s+(i%2)*.06*s,y+yy*s,hx-.02*s+(i%2)*.06*s,y+(yy+.07)*s,r=.015*s,fill=DARK)
    for i in range(7):
        c.rect(x+.12*s+i*.025*s, y+.5*s+i*.07*s, x+.17*s+i*.025*s, y+.55*s+i*.07*s, r=.01*s, fill=INK)  # 7 bones!

def bee(c,x,y,s):
    cx,cy=x+.5*s,y+.56*s
    c.ell(cx-.08*s,cy-.28*s,.16*s,.11*s,fill=LIGHT,outline=INK,width=.02*s)
    c.ell(cx+.12*s,cy-.3*s,.14*s,.1*s,fill=LIGHT,outline=INK,width=.02*s)
    body=Image.new("L",(W*S,H*S),0); bd=ImageDraw.Draw(body)
    bd.ellipse([int(v*S) for v in (cx-.34*s,cy-.2*s,cx+.34*s,cy+.2*s)],fill=255)
    stripes=Image.new("L",(W*S,H*S),255); sd=ImageDraw.Draw(stripes)
    sd.rectangle([0,0,W*S,H*S],fill=MID)
    for k in (-.12,.04,.2): sd.rectangle([int((cx+k*s)*S),0,int((cx+(k+.08)*s)*S),H*S],fill=INK)
    c.im.paste(stripes,(0,0),body)
    c.poly([(cx+.33*s,cy-.04*s),(cx+.46*s,cy),(cx+.33*s,cy+.04*s)],fill=INK)
    c.ell(cx-.36*s,cy-.02*s,.12*s,fill=INK); c.ell(cx-.39*s,cy-.05*s,.03*s,fill=255)
    c.line([(cx-.4*s,cy-.12*s),(cx-.46*s,cy-.3*s)],.02*s); c.ell(cx-.46*s,cy-.3*s,.03*s,fill=INK)
    squiggle(c,x+.05*s,x+.6*s,y+.92*s,amp=.035*s,waves=3,w=.018*s,fill=DARK)

def moon(c,x,y,s):
    cx,cy,r=x+.48*s,y+.52*s,.36*s
    c.ell(cx,cy,r,fill=INK)
    halftone(c,cx-.05*s,cy+.05*s,r*.9,step=.06*s,maxr=.02*s,fill=DARK)
    c.ell(cx+.2*s,cy-.12*s,r*.85,fill=255)
    for sx,sy,sr in [(.86,.2,.06),(.8,.78,.04),(.2,.12,.035)]:
        px,py,R=x+sx*s,y+sy*s,sr*s
        c.poly([(px,py-R*2),(px+R*.5,py-R*.5),(px+R*2,py),(px+R*.5,py+R*.5),(px,py+R*2),(px-R*.5,py+R*.5),(px-R*2,py),(px-R*.5,py-R*.5)],fill=INK)

ILLUS=[octopus,bird,clock,sky,giraffe,bee,moon]

# ---------- layouts ----------
def header(c,date):
    halftone(c,W-60,40,330,step=28,maxr=12,fill=MID)
    num=str(date.day); f=BLACK(210)
    c.text(M-8,30,num,f)
    nx=M+c.tw(num,f)+30
    c.text(nx,95,f"{MON[date.month-1] if date.month<=10 else '十'+MON[date.month-11]}月",BOLD(46))
    c.text(nx,160,f"星期{WD[date.weekday()]}",SANS(46),fill=DARK)
    # week dots
    y=355
    for i in range(7):
        x=M+12+i*58
        if i==date.weekday(): c.ell(x,y,17,fill=INK)
        else: c.ell(x,y,9,fill=MID if i<5 else LIGHT, outline=None)

NOSTART="，。！？、；：）」』,.!?)～"
def wrap(c,t,f,maxw):
    lines=[""]
    for ch in t:
        if c.tw(lines[-1]+ch,f)>maxw and not (ch in NOSTART):
            # keep latin words together
            if ch.isascii() and ch.isalnum():
                m=re.search(r"[A-Za-z0-9\-]+$",lines[-1])
                if m and m.start()>0: w=m.group(); lines[-1]=lines[-1][:m.start()]; lines.append(w+ch); continue
            lines.append(ch)
        else: lines[-1]+=ch
    return [l for l in lines if l.strip()] or [""]

def am(date,i):
    c=C(); header(c,date)
    e,q,a,ex=FACTS[i]
    blob(c,W/2,690,W/2-M+30,230,seed=i+1)
    chip(c,M+10,500,"今日快閃")
    y=590
    for ln in wrap(c,q,BLACK(62),640): c.text(M+10,y,ln,BLACK(62)); y+=84
    c.text(M+10,y+14,"放學回來告訴我答案！" if date.weekday()<5 else "下午告訴我答案！",SANS(36),fill=DARK)
    ILLUS[i](c,W-M-330,520,320)
    qy=1030
    for ln in QUOTES[i]: c.center(qy,ln,SERIF(100)); qy+=140
    squiggle(c,W/2-150,W/2+150,qy+40,amp=10,waves=4,w=7,fill=MID)
    wk=date.weekday()<5; items=WEEKDAY_TODO if wk else WEEKEND_TODO
    x=M; y=1470
    for it in items:
        f=MED(36); w=c.tw(it,f)+96
        if x+w>W-M: break
        c.rect(x,y,x+w,y+72,r=36,outline=INK,width=4); c.ell(x+38,y+36,13,outline=INK,width=4)
        c.text(x+64,y+10,it,f); x+=w+18
    return c.out()

def pm(date,i):
    c=C(); header(c,date)
    e,q,a,ex=FACTS[i]
    blob(c,W/2,800,W/2-M+30,340,seed=i+11)
    chip(c,M+10,500,"答案揭曉")
    c.text(M+10,590,q,MED(40),fill=DARK)
    ILLUS[i](c,W/2-160,650,320)
    c.center(990,a,BLACK(100))
    for k,ln in enumerate(wrap(c,ex,SANS(38),W-2*M-80)): c.center(1125+k*56,ln,SANS(38),fill=DARK)
    qy=1250
    for ln in QUOTES[i]: c.center(qy,ln,SERIF(66)); qy+=92
    if i+1<len(FACTS):
        nd=date+datetime.timedelta(days=1)
        c.rect(M,1478,W-M,1478,fill=INK)
        c.line([(M,1470),(W-M,1470)],3,fill=MID)
        c.text(M,1520,f"明天星期{WD[nd.weekday()]}的題目，跟牠有關 →",MED(36),fill=DARK)
        ILLUS[i+1](c,W-M-120,1490,120)
    else:
        c.line([(M,1470),(W-M,1470)],3,fill=MID)
        c.text(M,1520,"這週的題目都答完了，好棒！",MED(36),fill=DARK)
    return c.out()

def default():
    c=C(); halftone(c,W/2,H/2-60,520,step=34,maxr=15,fill=LIGHT)
    qy=650
    for ln in ["Be kind.","You are loved."]: c.center(qy,ln,SERIF(120)); qy+=170
    squiggle(c,W/2-160,W/2+160,qy+50,amp=11,waves=4,w=8,fill=MID)
    return c.out()

