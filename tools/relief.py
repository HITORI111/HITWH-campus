"""Measured plan outlines, adjustable grades. Only refine affected 10 m terrain cells.
The source DEM is far too coarse to measure individual steps or dorm thresholds.
"""
import struct, zlib
import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter
from shapely import distance, points, box as rect
from geo import Polygon, pts, LineString
import dormsites,liuyuan,seven,ridge_plan,songhai

# Shared by plaza stonework, terrain and the walk tests, in metres.
from songhai import STAIR_TOP,STAIR_RUN,RISE,COUNT
DROP = RISE*COUNT
PAD = 29.4
LAKE_STEPS=((147.,2.,3),(168.,4.,6))
LAKE_RISER=.15
FIELD = Polygon(pts(1262432765)).union(Polygon(pts(657768309)))
no_plants=[rect(-388.2,-510.4,-325.45,-449.74),rect(-259.,-521.,-97.,-443.1),ridge_plan.WORKS,*liuyuan.avoid,rect(-28,220,31,421),rect(60,312,136,385),rect(127,275,190,315),
           rect(-299,-62,-215,-10),rect(-302,33,-131,49),rect(-299,-108,-214,-60),rect(-272,-356,-135,-267),rect(-448,-204,-329,-101),FIELD.buffer(3.2)]
# One shared chainage for the slope, risers, and the red brick path.
HILL=LineString(pts(657768320)+pts(657768321)[1:]+pts(657768314)[1:])
HILL_RUNS=((2.5,9.,10),(10.,16.,11),(22.,28.25,17))
def hillside(d,lateral=0.):
    origin=HILL.interpolate(d)
    nxt=HILL.interpolate(d+.025)
    return origin.x-(nxt.y-origin.y)*40*lateral,origin.y+(nxt.x-origin.x)*40*lateral

def bend(u):
    return .00483*u*u

def smooth(t):
    a=np.clip(t,0.,1.)
    return a*a*(3.-2.*a)

def _base(lo):
    """Evaluate the *same two triangles* as the coarser, unmodified surface."""
    iz,ix=np.ogrid[0:1601,0:1201]
    z=75+iz//10
    x=75+ix//10
    p,q=(ix%10)*np.float32(.1),(iz%10)*np.float32(.1)
    return np.where(p+q<=1,
        lo[z,x]*(1-p-q)+lo[z,x+1]*p+lo[z+1,x]*q,
        lo[z+1,x+1]*(p+q-1)+lo[z+1,x]*(1-p)+lo[z,x+1]*(1-q)).astype('<f4')

def refine(lo):
    """Memoise the working height calculation for repeated inspection tools.
    Caches are dispensable. Geometry is never read back from a prior bake.
    """
    import hashlib,os
    from pathlib import Path
    from geo import ROOT
    key=hashlib.sha256(lo.tobytes())
    for src in ('relief','hydro','garden_grade','songhai','ridge_plan','ridge_grade','geo','road_grade','m_court','grades','rear_grade','east_plan','research_plan','civic_grade','ning_approach','activity_grade','terrace_sites','dormsites','seven','quarter','courtgrid','liuyuan','academic','yanxue','south5','buildkit','junction'):
        key.update((ROOT/'tools'/(src+'.py')).read_bytes())
    key.update(b'ning-5' if (ROOT/'sources/ning-shell.npz').is_file() else b'ning-legacy')
    key.update((ROOT/'sources/osm.json').read_bytes())
    key.update((ROOT/'tools/site_variants.json').read_bytes())
    key.update((ROOT/'tools/vista.py').read_bytes())
    key.update((ROOT/'sources/vista/context.json').read_bytes())
    cache=ROOT/'.bake-cache'
    cache.mkdir(exist_ok=True)
    save=cache/'terrain.npz'
    if save.exists() and not os.environ.get('HITWH_FRESH'):
        try:
            with np.load(save,allow_pickle=False) as d:
                if str(d['cache_key'])==key.hexdigest() and d['samples'].shape==(1601,1201):
                    return d['samples'],d['refine_mask']
        except (ValueError,OSError,KeyError,EOFError):pass
    h,changed=_refine(lo)
    temp=cache/('terrain-%d.npz'%os.getpid())
    np.savez(temp,cache_key=key.hexdigest(),samples=h,refine_mask=changed)
    temp.replace(save)
    return h,changed

def _refine(lo):
    ref=_base(lo)
    h=ref.copy()
    z,x=np.ogrid[-1100:501,-800:401]
    # Remove grade kinks at old 10 m diagonals along the inhabited routes.
    # Leave the surrounding DEM, water, level pads and distant skyline intact.
    for cx,cz,a,b,soft in [(-316,-346,28,487,9),(-23,-357,78,108,16),
                            (-214,-332,85,56,14),(3,76,77,66,10)]:
        s=np.s_[1100+cz-b-soft:1101+cz+b+soft,800+cx-a-soft:801+cx+a+soft]
        dz,dx=np.ogrid[-b-soft:b+soft+1,-a-soft:a+soft+1]
        t=1-smooth(np.maximum(np.abs(dz)-b,np.abs(dx)-a)/soft)
        h[s]+=t*(gaussian_filter(h[s],2.)-h[s])
    # The terrace runs across the north side, below the parking on the main
    # building side. It is NOT a ring of steps surrounding the colonnade.
    s=np.s_[1145:1281,715:895]
    u=x[:,s[1]]-songhai.STAIR_X
    v=z[s[0],:]
    r=v-bend(u)
    flank=smooth((np.abs(u)-37)/12)
    down=np.clip((r-STAIR_TOP)/STAIR_RUN,0,1)*(1-flank)+smooth((v-STAIR_TOP-1.3)/22.)*flank
    h[s]-=DROP*down*(1-smooth((np.abs(u)-46)/37))*(1-smooth((v-128)/48))
    # 814528380 @ 00:15, approaching from the south. The raised walk
    # crosses the gap between the lakes in two flights, separated by a
    # landing. Do not run a ramp through the whole colonnade.
    s=np.s_[1218:1381,711:896]
    u=np.abs(x[:,s[1]]-3)
    v=z[s[0],:]
    side=smooth((u-6)/11.)
    target=9.2-DROP
    for start,run,count in LAKE_STEPS:
        across=np.clip((v-start)/run,0,1)
        soft=smooth((v-start+9)/(run+18))
        target=target-LAKE_RISER*count*(across+side*(soft-across))
    weight=smooth((v-118)/10.)*(1.-smooth((v-237)/42.))*(1-smooth((u-24)/66.))
    h[s]+=weight*(target-h[s])
    # Football court and race training area share a level edge. On the
    # spectator side, taper back into the hill instead of lifting the statue.
    s=np.s_[510:680,710:845]
    xx,zz=np.broadcast_arrays(x[:,s[1]],z[s[0],:])
    d=distance(FIELD,points(xx,zz))
    h[s]+=(PAD-h[s])*(1-smooth((d-2.6)/15.))
    # Cross-level the three flights above the clock. Retain sloped landings
    # where the two arc-shaped paths intersect. The field data cannot resolve
    # individual riser heights.
    s=np.s_[726:762,709:775]
    from shapely import line_locate_point
    xx,zz=np.broadcast_arrays(x[:,s[1]],z[s[0],:])
    pt=points(xx,zz)
    d=line_locate_point(HILL,pt)
    y=np.interp(d,[0,2.5,9,10,16,19,22,28.25,30,42,49],
                  [18.21,18.44,19.97,19.99,21.78,21.94,22.11,25.0,25.12,29.91,30.3])
    wgt=(1-smooth((distance(HILL,pt)-2.34)/6.6))*smooth(d/2.)*(1.-smooth((d-37)/8.))
    h[s]+=(y-h[s])*wgt
    dormsites.shape_terrain(h,x,z)
    import grades
    grades.soften(h,x,z)
    import junction
    junction.grades(h,x,z)
    seven.shape(h,x,z)
    import courtgrid
    courtgrid.height(h,x,z)
    import yanxue,south5,academic
    academic.grades(h,x,z)
    import quarter
    quarter.terrain(h,x,z)
    liuyuan.shape_terrain(h,x,z)
    yanxue.shape_terrain(h,x,z)
    import research_plan
    research_plan.south_grade(h,x,z)
    import civic_grade
    civic_grade.grade(h,x,z)
    import ning_approach
    ning_approach.grade(h,x,z)
    import activity_grade
    activity_grade.grade(h,x,z)
    south5.shape_terrain(h,x,z)
    import terrace_sites
    terrace_sites.grade(h,x,z)
    import rear_grade
    rear_grade.grade(h,x,z)
    import east_plan
    east_plan.grades(h,x,z)
    songhai.grading(h)
    import ridge_grade
    ridge_grade.bake(h,x,z)
    import hydro
    hydro.shape(h)
    import garden_grade
    garden_grade.grade(h)
    import road_grade
    road_grade.finish(h)
    assert np.isfinite(h).all()
    changed=maximum_filter((abs(h-ref)>1e-6).astype('u1'),size=11)[5::10,5::10]
    return h,changed.astype(bool)

def write(out,lo,fine,changed):
    """Index only used vertices. Split neighbouring coarse faces along each
    shared fine edge (no T junctions). Both triangles retain the SW-NE diagonal.
    """
    (out/'detail.bin').write_bytes(zlib.compress(fine.astype('<f4').tobytes(),4))
    cells=np.zeros((lo.shape[0]-1,lo.shape[1]-1),bool)
    cells[75:235,75:195]=changed
    def point(x,z):return z*2901+x
    def pairs(j,d):
        return np.stack((j,j+d,j+2901*d,j+2901*d,j+d,j+2902*d),-1).reshape(-1,3)
    zs,xs=np.where(cells)
    i=point(xs*10,zs*10)
    a=np.arange(10)
    j=(i[:,None,None]+point(a[None,:],a[:,None])).ravel()
    detail=pairs(j,1)
    adjacent=(np.roll(cells,1,0).astype(int)+2*np.roll(cells,-1,1)+
              4*np.roll(cells,-1,0)+8*np.roll(cells,1,1))
    zs,xs=np.where(~cells & (adjacent==0))
    coarse=pairs(point(xs*10,zs*10),10)
    # A triangle fan on each *half* of a transition cell keeps its surface
    # planar, even where two edges of that triangle happen to be refined.
    fans=[]
    for z,x in zip(*np.where((~cells)&(adjacent!=0))):
        m=adjacent[z,x]
        i=point(x*10,z*10)
        for root,mid,prev,nex,di,dj in [(i,i+point(3,3),8,1,-2901,1),
                     (i+29020,i+point(7,7),2,4,2901,-1)]:
            left=root-10*di
            right=root+10*dj
            if not m&(prev|nex):
                fans.append((left,root,right))
                continue
            seq=([left+k*di for k in range(10)] if m&prev else [left])+[root]
            seq+=([root+k*dj for k in range(1,11)] if m&nex else [right])
            for p,q in zip(seq,seq[1:]+seq[:1]):fans.append((mid,p,q))
    keys,idx=np.unique(np.vstack((coarse,detail,fans)),return_inverse=True)
    z,x=np.divmod(keys,2901)
    y=lo[z//10,x//10].copy()
    dz,dx=np.gradient(lo,10.)
    nx,nz=-dx[z//10,x//10],-dz[z//10,x//10]
    inside=(x>=750)&(x<=1950)&(z>=750)&(z<=2350)
    j,k=z[inside]-750,x[inside]-750
    y[inside]=fine[j,k]
    dz,dx=np.gradient(fine)
    nx[inside],nz[inside]=-dx[j,k],-dz[j,k]
    norm=np.column_stack((nx,np.ones_like(y),nz))
    norm/=np.linalg.norm(norm,axis=1,keepdims=True)
    with (out/'terrain.bin').open('wb') as f:
        f.write(struct.pack('<II',len(keys),idx.size))
        f.write(np.column_stack((x-1550,y,z-1850)).astype('<f4').tobytes())
        f.write(norm.astype('<f4').tobytes())
        f.write(idx.astype('<i4').tobytes())
    print('Adaptive ground:',changed.sum(),'refined cells,',len(keys),'vertices,',idx.size//3,'faces')
