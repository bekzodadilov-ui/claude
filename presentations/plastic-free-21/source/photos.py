import json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import os
W=os.environ.get('OI_DIR','./work/')  # folder with oi/<ImageID>.jpg from the Open Images S3 mirror + sel.json
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'img/')
sel=json.load(open(W+'sel.json'))
DARK=np.array([0x2A,0x41,0x27],float); MOSS=np.array([0x57,0x71,0x44],float)
DPI=150
def crop(im,aspect,fx=0.5,fy=0.5,zoom=1.0):
    w,h=im.size
    if w/h>aspect: ch=h/zoom; cw=ch*aspect
    else: cw=w/zoom; ch=cw/aspect
    x0=min(max(fx*w-cw/2,0),w-cw); y0=min(max(fy*h-ch/2,0),h-ch)
    return im.crop((int(x0),int(y0),int(x0+cw),int(y0+ch)))
def grade(a,sat=0.72,warm=0.18,bright=0.9,contrast=0.92):
    lum=(a@[0.299,0.587,0.114])[...,None]
    a=lum+(a-lum)*sat
    shadow=np.array([0x1E,0x33,0x1C],float); high=np.array([0xF4,0xDF,0xA2],float)
    t=np.clip(lum/255,0,1)
    tone=shadow*(1-t)+high*t
    a=a*(1-warm)+tone*warm
    a=(a-128)*contrast+128
    return np.clip(a*bright,0,255)
def fade(a,direction,color,start,end,maxa=1.0,power=1.6):
    h,w,_=a.shape
    if direction in('left','right'):
        x=np.linspace(0,1,w)
        if direction=='left': x=1-x   # fade toward left edge
        r=np.clip((x-start)/(end-start),0,1)**power*maxa
        m=np.tile(r[None,:,None],(h,1,1))
    else:
        y=np.linspace(0,1,h)
        if direction=='top': y=1-y
        r=np.clip((y-start)/(end-start),0,1)**power*maxa
        m=np.tile(r[:,None,None],(1,w,1))
    return a*(1-m)+color*m
def overlay(a,color,alpha): return a*(1-alpha)+color*alpha
def save(a,name,radius_in=0):
    im=Image.fromarray(a.astype('uint8'))
    if radius_in:
        r=int(radius_in*DPI); mask=Image.new('L',im.size,0)
        ImageDraw.Draw(mask).rounded_rectangle([0,0,im.size[0]-1,im.size[1]-1],r,fill=255)
        im=im.convert('RGBA'); im.putalpha(mask); im.save(OUT+name+'.png',optimize=True)
    else: im.save(OUT+name+'.jpg',quality=86,optimize=True,progressive=True)
def load(key,w_in,h_in,fx=.5,fy=.5,zoom=1.0,blur=0):
    im=Image.open(W+'oi/'+sel[key]+'.jpg').convert('RGB')
    im=crop(im,w_in/h_in,fx,fy,zoom).resize((int(w_in*DPI),int(h_in*DPI)),Image.LANCZOS)
    if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(im).astype(float)
# 1 title: full bleed, fade to DARK on left
a=grade(load('Lit2',13.333,7.5,fx=.6,fy=.5),bright=.85,contrast=1.0); a=fade(a,'left',DARK,0.27,0.56,power=1.25); a=fade(a,'bottom',DARK,0.75,1.0,maxa=.6); save(a,'s01_title')
# 2 team band
a=grade(load('Stu12',13.333,3.6,fx=.5,fy=.42),bright=.8); a=overlay(a,DARK,.38); a=fade(a,'bottom',MOSS,0.35,1.0,power=1.2); save(a,'s02_team')
# 3 problem bg
a=grade(load('Lit16',13.333,7.5,fx=.5,fy=.5,blur=1.2),sat=.65,bright=.75); a=overlay(a,DARK,.62); save(a,'s03_problem')
# 4 uzbekistan framed portrait
a=grade(load('Uzb0',3.7,4.55,fx=.66,fy=.5),sat=.8,warm=.2,bright=.88,contrast=1.05); save(a,'s04_bukhara',radius_in=0.18)
# 5 why students: right panel fade left to MOSS
a=grade(load('Cup36',5.2,7.5,fx=.5,fy=.45),bright=.9); a=fade(a,'left',MOSS,0.55,1.0,power=1.4); a=fade(a,'bottom',MOSS,0.78,1.0,maxa=.85); save(a,'s05_cup')
# 13 year: right panel bottles
a=grade(load('Bot1',5.6,7.5,fx=.6,fy=.55),sat=.6,warm=.28,bright=.72,contrast=1.18); a=fade(a,'left',MOSS,0.55,1.0,power=1.4); a=fade(a,'bottom',MOSS,0.78,1.0,maxa=.85); save(a,'s13_bottles')
# 19 do differently: right panel
a=grade(load('Stu23',4.4,7.5,fx=.6,fy=.5),bright=.82,contrast=1.05); a=fade(a,'left',MOSS,0.55,1.0,power=1.4); a=fade(a,'bottom',MOSS,0.78,1.0,maxa=.85); save(a,'s19_students')
# 20 conclusion: right half, fade to DARK
a=grade(load('Cup31',7.2,7.5,fx=.42,fy=.55),bright=.95); a=fade(a,'left',DARK,0.45,1.0,power=1.3); save(a,'s20_mug')
# 21 thank you: full bleed
a=grade(load('Sma2',13.333,7.5,fx=.72,fy=.5),bright=.85); a=fade(a,'left',DARK,0.27,0.6,power=1.2); a=overlay(a,DARK,.15); save(a,'s21_phone')
# 3 contents: right panel, mountain of rubbish
a=grade(load('Bag15',4.6,7.5,fx=.55,fy=.5),sat=.62,warm=.24,bright=.78,contrast=1.05); a=fade(a,'left',MOSS,0.55,1.0,power=1.4); a=fade(a,'bottom',MOSS,0.78,1.0,maxa=.85); save(a,'s03_contents')
print('done')
