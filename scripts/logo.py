from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
out=sys.argv[1]
FONT="/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SMALL="/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
def make(fill, accent, stroke, name, shadow=True):
    W,H=1400,420
    img=Image.new("RGBA",(W,H),(0,0,0,0))
    f=ImageFont.truetype(FONT,230); fs=ImageFont.truetype(SMALL,46)
    word="KEELAT"; track=22
    widths=[f.getbbox(c)[2]-f.getbbox(c)[0] for c in word]
    total=sum(widths)+track*(len(word)-1)
    x0=(W-total)//2; y=40
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    x=x0
    for c,w in zip(word,widths):
        d.text((x-f.getbbox(c)[0],y),c,font=f,fill=fill,stroke_width=stroke[0],stroke_fill=stroke[1])
        x+=w+track
    # accent bar + tagline
    bar_y=y+262
    d.rectangle([x0,bar_y,x0+total,bar_y+12],fill=accent)
    tag="POWER TOOLS"
    tw=d.textlength(tag,font=fs)+ (len(tag)-1)*14
    tx=(W-tw)/2
    for c in tag:
        d.text((tx,bar_y+30),c,font=fs,fill=fill,stroke_width=max(0,stroke[0]//3),stroke_fill=stroke[1]); tx+=d.textlength(c,font=fs)+14
    if shadow:
        a=layer.split()[3]
        sh=Image.new("RGBA",(W,H),(0,0,0,0)); sh.putalpha(a.point(lambda v:int(v*0.45)))
        sh=sh.filter(ImageFilter.GaussianBlur(8))
        img.alpha_composite(sh,(4,6))
    img.alpha_composite(layer)
    img=img.crop(img.getbbox())
    img.save(f"{out}/{name}.png")
    return img
w=make((255,255,255,255),(255,194,14,255),(0,None),"logo_keelat_putih")
y=make((255,194,14,255),(255,255,255,255),(6,(0,0,0,255)),"logo_keelat_kuning")
# 60% opacity watermark-ready version
wm=w.copy(); a=wm.split()[3].point(lambda v:int(v*0.6)); wm.putalpha(a); wm.save(f"{out}/logo_keelat_watermark_60.png")
# preview sheet on a frame from the video
bg=Image.open(sys.argv[2]).convert("RGBA").resize((1080,1920))
for img,yy in ((w,250),(y,820),(wm,1400)):
    s=img.resize((800,int(img.height*800/img.width)))
    bg.alpha_composite(s,((1080-s.width)//2,yy))
bg.convert("RGB").save(sys.argv[3],quality=90)
