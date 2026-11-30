import math
from design import *

# ---- extra illustrations ----
def cloud(c,x,y,s):
    halftone(c,x+.5*s,y+.45*s,.42*s,step=.055*s,maxr=.016*s,fill=MID)
    for bx,by,br in [(.28,.55,.16),(.48,.44,.22),(.68,.55,.16)]: c.ell(x+bx*s,y+by*s,br*s,fill=255,outline=INK,width=.03*s)
    c.rect(x+.12*s,y+.55*s,x+.84*s,y+.71*s,r=.08*s,fill=255,outline=INK,width=.03*s)
    c.rect(x+.14*s,y+.5*s,x+.82*s,y+.69*s,fill=255)
    for dx in (.3,.5,.7):
        c.line([(x+dx*s,y+.8*s),(x+(dx-.04)*s,y+.9*s)],.03*s,fill=DARK)

def desert(c,x,y,s):
    c.ell(x+.68*s,y+.3*s,.17*s,fill=INK)
    for i in range(10):
        a=i/10*2*math.pi; c.ell(x+.68*s+.25*s*math.cos(a),y+.3*s+.25*s*math.sin(a),.025*s,fill=INK)
    pts=[(x+.02*s,y+.95*s)]+[(x+(.02+t/100*.96)*s, y+(.72-.12*math.sin(t/100*math.pi*1.6))*s) for t in range(101)]+[(x+.98*s,y+.95*s)]
    c.poly(pts,fill=MID)
    halftone(c,x+.3*s,y+.85*s,.22*s,step=.05*s,maxr=.014*s,fill=DARK)
    cx=x+.25*s
    c.rect(cx-.03*s,y+.38*s,cx+.03*s,y+.78*s,r=.03*s,fill=INK)
    c.rect(cx-.13*s,y+.5*s,cx-.08*s,y+.62*s,r=.025*s,fill=INK); c.rect(cx-.13*s,y+.6*s,cx,y+.65*s,fill=INK)
    c.rect(cx+.08*s,y+.45*s,cx+.13*s,y+.58*s,r=.025*s,fill=INK); c.rect(cx,y+.55*s,cx+.13*s,y+.6*s,fill=INK)

def cake(c,x,y,s):
    cx=x+.5*s
    c.rect(x+.14*s,y+.5*s,x+.86*s,y+.9*s,r=.04*s,fill=MID)
    c.rect(x+.14*s,y+.5*s,x+.86*s,y+.6*s,r=.04*s,fill=255,outline=INK,width=.025*s)
    for i in range(6): c.ell(x+(.2+i*.12)*s,y+.62*s,.05*s,fill=255)
    for i in range(5): c.ell(x+(.24+i*.13)*s,y+.77*s,.025*s,fill=INK)
    c.rect(x+.08*s,y+.88*s,x+.92*s,y+.93*s,r=.02*s,fill=INK)
    c.ell(cx,y+.42*s,.07*s,fill=INK); c.line([(cx,y+.36*s),(cx+.06*s,y+.24*s)],.02*s)

def maths(c,x,y,s):
    c.ell(x+.3*s,y+.3*s,.2*s,fill=LIGHT,outline=INK,width=.025*s)
    c.rect(x+.22*s,y+.28*s,x+.38*s,y+.32*s,fill=INK); c.rect(x+.28*s,y+.22*s,x+.32*s,y+.38*s,fill=INK)
    c.rect(x+.52*s,y+.12*s,x+.9*s,y+.5*s,r=.05*s,fill=INK)
    c.rect(x+.62*s,y+.29*s,x+.8*s,y+.33*s,fill=255)
    c.poly([(x+.12*s,y+.92*s),(x+.32*s,y+.56*s),(x+.52*s,y+.92*s)],fill=MID)
    halftone(c,x+.32*s,y+.8*s,.14*s,step=.04*s,maxr=.012*s,fill=INK)
    cx,cy=x+.74*s,y+.74*s
    c.ell(cx,cy,.18*s,fill=255,outline=INK,width=.025*s)
    c.ell(cx,cy-.08*s,.022*s,fill=INK); c.ell(cx,cy+.08*s,.022*s,fill=INK); c.rect(cx-.09*s,cy-.018*s,cx+.09*s,cy+.018*s,fill=INK)

def bubbles(c,x,y,s):
    c.rect(x+.02*s,y+.08*s,x+.6*s,y+.48*s,r=.12*s,fill=INK)
    c.poly([(x+.14*s,y+.44*s),(x+.08*s,y+.62*s),(x+.3*s,y+.46*s)],fill=INK)
    for i in range(3): c.ell(x+(.17+i*.14)*s,y+.28*s,.04*s,fill=255)
    c.rect(x+.38*s,y+.44*s,x+.98*s,y+.84*s,r=.12*s,fill=LIGHT,outline=INK,width=.025*s)
    c.poly([(x+.82*s,y+.82*s),(x+.92*s,y+.98*s),(x+.7*s,y+.83*s)],fill=INK)
    c.poly([(x+.81*s,y+.8*s),(x+.88*s,y+.91*s),(x+.73*s,y+.82*s)],fill=LIGHT)
    c.text(x+.6*s,y+.5*s,"?!",BLACK(int(.18*s)))


