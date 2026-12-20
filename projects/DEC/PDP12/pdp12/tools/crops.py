import sys
from PIL import Image
# usage: crops.py image outprefix  -> 6 tiles, 1700x1350 each, scaled 0.75
im=Image.open(sys.argv[1]); pre=sys.argv[2]
xs=[(250,1950),(1650,3350),(3100,4900)]; ys=[(120,1470),(1350,2700)]
k=0
for y0,y1 in ys:
    for x0,x1 in xs:
        t=im.crop((x0,y0,x1,y1)); t=t.resize((int(t.width*.75),int(t.height*.75))); t.save('%s%d.png'%(pre,k)); k+=1
