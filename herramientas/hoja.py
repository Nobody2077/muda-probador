import sys
from PIL import Image
o,*l=sys.argv[1:]; i=[Image.open(x).convert('RGB') for x in l]; c=Image.new('RGB',(sum(x.width for x in i),max(x.height for x in i)))
x=0
for k in i: c.paste(k,(x,0)); x+=k.width
c.save(o)
