"""Builds assets/map.js from OpenStreetMap extracts (ODbL). See README in this folder.
usage: build_map.py <folder with r1.json to r4.json and map.json> <output map.js>"""
import sys,json,math,base64,io,collections,re
from PIL import Image,ImageDraw
SRC,OUT=sys.argv[1:3];rd=lambda n:json.load(open(f'{SRC}/{n}.json'))
lat0,lon0,K,OX,OZ=-33.886,151.189,111320,17.2,9.8;kx=math.cos(math.radians(lat0))*K
W=lambda p:((p['lon']-lon0)*kx+OX,-(p['lat']-lat0)*K+OZ);ring=lambda g:[W(p) for p in g if p]
B,H,L=(rd(n)['elements'] for n in('r1','r2','r3'));OLD=rd('map')
X0,Z0,X1,Z1=-902.78,-380.0,1180.0,940.0;RES=.75;GW,GH=int((X1-X0)/RES),int((Z1-Z0)/RES)
T=lambda e:e.get('tags',{})
def inside(p,r):
    x,z=p;c=False;j=len(r)-1
    for i in range(len(r)):
        (xi,zi),(xj,zj)=r[i],r[j]
        if(zi>z)!=(zj>z)and x<(xj-xi)*(z-zi)/(zj-zi)+xi:c=not c
        j=i
    return c
def polys(e):
    if e['type']=='way':r=ring(e.get('geometry',[]));return[[r]] if len(r)>3 and r[0]==r[-1] else []
    if e['type']!='relation':return[]
    def join(role):
        S=[ring(m['geometry']) for m in e['members'] if m['role']==role and m.get('geometry')];O=[]
        while S:
            c=S.pop(0)
            while c[0]!=c[-1]:
                for i,s in enumerate(S):
                    if s[0]==c[-1]:c+=s[1:];S.pop(i);break
                    if s[-1]==c[-1]:c+=s[::-1][1:];S.pop(i);break
                else:break
            if len(c)>3 and c[0]==c[-1]:O.append(c)
        return O
    o,h=join('outer'),join('inner');return[[r]+[k for k in h if inside(k[0],r)] for r in o]
area=lambda r:abs(sum(r[i][0]*r[i-1][1]-r[i-1][0]*r[i][1] for i in range(len(r))))/2
cen=lambda r:(sum(a for a,_ in r[:-1])/(len(r)-1),sum(b for _,b in r[:-1])/(len(r)-1))
def simp(r,eps):
    if len(r)<4:return r
    def dp(a):
        (x1,z1),(x2,z2)=a[0],a[-1];L2=math.hypot(x2-x1,z2-z1) or 1;m,k=0,0
        for i in range(1,len(a)-1):
            x,z=a[i];d=abs((x2-x1)*(z1-z)-(x1-x)*(z2-z1))/L2 if a[0]!=a[-1] else math.hypot(x-x1,z-z1)
            if d>m:m,k=d,i
        return dp(a[:k+1])[:-1]+dp(a[k:]) if m>eps else[a[0],a[-1]]
    return dp(r)
inb=lambda r,m=0:any(X0-m<x<X1+m and Z0-m<z<Z1+m for x,z in r)
# ---------------- ground classes: 0 grass 1 paving 2 road 3 turf 4 water 5 building 7 main road ----------------
RGB={0:(0,0,0),1:(255,0,0),2:(0,255,0),3:(0,0,128),4:(0,0,255),5:(250,0,0),7:(0,240,0)}
im=Image.new('P',(GW,GH),0);pal=[0]*768;CI={}
for i,(k,c) in enumerate(RGB.items()):CI[k]=i;pal[i*3:i*3+3]=c
im.putpalette(pal);d=ImageDraw.Draw(im);P=lambda r:[((x-X0)/RES,(z-Z0)/RES) for x,z in r]
def fill(pp,k):
    for q in pp:
        if inb(q[0],50):d.polygon(P(q[0]),fill=CI[k])
def line(r,w,k):
    if not inb(r,50):return
    p=P(r);w=max(2,w/RES);d.line(p,fill=CI[k],width=round(w),joint='curve')
    for x,y in p:d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=CI[k])
pave={'commercial','retail','industrial','construction','brownfield','railway'}
for e in L:
    if T(e).get('landuse') in pave:fill(polys(e),1)
for e in L:
    t=T(e)
    if t.get('landuse') in('grass','recreation_ground','cemetery','religious') or t.get('leisure') in('park','garden','common','playground') or t.get('natural') in('scrub','wood','shrubbery'):fill(polys(e),0)
for e in L:
    if T(e).get('amenity')=='parking' and T(e).get('parking') in(None,'surface'):fill(polys(e),2)
for e in L:
    t=T(e)
    if t.get('leisure')=='pitch':fill(polys(e),3)
    if t.get('natural')=='water' or t.get('leisure')=='swimming_pool' and t.get('location')!='indoor':fill(polys(e),4)
under=lambda t:t.get('tunnel') in('yes','building_passage') or str(t.get('layer','0')).startswith('-') or str(t.get('level','0')).startswith('-') or t.get('indoor')=='yes' or t.get('highway')=='corridor'
ways=[(T(e),ring(e['geometry'])) for e in H if e['type']=='way' and 'highway' in T(e) and e.get('geometry')]
for e in H:
    if T(e).get('highway')=='pedestrian' and not under(T(e)):fill(polys(e),1)
CARS={'trunk':0,'primary':0,'trunk_link':0,'primary_link':0,'secondary':1,'tertiary':1,'secondary_link':1,'residential':2,'unclassified':2,'living_street':2}
def lanes(t):
    k=CARS[t['highway']];o=t.get('oneway')=='yes'
    try:n=int(t['lanes'])
    except(KeyError,ValueError):n=(2 if o else 4)if k==0 else(1 if o else 2)
    return max(1,min(5,n)),int(o)
LW=3.2;rw=lambda t:lanes(t)[0]*LW+(2.4 if CARS[t['highway']]==0 else 1)
roads=[(t,r) for t,r in ways if t['highway'] in CARS and not under(t) and t.get('area')!='yes']
for t,r in roads:line(r,rw(t)+(5.6 if t['highway']!='living_street' else 3),1)# footpaths each side of the street
for t,r in ways:
    k=t['highway']
    if under(t) or t.get('area')=='yes':continue
    if k=='service':line(r,{'driveway':3.2,'alley':3.6,'parking_aisle':5.5}.get(t.get('service'),4.4),2)
for t,r in ways:
    k=t['highway']
    if under(t) or t.get('area')=='yes':continue
    if k in('footway','path','steps','cycleway'):
        try:w=float(t.get('width','').replace('m',''))
        except ValueError:w={'steps':3,'cycleway':2.6}.get(k,2.3)
        if t.get('footway')!='crossing':line(r,min(w,8),1)
    elif k=='pedestrian':line(r,6,1)
for c in(2,1,0):
    for t,r in roads:
        if CARS[t['highway']]==c:line(r,rw(t),1 if t['highway']=='living_street' and 'asphalt' not in t.get('surface','') else 7 if c==0 else 2)
# ---------------- buildings: hand-placed named ones stay, everything else comes from the map ----------------
keep=[b for b in OLD['b'] if b[2]]
STATION={389395206,389395210,389395211,389395214,389395216,389395217,842098644,842098645,842098646,842098647,842098648,1205382756,1205382759,1205382760,1205382761,1205382762,1205382763,1315658627,1241921166,389395208,389395213,632329682,1243188479,1243188480,1243188481,1243188482,1243188484}
MS=1.0;mW,mH=int((X1-X0+400)*MS),int((Z1-Z0+400)*MS);mk=Image.new('L',(mW,mH),0);md=ImageDraw.Draw(mk);MP=lambda r:[((x-X0+200)*MS,(z-Z0+200)*MS) for x,z in r]
for b in keep:
    r=b[3][0];md.polygon(MP(list(zip(r[::2],r[1::2]))),fill=255)
md.rectangle([*MP([(-48,-68)])[0],*MP([(52,64)])[0]],fill=255)# the Quadrangle and Great Hall are modelled by hand
for x0,z0,x1,z1 in[(128,78,139,89),(190,352,240,440)]:pass
STY={'sand':0,'sandP':1,'brick':2,'conc':3,'glass':4,'white':5,'redb':6,'terr':7,'shop':8}
KNOWN={'Badham Building':('sandP',12),'R. D. Watt Building':('brick',12),'J. D. Stewart Building':('brick',12),'Mackie Building':('brick',14),'RC Mills Building':('brick',13),'Edward Ford Building':('brick',16),'Edgeworth-David':('brick',14),'Heydon-Lawrence Building':('brick',11),'McMaster Building':('brick',11),'McMaster Annexe':('brick',9),'W. H. Maze Building':('brick',11),'Old Darlington School':('brick',8),'Science Road Cottage':('brick',5),'F23 Michael Spence Building':('glass',20),'Social Sciences Building (SSB)':('glass',22),'LEES1 Building':('glass',26),'Sydney Nanoscience Hub':('white',15),'The Hub':('white',14),'Eastern Avenue Auditorium':('white',12),'Civil and Mining Engineering':('conc',18),'Electrical Engineering':('conc',22),'Chemical Engineering Building':('conc',16),'Computer Science Building':('glass',18),'International House':('conc',22),'Baxter Lodge':('brick',9),'The Round House':('brick',9),'University of Sydney Footbridge Theatre':('white',11),'Services Building':('conc',12),'Darlington Centre':('terr',9),'Law School Teaching Annex':('conc',8),'Aeronautical Engineering':('conc',12),'Engineering Link Building':('conc',12),'Wallace Theatre':('conc',9),'Gillespie Hall':('brick',10),'Storie Dixon Wing':('brick',14),'Biochemistry & Microbiology':('conc',20)}
out=[];names=[];cano=[];dropped=0
def share(r):
    p=MP(r);x0=max(0,int(min(a for a,_ in p)));y0=max(0,int(min(b for _,b in p)));x1=min(mW-1,int(max(a for a,_ in p))+1);y1=min(mH-1,int(max(b for _,b in p))+1)
    if x1<=x0 or y1<=y0:return 1
    c=Image.new('L',(x1-x0,y1-y0),0);ImageDraw.Draw(c).polygon([(a-x0,b-y0) for a,b in p],fill=255);k=mk.crop((x0,y0,x1,y1));n=s=0
    for a,b in zip(c.tobytes(),k.tobytes()):
        if a:n+=1;s+=b>0
    return s/max(1,n)
hsh=lambda x,z:(int(x*7)*73856093^int(z*7)*19349663)&0xffff
for e in B:
    t=T(e);bt=t.get('building')
    if not bt or e['id'] in STATION or str(t.get('layer','0')).startswith('-') or str(t.get('location',''))=='underground':continue
    for q in polys(e):
        r=q[0];A=area(r);cx,cz=cen(r)
        if A<9 or not(X0-40<cx<X1+60 and Z0-40<cz<Z1+60):continue
        if share(r)>.3:dropped+=1;continue
        try:lv=float(t.get('building:levels','').split(';')[0])
        except ValueError:lv=0
        try:h=float(t.get('height','').replace('m',''))
        except ValueError:h=0
        n=t.get('name','');s0=hsh(cx,cz);sm=A<230
        if bt=='roof' or bt=='carport':cano.append([round(h or 3.4,1),simp(r,.25)]);continue
        if bt in('house','terrace','semidetached_house','detached') or bt in('yes','residential') and A<190 and lv in(0,1,2) and s0%5:st='terr';h=h or{0:7.2,1:4.6,2:7.4}.get(lv,lv*3.3+.8)
        elif bt in('garage','garages','shed','service','hut','kiosk','toilets'):st='conc' if s0%2 else 'brick';h=h or 3.2*max(1,lv)
        elif bt in('retail','pub') or bt=='commercial' and A<320:st='shop';h=h or(lv or 2)*3.7+.8
        elif bt in('church','chapel','cathedral'):st='sand';h=h or 11
        elif bt in('apartments','residential','flats','hotel','dormitory'):st=('redb','brick','white','conc','redb','white')[s0%6];h=h or(lv or 4)*3.1+.6
        elif bt in('commercial','office'):st=('glass','conc','glass','white')[s0%4];h=h or(lv or 4)*3.8
        elif bt in('industrial','warehouse'):st='redb' if s0%3 else 'conc';h=h or max(6,lv*4.2)
        elif bt in('university','college','school','hospital'):st=('conc','brick','white','redb')[s0%4];h=h or(lv or 3)*3.9
        else:st=('brick','redb','conc','white','redb')[s0%5];h=h or(lv or(2 if sm else 3))*3.5
        if n in KNOWN:st,kh=KNOWN[n];h=h if lv else kh
        rr=[simp(x,.18 if sm else .3)[:-1] for x in q if area(x)>4];rr=[x for x in rr if len(x)>2]
        if not rr:continue
        roof=1 if(st=='terr' or t.get('roof:shape') in('gabled','hipped') or bt in('church','chapel'))and len(q)==1 and A<700 else 0
        out.append([STY[st],round(h,1),roof,s0%8,rr])
        if n and(bt in('university','college','hospital','church','school','train_station','library','museum','theatre') or A>900):names.append([n,round(cx),round(cz),round(h,1)])
        for x in q[:1]:fill([[x]],5)
for b in keep:
    r=b[3][0];fill([[list(zip(r[::2],r[1::2]))]],5)
# ---------------- the rail corridor ----------------
RL={34891022,151675670};cs=.5;cx0,cz0,cx1,cz1=-150,300,1240,1260
cm=Image.new('L',(int((cx1-cx0)/cs),int((cz1-cz0)/cs)),0);cd=ImageDraw.Draw(cm);CP=lambda r:[((x-cx0)/cs,(z-cz0)/cs) for x,z in r]
allE=L+B+H+rd('r4')['elements']
for e in allE:
    if e['id'] in RL or e['id']==585998416 and e['type']=='way':
        for q in polys(e):cd.polygon(CP(q[0]),fill=255)
def trace(m):
    """outline of the biggest blob"""
    w,h=m.size;px=m.load();lab={};best=[]
    seen=Image.new('L',(w,h),0);sp=seen.load();blobs=[]
    for y in range(0,h,8):
        for x in range(0,w,8):
            if px[x,y] and not sp[x,y]:
                c=m.copy();ImageDraw.floodfill(c,(x,y),128);n=c.histogram()[128];
                for i,v in enumerate(c.tobytes()):
                    if v==128:sp[i%w,i//w]=1
                blobs.append((n,c))
    R=[]
    for n,c in sorted(blobs,key=lambda b:-b[0]):
        if n<4000:continue
        q=c.load();on=lambda x,y:0<=x<w and 0<=y<h and q[x,y]==128
        s=next((x,y) for y in range(h) for x in range(w) if on(x,y));p,dr=s,0;O=[];D=[(1,0),(0,1),(-1,0),(0,-1)]
        # walk the pixel edges, keeping the blob on the right-hand side
        p=(s[0],s[1])
        while True:
            O.append(p);x,y=p;dx,dy=D[dr]
            f={0:((x,y),(x,y-1)),1:((x-1,y),(x,y)),2:((x-1,y-1),(x-1,y)),3:((x,y-1),(x-1,y-1))}[dr]
            if on(*f[1]):dr=(dr-1)%4
            elif not on(*f[0]):dr=(dr+1)%4;O.pop();
            else:p=(x+dx,y+dy)
            if p==s and len(O)>3:break
            if len(O)>200000:raise SystemExit('trace')
        R.append(simp([(cx0+x*cs,cz0+y*cs) for x,y in O]+[(cx0+O[0][0]*cs,cz0+O[0][1]*cs)],.7)[:-1])
    return R
cut=trace(cm);print('cut outlines',[len(c) for c in cut])
def absr(b):return [(x,z) for x,z in b[4][0][:-1]] if b[4][0][0]==b[4][0][-1] else b[4][0]
hut=[b for b in out if any(inside(cen(b[4][0]+b[4][0][:1]),c) for c in cut)]
for b in hut:print('in the cutting:',[round(v) for v in cen(b[4][0]+b[4][0][:1])],round(area(b[4][0])),'m2')
out=[b for b in out if b not in hut]
# ---------------- trees, lamps, benches ----------------
old=OLD['t'];tr=[(old[i],old[i+1]) for i in range(0,len(old),2)];cell=collections.defaultdict(list)
for p in tr:cell[int(p[0]//6),int(p[1]//6)].append(p)
def near(p,r=3.2):
    if 35<p[0]<135 and -105<p[1]<335:return True# the clubs fair stands here; its trees were already mapped
    a,b=int(p[0]//6),int(p[1]//6);return any(math.dist(p,q)<r for i in(-1,0,1) for j in(-1,0,1) for q in cell[a+i,b+j])
nt=0
for e in L:
    if T(e).get('natural')=='tree' and e['type']=='node':
        p=W(e)
        if X0<p[0]<X1 and Z0<p[1]<Z1 and not near(p):tr.append(p);cell[int(p[0]//6),int(p[1]//6)].append(p);nt+=1
    if T(e).get('natural')=='tree_row' and e.get('geometry'):
        r=ring(e['geometry'])
        for a,b in zip(r,r[1:]):
            n=int(math.dist(a,b)//8)
            for i in range(n+1):
                p=(a[0]+(b[0]-a[0])*i/max(1,n),a[1]+(b[1]-a[1])*i/max(1,n))
                if X0<p[0]<X1 and Z0<p[1]<Z1 and not near(p,5):tr.append(p);cell[int(p[0]//6),int(p[1]//6)].append(p);nt+=1
OB=(-902.78,-360.5,781.4,749.3);new=lambda p:X0<p[0]<X1 and Z0<p[1]<Z1 and not(OB[0]<p[0]<OB[2] and OB[1]<p[1]<OB[3])
extra={'bench':[],'lamp':[],'bin':[],'tap':[],'bus':[]}
for e in L+H:
    t=T(e)
    if e['type']!='node':continue
    p=W(e);k={'bench':'bench','waste_basket':'bin','drinking_water':'tap'}.get(t.get('amenity')) or('lamp' if t.get('highway')=='street_lamp' else 'bus' if t.get('highway')=='bus_stop' else None)
    if k=='bus' and X0<p[0]<X1 and Z0<p[1]<Z1:extra['bus'].append([round(p[0],1),round(p[1],1),t.get('name','')])
    elif k and new(p):
        a=99
        if t.get('direction','').isdigit():a=round(math.radians(180-int(t['direction'])),2)
        extra[k]+=[round(p[0],1),round(p[1],1)]+([a] if k=='bench' else[0] if k in('lamp','bin') else[])
# ---------------- roads for traffic ----------------
key=lambda p:(round(p[0],1),round(p[1],1));cnt=collections.Counter()
mr=[(t,[key(p) for p in r]) for t,r in roads if t['highway']!='living_street' and inb(r,0)]
for t,r in mr:
    for p in r:cnt[p]+=1
    cnt[r[0]]+=1;cnt[r[-1]]+=1
nid={};N=lambda p:nid.setdefault(p,len(nid));rn=[''];rows=[]
for t,r in mr:
    if t.get('oneway')=='-1':r=r[::-1];t={**t,'oneway':'yes'}
    c=CARS[t['highway']];l,o=lanes(t);nm=t.get('name','')
    if nm not in rn:rn.append(nm)
    cur=[r[0]]
    for i,p in enumerate(r[1:],1):
        cur.append(p)
        if cnt[p]>1 or i==len(r)-1:rows.append([nm,c,l,o,cur]);cur=[p]
# join plain two-way continuations so signs, lane lines and cars run smoothly
ends=collections.defaultdict(list)
for w in rows:ends[w[4][0]].append(w);ends[w[4][-1]].append(w)
for p in list(ends):
    while True:
        E=[w for w in ends[p] if w is not None]
        if len(E)!=2 or E[0] is E[1] or E[0][:4]!=E[1][:4]:break
        a,b=E
        if a[4][-1]!=p:a,b=b,a
        if a[4][-1]!=p:
            if a[3]:break
            a[4]=a[4][::-1]
        if b[4][0]!=p:
            if b[3]:break
            b[4]=b[4][::-1]
        if a[4][0]==b[4][-1]:break
        q=b[4][-1];a[4]=a[4]+b[4][1:];ends[p]=[];ends[q]=[a if w is b else w for w in ends[q]];rows=[w for w in rows if w is not b];break
rn=sorted(set(w[0] for w in rows));rows=[w for w in rows if sum(math.dist(a,b) for a,b in zip(w[4],w[4][1:]))>.5];nid={}
for w in rows:N(w[4][0]);N(w[4][-1])
rw2=[[rn.index(w[0]),w[1],w[2],w[3],nid[w[4][0]],nid[w[4][-1]]]+[round(v,1) for p in simp(w[4],.25) for v in p] for w in rows]
def nearest(p):
    b=(1e9,0)
    for i,w in enumerate(rows):
        for a,c in zip(w[4],w[4][1:]):
            dx,dz=c[0]-a[0],c[1]-a[1];l=dx*dx+dz*dz or 1;u=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/l));D=math.hypot(p[0]-a[0]-dx*u,p[1]-a[1]-dz*u)
            if D<b[0]:b=(D,i)
    return b
X=[]
for e in H:
    t=T(e)
    if e['type']=='node' and t.get('highway') in('crossing','traffic_signals') and inb([W(e)]):
        sg=t.get('crossing')=='traffic_signals' or t.get('crossing:signals')=='yes';z=t.get('crossing') in('zebra','marked','uncontrolled') and t.get('crossing:markings')!='no'
        if t.get('highway')=='traffic_signals' and not sg or not(sg or z):continue
        p=W(e);D,i=nearest(p)
        if D<1.2 and all(math.dist(p,q[:2])>(5 if q[2]==i else 0) for q in X):X.append([round(p[0],1),round(p[1],1),i,int(sg)])
# ---------------- where people walk ----------------
inC=lambda p:any(inside(p,c) for c in cut)
bm=im.load();cls=lambda p:bm[min(GW-1,max(0,int((p[0]-X0)/RES))),min(GH-1,max(0,int((p[1]-Z0)/RES)))]
nodes={};adj=set()
def node(p):return nodes.setdefault((round(p[0]*2),round(p[1]*2)),len(nodes))
def seg(a,b):
    n=max(1,math.ceil(math.dist(a,b)/13));prev=None
    pts=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
    for u,v in zip(pts,pts[1:]):
        m=max(2,math.ceil(math.dist(u,v)/.75));ok=True
        for i in range(m+1):
            p=(u[0]+(v[0]-u[0])*i/m,u[1]+(v[1]-u[1])*i/m)
            if not(X0+4<p[0]<X1-4 and Z0+4<p[1]<Z1-4) or cls(p) in(CI[5],CI[4]) or inC(p):ok=False;break
        if ok:
            i,j=node(u),node(v)
            if i!=j:adj.add((min(i,j),max(i,j)))
for t,r in ways:
    if under(t) or t.get('access') in('private','no') or t.get('area')=='yes':continue
    k=t['highway']
    if k in('footway','path','pedestrian','steps','living_street') or k=='cycleway' and t.get('foot') in('yes','designated') or k=='service' and t.get('service') not in('driveway','parking_aisle'):
        for a,b in zip(r,r[1:]):seg(a,b)
# keep the parts that hang together
g=collections.defaultdict(list)
for a,b in adj:g[a].append(b);g[b].append(a)
seen={};parts=[]
for s in g:
    if s in seen:continue
    st=[s];seen[s]=1;c=[]
    while st:
        u=st.pop();c.append(u)
        for v in g[u]:
            if v not in seen:seen[v]=1;st.append(v)
    parts.append(c)
parts.sort(key=len,reverse=True);good={u for c in parts if len(c)>=14 for u in c};pos={v:k for k,v in nodes.items()}
order=sorted(good,key=lambda u:(pos[u][1]//16,pos[u][0]));ix={u:i for i,u in enumerate(order)};E2=sorted((min(ix[a],ix[b]),max(ix[a],ix[b])) for a,b in adj if a in good and b in good)
gn=[];px=pz=0
for u in order:x,z=pos[u];gn+=[x-px,z-pz];px,pz=x,z
ge=[];pa=0
for a,b in E2:ge+=[a-pa,b-a];pa=a
# ---------------- rails and platforms near Redfern ----------------
rail=[]
for e in H:
    t=T(e)
    if e['type']=='way' and t.get('railway')=='rail' and e.get('geometry') and not str(t.get('layer','0')) in('-3','-5','-4'):
        r=ring(e['geometry'])
        if any(300<x<1240 and 300<z<1250 for x,z in r) and any(inC(p) for p in r):rail.append([t.get('ref',''),[round(v,1) for p in simp(r,.12) for v in p]])
# ---------------- Redfern Station: outlines as mapped, in metres ----------------
ALL={}
for e in allE:
    k=(e['type'],e['id'])
    if k not in ALL or len(str(e))>len(str(ALL[k])):ALL[k]=e
flat=lambda r:[round(v,1) for p in r for v in p]
wy=lambda i:flat(ring(ALL['way',i]['geometry'])[:-1] if ring(ALL['way',i]['geometry'])[0]==ring(ALL['way',i]['geometry'])[-1] else ring(ALL['way',i]['geometry']))
tag=lambda k,v:[(T(e),W(e)) for e in ALL.values() if e['type']=='node' and 'lat' in e and T(e).get(k)==v and 795<W(e)[0]<1010 and 610<W(e)[1]<860]
R9=[ring(e['geometry']) for e in ALL.values() if e['type']=='way' and T(e).get('railway')=='rail' and e.get('geometry')]
at=collections.defaultdict(list);key1=lambda p:(round(p[0],2),round(p[1],2))
for i,r in enumerate(R9):
    for j,p in enumerate(r):at[key1(p)].append((i,j))
def run(p,q):
    '''follow the rails from p towards q, taking the straightest line at every set of points'''
    o=[p,q]
    while -100<o[-1][0]<1400 and -200<o[-1][1]<1300:
        a,b=o[-2:];hx,hz=b[0]-a[0],b[1]-a[1];hl=math.hypot(hx,hz) or 1;best=(.86,None)
        for i,j in at[key1(b)]:
            for k in(j-1,j+1):
                if 0<=k<len(R9[i]):
                    c=R9[i][k];dx,dz=c[0]-b[0],c[1]-b[1];l=math.hypot(dx,dz) or 1;v=(dx*hx+dz*hz)/l/hl
                    if v>best[0]:best=(v,c)
        if best[1] is None or len(o)>900:break
        o.append(best[1])
    return o
track={}
for e in ALL.values():
    t=T(e)
    if e['type']=='node' and t.get('railway')=='stop' and t.get('name')=='Redfern' and t.get('local_ref'):
        p=W(e);r=min(R9,key=lambda r:min(math.dist(p,q) for q in r));j=min(range(len(r)),key=lambda j:math.dist(r[j],p))
        A=run(r[j],r[j+1]) if j+1<len(r) else [r[j]];Bk=run(r[j],r[j-1]) if j else [r[j]]
        if len(A)<2:A=run(r[j-1],r[j])[1:]
        if len(Bk)<2:Bk=run(r[j+1],r[j])[1:]
        L=Bk[::-1]+A[1:]
        if L[0][0]>L[-1][0]:L=L[::-1]
        track[t['local_ref']]=[round(p[0],1),round(p[1],1)]+flat(simp(L,.08))
plat={}
for e in ALL.values():
    t=T(e)
    if t.get('railway')=='platform' and t.get('ref') and e['type'] in('way','relation'):
        for q in polys(e):
            c=cen(q[0])
            if 760<c[0]<1010 and 620<c[1]<860:plat[t['ref']]=flat(q[0][:-1])
steps=[[round(int(t.get('step_count',0) or 0)),t.get('level',''),wy(i)] for i,t in ((e['id'],T(e)) for e in ALL.values() if e['type']=='way' and T(e).get('highway')=='steps' and e.get('geometry')) if all(795<x<1000 and 620<z<765 for x,z in ring(ALL['way',i]['geometry'])) and i!=1115441331]
stn={'lawson':wy(389395206),'link':wy(842098648),'gibbons':wy(389395216),'south':wy(1205382756),'evel':wy(632329682),'yard':wy(1205382757),'under':wy(944470621),
 'roofs':[wy(i) for i in(842098644,842098645,842098646,842098647,389395210)],'stairRoofs':[wy(i) for i in(1205382759,1205382760,1205382761,1205382762)],
 'brick':[wy(i) for i in(389395211,389395213,389395214,389395217,389395208,1243188484)],'huts':[wy(i) for i in(1243188479,1243188480,1243188481,1243188482)],
 'plat':plat,'steps':steps,'lifts':[[int(t['ref'].split()[1]),round(p[0],1),round(p[1],1),t['description']] for t,p in tag('highway','elevator')],
 'gates':[[round(p[0],1),round(p[1],1)] for t,p in tag('barrier','turnstile')],'bench':[[round(p[0],1),round(p[1],1)] for t,p in tag('amenity','bench') if t.get('level')=='-1'],'track':track}
print('station: platforms',sorted(plat),'steps',len(steps),'lifts',len(stn['lifts']),'gates',len(stn['gates']),'tracks',{k:(len(v)//2,v[2:4],v[-2:]) for k,v in sorted(track.items())})
buf=io.BytesIO();im.save(buf,'PNG',optimize=True);png=base64.b64encode(buf.getvalue()).decode()
dm=lambda r:[round(v*10) for p in r for v in p]
def delta(r):
    o=[];x=z=0
    for a,b in r:a,b=round(a*10),round(b*10);o+=[a-x,b-z];x,z=a,b
    return o
bl=[[s,h,rf,v]+[delta(x) for x in q] for s,h,rf,v,q in out]
M={'g':[X0,Z0,X1-X0,Z1-Z0,GW,GH],'keep':keep,'n':OLD['n'],'b':bl,'can':[[h,delta(r[:-1])] for h,r in cano],'names':names,'t':[round(v,1) for p in tr for v in p],'png':'data:image/png;base64,'+png,'gn':gn,'ge':ge,'roads':{'n':rn,'w':rw2,'x':X},'cut':[[round(v,1) for p in c for v in p] for c in cut],'rail':rail,'extra':extra,'stn':stn}
s=json.dumps(M,ensure_ascii=False,separators=(',',':'));open(OUT,'w').write('// Map data (c) OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright). Built by tools/map/build_map.py\nwindow.USYD_MAP='+s+';\n')
im.convert('RGB').save(SRC+'/ground_new.png')
print('buildings',len(out),'kept',len(keep),'overlapping old',dropped,'canopies',len(cano),'names',len(names),'trees +',nt,'=',len(tr),'png',len(png)//1024,'KB','roads',len(rows),'crossings',len(X),sum(q[3] for q in X),'nodes',len(order),'edges',len(E2),'parts',[len(c) for c in parts[:6]],'rail',len(rail),'total',len(s)//1024,'KB')
