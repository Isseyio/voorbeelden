import sys
from PIL import Image, ImageDraw
def cover(img, w, h, anchor_y=0.5):
    s=max(w/img.width, h/img.height); im=img.resize((round(img.width*s), round(img.height*s)), Image.LANCZOS)
    x=(im.width-w)//2; y=int((im.height-h)*anchor_y); return im.crop((x,y,x+w,y+h))
def compose(phone, screen_img, box, radius, island=None, out=None, top_pad=0, bg=None):
    base=Image.open(phone).convert('RGBA'); x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    scr=Image.new('RGBA',(w,h),bg or (255,255,255,255))
    src=Image.open(screen_img).convert('RGBA')
    if top_pad:
        inner=cover(src,w,h-top_pad,0) if src.width/src.height>w/(h-top_pad) else src.resize((w,round(src.height*w/src.width)),Image.LANCZOS).crop((0,0,w,h-top_pad))
        scr.paste(inner,(0,top_pad))
    else:
        scr=cover(src,w,h)
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),radius=radius,fill=255)
    base.paste(scr,(x0,y0),m)
    if island:
        ImageDraw.Draw(base).rounded_rectangle(island,radius=(island[3]-island[1])//2,fill=(8,8,10,255))
    base.save(out); return base
if __name__=='__main__':
    pass

def restore_dark(out, phone, box, thr=150):
    a=Image.open(out).convert('RGBA'); o=Image.open(phone).convert('RGBA')
    pa=a.load(); po=o.load(); x0,y0,x1,y1=box
    for y in range(y0,y1):
        for x in range(x0,x1):
            p=po[x,y]
            if p[3]>200 and sum(p[:3])<thr: pa[x,y]=p
    a.save(out)
