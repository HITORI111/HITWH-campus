"""Per-address entrance geometry. All offsets are relative to the selected wall.
Keep unconfirmed entrance assignments here, not in the OSM extract."""
from buildkit import *
from shapely.geometry import box as rect
from shapely.affinity import rotate
from random import Random

# wall index, fraction along edge, entrance family, landing width, accent
SPECS={
155225091:[(1,.499,'frame',7.44,'825246')],
174336463:[(1,.841,'porch',6.189,'6b6157')],
174336460:[(1,.502,'porch',6.17,'844733')],
174336461:[(3,.50,'frame',5,'735142')],
155225090:[(2,.411,'porch',5.731,'81462b')],
174336462:[(8,.5,'passage',2.08,'475e69')],
636443696:[(16,.50,'east_core',6.58,'73372e')],
425467441:[(5,.5,'glazed',6.2,'8e5038')],
425467442:[(5,.5,'existing',6.67,'956945')],
424022301:[(5,.5,'glazed',6.2,'b56154')],
425467438:[(5,.5,'glazed',6.2,'8d393e')],
657768306:[(0,.52,'arch',6.9,'7b3f34')],
}
from ridge_plan import ENTRIES as RIDGE_DOORS
for i,(edge,fraction) in RIDGE_DOORS.items():
    SPECS[i]=[(edge,fraction,'hill_lobby',6.72 if i>1400 else 6.09,'435466')]
ENTRY_ROUTES={}
STONE='e2dbca';DARK='273942';ALU='aeb5b2';WHITE='faf6ec'
class Local:
    def __init__(self,X,Z,rot,x0,y0,z0):
        self.x,self.z=X-x0,Z-z0
        self.rot=rot
        self.c,self.s=cos(rot),sin(rot)
        self.y=ground(X,Z)-y0
        self.X,self.Z=X,Z
        self.Y=y0
    def p(self,u,h,v):return (self.x+u*self.c-v*self.s,self.y+h,self.z+u*self.s+v*self.c)
    def slab(self,u,h,v,w,b,d,c,k=0,block=False):
        loc=self.p(u,h,v)
        box(*loc,w,b,d,c,k,self.rot)
        if block:solid(*loc,w,b,d,self.rot)
    def panel(self,u,h,v,w,b,d,c):
        self.slab(u,h,v,w,b,d,STONE)
        self.slab(u,h,v+d/2+.02,w-.14,b-.115,.045,c)
    def label(self,txt,u,h,v,sz,col):
        sign(txt,*self.p(u,h,v),sz,col,self.rot)
    def plan(self,u,v):return (self.X+u*self.c-v*self.s,self.Z+u*self.s+v*self.c)
def frame_at(i,edge,fraction):
    coords=list(orient(B[i].simplify(.35),1).exterior.coords)
    a,b=coords[edge:edge+2]
    X=a[0]+(b[0]-a[0])*fraction; Z=a[1]+(b[1]-a[1])*fraction
    return X,Z,(atan2(b[1]-a[1],b[0]-a[0])+pi)%(2*pi)

def top_planes(f,w,first,top,begin,end,drop):
    # Accumulate metre-space top planes before recording the rails.
    # Construct their local transforms at runtime so relocation is safe.
    import buildkit
    item=buildkit.current
    planes=item.setdefault('walk_surfaces',[])
    item.setdefault('tread_faces',[]).append([first,len(item['verts'])])
    def add(a,b,high,low):
        planes.append(dict(center=f.plan(0,(a+b)*.5),span=[w,b-a+.001],yaw=f.rot,
                            y=f.Y+f.y+(high+low)*.5,slope=(low-high)/(b-a)))
    add(.25,begin,top,top)
    add(begin,end,top,top-drop)

def landing(f,w,color,high):
    import buildkit
    first=len(buildkit.current['verts'])
    # Rain canopy apron. Treads descend along the normal, never up a facade.
    for j in range(6):
        d=1.65+j*.345
        top=high-.117*j
        f.slab(0,top-.605,d,w+.18,1.21,.364,'baafa1')
        f.slab(0,top+.008,d+.14,w+.16,.041,.067,'e5dcd0')
    f.slab(0,high-.59,.805,w+.1,1.18,1.46,'cbc5bb')
    top_planes(f,w+.073,first,high,1.54,3.559,.684)
    for side in [-1,1]:
        u=side*(w/2-.16)
        beam(f.p(u,high+.89,1.36),f.p(u,high+.476,2.94),.042,DARK,6)
        for dep,ht in [(1.36,high),(2.94,high-.41)]:
            beam(f.p(u,ht,dep),f.p(u,ht+.89,dep),.037,DARK,6)
def _doors(f,w,color,high,bays):
    f.slab(0,high+1.52,.83,w,3.1,.68,'263844',0,True)
    for k in range(bays):
        step=(w-.33)/bays
        u=(k-(bays-1)/2)*step
        f.slab(u,high+1.18,1.205,step-.059,2.29,.089,'284652' if k%2 else '375569',1)
        f.slab(u,high+2.63,1.205,step-.059,.454,.082,'486577',1)
        f.slab(u-step/2,high+1.46,1.269,.063,2.94,.074,ALU)
        for h in (.095,.93,2.365,2.906):
            f.slab(u,high+h,1.26,step,.079,.074,ALU if h!=.93 else color)
        if k in [bays//2-1,bays//2]:
            hh=1 if k<bays//2 else -1
            f.slab(hh*.14,high+1.13,1.343,.045,.669,.06,WHITE)
    f.slab(0,high+.025,1.33,w,.048,.38,ALU)
    f.slab(w*.48,high+1.306,1.445,.21,.34,.117,DARK)
    f.slab(w*.48,high+1.36,1.509,.14,.07,.017,'67d2d1',2)
def skins(f,kind,w,h,y,tone,floors,i,high):
    slab=f.slab
    # Envelope relief at the circulation core. Where the entrance is not
    # visible in an image these details are game-scale approximations.
    top=h-y
    if kind=='frame':
        slab(0,top*.51,.61,w*.88,top,.59,'ded6c5')
        for j in range(1,floors):
            h0=(j+.49)*h/floors-y
            if h0<4.81:continue
            for k in (-1,0,1):
                slab(1.19*k,h0,.934,1.12,1.98,.127,'355569',1)
                slab(1.19*k,h0+.46,1.012,1.153,.081,.056,ALU)
            slab(0,h0-1.05,1.01,3.76,.163,.331,WHITE)
    if kind=='porch':
        # Darker plinth below a shallow square bay, stone side walls.
        slab(0,top*.54,.32,w+.332,top,.53,'c8b298')
        for j in range(1,floors):
            h0=(j+.556)*h/floors-y
            if h0<4.82:continue
            for k in (-1,1):
                slab(k*1.13,h0,.678,1.61,2.02,.203,WHITE)
                slab(k*1.13,h0,.804,1.45,1.87,.12,'2b505c',1)
                slab(k*1.13,h0,.881,.074,1.91,.05,WHITE)
            slab(0,h0-1.18,.73,w+.37,.17,.52,WHITE)
        for k in (-1,1):
            slab(k*(w*.5-.11),top*.5+.44,.588,.39,top-.51,.617,tone)
        slab(0,top+.6,.56,w+1.1,.33,1.33,WHITE)
    if kind=='round':
        for side in (-1,1):
            for offset in [1.13,1.61]:
                slab(side*(w*.5+offset),top/2,.453,.26,top,.53,WHITE)
            for j in range(7):
                a,b=j*pi/14,(j+1)*pi/14
                x=side*w/2*cos(a)
                x1=side*w/2*cos(b)
                def ring(u,z,yy):return f.p(u,yy,z)
                for yy in [high+3.01,high+3.13]:
                    tri(ring(0,.68,yy),ring(x,.68+2.98*sin(a),yy),ring(x1,.68+2.98*sin(b),yy),tone)
                beam(ring(x,.68+2.98*sin(a),high+3.13),ring(x1,.68+2.98*sin(b),high+3.13),.072,WHITE)
    if kind=='arch':
        # 12: snow-mov 09, paired flanking openings against the dark brick base.
        for side in [-1,1]:
            for j in range(1,7):
                u=side*(w*.5+2.99*j)
                slab(u,high+1.94,.36,1.84,1.86,.15,'f1e9d8')
                slab(u,high+1.94,.478,1.59,1.61,.107,'354c5a',1)
                slab(u,high+1.94,.562,.092,1.66,.079,ALU)
                slab(u,high+1.03,.43,1.99,.16,.53,'d3cdc4')
    if kind=='metal':
        # Towers with narrow vertical end lights flanking the foyer.
        for side in [-1,1]:
            slab(side*.38*w,top*.51,.58,1.05,top,.54,'455563')
            for j in range(1,floors):
                ht=h*(j+.68)/floors-y
                slab(side*.38*w,ht,.89,.91,2.13,.125,'203e59',1)
                slab(side*.38*w,ht-1.075,.89,1.05,.116,.2,ALU)
    if kind=='slab':
        slab(0,high+1.67,.42,w+1.91,3.97,.82,'686961')
        for j in [-1,1]:
            slab(j*(w*.5+.47),high+1.74,.956,.64,3.58,.233,'c5c6c0')
            for k in range(7):slab(j*(w*.5+.47),high+.28+k*.51,1.077,.63,.039,.041,'606e71')

def decorate(o,i,p,x,z,h,levels):
    if i not in SPECS:return
    o['entrances']=[]
    for idx,(j,t0,kind,w0,tone) in enumerate(SPECS[i]):
        X,Z,r=frame_at(i,j,t0)
        f=Local(X,Z,r,x,ground(x,z),z)
        start=f.plan(0,1.0); end=f.plan(0,10)
        o['entrances'].append(dict(pos=[X,Z],normal=[-f.s, f.c],family=kind,wall=j,confirmed=i==425467442,through=kind=='passage',
                                  oriented_by_user=(i==636443696)))
        if kind=='passage':
            o['entrances'][-1].update(through_glass=True,control='resident description; axis and door dimensions inferred')
        if kind=='hill_lobby':
            import ridge_halls
            ridge_halls.door(i,f,w0)
            o['entrances'][-1]['control']='plan, approach side'
            continue
        if kind in ('existing','passage'):continue
        slab=f.slab
        high=.41
        landing(f,w0,tone,high)
        if i not in (155225091,174336463,174336460,174336461):skins(f,kind,w0,h,f.y,tone,levels,i,high)
        s0=w0*.5
        if kind in ('frame','porch','slab','metal','terrace'):
            full=kind in ('porch','frame')
            slab(0,1.99,.19,w0+1.29,5.64,1.,STONE if full else tone)
            for k in [-1,1]:
                u=k*s0
                slab(u,high+1.64,1.35,.55,3.57,.64,tone if full else ALU,0,True)
                for yy in [high+.19,high+3.19]:
                    slab(u,yy,1.35,.73,.26,.86,WHITE)
                if full:
                    for jj in range(8):slab(u,high+.59+.309*jj,1.687,.551,.023,.023,STONE)
            if kind in ('metal','terrace','slab'):
                # Thin glazed canopy with diagonal steel suspension.
                slab(0,high+3.268,1.59,w0+.95,.132,2.62,'456778',1)
                for k in range(9):slab((k-4)*(w0+.78)/8,high+3.32,1.59,.072,.132,2.65,DARK)
                for k in [-1,1]:
                    beam(f.p(k*s0*.8,high+4.67,.67),f.p(k*s0*.8,high+3.36,2.74),.035,DARK,6)
            else:
                slab(0,high+3.317,1.56,w0+1.3,.315,2.87,WHITE)
                slab(0,high+3.522,1.56,w0+1.45,.109,2.99,tone)
            if kind=='frame' and i!=174336461:
                for dx in (-1,1):
                    slab(dx*(s0+.41),h*.47,.306,.35,h*.97,.57,WHITE)
                slab(0,h-.43,.32,w0+1.22,.72,.89,WHITE)
        if kind in ('round','arch'):
            slab(0,2.27,.25,w0+1.28,5.55,.95,tone)
            for side in (-1,1):
                slab(side*s0,high+1.61,1.31,.64,3.66,1.47,tone,0,True)
                for k in range(6):slab(side*s0,high+.28+k*.54,1.31,.68,.047,1.51,STONE)
            for k in range(22):
                def q(j,r1,v):
                    a=j*pi/22
                    return f.p(r1*cos(a),high+3.38+r1*(.878 if kind=="arch" else .564)*sin(a),v)
                tri(f.p(0,high+3.35,1.38),q(k,s0,1.38),q(k+1,s0,1.38),'264560',1)
                quad(q(k,s0-.03,1.44),q(k,s0+.53,1.44),q(k+1,s0+.53,1.44),q(k+1,s0-.03,1.44),tone)
                quad(q(k,s0+.53,.24),q(k,s0+.53,1.44),q(k+1,s0+.53,1.44),q(k+1,s0+.53,.24),tone)
                if k%3==2 and kind=='round':beam(f.p(0,high+3.35,1.4),q(k,s0,1.41),.029,ALU,5)
            if kind=='arch':
                for j in range(-3,4):
                    u=j*s0/4
                    t=s0*.878*(1.-(j/4)**2)**.5
                    slab(u,high+3.38+.5*t,1.497,.082,t,.058,DARK)
                slab(0,high+4.73,1.49,w0*.901,.08,.069,DARK)
                slab(0,high+3.832,2.026,w0*.998,.146,1.513,'445663')
                for j in (-1,1):
                    beam(f.p(j*s0*.86,high+4.504,1.445),f.p(j*s0*.86,high+3.89,2.755),.035,DARK)
            slab(0,high+3.16,1.78,w0+.97,.22,2.05,STONE)
        if kind=='glazed':
            slab(0,h*.48,.28,w0+1.29,h*1.015,1.06,WHITE)
            for k in [-1,1]:
                slab(k*s0,high+1.72,1.395,.47,3.59,.83,'e8dcca',0,True)
                slab(k*(s0+.47),h*.5,.61,.28,h+1.01,.69,tone)
            for row in range(1,levels):
                for col in [-1,1]:
                    slab(col*1.04,(row+.57)*h/levels,.894,1.91,2.06,.14,'3f5866',1)
                    slab(col*1.04,(row+.57)*h/levels,.97,.066,2.06,.078,WHITE)
                    slab(col*1.04,(row+.76)*h/levels,.973,1.91,.072,.08,WHITE)
            slab(0,high+3.24,1.75,w0+.57,.37,2.42,tone)
        door_width={'metal':5.51,'frame':3.31,'porch':3.88,'glazed':4.94,'round':4.56,'slab':4.23,'arch':4.34,'terrace':6.19}[kind]
        _doors(f,door_width,tone,high,6 if kind in ('terrace','metal') else (2 if kind=='frame' else 4))
        title=names[i].split(' · ')[0]
        plate_color=WHITE if kind in ('round','porch','frame') else tone
        lettering=tone if plate_color==WHITE else 'fffbe8'
        f.panel(0,high+3.68,2.92,min(4.61,w0-.65),.84,.19,plate_color)
        f.label(' '.join(title),0,high+3.674,3.08,.524,lettering)
        slab(0,high+3.18,2.9,min(4.63,w0-.61),.17,.19,tone)
        for u in (-1.61,1.61):
            slab(u,high+3.11,2.79,.296,.077,.176,'ffe6bc',2)
        # Return piers sit against the existing wall. No freestanding door card.
        for u in [-1,1]:
            slab(u*(s0+.12),high+2.05,.40,.38,4.42,.93,WHITE)
def paving(paint,path):
    for i,entries in SPECS.items():
        if i in (174336462,636443696) or i in RIDGE_DOORS:continue
        for j,t0,kind,w0,tone in entries:
            X,Z,r=frame_at(i,j,t0)
            f=Local(X,Z,r,0,0,0)
            mid=Point(*f.plan(0,2.3))
            road=min(roads.values(),key=lambda l:l.distance(mid))
            dest=road.interpolate(road.project(mid))
            a,b=f.plan(0,.08),f.plan(0,4.75)
            paint(Polygon([f.plan(u,v)for u,v in [(-w0*.68,.05),(w0*.68,.05),(w0*.68,5.4),(-w0*.68,5.4)]]),3)
            p=LineString([a,b,dest.coords[0]])
            if not any(g.buffer(-.14).intersects(p)for g in B.values()) and p.length<34:
                approach=LineString([b,dest.coords[0]])
                if approach.length>5.6:
                    from shapely.ops import substring
                    # Meet the outer footway with a square end, keeping the
                    # driveway clear. Avoid round caps stopping in the grass.
                    from geo import t,w
                    category=next((t(w[i]).get('highway') for i,line in roads.items() if line is road),'')
                    gap=4.55 if road is roads[110496025] else 3.76 if category in ('service','unclassified','residential') else 0
                    paint(substring(approach,0,approach.length-gap).buffer(1.34,cap_style=2),17)
