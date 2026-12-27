"""Campus vegetation distributions. Multi-date visible colour, not species or NDVI."""
import zlib,math,random
import numpy as np
import rasterio
from rasterio.warp import reproject
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy.ndimage import gaussian_filter
from shapely.geometry import Point,LineString,box as rect
import relief
from shapely.prepared import prep
from shapely.ops import unary_union
from geo import B,ROOT,boundary,c,s,gps
from buildkit import OUT,ground

def bake_tones():
    lon,lat=gps(-800,-1100)
    convert=Affine(c/88400,-s/88400,lon,-s/111000,-c/111000,lat)
    data=[]
    for date in ('20260929','20261130'):
        arr=np.zeros((3,1600,1200),dtype=np.float32)
        with rasterio.open(ROOT/'sources'/f'{date}.tif') as src:
            reproject(src.read(),arr,src_transform=src.transform,src_crs=src.crs,dst_transform=convert,dst_crs='EPSG:4326',resampling=Resampling.bilinear)
        data.append(arr)
    def exc(t):return 2*t[1]-t[0]-t[2]
    vals=((exc(data[0])+1)*.018,(exc(data[1])+8)*.021,(data[0].mean(axis=0)-35)*.009)
    buf=np.stack([gaussian_filter(v.clip(.05,.95),3.5) for v in vals],axis=2)
    buf[data[0][1]<1]=(.31,.35,.39)
    raw=np.uint8(buf*255)
    (OUT/'meadow.bin').write_bytes(zlib.compress(raw.tobytes(),5))
    return buf

def thickets(mat,lakes,instances,place,views):
    tone=bake_tones()
    randomizer=random.Random(7326)
    rnd=randomizer.random
    canopy={'tree','willow','pine','blossom'}
    # Keep foreground approach axes and verified outlooks clear.
    windows=[]
    for e in views:
        if e.get('height',0)>0:continue
        x,z=e['x'],e['z']
        a=e['yaw']
        u,v=x-12*math.sin(a),z-12*math.cos(a)
        windows.append(LineString([(x,z),(u,v)]).buffer(1.92))
    natural=prep(boundary.buffer(-2.0))
    exclude=prep(unary_union([*windows,*relief.no_plants,*[p.buffer(2.4) for p in B.values()],
        rect(-317,-748,-256,-673),rect(-442,-867,-291,-766),
        rect(-393,-648,-214,-549),rect(-333,-436,-270,-291),
        rect(-78,-449,25,-271),rect(-122,-376,-63,-303),
        rect(-160,-178,-102,-100),rect(-329,52,-181,268),
        rect(-15,20,15,414),rect(-89,20,92,140),rect(-36,-155,7,-97),
        rect(-315,-612,-280,-570),rect(-207,-371,-163,-322),
        rect(-105,-389,-42,-330),
    ]))
    try_lake=unary_union([p.boundary for p in lakes.values()])
    margins=prep(try_lake.buffer(11))
    thickets=prep(try_lake.buffer(28))
    clear=prep(unary_union(windows))
    for typ in canopy|{'bush'}:
        if typ in instances:
            # Do not delete a planted tree yet leave its pit and solid trunk.
            def in_pit(p):
                u,v=int((p[0]+800)*4),int((p[2]+1100)*4)
                return 0<=u<4800 and 0<=v<6400 and mat[v,u]==13
            instances[typ]=[p for p in instances[typ] if in_pit(p) or not clear.contains(Point(p[0],p[2]))]
    trees={(round(x/3.3),round(z/3.3)) for key in canopy for x,y,z,*_ in instances.get(key,())}
    shrubs={(round(x/1.15),round(z/1.15)) for x,y,z,*_ in instances.get('bush',())}
    def free(pt):
        x,z=pt.x,pt.y
        return (-800<x<400 and -1100<z<500 and mat[int((z+1100)*4),int((x+800)*4)]==0 and natural.contains(pt) and not exclude.contains(pt))
    # Generate small irregular groups in the canopy zones rather than covering
    # the open playing fields and plazas with a uniform scatter.
    for j in range(31400):
        x,z=rnd()*1030-729,rnd()*1475-1060
        g,ret,light=tone[int(z+1100),int(x+800)]
        if g<.275 and not (-121<x<121 and 60<z<285):continue
        pt=Point(x,z)
        if not free(pt):continue
        bank=margins.contains(pt)
        lush=thickets.contains(pt) or (-118<x<118 and 70<z<282)
        score=g*.92+ret*.29-light*.28
        if not lush and rnd()>score*.86:continue
        treecell=round(x/3.3),round(z/3.3)
        if treecell not in trees and (rnd()<.68 or z< -840):
            typ='willow' if bank and rnd()<.78 else ('pine' if ret>.65 or z< -821 or rnd()<.25 else ('tree' if rnd()<.91 else 'blossom'))
            place(typ,x,z,(.83+.61*rnd())*(1.13 if z< -854 else 1),rnd()*6.28)
            trees.add(treecell)
        if z< -810 or rnd()>(.36 if lush else .24):continue
        for u in range(randomizer.randint(3,8)):
            a,b=x+randomizer.gauss(0,1.72),z+randomizer.gauss(0,1.8)
            cell=round(a/1.15),round(b/1.15)
            if cell not in shrubs and free(Point(a,b)):
                place('bush',a,b,.43+1.11*rnd(),6.28*rnd())
                shrubs.add(cell)
    # Existing site shrubs provide near detail at library & gardens; very close
    # to the two lake edges position pendulous trees without blocking the path.
    for p in lakes.values():
        edge=p.buffer(6.8).exterior
        for d in np.arange(1.,edge.length,15.65):
            a=edge.interpolate(d)
            cell=round(a.x/3.3),round(a.y/3.3)
            if cell not in trees and free(a):
                place('willow',a.x,a.y,.86+.17*rnd(),6.28*rnd())
                trees.add(cell)

def contact(instances):
    # Soft ground darkening, including displaced tree crown shadows that remain
    # beyond the mobile directional shadow cascade. No permanent building shadows.
    from scipy.ndimage import gaussian_filter
    shadow=np.zeros((3200,2400),dtype=np.float32)
    shade=shadow.copy()
    for typ in ('tree','willow','pine','bush','blossom','lamp','plaza_light','avenue_light','portal_light','gardenlamp','goldleaf','bench','curb_seat'):
        for x,y,z,size,angle in instances.get(typ,[]):
            r,c0=int((z+1100)*2),int((x+800)*2)
            if not (25<=r<3175 and 25<=c0<2375):continue
            radius=1 if typ in ('bush','lamp','plaza_light','avenue_light','portal_light','gardenlamp','goldleaf','bench','curb_seat') else 3
            shadow[r-radius:r+radius+1,c0-radius:c0+radius+1]=.86
            if radius==3:
                rr=r-int(8*size);cc=c0-int(6*size)
                for m in range(3):
                    a=cc+round(3*math.cos(angle+m*2.094));b=rr+round(3*math.sin(angle+m*2.094))
                    q=max(2,int(3.95*size))
                    shade[b-q:b+q+1,a-q:a+q+1]+=.43
    shade=gaussian_filter(shadow,1.3)*.91+gaussian_filter(shadow,5)*.54+gaussian_filter(shade,2.51)*1.09
    # Soft underbody contact, including the side away from the sun.
    for kind,rows in instances.items():
        if not kind.startswith('northcar_'):continue
        for x,y,z,size,angle in rows:
            i,j=round(2*(z+1100)),round(2*(x+800))
            if not (9<i<3191 and 9<j<2391):continue
            v,u=np.mgrid[i-8:i+9,j-8:j+9]*.5
            v-=z+1100-.25
            u-=x+800-.25
            left=(u*math.cos(angle)+v*math.sin(angle))/(2.16*size)
            right=(v*math.cos(angle)-u*math.sin(angle))/(size*.944)
            patch=shade[i-8:i+9,j-8:j+9]
            patch[:]=np.maximum(patch,1.04*np.exp(-.584*(left**4+right**4)))
    (OUT/'contact.bin').write_bytes(zlib.compress((np.clip(shade,0,1)*255).astype('uint8').tobytes(),6))

# These plants have matched three-dimensional and distant representations.
WOODY=('tree','blossom','willow','pine')
FULL=WOODY+('bush','goldleaf')
def border_woods(mat,instances,place):
    """Backdrop beyond the walkable area. Keep roads and roofs open and use
    both satellite dates to determine visible cover. No random pine carpet
    across the city, parking lots, approach to the sea or residential blocks.
    """
    import vista
    from shapely.geometry import Polygon
    from shapely import contains_xy
    rng=np.random.default_rng(874913)
    # A 5 m site grid is only a sampling frame. The two inputs are ~10 m.
    xmin,zmin=-1470,-1780
    cols,rows=535,542
    lon,lat=gps(xmin,zmin)
    trans=Affine(c*5/88400,-s*5/88400,lon,-s*5/111000,-c*5/111000,lat)
    masks=[]
    for date in ('20260929','20261130'):
        im=np.zeros((3,rows,cols),'f')
        with rasterio.open(vista.DATA/f'{date}.tif')as source:
            reproject(source.read(),im,src_transform=source.transform,src_crs=source.crs,
                      dst_transform=trans,dst_crs='EPSG:4326',resampling=Resampling.bilinear)
        r,g,b=im
        masks.append((2*g-r-b,g,r))
    (summer,g,r),(winter,_,_)=masks
    xx=np.arange(cols)[None,:]*5+xmin+2.5+rng.uniform(-1.97,1.97,(rows,cols))
    zz=np.arange(rows)[:,None]*5+zmin+2.5+rng.uniform(-1.97,1.97,(rows,cols))
    woods=[]
    clear=[boundary.buffer(3.5)]
    for key,(tags,controls) in vista.features().items():
        if tags.get('highway') and len(controls)>=2:
            rad={'primary':17.,'secondary':12.,'residential':6.6,'footway':3.3}.get(tags['highway'],5.1)
            clear.append(LineString(controls).buffer(rad))
        elif len(controls)>3 and controls[0]==controls[-1]:
            if tags.get('natural')=='wood' or tags.get('landuse')=='forest':
                woods.append(Polygon(controls).buffer(-1.6))
            if tags.get('building') or tags.get('natural') in ('water','beach'):
                clear.append(Polygon(controls).buffer(3.))
    avoid=unary_union(clear)
    forest=unary_union(woods)
    from shapely import prepare
    prepare(avoid);prepare(forest)
    inwood=contains_xy(forest,xx,zz)
    score=np.clip((summer-10.)/36.,.0,1.)
    strength=np.where(inwood,np.where(g>0,.23+.49*score,.52),.54*score*(g>r+5.)*(g<161.))
    eligible=(rng.random(g.shape)<strength)&~contains_xy(avoid,xx,zz)&contains_xy(vista.mainland(),xx,zz)
    valid_rows,valid_cols=np.nonzero(eligible)
    occupied=set()
    for a,b in zip(valid_rows,valid_cols):
        x,z=float(xx[a,b]),float(zz[a,b])
        key=round(x/4.43),round(z/4.43)
        if key in occupied or ground(x,z)<4.55:continue
        if -800<=x<400 and -1100<=z<500 and mat[int(4*(z+1100)),int(4*(x+800))]!=0:continue
        if not inwood[a,b] and (x<-840 or z<-1040) and ground(x,z)<9.:continue
        ratio=.19+.52*inwood[a,b]+.16*(winter[a,b]>9.)
        kind='pine' if rng.random()<ratio else 'tree'
        scale=rng.uniform(.679,1.284)*(1.183 if inwood[a,b] else .927)
        place(kind,x,z,scale,rng.uniform(0.,6.283))
        occupied.add(key)
    print('Backdrop trees',len(occupied))

def prune(mat,lakes,instances):
    """Remove duplicates and generated crowns whose roots ended up in a
    pond or on a vehicle lane. Retain the measured road planting strips."""
    from shapely import contains_xy
    import hydro
    water=prep(unary_union([p.buffer(.99)for p in lakes.values()]+
               [LineString(edges).buffer(width*.5+.91)for _,_,edges,width,_ in hydro.BRIDGES]))
    def label(x,z):
        if -800<=x<400 and -1100<=z<500:return int(mat[int(4*(z+1100)),int(4*(x+800))])
        return 0
    occupied={}
    def cell(x,z):return math.floor(x/1.5),math.floor(z/1.5)
    def available(x,z,r):
        u,v=cell(x,z)
        for i in range(u-1,u+2):
            for j in range(v-1,v+2):
                for a,b in occupied.get((i,j),()):
                    if (a-x)**2+(b-z)**2<r*r:return False
        return True
    # The foreground of photo 24 is a trellis of low planting. Keep tall
    # trees on the perimeter, not between its roof and the pond.
    for k in WOODY:
        instances[k]=[v for v in instances[k] if not (
            (-410.<v[0]< -324.9 and -511.<v[2]< -445.9 and v[3]>.657)
            or (-260.<v[0]< -104. and -523.<v[2]< -441. and v[3]>.601))]
    discarded=0
    for kind in FULL:
        if kind not in instances:continue
        retain=[]
        for pt in instances[kind]:
            x,y,z,s,a=pt
            if -313.55<x<-287.2 and -402.9<z<-370. and kind!='bush':continue
            k=label(x,z)
            if k in (2,4,5,6,7,8,10) or water.contains(Point(x,z)):
                discarded+=1;continue
            if kind in WOODY:
                if not available(x,z,1.427 if k!=13 else .625):
                    discarded+=1;continue
                occupied.setdefault(cell(x,z),[]).append((x,z))
            retain.append(pt)
        instances[kind]=retain
    print('Conflicting plant placements omitted',discarded)

def tree_zones(mat,instances):
    # Trees far outside the campus cannot be approached in walking / free
    # flight, so no trunk contacts or dormant close-detail batches there.
    from shapely import contains_xy
    from scipy.ndimage import maximum_filter
    domain=boundary.buffer(2.7)
    close=boundary.buffer(158.)
    from shapely import prepare
    prepare(close);prepare(domain)
    street=maximum_filter((mat==2)|(mat==16)|(mat==17)|(mat==13)|(mat==15)|(mat==11),size=23)
    zones={}
    for k in FULL:
        v=np.array(instances[k])
        x,z=v[:,0],v[:,2]
        inside=contains_xy(domain,x,z)
        near=contains_xy(close,x,z)
        c=np.clip(((x+800)*4).astype('i4'),0,4799)
        r=np.clip(((z+1100)*4).astype('i4'),0,6399)
        washed=inside&street[r,c] if k in WOODY else np.zeros(len(x),bool)
        flags=inside.astype('u1')+2*near.astype('u1')+4*washed.astype('u1')
        zones[k]=flags.tolist()
    return zones

if __name__=='__main__':bake_tones()
