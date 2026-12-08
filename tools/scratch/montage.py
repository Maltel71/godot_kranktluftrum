import sys,glob,os
from PIL import Image,ImageDraw
d=sys.argv[1]; out=sys.argv[2]; sz=int(sys.argv[3]) if len(sys.argv)>3 else 260
fs=sorted(glob.glob(d+"/*.png")); cols=6; rows=(len(fs)+cols-1)//cols
im=Image.new("RGB",(cols*sz,rows*(sz+14)),(110,110,110)); dr=ImageDraw.Draw(im)
for i,f in enumerate(fs):
    t=Image.open(f).convert("RGBA"); t.thumbnail((sz-4,sz-4))
    x,y=(i%cols)*sz,(i//cols)*(sz+14); im.paste(t,(x+2,y+14),t); dr.text((x+2,y+1),os.path.basename(f)[:30],fill=(255,255,0))
im.save(out)
