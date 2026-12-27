"""Bake surface shoulders, metric UVs and raised stone reveals.

The 25 cm material map remains authoritative. The companion atlas has two
smooth edge fields and a pair of metric, wrapped coordinates. UVs project
onto the actual street centreline and follow its cumulative arc length.
"""
from math import atan2, ceil, cos, floor, hypot, pi, sin
import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from shapely.prepared import prep
import zlib
import buildkit as bk

ROWS, COLS = 3200, 2400
X0, Z0 = -800., -1100.
PERIOD = 4.8
AXIS_X = np.arange(COLS, dtype='f') * .5 + X0 + .25
AXIS_Z = np.arange(ROWS, dtype='f') * .5 + Z0 + .25


def _band(mask):
    """Monotone pseudo-distance near a half-plane; 50% is the boundary.

    Average the four source samples before smoothing. At an isolated edge,
    0.25 / 0.75 correspond to approximately 32 cm each side of the seam.
    This bounded field is deliberately not used for gameplay distances.
    """
    lo = mask.reshape((ROWS, 2, COLS, 2)).mean(axis=(1, 3), dtype='f')
    gaussian_filter(lo, .90, output=lo, mode='nearest', truncate=2.5)
    return np.rint(lo * 255).astype('uint8')


def _area(bounds, margin=0.):
    x1, z1, x2, z2 = bounds
    s = (slice(max(0, floor((z1-margin-Z0)*2)), min(ROWS, max(0, ceil((z2+margin-Z0)*2)))),
         slice(max(0, floor((x1-margin-X0)*2)), min(COLS, max(0, ceil((x2+margin-X0)*2)))))
    return s, AXIS_X[s[1]][None, :], AXIS_Z[s[0]][:, None]


def _wrap(v):
    return (np.rint(v * (256 / PERIOD)).astype('int32') & 255).astype('uint8')


class Flow:
    def __init__(self):
        self.uv = np.zeros((ROWS, COLS, 2), 'uint8')
        self.score = np.full((ROWS, COLS), np.inf, 'f')

    def field(self, bounds, angle, priority, radius=0):
        s, x, z = _area(bounds)
        dx, dz = x - (bounds[0]+bounds[2])*.5, z - (bounds[1]+bounds[3])*.5
        mask = self.score[s] > priority
        if radius:
            mask &= dx*dx+dz*dz < radius*radius
        self.score[s][mask] = priority
        self.uv[s][mask] = np.stack((_wrap(dx*cos(angle)+dz*sin(angle)),
                                    _wrap(dz*cos(angle)-dx*sin(angle))), -1)[mask]

    def ribbon(self, path, reach, priority, balance=1.):
        # Each chart is evaluated in its own metre basis. For ordinary bends the
        # longitudinal origin is continuous; junctions are separate bonded runs.
        pts = list(path.simplify(.10).coords)
        # Share the same UV across moderate bends by mapping both sides of
        # a miter to the exact cumulative station. Sharp junctions get a
        # deliberately separate bedding course rather than a folded grid.
        def half_turn(u,v):
            mag=hypot(*u)*hypot(*v)
            den=mag+u[0]*v[0]+u[1]*v[1]
            return (u[0]*v[1]-u[1]*v[0])/den if den>max(1e-7,mag*1.55) else 0.
        segments=[(q[0]-p[0],q[1]-p[1]) for p,q in zip(pts,pts[1:])]
        turns=[0.]+[half_turn(p,q) for p,q in zip(segments,segments[1:])]+[0.]
        length = .0
        for index, (p, q) in enumerate(zip(pts, pts[1:])):
            a, b = q[0]-p[0], q[1]-p[1]
            size = hypot(a,b)
            if size < .10:
                continue
            a, b = a/size, b/size
            s, x, z = _area((min(p[0],q[0]), min(p[1],q[1]), max(p[0],q[0]), max(p[1],q[1])),reach)
            dx, dz = x-p[0], z-p[1]
            forward = a*dx+b*dz
            cross = a*dz-b*dx
            d2 = cross*cross + (forward-forward.clip(0,size))**2
            u0=turns[index]*cross
            u1=size-turns[index+1]*cross
            along=size*(forward-u0)/np.maximum(u1-u0,size*.64)
            excess=np.maximum(np.maximum(u0-forward,forward-u1),0.)
            score = priority + balance*(d2+excess**2)/(reach*reach)
            mask = (d2 <= reach*reach) & (score < self.score[s])
            self.score[s][mask] = score[mask]
            self.uv[s][mask] = np.stack((_wrap(along[mask]+length), _wrap(cross[mask])), -1)
            length += size

    def circle(self, x, z, radius, span):
        s, u, v = _area((x-radius,z-radius,x+radius,z+radius),span+1.)
        r = np.hypot(u-x, v-z)
        idx = np.abs(r-radius) < span
        # Use a whole number of periods so the first course meets the last.
        meridian = atan2(1.,0.) + np.arctan2(v-z,u-x)
        circumference = round(2*pi*radius/PERIOD)*PERIOD
        self.uv[s][idx] = np.stack((_wrap(meridian[idx]*circumference/(2*pi)), _wrap(r[idx])), -1)


def _flow(ways, features):
    f = Flow()
    # Forecourts and perimeter paths align to built edges. Ground painting order
    # does not determine the paving grid, so stripes don't turn it by 90 degrees.
    for footprint in bk.B.values():
        f.ribbon(LineString(footprint.exterior.coords), 3.8, 5.)
    # Auxiliary park paths drawn directly in the site plan.
    for geom, k in features:
        if k not in (3, 11, 12, 15, 16, 17) or geom.is_empty or geom.area < 8:
            continue
        if geom.geom_type != 'Polygon':
            continue
        rect = geom.minimum_rotated_rectangle
        if rect.geom_type != 'Polygon':
            continue
        corners = list(rect.exterior.coords)
        edges = [(q[0]-p[0],q[1]-p[1]) for p,q in zip(corners,corners[1:])]
        a,b = max(edges,key=lambda d:hypot(*d))
        wide = min(hypot(*d) for d in edges)
        if wide > 5.9 or hypot(a,b) < 2.3*wide or geom.area/rect.area < .73:
            continue
        x,z = rect.centroid.coords[0]
        f.ribbon(LineString([(x-a*.5,z-b*.5),(x+a*.5,z+b*.5)]),wide*.55+.8,2.6)
    for width, path in ways:
        if path.length > .1:
            f.ribbon(path,width*.5+2.8,1.)
    # Ground-truth lake paths follow the shoreline, not the nearest campus road.
    for i,o in bk.ws.items():
        if bk.t(o).get('natural') == 'water':
            f.ribbon(LineString(bk.pts(i)),3.,-.25)
    # Square pavers follow the campus entry axis or the building frontage.
    f.field((-60,18,69,79),0,-2)
    f.field((-15,116,18,401),pi/2,-2)
    f.field((-15,226,19,263),pi/2,-3)
    f.field((-308,-745,-255,-683),0,-2)
    f.field((-197,-354,-163,-341),.28,-2)
    f.field((-194,-372,-162,-355),.04,-2)
    f.field((-311,-409,-271,-364),-.02,-2)
    f.field((-28,-114,-4,-83),0,-2)
    f.field((-36,49,42,127),0,-3,39)
    # Main promenade, including the terracotta crossbands, follows its own line.
    # Large court fronts maintain a single axis despite nearby short paths.
    f.field((-308,-622,-218,-559),0,-8)
    f.field((-234,-635,-116,-570),0,-7)
    f.field((-299,-671,-180,-643),0,-7)
    f.field((-306,-741,-258,-686),0,-8)
    f.field((-349,-619,-327,-573),0,-8)
    f.ribbon(bk.roads[142917707],10.55,-6)
    f.ribbon(bk.roads[110496025],9.3,-5)
    for i in (657768316,657768317,657768320,657768321,657768314,657768315):
        f.ribbon(bk.roads[i],2.1,-5)
    f.circle(-219,-481,12.5,2.1)
    f.circle(5.32,107.35,30.32,4.3)
    # All paving under the arched passage, apron, bike rows, and court at
    # dorm six shares the axis and origin of its facade (including tile phase).
    import dormsites as dorm
    region,x,z=_area(dorm.footprint(-65,-10,65,41).bounds)
    dx,dz=x-dorm.CX,z-dorm.CZ
    u=dx*dorm.C+dz*dorm.S
    v=dz*dorm.C-dx*dorm.S
    mask=((u>=-64.75)&(u<=64.25)&(v>=-8.5)&(v<20.1)) | ((abs(u)<24.3)&(v>=16.)&(v<=40.1))
    f.uv[region][mask]=np.stack((_wrap(u[mask]),_wrap(v[mask])),-1)
    f.score[region][mask]=-10
    # Paved cells not covered by any named feature use a local square grid.
    s = ~np.isfinite(f.score)
    f.uv[:,:,0][s] = np.broadcast_to(_wrap(AXIS_X),s.shape)[s]
    f.uv[:,:,1][s] = np.broadcast_to(_wrap(AXIS_Z)[:,None],s.shape)[s]
    return f.uv


def _motor_edge(ways, mat):
    """Positive is inside the road, negative on the pavement. +/- 1 metre."""
    margin = np.full((ROWS, COLS), -1., dtype='f')
    for width,path in ways:
        if not 6 <= width < 18: continue
        pts = list(path.coords)
        for p,q in zip(pts,pts[1:]):
            dx,dz=q[0]-p[0],q[1]-p[1]
            length2=dx*dx+dz*dz
            if length2 < .0001: continue
            s,x,z=_area((min(p[0],q[0]),min(p[1],q[1]),max(p[0],q[0]),max(p[1],q[1])),width*.5+1.)
            a,b=x-p[0],z-p[1]
            t=np.clip((a*dx+b*dz)/length2,0.,1.)
            edge=width*.5-np.hypot(a-dx*t,b-dz*t)
            np.maximum(margin[s],edge,out=margin[s])
    # Paved forecourts or playing fields can replace the planned road entirely.
    # Do not overlay ribbons there.
    driving = (mat==2).reshape(ROWS,2,COLS,2).any(axis=(1,3))
    margin[~maximum_filter(driving,size=5)] = -1.
    return np.rint(np.clip(margin*.5+.5,0,1)*255).astype('uint8')


def _material(mat, x, z):
    i,j = floor(4*(z-Z0)),floor(4*(x-X0))
    return int(mat[i,j]) if 0 <= j < 4800 and 0 <= i < 6400 else -1


def _curbs(mat,ways):
    """Open intersections, pedestrian connections and building frontages.

    Granite stones are joined into spatial batches, without collision objects.
    The promenade already has a bespoke kerb. All other roads retain their
    walkable, flush shoulder whenever the verge is part of a crossing.
    """
    # Focus the solid bevels where players can approach them on foot.
    selected = []
    for width,line in ways:
        if not 6.0<=width<18 or line.length < 18:
            continue
        if line.hausdorff_distance(bk.roads[110496025]) < 1:
            continue
        if line.distance(Point(-319,-303))<5:continue
        if line.bounds[0] < -500 and line.bounds[3] < -500:
            continue
        selected.append((width,line))
    windows = [
        (0,329,109),(-296,-715,16),(-308,-364,14),(-180,-341,21),(0,391,32),(0,296,21),
        (3,66,61),(-98,-349,21),(-18,-109,21),(-226,164,85),(-200,-426,12)]
    excludes = [p.buffer(.8) for p in bk.B.values()]
    excludes += [Point(x,z).buffer(r) for x,z,r in windows]
    excludes += [LineString(bk.pts(i)).buffer(3.5) for i,o in bk.ws.items() if bk.t(o).get('natural')=='water']
    # The full street area, not just the centreline, is reserved across junctions.
    routes = [(e, e.buffer(width*.5+1.1)) for width,e in ways]
    closed = prep(unary_union(excludes))
    blocks = {}
    for width,e in selected:
        crossing = prep(unary_union([area for other,area in routes
                                     if other is not e and e.distance(other)<width+11]))
        for side in [1.,-1.]:
            # A shallow bevel follows the road surface on both slopes.
            boundary = e.offset_curve(side*(width*.5+.10))
            for row in getattr(boundary,'geoms',[boundary]):
                if row.is_empty or row.length < 8:
                    continue
                count = ceil(row.length / 2.0)
                for j in range(1,count-1):
                    p = row.interpolate((j+.004)/count,normalized=True)
                    q = row.interpolate((j+.996)/count,normalized=True)
                    x,z=(p.x+q.x)*.5,(p.y+q.y)*.5
                    length=p.distance(q)
                    if length<1.0: continue
                    nx,nz=side*(p.y-q.y)/length,side*(q.x-p.x)/length
                    seg = LineString([p,q])
                    if closed.intersects(seg) or crossing.intersects(seg): continue
                    # Require a drive/footway pair at both ends and at the middle.
                    if not all(_material(mat,u-nx*.54,v-nz*.54)==2 and
                               _material(mat,u+nx*.56,v+nz*.56) in [3,11,12,15,16,17]
                               for u,v in [(p.x,p.y),(x,z),(q.x,q.y)]):
                        continue
                    blocks.setdefault((floor(x/120),floor(z/120)),[]).append((p,q,nx,nz))
    for (a,b),strips in sorted(blocks.items()):
        ox,oz=120*a+60,120*b+60
        oy=bk.ground(ox,oz)
        bk.node(f'kerb-{a}-{b}','石材路缘',ox,oz,'landmark')
        for j,(p,q,nx,nz) in enumerate(strips):
            delta=bk.ground(q.x,q.y)-bk.ground(p.x,p.y)
            # Omit steep cuts on folded terrain triangles.
            if abs(delta)>.60:
                continue
            def cross(end):
                def vertex(offset,h):
                    xx,zz=end.x+nx*offset,end.y+nz*offset
                    return (xx-ox,bk.ground(xx,zz)-oy+h,zz-oz)
                return [vertex(d,h) for d,h in [(-.12,-.065),(-.12,.065),(-.094,.091),(.10,.091),(.10,-.065)]]
            start,end=cross(p),cross(q)
            # Cross-section order gives upward-facing normals on top strips.
            if (q.x-p.x)*nz-(q.y-p.y)*nx < 0:
                start,end=end,start
            for k,col in enumerate(['827f76','d3cfc3',['b8b6ad','aaa99f','b4b2a8'][j%3],'8e887d']):
                bk.quad(start[k],start[k+1],end[k+1],end[k],col)
    print("pavement bevels",sum(map(len,blocks.values())), "sections", len(blocks))


def _edge_planes(mat, features):
    """Fit secondary material half-planes inside 25 cm cells.

    RG8 packed as 5-bit neighbour+1 (zero means no cut), 6-bit angle, 5-bit
    distance. Re-burn the original polygons in painter's order in 64 m tiles;
    the temporary 12x12 subcells never become a resident texture.
    """
    from shapely import STRtree
    from shapely.geometry import box
    from rasterio.features import rasterize
    from rasterio.transform import Affine
    from scipy.ndimage import minimum_filter
    n = 12
    step = 256
    h, w = mat.shape
    edge = np.zeros((h,w,2),np.uint8)
    paved = (mat!=0).astype('f')
    # Limit work to tiles with at least one real material boundary.
    active = minimum_filter(mat,3) != maximum_filter(mat,3)
    feature_index = STRtree([geo for geo,code in features])
    axis = np.arange(n,dtype=np.float32) - ((n-1)*.5)
    uu,vv = np.meshgrid(axis,axis)
    for i in range(0,h,step):
        for j in range(0,w,step):
            rows,cols = np.nonzero(active[i:i+step,j:j+step])
            if not len(rows):continue
            x,z = X0+j*.25, Z0+i*.25
            height,width = min(h-i,step),min(w-j,step)
            keys = feature_index.query(box(x,z,x+width*.25,z+height*.25))
            if not len(keys):continue
            sub = rasterize([features[k] for k in sorted(keys)],
                            out_shape=(height*n,width*n),dtype='uint8',
                            transform=Affine(.25/n,0,x,0,.25/n,z))
            samples = sub.reshape(height,n,width,n).transpose(0,2,1,3)[rows,cols].reshape(-1,n*n)
            r,c = rows+i,cols+j
            base = mat[r,c]
            diff = samples!=base[:,None]
            cuts = diff.any(axis=1)
            if not cuts.any(): continue
            r,c,samples,diff=r[cuts],c[cuts],samples[cuts],diff[cuts]
            paved[r,c]=(samples!=0).mean(axis=1)
            other = samples[np.arange(len(r)),diff.argmax(axis=1)]
            # More than two surfaces occasionally meet at a corner. Only fit
            # the largest adjacent patch so a one-subpixel stripe cannot leak.
            many = np.any(diff & (samples!=other[:,None]),axis=1)
            if many.any():
                q = samples[many].astype(np.int32)
                q[~diff[many]]=0
                q[diff[many]]+=1
                q+=np.arange(len(q),dtype=np.int32)[:,None]*32
                counts=np.bincount(q.ravel(),minlength=len(q)*32).reshape(-1,32)
                other[many] = counts[:,1:].argmax(axis=1)
            mask=samples==other[:,None]
            # Normal from the first moment. Invert clipped square area to
            # obtain the signed offset, including shallow diagonal slices.
            u=np.sum(mask*uu.ravel(),axis=1)
            v=np.sum(mask*vv.ravel(),axis=1)
            angle=np.arctan2(v,u)
            t=np.rint(angle*(32./pi)).astype('int16') & 63
            area=np.minimum(mask.mean(axis=1),.5)
            a,b=np.abs(np.cos(angle)),np.abs(np.sin(angle))
            big,small=np.maximum(a,b),np.minimum(a,b)
            off=np.where(area*big*2<small,big+small-np.sqrt(8*area*big*small),big*(1-2*area))
            quant=np.rint(np.clip(off*(31./np.sqrt(2.)),0,31)).astype('int16')
            edge[r,c,0]=(other+1) | ((t & 7)<<5)
            edge[r,c,1]=(quant<<3) | (t>>3)
    (bk.OUT/'edge.bin').write_bytes(zlib.compress(edge.tobytes(),5))
    print('pavement subpixel boundaries',np.count_nonzero(edge[:,:,0]))
    return _band(paved)

def bake(mat, ways, features):
    if mat.shape != (ROWS*2,COLS*2):raise ValueError('expected a 25 cm land mask')
    result = np.empty((ROWS, COLS, 4),np.uint8)
    result[:,:,0] = _edge_planes(mat,features)
    result[:,:,1:3] = _flow(ways,features)
    result[:,:,3] = _motor_edge(ways,mat)
    result[result[:,:,0] == 0,1:3] = 0
    (bk.OUT/'pavement.bin').write_bytes(zlib.compress(result.tobytes(),4))
    _curbs(mat,ways)
