"""Builds assets/streets.js: real trees, paving surfaces, crossings and light poles.
usage: build_streets.py <folder with r1.json to r4.json, map.js, Trees.json, Register.json, Lights.json, Light_poles.json, Smart_poles.json> <output streets.js>"""
import sys,json,math,base64,io,collections
from PIL import Image,ImageDraw
SRC,OUT=sys.argv[1:3];rd=lambda n:json.load(open(f'{SRC}/{n}.json'))
lat0,lon0,K,OX,OZ=-33.886,151.189,111320,17.2,9.8;kx=math.cos(math.radians(lat0))*K
xy=lambda x,y:((x-lon0)*kx+OX,-(y-lat0)*K+OZ);W=lambda p:xy(p['lon'],p['lat']);ring=lambda g:[W(p) for p in g if p]
s=open(SRC+'/map.js').read();MAP=json.loads(s[s.index('{'):s.rindex('}')+1])
X0,Z0,GWm,GHm,GW,GH=MAP['g'];X1,Z1=X0+GWm,Z0+GHm;inb=lambda p,m=0:X0+m<p[0]<X1-m and Z0+m<p[1]<Z1-m
T=lambda e:e.get('tags',{});seen=set();E=[]
for i in(1,2,3,4):
    for e in rd(f'r{i}')['elements']:
        k=(e['type'],e['id'])
        if k not in seen:seen.add(k);E.append(e)
G=Image.open(io.BytesIO(base64.b64decode(MAP['png'].split(',')[1]))).convert('RGB');gp=G.load()
def cls(x,z):
    i,j=int((x-X0)/GWm*GW),int((z-Z0)/GHm*GH)
    if not(0<=i<GW and 0<=j<GH):return 0
    r,g,b=gp[i,j];return 4 if b>200 else 3 if b>60 else 1 if r>252 else 5 if r>200 else 2 if g>250 else 7 if g>200 else 0
class Near:
    def __init__(s,c):s.c=c;s.d=collections.defaultdict(list)
    def add(s,x,z,v=None):s.d[int(x//s.c),int(z//s.c)].append((x,z,v))
    def get(s,x,z,r):
        b=None;n=int(r//s.c)+1;i,j=int(x//s.c),int(z//s.c)
        for a in range(i-n,i+n+1):
            for c in range(j-n,j+n+1):
                for q in s.d.get((a,c),()):
                    D=math.hypot(q[0]-x,q[1]-z)
                    if D<=r and(b is None or D<b[0]):b=(D,q[2],q[0],q[1])
        return b
# ---------------- what the ground is made of ----------------
# black: granite pavers (or a plain road), red: asphalt, green: concrete, blue: paving stones, red+green: brick and setts, red+blue: gravel
SW,SH=GW//2,GH//2;sm=Image.new('P',(SW,SH),0);SC=[(0,0,0),(255,0,0),(0,255,0),(0,0,255),(255,255,0),(255,0,255)];pal=[0]*768
for i,c in enumerate(SC):pal[i*3:i*3+3]=c
sm.putpalette(pal);sd=ImageDraw.Draw(sm);SP=lambda r:[((x-X0)/GWm*SW,(z-Z0)/GHm*SH) for x,z in r]
def line(r,w,k):
    p=SP(r);w=w/GWm*SW;sd.line(p,fill=k,width=max(1,round(w)),joint='curve')
    for x,y in p:sd.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=k)
SUR={'asphalt':1,'concrete':2,'concrete:plates':2,'concrete:lanes':2,'paving_stones':3,'paved':3,'sett':4,'bricks':4,'brick':4,'cobblestone':4,'unhewn_cobblestone':4,'compacted':5,'fine_gravel':5,'gravel':5,'dirt':5,'ground':5,'unpaved':5,'wood':2,'metal':2}
under=lambda t:t.get('tunnel') in('yes','building_passage') or str(t.get('layer','0')).startswith('-') or str(t.get('level','0')).startswith('-') or t.get('indoor')=='yes'
ways=[(T(e),ring(e['geometry'])) for e in E if e['type']=='way' and 'highway' in T(e) and e.get('geometry')];ways=[(t,r) for t,r in ways if not under(t) and any(inb(p,-60) for p in r)]
sd.rectangle((0,0,SW,SH),fill=2)
CAR={'trunk':0,'primary':0,'secondary':1,'tertiary':1,'residential':2,'unclassified':2,'living_street':2}
used=collections.Counter()
for c in(2,1,0):# footpaths beside streets: asphalt in the back streets, pavers along the shopping streets
    for t,r in ways:
        if CAR.get(t['highway'])==c:line(r,26 if c==0 else 20,1 if c==2 else 0)
for t,r in ways:
    if t.get('area')=='yes' and t['highway'] in('pedestrian','footway') and len(r)>3:
        k=SUR.get(t.get('surface'),0);sd.polygon(SP(r),fill=k);used[k]+=1
for t,r in ways:
    if t.get('area')=='yes':continue
    k=t['highway'];q=SUR.get(t.get('surface'))
    if k=='pedestrian':line(r,11,0 if q is None else q);used['ped',q]+=1
for t,r in ways:
    if t.get('area')=='yes':continue
    k=t['highway'];q=SUR.get(t.get('surface'))
    if k in('footway','path','steps','cycleway') and t.get('footway')!='crossing':
        if q is None:continue
        line(r,3.6 if t.get('footway')=='sidewalk' else 4.4,q);used['foot',q]+=1
for t,r in ways:# the roadway itself: only what is not plain asphalt
    if t['highway'] in CAR or t['highway']=='service':
        q=SUR.get(t.get('surface'));w=(4.4 if t['highway']=='service' else 7)
        if t.get('surface') in('paving_stones','sett','bricks','cobblestone'):line(r,w,q)
        elif t['highway']=='service':line(r,w,1)
        else:line(r,w,0)
buf=io.BytesIO();sm.save(buf,'PNG',optimize=True);surf=base64.b64encode(buf.getvalue()).decode();sm.convert('RGB').save(OUT+'.surf.png')
# ---------------- crossings along their mapped line ----------------
cw=collections.defaultdict(list);key=lambda p:(round(p[0],1),round(p[1],1))
for e in E:
    t=T(e)
    if e['type']=='way' and(t.get('footway')=='crossing' or t.get('cycleway')=='crossing') and e.get('geometry'):
        r=ring(e['geometry'])
        for p in r:cw[key(p)].append((t,r))
cross=[];cst=collections.Counter();kerb=Near(6)
for e in E:
    if e['type']=='node' and T(e).get('barrier')=='kerb' or e['type']=='node' and T(e).get('kerb'):kerb.add(*W(e),T(e))
for e in E:
    t=dict(T(e))
    if e['type']!='node' or t.get('highway') not in('crossing','traffic_signals'):continue
    p=W(e)
    if not inb(p,4):continue
    L=cw.get(key(p))
    if not L:cst['no line']+=1;continue
    wt,r=L[0];m=t.get('crossing:markings') or wt.get('crossing:markings');c=t.get('crossing') or wt.get('crossing');sig=c=='traffic_signals' or t.get('crossing:signals')=='yes'
    if m=='no' or c in('unmarked','no') and not m or not(m or sig or c in('zebra','marked','uncontrolled')):st=0
    elif m=='zebra' or c=='zebra' or(not sig and m in(None,'yes') ):st=1
    elif m=='dashes':st=3
    elif m=='surface':st=4
    else:st=2
    # follow the line both ways from the node until it leaves the road
    i=min(range(len(r)),key=lambda i:math.dist(r[i],p));ends=[]
    for dr in(-1,1):
        q=p;j=i;last=p;D=0
        while 0<=j+dr<len(r) and D<24:
            a,b=r[j],r[j+dr];n=max(1,int(math.dist(a,b)/.3));stop=False
            for u in range(1,n+1):
                q=(a[0]+(b[0]-a[0])*u/n,a[1]+(b[1]-a[1])*u/n);D+=math.dist(a,b)/n
                if cls(*q) not in(2,7):stop=D>1.2
                if stop:break
                last=q
            j+=dr
            if stop:break
        ends.append(last)
    a,b=ends;l=math.dist(a,b)
    if l<2.2:cst['short']+=1;continue
    tac=int((t.get('tactile_paving') or wt.get('tactile_paving'))=='yes')
    if not tac:tac=int(all((k:=kerb.get(*q,2.5)) and (k[1] or {}).get('tactile_paving')=='yes' for q in ends))
    if not st and not tac:cst['plain']+=1;continue
    cross.append([round(v,1) for v in(*a,*b)]+[st,tac,int(sig)]);cst[st,tac]+=1
# ---------------- trees ----------------
FORMS='fig plane brush gum jac paper small casu palm column conifer decid bottle crepe'.split()
GEN={'Ficus':'fig','Platanus':'plane','Lophostemon':'brush','Corymbia':'gum','Eucalyptus':'gum','Angophora':'gum','Syncarpia':'brush','Jacaranda':'jac','Melaleuca':'paper','Casuarina':'casu','Allocasuarina':'casu','Livistona':'palm','Washingtonia':'palm','Phoenix':'palm','Archontophoenix':'palm','Syagrus':'palm','Howea':'palm','Cupressus':'column','Callitris':'column','Juniperus':'column','Araucaria':'conifer','Pinus':'conifer','Cedrus':'conifer','Agathis':'conifer','Taxodium':'conifer','Callistemon':'bottle','Lagerstroemia':'crepe','Liquidambar':'plane','Liriodendron':'plane','Quercus':'plane','Pistacia':'decid','Sapium':'decid','Triadica':'decid','Robinia':'decid','Koelreuteria':'decid','Fraxinus':'decid','Acer':'decid','Celtis':'decid','Ulmus':'decid','Pyrus':'decid','Zelkova':'decid','Gleditsia':'decid','Brachychiton':'decid','Populus':'decid','Prunus':'crepe','Magnolia':'small','Erythrina':'decid','Betula':'decid','Tipuana':'decid','Melia':'decid'}
def form(n):
    n=(n or '').strip()
    if n.startswith('Populus') and('nigra' in n or 'simonii' in n):return'column'
    if n.startswith('Fraxinus griffithii') or n.startswith('Quercus ilex'):return'small'
    return GEN.get(n.split(' ')[0].split("'")[0].capitalize() if n else '','small')
sp=[];six={};trees=[];nt=Near(6);src=collections.Counter()
def add(x,z,name,f,h,c,why):
    if not inb((x,z),1) or nt.get(x,z,1.6):return
    if name not in six:six[name]=len(sp);sp.append([name,FORMS.index(f)])
    h=max(2.2,min(34,h));c=max(1.2,min(30,c));trees.append([round(x*10),round(z*10),six[name],round(h),round(c)]);nt.add(x,z,(name,f));src[why]+=1
for f in rd('Trees'):
    a=f['attributes'];p=xy(f['geometry']['x'],f['geometry']['y'])
    if not inb(p,1) or a['Tree_Status']!='Tree':continue
    n=(a['CommonName'] or a['SpeciesName'] or 'Tree').strip();h=a['TreeHeight'] or 5;c=a['TreeCanopyNS'] or h*.6;add(*p,n,form(a['SpeciesName']),h,c,'city')
fl=lambda v,d:float(v) if v and str(v).replace('.','').isdigit() else d
for f in rd('Register'):
    if not f.get('geometry'):continue
    a=f['attributes'];p=xy(f['geometry']['x'],f['geometry']['y'])
    if nt.get(*p,4):continue
    add(*p,(a['common_name'] or 'Tree').strip(),form(a['species']),fl(a['height'],14),fl(a['spread'],12),'register')
# trees with a place but no species: the University's Grounds Conservation Plan (2002) says what lines each campus road
R=lambda *q:q
PLAN={'Science Road':R(('Brush Box','brush',6),('Chinese Elm','decid',2),('Jacaranda','jac',2),('Lombardy Poplar','column',1)),'University Avenue':R(('Small Leafed Fig','fig',1),),'University Place':R(('Port Jackson Fig','fig',1),),'Manning Road':R(('Lombardy Poplar','column',3),('Chinese Nettle Tree','decid',2),('Brush Box','brush',2)),'Physics Road':R(('Jacaranda','jac',3),('Mediterranean Cypress','column',1),('London Plane','plane',1)),'Fisher Road':R(('Hills Weeping Fig','fig',1),('London Plane','plane',2)),'Western Avenue':R(('Brush Box','brush',4),('Hills Weeping Fig','fig',2),('Camphor Laurel','small',2),('Moreton Bay Fig','fig',2)),'Maze Crescent':R(('Swamp Oak','casu',3),('Spotted Gum','gum',3),('London Plane','plane',3),('Lombardy Poplar','column',1)),'Darlington Road':R(('Cottonwood','decid',1),),'Barff Road':R(('London Plane','plane',2),('Brush Box','brush',1)),'Codrington Street':R(('Brush Box','brush',1),),'Butlin Avenue':R(('London Plane','plane',2),('Brush Box','brush',1)),'Regimental Drive':R(('Southern Blue Gum','gum',3),('River Oak','casu',2),('Silky Oak','casu',1)),'Ross Street':R(('Southern Blue Gum','gum',2),('Brush Box','brush',1))}
CAMP=R(('Brush Box','brush',4),('Spotted Gum','gum',3),('London Plane','plane',2),('Port Jackson Fig','fig',1),('Jacaranda','jac',1),('Tuckeroo','small',2))
SIZE={'fig':(14,15),'plane':(14,11),'brush':(11,9),'gum':(18,11),'jac':(9,10),'paper':(10,5),'small':(7,5),'casu':(14,6),'palm':(11,4),'column':(14,3.5),'conifer':(20,8),'decid':(8,7),'bottle':(5,4),'crepe':(5,4)}
rn=Near(8)
for t,r in ways:
    n=t.get('name','')
    if n in PLAN or n=='Eastern Avenue':
        for a,b in zip(r,r[1:]):
            m=max(1,int(math.dist(a,b)/3))
            for i in range(m+1):rn.add(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m,n)
hsh=lambda x,z:((int(x*7)*73856093^int(z*7)*19349663)&0xffffff)/0xffffff
def pickw(L,u):
    u*=sum(q[2] for q in L)
    for q in L:
        u-=q[2]
        if u<=0:return q
    return L[-1]
o=MAP['t'];zone=collections.Counter()
for x,z in zip(o[::2],o[1::2]):
    if nt.get(x,z,4):continue
    u=hsh(x,z);q=rn.get(x,z,24);camp=-420<x<420 and -160<z<470
    if 60<x<165 and -30<z<300:q=(0,'Eastern Avenue')
    if q and q[1]=='Eastern Avenue':L=R(('London Plane','plane',1),) if x>110 else R(('Brush Box','brush',3),('Lemon Scented Gum','gum',2))
    elif q:L=PLAN[q[1]]
    else:
        g=nt.get(x,z,16 if camp else 45);L=R((g[1][0],g[1][1],1),) if g and(not camp or u<.75) else CAMP
    zone[q[1] if q else 'near']+=1;n,f,_=pickw(L,hsh(z,x));H,C=SIZE[f];k=.75+.5*u;add(x,z,n,f,H*k,C*k,'osm')
trees.sort(key=lambda t:(t[1]//400,t[0]));flat=[];px=pz=0
for t in trees:flat+=[t[0]-px,t[1]-pz,*t[2:]];px,pz=t[0],t[1]
# ---------------- light poles ----------------
# 0 path light, 1 street light on an arm, 2 Smartpole, 3 timber pole
lamps=[];nl=Near(8);lc=collections.Counter()
def lamp(p,k,h,why):
    if not inb(p,3) or nl.get(*p,3.5):return
    nl.add(*p);lamps.extend([round(p[0],1),round(p[1],1),k,h]);lc[why,k]+=1
for f in rd('Smart_poles'):lamp(xy(f['geometry']['x'],f['geometry']['y']),2,9,'smart')
P=[(xy(f['geometry']['x'],f['geometry']['y']),f['attributes']) for f in rd('Light_poles')];pn=Near(8)
for p,a in P:pn.add(*p,a)
for f in rd('Lights'):
    a=f['attributes']
    if a['Mounting']!='Pole' or a['Purpose'] not in('Path','Street','Not Applicable'):continue
    p=xy(f['geometry']['x'],f['geometry']['y']);q=pn.get(*p,2.5);h=(q[1]['Height'] or 0) if q else 0;st=a['Purpose']=='Street' or h>6
    lamp(p,1 if st else 0,round(h if 3<=h<=12 else 8 if st else 4.5,1),'lights')
rd2=Near(10)
for t,r in ways:
    if t['highway'] in CAR:
        for a,b in zip(r,r[1:]):
            m=max(1,int(math.dist(a,b)/4))
            for i in range(m+1):rd2.add(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m,1)
for p,a in P:
    h=a['Height'] or 0;st=rd2.get(*p,11);k=3 if a['Material']=='Wood' else 1 if h>6 or st and not 0<h<=5 else 0;lamp(p,k,round(h if 3<=h<=12 else 8 if k else 4.5,1),'poles')
for e in E:
    if e['type']=='node' and T(e).get('highway')=='street_lamp':
        p=W(e);st=rd2.get(*p,9);lamp(p,1 if st else 0,8 if st else 4.5,'osm')
M={'surf':'data:image/png;base64,'+surf,'x':cross,'sp':sp,'t':flat,'lamp':lamps}
j=json.dumps(M,ensure_ascii=False,separators=(',',':'));open(OUT,'w').write('// Trees and light poles: City of Sydney open data (CC BY 4.0, https://data.cityofsydney.nsw.gov.au). Surfaces, crossings and other trees: (c) OpenStreetMap contributors, ODbL 1.0. Built by tools/map/build_streets.py\nwindow.USYD_STREETS='+j+';\n')
print('trees',len(trees),dict(src),'zones',zone.most_common(14));print('forms',collections.Counter(FORMS[sp[t[2]][1]] for t in trees).most_common());print('species',len(sp),'cross',len(cross),dict(cst));print('lamps',len(lamps)//4,dict(lc));print('surfaces',dict(used));print('KB',len(j)//1024,'surf',len(surf)//1024)
