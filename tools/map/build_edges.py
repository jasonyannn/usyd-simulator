"""Adds a smooth-edged ground picture to streets.js: the same drawing as build_map.py, at three times the detail, scaled down.
usage: build_edges.py <folder with r1.json to r4.json and map.json> <streets.js>"""
import sys,os,io,base64,json
from PIL import Image,ImageFilter
here=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(here,'build_map.py')).read()
src=src[:src.index('# ---------------- roads for traffic')];assert src.count('RES=.75')==1
SRC,ST=sys.argv[1:3];sys.argv=['build_map.py',SRC,'-'];g={'__name__':'edges'};exec(compile(src.replace('RES=.75','RES=.25'),'build_map','exec'),g)
im=g['im'];w,h=im.size;CI=g['CI'];print(w,h)
lut=lambda f:[f.get(i,0) for i in range(256)]
R=im.point(lut({CI[1]:255,CI[5]:255}),'L');G=im.point(lut({CI[2]:255,CI[7]:255}),'L');B=im.point(lut({CI[3]:128,CI[4]:255}),'L')
s=open(ST).read();i=s.index('{');D=json.loads(s[i:s.rindex('}')+1]);GW,GH=2777,1760
q=[c.resize((GW,GH),Image.BOX).filter(ImageFilter.GaussianBlur(1.1)) for c in(R,G)]+[B.resize((GW,GH),Image.BOX)]
q=[c.point(lambda v:round(v/255*15)*17) for c in q]
o=io.BytesIO();Image.merge('RGB',q).save(o,'WEBP',lossless=True,quality=100,method=6);D['aa']='data:image/webp;base64,'+base64.b64encode(o.getvalue()).decode();print('KB',len(D['aa'])//1024)
open(ST,'w').write(s[:i]+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
