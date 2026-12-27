"""Fit the hill to surveyed podiums and the projected circulation network.
Road heights between drawings are interpolated. Preserve steep flights; do not
clip them with the coarse road grade filter or smooth their landings together.
"""
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from shapely import points, contains_xy, distance
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from geo import B,roads
import ridge_plan as plan

def ease(v):
    a=np.clip(v,0.,1.)
    return a*a*(3.-2.*a)
def profile(line,anchors):
    q=np.asarray(line.coords)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    u=np.linspace(0,d[-1],max(10,round(d[-1]*1.8)))
    anchor=np.array(anchors)
    y=PchipInterpolator(anchor[:,0]*d[-1],anchor[:,1])(u)
    return LineString(np.column_stack([np.interp(u,d,c) for c in q.T])),y

def layout():
    # Hope Road to the two new residential groups. Put the ascent back
    # between the level crossing at the foot and the turn at the top.
    foot=roads[657768307]
    ramp=profile(foot,[(0.,30.73),(.16,30.97),(.27,31.96),(.67,37.35),(.8,38.59),(1.,39.45)])
    road=roads[657768308]
    q=np.asarray(road.coords)
    # Work on the west end of the road in the same direction as OSM.
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    def loc(n):return d[n]/d[-1]
    elbow=[(0.,33.15),(loc(2),33.29),(loc(4),33.79),(loc(6),35.59),(loc(8),38.96),
           (loc(9),39.45),(loc(10),37.65),(loc(12),36.06),(loc(13),35.86),
           (loc(15),35.88),(loc(16),35.74),(1.,33.84)]
    ring=profile(road,elbow)
    return {**plan.EXTRA,'ramp':ramp,'ring':ring}
def bake(h,xx,zz):
    xmin,xmax,zmin,zmax=11,290,-771,-266
    s=np.s_[1100+zmin:1101+zmax,800+xmin:801+xmax]
    x,z=np.broadcast_arrays(xx[:,s[1]],zz[s[0],:])
    p=np.stack([x,z],-1)
    base=h[s].astype('f8')
    level=base.copy()
    locked=np.zeros_like(h[s],dtype=bool)
    # Feather the outer boundary, centred on the area of actual construction.
    footprint=plan.WORKS.union(unary_union([ln.buffer(6.5) for ln,_ in plan.ROAD_LINKS.values()]))
    region=(1-ease((distance_transform_edt(~contains_xy(footprint,x,z))-8)/27.))
    # The changes to the two connecting approaches are local.
    region=np.maximum(region,(1-ease((np.abs(z+462)-120.)/26.))*ease((x-31.)/14.)*(1.-ease((x-143.)/15.)))
    old=roads[1262432757]
    from shapely.ops import substring
    tail=substring(old,old.length-96.,old.length)
    region=np.maximum(region,1-ease((distance(tail,points(x,z))-6.)/23.))
    region*=ease((x-14.)/18.)*ease((xmax-x)/20.)*ease((z-zmin)/40.)*ease((zmax-z)/20.)
    level[region<.001]=base[region<.001]
    locked[region<.001]=True

    targets=layout()
    # Both ends of the Hope Road loop remain on the existing road surface.
    # Let the climb begin after the turn, rather than where the two masks meet.
    for entry in ('ring','ramp'):
        curve,elevation=targets[entry]
        xs,vs=np.asarray(curve.coords).T
        for j,(a,b) in enumerate(zip(xs,vs)):
            if a>76:continue
            inherited=h[round(b)+1100,round(a)+800]
            t=ease((a-(38 if entry=='ramp' else 37))/(17 if entry=='ramp' else 38))
            elevation[j]=inherited*(1.-t)+elevation[j]*t
    # A gradual transition from the old north-bound road to the new junction.
    px,pz=tail.coords[0]
    v=h[round(pz)+1100,round(px)+800]
    end=plan.on_road('east14',tail.coords[-1])
    targets['far']=profile(tail,[(0,v),(.36,.53*v+.47*end),(.796,end+.324),(1.,end)])
    old=roads[1262432758]
    targets['trail']=profile(old,[(0.,40.6),(.43,50.),(1.,plan.on_road('west14',old.coords[-1]))])
    def roadcast():
        summed=np.zeros_like(base)
        den=np.zeros_like(base)
        for name,(g,altitude) in targets.items():
            r=plan.WIDTH.get(name,7.)*.5+.89
            if name=='trail':r=1.92
            q=np.asarray(g.coords)
            lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
            t=np.arange(0.,g.length,.39)
            ll=np.column_stack([np.interp(t,lengths,v) for v in q.T])
            dist,k=cKDTree(ll).query(p,distance_upper_bound=r+1.25)
            take=dist<r+1.25
            d=dist[take]
            weight=(1.-ease((d-r)/1.25))/(1.+d**2*.146)
            idx=k[take]
            vec=ll[np.minimum(idx+1,len(ll)-1)]-ll[np.maximum(0,idx-1)]
            vec/=np.maximum(.01,np.linalg.norm(vec,axis=1,keepdims=True))
            delta=np.clip(np.sum((p[take]-ll[idx])*vec,axis=1),-.295,.295)
            summed[take]+=weight*(np.interp(t[idx]+delta,lengths,altitude)-np.minimum(d,r)*.007)
            den[take]+=weight
        mask=den>0
        unified=summed/np.maximum(den,1.e-8)
        blurred=gaussian_filter(unified,2.18)/np.maximum(gaussian_filter(mask.astype(float),2.18),1.e-7)
        level[mask]=blurred[mask]*.88+.12*unified[mask]
        locked[mask]=True
        return mask,level.copy(),den
    road_locked,heights,strength=roadcast()

    def patch(poly,value):
        inside=contains_xy(poly,x,z)
        level[inside]=value
        locked[inside]=True
    # Same landings as the elevations marked on the two as-built drawings.
    for i,polygon in plan.FOOT.items():
        patch(polygon.buffer(1.46,join_style=2),plan.DATUM[i][0]-.072)
        patch(polygon.buffer(.52),plan.DATUM[i][0])
    for i,poly in plan.DECKS.items():
        patch(poly.buffer(.77),plan.DATUM[i][0]-.072)
    # Climbing connection from A to B and the nearly level deck toward C.
    patch(LineString([plan.frame(1401,-18.6,-12.),plan.FLIGHTS[1].end]).buffer(5.19),48.878)
    patch(LineString([plan.frame(1403,-18.0,42.7),plan.frame(1402,-22.1,-10.6)]).buffer(4.49),54.66)
    # This lower apron and terrace are at different heights in the front photo.
    patch(LineString([(171.,-468.),(207.,-471.)]).buffer(4.3),44.33)
    for stairs in plan.FLIGHTS:
        u=x-stairs.u; v=z-stairs.v
        across=stairs.tangent[0]*u+stairs.tangent[1]*v
        along=stairs.normal[0]*u+stairs.normal[1]*v
        idx=(np.abs(across-stairs.center(along))<stairs.half(along)+.31)&(along>-1.3)&(along<stairs.run+1.13)
        level[idx]=stairs.sample(along[idx])
        locked[idx]=True
    # Avoid the worst DSM roof bias at the neighboring six-storey wings.
    # Their forecourts stay lower than the new access ramps.
    for i,y in ((657768305,33.92),(657768306,33.31)):
        mask=contains_xy(B[i].buffer(1.14),x,z)
        # The long wings are on a hillside. The street-facing forecourt
        # is level; the basement is partially embedded towards the back.
        adj=ease((x[mask]-65.)/43.)
        gain=np.interp(z[mask],[-560.,-520.,-452.,-417.,-381.,-356.],
                     [1.99,2.05,2.52,3.76,2.,.87])
        level[mask]=y+adj*gain
        locked[mask]=True
    level[road_locked]=heights[road_locked]
    # Diffusion only fills gaps between control lines; projected heights stay
    # invariant on all roads, treads and building foundations.
    idx=distance_transform_edt(~locked,return_distances=False,return_indices=True)
    level=level[tuple(idx)]
    for sigma,repeats in [(6.,3),(3.,5),(1.7,10),(1.,29)]:
        for _ in range(repeats):
            g=gaussian_filter(level,sigma)
            level[~locked]=g[~locked]
    level=np.where(locked,level,gaussian_filter(level,1.35))
    # Preserve the surveyed controls in the interior, not the sharp edges
    # of hand-drawn masks. Smooth steps at the perimeter of free terrain.
    output=region*level+(1.-region)*base
    for _ in range(12):
        high=np.maximum(np.abs(np.diff(output,axis=1,append=output[:,-1:])),np.abs(np.diff(output,axis=0,append=output[-1:])))
        from scipy.ndimage import maximum_filter
        t=ease((maximum_filter(high,3)-.47)/.24)
        t*=region
        output+=(gaussian_filter(output,.97)-output)*t*.86
    # Filtering of a neighbouring hillside cannot bank the road itself.
    # Keep a smooth transition through its outermost verge.
    core=ease((strength-.08)/.205)*region
    output+=core*(heights-output)
    # The lower tree-lined artery and its shoulder retain their earlier
    # grade. Blend in only beyond the edge, clear of the crossing.
    hope=roads[657768291].segmentize(.41)
    distance_to_hope=cKDTree(np.array(hope.coords)).query(p)[0]
    blend=ease((distance_to_hope-4.88)/5.25)
    output=base+(output-base)*blend
    # Set the grade cut back beneath the podium, otherwise the 1 m DTM
    # interpolates directly across the glazed wall. The platform is a separate
    # physical slab in the model. Keep the two adjacent stair axes intact.
    (cx,cz),_,ca,sa=plan.basis(1401)
    u=(x-cx)*ca+(z-cz)*sa
    v=-(x-cx)*sa+(z-cz)*ca
    left,right,back,front=plan.APRON
    # West basement windows extend all the way to the shared flight.
    # Cut into the generated hillside only where there is a real wall.
    apron=44.372+.011*(front-v)
    right=4.3
    south=ease((v-back-.12)/2.85)*ease((right+2.16-u)/1.84)
    south*=ease((u-left+11.)/7.)*ease((front+12.-v)/5.6)
    west=ease((v+18.)/3.6)*ease((left+4.16-u)/2.94)
    west*=ease((u-left+10.5)/5.74)*ease((front+8.-v)/5.3)
    ybase=44.388+np.maximum(front-v,0.)*.038
    output+=np.minimum(ybase-output,0.)*west
    output+=np.minimum(apron-output,0.)*south
    # Flatten individual parking rows, avoiding the previous banks across
    # painted spaces. Fall along the aisle remains deliberate and adjustable.
    for (_,a,b),(y0,y1) in zip(plan.ROWS14,plan.PARK_LEVELS):
        a=plan.space14(a);b=plan.space14(b);ab=b-a
        al=np.clip(((x-a[0])*ab[0]+(z-a[1])*ab[1])/np.dot(ab,ab),0.,1.)
        dd=np.hypot(x-a[0]-al*ab[0],z-a[1]-al*ab[1])
        apply=(1.-ease((dd-2.65)/2.83))*(1.-core)
        output+=((y0+(y1-y0)*al)-output)*apply
    # Low raised turf in front of the ground floor, between the two drives.
    d=distance(LineString([(163.61,-462.26),(168.,-460.99),(174.,-458.28)]),points(x,z))
    output+=np.maximum(0.,44.418-output)*(1.-ease((d-.57)/2.92))*(1.-core)
    # The short raised island ends at the *verge*. Do not use the
    # radial falloff as the slope of the bordering sidewalk or its kerb.
    ds=np.vstack([np.asarray(plan.EXTRA[key][0].segmentize(.28).coords)
                  for key in ('east14','west14')])
    d=cKDTree(ds).query(p)[0]
    t=(1-ease((d-4.35)/1.196))*ease((z+486.)/12.)*(1.-ease((z+451.)/8.))
    # Roadcast has already joined both streets at the corner. Reusing it
    # prevents the vertical jump caused by two competing shoulder masks.
    output+=(heights-output)*t*road_locked
    # Interpolate down to the front of each flight, never across the
    # balustrade into the high deck. The physical walk surfaces cover the
    # trimmed region. Keep both outer landing slabs accessible.
    for j,f in enumerate(plan.FLIGHTS):
        u=x-f.u; v=z-f.v
        a=f.tangent[0]*u+f.tangent[1]*v
        b=f.normal[0]*u+f.normal[1]*v
        half=f.half(b)
        gap=np.abs(a-f.center(b))-half
        if j==3:
            # South stair climbs from west to east. Cut below it rather
            # than generating an exposed ramp high above the car bays.
            pad=(gap<1.24)&(b>-4.15)&(b<f.run+2.17)
            output[pad]=44.33
            continue
        crossing=(gap<.94)&(b>-1.44)&(b<f.run+1.82)&(strength<.07)
        apron=f.sample(b)-.099*ease((b+.27)/.68)*ease((f.run+.46-b)/.83)
        output[crossing]=apron[crossing]
    # Steep behind the west parapet but level on its protected landing.
    for k in [1401,1402,1403]:
        exact=contains_xy(plan.DECKS[k].buffer(-.15),x,z)
        if k==1401:
            (cx,cz),_,ca,sa=plan.basis(1401)
            u=(x-cx)*ca+(z-cz)*sa
            v=-(x-cx)*sa+(z-cz)*ca
            exact&=(u>9.)|(v<-31.41)
        if k==1402:
            exact&=~contains_xy(plan.FLIGHTS[1].polygon(.1),x,z)
        output[exact]=plan.DATUM[k][0]-.072
    # The pavement passes directly below the west retaining wall. Do not
    # interpolate across both floor levels in the same one-metre cell. The
    # upper narrow gallery uses its own walking slab to the stair head.
    (cx,cz),_,ca,sa=plan.basis(1401)
    u=(x-cx)*ca+(z-cz)*sa
    v=-(x-cx)*sa+(z-cz)*ca
    west=plan.FLIGHTS[0]
    b=v+31.08
    gap=west.sample(b)-.099*ease((b+.27)/.68)*ease((west.run+.46-b)/.83)
    lip=west.bottom-.0342*np.maximum(.0,b-west.run)
    lower=np.where(b<west.run,gap,lip)
    # Clear the whole approach and release the height at the back of
    # the marked parking rows. The roadway remains unchanged.
    reach=ease((u+42.)/6.8)*ease((-u-24.64)/1.87)*ease((b+1.19)/1.07)
    near=ease((-v+11.92)/9.6)
    edge=ease((u+37.25)/4.95)
    reach*=np.maximum(near,edge)*ease((-v+19.87)/5.76)*(1.-ease(strength/.11))
    output+=reach*(lower-output)
    h[s]=output
