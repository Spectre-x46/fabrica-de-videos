import sys, glob, re
from PIL import Image, ImageDraw
tag=sys.argv[1]; cols=int(sys.argv[2]) if len(sys.argv)>2 else 3; W=int(sys.argv[3]) if len(sys.argv)>3 else 500
files=sorted(glob.glob(f"{tag}_t*.png"), key=lambda f:int(re.search(r'_t(\d+)',f).group(1)))
ims=[]
for f in files:
    im=Image.open(f).convert("RGB"); h=int(im.height*W/im.width); im=im.resize((W,h)); 
    d=ImageDraw.Draw(im); t=re.search(r'_t(\d+)',f).group(1); d.rectangle([0,0,70,22],fill="black"); d.text((4,4),f"t={int(t)}s",fill="yellow"); ims.append(im)
rows=(len(ims)+cols-1)//cols; h=ims[0].height
sheet=Image.new("RGB",(cols*W+ (cols-1)*4, rows*h+(rows-1)*4),"white")
for i,im in enumerate(ims): sheet.paste(im,((i%cols)*(W+4),(i//cols)*(h+4)))
sheet.save(f"{tag}_sheet.png"); print(f"{tag}_sheet.png", sheet.size, len(ims))
