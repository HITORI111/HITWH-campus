"""Terrain context from clipped public data. No street address or gameplay
collider is generated outside the playable area. Estimation only.
Local +X is the plan's right edge; +Z is towards the main gate.
"""
from functools import lru_cache
from collections import defaultdict
import json,math
import numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter,map_coordinates
from rasterio.features import rasterize
from rasterio.transform import Affine
from rasterio.warp import reproject,Resampling,transform
import rasterio as rio
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from shapely import contains_xy,prepare
from geo import ROOT,to_local,gps,boundary,c,s
DATA=ROOT/'sources/vista'
U,V=-2350.,-2900.
COUNT=2048
PITCH=2.5
CHART=Affine(PITCH,0.,U,0.,PITCH,V)
RADIUS=1020.
LIMIT=box(-2010,-2180,1690,1460)
WIDTH={'primary':18.4,'secondary':14.3,'tertiary':10.2,'tertiary_link':6.3,
       'secondary_link':6.1,'residential':6.62,'service':5.46,'unclassified':7.1}
@lru_cache(None)
def features():
    ways=json.loads((DATA/'context.json').read_text())['ways']
    return {v['id']:(v['tags'],[to_local(x,z)for x,z in v['points']]) for v in ways}
@lru_cache(None)
def mainland():
    flow=[]
    for i in [15240540,379500266,379500276,1221817718,15240673]:
        line=features()[i][1]
        if flow:assert flow[-1]==line[0]
        flow.extend(line if not flow else line[1:])
    p=Polygon([*flow,(-4520.,3721.),(5025.,3721.),(5025.,-2900.)]).buffer(0)
    assert p.contains(Point(0.,0.)) and p.contains(boundary) and not p.contains(Point(-1150.,-540.))
    prepare(p)
    return p

def fit_coast(h):
    """Flatten the distant marine DSM, never sculpt a walkable surface from
    a coastline. The 5m coarse shore has a continuous transition outside."""
    z,x=np.mgrid[-1850:1301:5,-1550:1351:5]
    land=contains_xy(mainland(),x,z)
    d=distance_transform_edt(land)*5.
    blend=np.clip((d-1.)/26.,0.,1.)
    around=boundary.buffer(12.3)
    prepare(around)
    protected=contains_xy(around,x,z)
    blend=np.maximum(blend,1.-np.clip(distance_transform_edt(~protected)*5./18.,0.,1.))
    # 10 m high-water samples can be adjacent to the coastal road. A
    # 2-D smoothstep over the signed distance keeps sea pixels level.
    h[:]=.1+(h-.1)*(blend*blend*(3.-2.*blend))
@lru_cache(None)
def roads():
    out={}
    for i,(tags,line)in features().items():
        road=tags.get('highway')
        if road not in WIDTH or tags.get('area')=='yes' or tags.get('tunnel'):continue
        way=LineString(line)
        if boundary.contains(way):continue
        q=way.difference(boundary.buffer(-3.)).intersection(LIMIT.buffer(330))
        if q.is_empty or q.length<2.:continue
        width=WIDTH[road]
        if tags.get('lanes','').isdigit():
            width=max(width*.56,min(width*1.38,int(tags['lanes'])*3.37+1.46))
        out[i]=(q,width,road)
    return out
@lru_cache(None)
def parcels():
    out=[]
    for i,(tags,pts) in features().items():
        if 'building' not in tags or len(pts)<4 or pts[0]!=pts[-1]:continue
        p=Polygon(pts)
        if not p.is_valid:p=p.buffer(0)
        if p.geom_type!='Polygon' or p.is_empty or p.area<29. or p.area>22000.:continue
        if not LIMIT.contains(p) or not mainland().covers(p) or p.distance(boundary)>RADIUS or p.distance(boundary)<2.1:continue
        out.append((i,tags,p))
    return out
@lru_cache(None)
def optics(day,res=5.):
    n=int(COUNT*PITCH/res)
    dst=np.zeros((3,n,n),'f')
    lon,lat=gps(U,V)
    transform0=Affine(c*res/88400,-s*res/88400,lon,-s*res/111000,-c*res/111000,lat)
    with rio.open(DATA/(day+'.tif'))as f:
        reproject(f.read(),dst,src_transform=f.transform,src_crs=f.crs,dst_transform=transform0,
            dst_crs='EPSG:4326',resampling=Resampling.bilinear)
        tags=f.tags()
    return dst,tags

def sample(image,x,z,method=1):
    scale=image.shape[-1]/(COUNT*PITCH)
    return map_coordinates(image,[(z-V)*scale-.5,(x-U)*scale-.5],order=method,mode='nearest')

def polygons(p):
    if p.geom_type=='Polygon':yield p
    else:
        for q in getattr(p,'geoms',[]):
            if q.geom_type=='Polygon':yield q
def roadbed():
    p=unary_union([line.buffer(.5*w,quad_segs=4)for line,w,_ in roads().values()])
    prepare(p)
    return p
def index():
    # Ignore an older outline that sits on a public right of way or is
    # duplicated by newer geometry. Keep differences explicit in the log.
    asphalt=roadbed()
    out=[]
    rejected=[]
    from shapely import STRtree
    footprints=[item[2]for item in parcels()]
    tree=STRtree(footprints)
    ids=set()
    for i,tags,g in parcels():
        p=orient(g.simplify(.69,preserve_topology=True),1)
        code=''
        for j in tree.query(p,predicate='intersects'):
            other=parcels()[j][0]
            if other not in ids:continue
            if p.intersection(footprints[j]).area>2.:code='overlap';break
        if not code and asphalt.intersects(p):
            if asphalt.intersection(p).area>.64:code='street'
        if code:
            rejected.append([i,code]);continue
        ids.add(i)
        out.append((i,tags,p))
    return out,rejected

def field(day):
    img,meta=optics(day,2.5)
    azimuth=math.radians(float(meta['sun_azimuth'])-26.)
    # The satellite solar azimuth is clockwise from geographic north.
    d=np.array([-math.sin(azimuth),math.cos(azimuth)])
    east=np.array([d[1],-d[0]])
    basis=np.stack([east,d],axis=1)
    sun=math.tan(math.radians(float(meta['sun_elevation'])))
    hsv=.268*img[0]+.559*img[1]+.173*img[2]
    return img,hsv,basis,sun

def profile(geo,f):
    """Project a family of parallel rays in the shadow direction from the
    down-sun silhouette. Ignore rays without both a trough and a recovery.
    One 10m pixel may mix several buildings; use only broad bands."""
    img,hsv,m,sun=f
    poly=np.array(geo.exterior.coords)@m
    mn,mx=poly[:,0].min(),poly[:,0].max()
    if mx-mn<5:return 0.,0,0.,np.zeros(3)
    side=np.linspace(mn+.94,mx-.94,max(5,round((mx-mn)/3.92)))
    front=np.full(len(side),-np.inf)
    back=np.full(len(side),np.inf)
    for (a,z),(b,q) in zip(poly,poly[1:]):
        if abs(b-a)<.0001:continue
        t=(side-a)/(b-a)
        mask=(t>=0)&(t<=1.)
        y=z+(q-z)*t[mask]
        front[mask]=np.maximum(y,front[mask])
        back[mask]=np.minimum(y,back[mask])
    atroof=np.array([side,(front+back)*.5]).T@m.T
    roof=np.median([sample(image,*atroof.T)for image in img],axis=1)
    if roof.max()<3.:return 0.,0,0.,np.zeros(3)
    along=np.arange(1.,max(80.,93./sun),2.)
    points=(np.stack([np.broadcast_to(side[:,None],(len(side),len(along))),front[:,None]+along[None,:]],axis=-1)@m.T)
    col=sample(hsv,points[:,:,0],points[:,:,1])
    # At least two samples per ray. Do not interpret a completely dark,
    # long strip as a measurement if there is no return to daylight.
    imin=np.argmin(col[:,:7],axis=1)
    minima=col[np.arange(len(side)),imin]
    threshold=np.clip(minima+29.,48.,74.)
    end=(col>=threshold[:,None])&(np.arange(len(along))>imin[:,None]+1)
    idx=np.argmax(end,axis=1)
    selected=(idx>0)&(minima<55.)&(abs(col[:,0]-minima)<98.)
    dist=along[idx]
    heights=dist[selected]*sun
    count=len(heights)
    if count<3 or count<.24*len(side):return 0.,count,0.,roof
    h=float(np.quantile(heights,.496))
    agreement=float(np.mean(np.abs(heights-h)<max(5.8,h*.345)))
    return h,count,agreement,roof

def profiles(groups):
    a,b=field('20260929'),field('20261130')
    results=[]
    for i,tags,shape in groups:
        x,z=shape.centroid.coords[0]
        hs,ns,cs,rs=profile(shape,a)
        hw,nw,cw,rw=profile(shape,b)
        valid_s=hs>0. and cs>.427
        valid_w=hw>0. and cw>.429
        ratio=max(hw,hs)/max(3.,min(hw,hs))
        if valid_s and valid_w and ratio<1.85:
            h=.36*hs+.64*hw
            kind='two'
        elif valid_w and nw>=5 and cw>=.582:
            h=hw
            kind='nov'
        elif valid_s and ns>=5 and cs>=.655:
            h=hs
            kind='sep'
        else:
            h=.0;kind=''
        results.append(dict(id=i,shape=shape,x=x,z=z,source=kind,metres=h,roof=(rs+rw)*.5,
                            sep=[hs,ns,cs],nov=[hw,nw,cw]))
    return results

def assign(measured):
    """Height classes for distant silhouettes. Return nothing on isolated
    unsupported parcels. Per-building storeys cannot be read at 10 m."""
    from scipy.spatial import cKDTree
    trusted=[]
    for r in measured:
        p=r['shape']
        red,green,blue=r['roof']
        a,b=p.minimum_rotated_rectangle.exterior.coords[:2]
        length=math.dist(a,b)
        r['width']=min(length,p.minimum_rotated_rectangle.area/max(length,.02))
        r['terracotta']=bool(red>green+12.5 and red>blue+11.)
        r['ratio']=float(p.area/p.minimum_rotated_rectangle.area)
        r['large']=bool(p.area>275 and r['width']>8.71)
        direct=r['source']
        if direct=='two':r['metres']=.721*r['nov'][0]+.279*r['sep'][0]
        if direct and r['large']:trusted.append(r)
    tree=cKDTree([(r['x'],r['z'])for r in trusted])
    for r in measured:
        x,z=r['x'],r['z']
        p=r['shape']
        red,green,blue=r['roof']
        high=0.
        direct=r['metres']
        same=tree.query_ball_point((x,z),172.)
        crowd=[trusted[j]['metres']for j in same if .38<trusted[j]['shape'].area/p.area<2.6]
        basis='band'
        if r['source']=='two' and min(r['nov'][0],r['sep'][0])>43. and p.area>400 and r['width']>12.:
            basis='long-shadow'
            high=np.clip(round(direct/6.)*6,48.,72.)
        elif p.area<84 or r['width']<6.15:
            if max(red,green,blue)<63 or p.distance(boundary)>370:continue
            high=4.15
            basis='ancillary'
        elif x>250 and -315<z<410 and p.area>324 and max(red,green,blue)>60:
            # The warm mid-rise rows opposite the campus in photos 02, 03.
            high=33. if r['large'] else 20.
            if r['source']=='two' and direct>32.:high=39.
            basis='east-rows'
        elif (z>410 and z<633 and -440<x<208) or (x<-440 and -310<z<275):
            # Pale repeated pitched blocks in aerials 02 and 03.
            high=(18.52 if p.area>282 else 12.5)
            basis='street-rows'
        elif r['source']=='two' and r['large']:
            high=round(np.clip(direct,12,39)/3.)*3.
            basis='two'
        elif len(crowd)>=3:
            high=round(np.clip(np.median(crowd),9.,33.)/3.)*3.
            if p.area<250:high=min(15.,high)
            basis='nearby'
        elif direct>0.:
            high=round(np.clip(direct,9.,24.)/3.)*3.
            basis='single'
        else:
            continue
        if r['terracotta'] and r['width']<17. and basis not in ['long-shadow','east-rows']:
            high=min(21.,high)
        r.update(height=float(high),kind=basis,gable=bool(r['terracotta'] and r['ratio']>.915 and high<=26.))
        yield r

def arrays(context):
    """Build a semantic mask from the two registered images. No downloaded
    tile is drawn on the landscape. The channels encode vegetation, roads,
    signed coastal distance and the inner campus exclusion mask."""
    def burn(features):
        return rasterize(features,out_shape=(COUNT,COUNT),transform=CHART,fill=0,dtype='uint8')
    land=burn([(mainland(),1)]).astype(bool)
    water=distance_transform_edt(~land).astype('f')
    dry=distance_transform_edt(land).astype('f')
    shore=((dry-water)*PITCH)/66.+.42
    # Beach strips follow the OSM polygons, not the DEM's coast-wide blur.
    beach=burn([(Polygon(pts).buffer(0),1)for tags,pts in features().values() if tags.get('natural')=='beach' and len(pts)>3])
    shore[beach>0]=np.clip(shore[beach>0],.455,.556)
    # The gate camera sees these markings even outside the school parcel.
    # Continue the local drawn white shoulder until the end of its taper.
    mask=burn([(boundary.buffer(1.21),1),(box(-17.,384.,17.,439.),1)]).astype(bool)
    fade=np.clip((distance_transform_edt(~mask)*PITCH-2.1)/7.4,0.,1.)
    mid=sorted([(q.buffer(width*.5,quad_segs=5),round(min(221,141.+width*5)))for q,width,_ in roads().values()],key=lambda z:z[-1])
    edge=burn([(q.buffer(1.73,quad_segs=4),79) for q,_ in mid]+mid).astype('f')/255.
    edge[~land]=0.
    shadow=burn([(r['shape'].buffer(1.23),1)for r in context])
    shade=gaussian_filter(shadow.astype('f'),1.004)
    summer,_=optics('20260929',PITCH);winter,_=optics('20261130',PITCH)
    r,g,b=summer
    green=np.clip((g*2.-r-b-1.)/36.,0.,1.)
    cool=np.clip((winter[1]*2.-winter[0]-winter[2])/25.,0.,1.)
    green=green*.804+cool*.196
    forest=burn([(Polygon(pts).buffer(0),1)for t,pts in features().values()
                  if len(pts)>3 and (t.get('landuse')=='forest' or t.get('natural')=='wood')])
    green=np.maximum(green,forest*.65)
    green=np.where((g<=.1)&(forest==0),.317,green)
    lush=gaussian_filter(green,.835)*(1.-.89*shade)
    # A slight negative code near external wall bases gives contact shade.
    rgb=np.stack([.088+.91*lush,edge*.9+.073*(1.-shade),np.clip(shore,0,1),fade],axis=-1)
    return (np.clip(rgb,0.,1.)*255.+.5).astype('u1')

def draw_wall(b,rec,base,shade,x,z,anchor):
    from roofs import faces
    p=rec['shape']
    floors=max(1,min(23,round(rec['height']/3.19)))
    top=base+rec['height']
    gable=rec['gable']
    roof='b5806b' if rec['terracotta'] else 'aaa9a0'
    if rec['roof'][2]>rec['roof'][0]+16:roof='8098aa'
    if rec['kind']=='east-rows':shade='dfbb92'
    def q(pt,h):return (pt[0]-x,h-anchor,pt[1]-z)
    for corners in faces(p):
        b.tri(*[q(u,top) for u in reversed(corners)],roof,0)
    raw=list(p.exterior.coords)
    near=p.distance(boundary)<145. and rec['height']>=8.
    for a,c in zip(raw,raw[1:]):
        length=math.dist(a,c)
        w=max(1,round(length/3.17))
        if length<4.27:w=0
        b.quad(q(c,base-18.),q(a,base-18.),q(a,base),q(c,base),'989490',0)
        # UV is measured in approximate window pitches, not scaled to a
        # texture scraped from a photograph. These are far-only shapes.
        v=[q(c,base),q(a,base),q(a,top),q(c,top)]
        b.triangle(*v[:3],shade,6,(0,0),(w,0),(w,floors))
        b.triangle(v[0],v[2],v[3],shade,6,(0,0),(w,floors),(0,floors))
        b.quad(q(c,top),q(a,top),q(a,top+.34),q(c,top+.34),'eee8da',0)
        if near and length>4.1:
            nx,nz=(c[1]-a[1])/length,(a[0]-c[0])/length
            def at(p,h,extent):
                X,Y,Z=q(p,h)
                return X+extent*nx,Y,Z+extent*nz
            for floor in range(floors+1):
                h=base+floor*rec['height']/floors
                r=.166 if floor!=floors else .361
                tone='e8e6da'if floor else 'a59c92'
                b.quad(at(c,h-.087,r),at(a,h-.087,r),at(a,h+.024,r),at(c,h+.024,r),tone,0)
                b.quad(at(a,h+.024,r),at(a,h+.024,0.),at(c,h+.024,0.),at(c,h+.024,r),tone,0)
            if length>19.:
                for j in range(3,w,4):
                    pts=[tuple(np.add(a,np.subtract(c,a)*k/w))for k in (j-.024,j+.024)]
                    b.quad(at(pts[1],base,.126),at(pts[0],base,.126),
                           at(pts[0],top,.126),at(pts[1],top,.126),'9e9589',0)
    if not gable:return
    a,c,d,e=list(orient(p.minimum_rotated_rectangle,1).exterior.coords)[:4]
    if math.dist(a,c)>math.dist(c,d):a,c,d,e=c,d,e,a
    mid=lambda t,r:tuple((u+v)*.5 for u,v in zip(t,r))
    rise=min(2.78,math.dist(a,c)*.141)
    m=q(mid(a,c),top+rise)
    n=q(mid(d,e),top+rise)
    b.tri(q(c,top),q(a,top),m,shade,0);b.tri(q(e,top),q(d,top),n,shade,0)
    b.quad(q(a,top+.22),q(e,top+.22),n,m,'b46140',0)
    b.quad(q(d,top+.22),q(c,top+.22),m,n,'a55438',0)

def skirt(b):
    """Join a visual-only 20 m horizon mesh to each 10 m vertex at
    the edge of the physics terrain. Sample the original public GLO-30.
    """
    from scipy.spatial import Delaunay
    from scipy.interpolate import RegularGridInterpolator
    side=20.
    x0,z0=-2310.,-2870.
    cols,rows=240,246
    height=np.zeros((rows,cols),'f')
    lon,lat=gps(x0-side*.5,z0-side*.5)
    trans=Affine(c*side/88400,-s*side/88400,lon,-s*side/111000,-c*side/111000,lat)
    with rio.open(ROOT/'sources/N37_00_E122_00_DEM.tif')as src:
        reproject(src.read(1),height,src_transform=src.transform,src_crs=src.crs,
            dst_transform=trans,dst_crs='EPSG:4326',resampling=Resampling.bilinear)
    height=gaussian_filter(height,1.352)
    zz,xx=np.mgrid[:rows,:cols]
    xx=xx*side+x0
    zz=zz*side+z0
    domain=contains_xy(mainland(),xx,zz)
    height[~domain]=.1
    low=RegularGridInterpolator((zz[:,0],xx[0,:]),height,bounds_error=False,fill_value=0.)
    def floor(x,z):
        if -1549<=x<=1349 and -1849<=z<=1299:return b.ground(x,z)
        return float(low([z,x])[0])
    grid=(xx< -1550)|(xx>1350)|(zz< -1850)|(zz>1300)
    edge=[(u,v)for u in range(-1550,1351,10) for v in (-1850,1300)]
    edge.extend([(u,v)for v in range(-1840,1300,10)for u in (-1550,1350)])
    yz=np.array(edge)
    point=np.c_[xx[grid],zz[grid]]
    xy=np.r_[point,yz]
    alt=b.height[::2,::2][((yz[:,1]+1850)/10).astype('i'),((yz[:,0]+1550)/10).astype('i')]
    y=np.r_[height[grid],alt]
    faces=Delaunay(xy).simplices
    center=xy[faces].mean(1)
    outside=(center[:,0]<-1550)|(center[:,0]>1350)|(center[:,1]<-1850)|(center[:,1]>1300)
    # Delaunay is CCW in X,Z. Godot uses clockwise triangles.
    idx=faces[outside]
    p=np.column_stack((xy[:,0],y,xy[:,1]))
    n=np.zeros_like(p)
    a0,b0,c0=np.moveaxis(p[idx],1,0)
    normal=np.cross(c0-a0,b0-a0)
    assert (normal[:,1]>0.).all()
    for v in idx.T:np.add.at(n,v,normal)
    n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],.0001)
    o=b.node('outer-ground','校外地形延伸',0,0,'landscape')
    o['pos']=[0.,0.,0.]
    o['verts']=np.column_stack((p,n,np.zeros((len(p),6))))[idx.ravel()].astype('<f4')
    o.update(edges=len(edge),triangles=len(idx))
    print('Horizon',len(edge),'matching border samples',len(idx),'faces')
    return floor

def model(b,output):
    import zlib
    from collections import Counter
    available,rejected=index()
    stats=profiles(available)
    visible=list(assign(stats))
    floor=skirt(b)
    tag=arrays(visible)
    (output/'vista.bin').write_bytes(zlib.compress(tag.tobytes(),5))
    blocks=defaultdict(list)
    table=[]
    for r in visible:
        blocks[(math.floor(r['x']/244),math.floor(r['z']/244))].append(r)
    for (i,j),rows in sorted(blocks.items()):
        x=np.clip((i+.5)*244,-1475.,1250.);z=np.clip((j+.5)*244,-1780.,1235.)
        site=b.node('vista_%s_%s'%(i,j),'校外轮廓',x,z,'backdrop')
        y=site['pos'][1]
        for r in rows:
            p=r['shape']
            values=[floor(*q)for q in p.exterior.coords]
            base=float(np.median(values))
            wall=('ddd9ca','d1c6b5','d2cbc1','e6e2d7','c5c7c5')[r['id']%5]
            draw_wall(b,r,base,wall,x,z,y)
            table.append(dict(osm=r['id'],height=r['height'],basis=r['kind'],source=r['source'],
                       roof='pitched' if r['gable']else 'flat',tile=site['id'],
                       sep=np.round(r['sep'],2).tolist(),nov=np.round(r['nov'],2).tolist()))
        site['footprints']=[r['id']for r in rows]
    print('Outer blocks',len(visible),'in',len(blocks),'tiles',Counter(q['kind']for q in visible))
    report=dict(original=len(available)+len(rejected),sources=['20260929','20261130'],estimate=True,
                area_limit=RADIUS,withheld=rejected,unclassified=[r['id']for r in stats if 'kind'not in r],
                roads=len(roads()),features=table)
    dest=ROOT/'docs/v6/vista.json';dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text(json.dumps(report,separators=(',',':'),ensure_ascii=False)+'\n')
    return report

