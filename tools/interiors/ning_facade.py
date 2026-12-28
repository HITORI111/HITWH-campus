"""B19. The supplied five-level plan replaces the inferred outdoor passage.

The main door faces east onto the existing eight risers. All five storeys,
both courtyard cutouts and the N229 drum share one entrance-local frame.
The original drawing coordinates are not GPS or survey dimensions.
"""
from functools import lru_cache
from math import pi
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,Point,box as rect
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from buildkit import B,names,node,sign,solid,ground,box,tri,quad,cyl
from ning_approach import RISE,BASE

ID=174337608
CENTRE_Z=-592.5
PIVOT=(-360.,CENTRE_Z)
ENTRY=(-343.,CENTRE_Z)
LANDING=BASE+RISE
ART=Path(__file__).resolve().parents[2]/'sources'/'ning-shell.npz'

# Architectural dimensions fitted to the campus apron. The upper storeys
# step back from the west wing. The lecture theatre has a low drum and link.
COURTS=[rect(-398,-602.9,-363.4,-582.1),rect(-427.7,-602.9,-404.3,-582.1)]
@lru_cache(None)
def ring(index,key=0):
    if ART.exists():
        with np.load(ART) as src:
            a=src[f'floor{index}_{key}']
        return [(ENTRY[0]-d,ENTRY[1]-u) for u,d in a]
    if key:return list(COURTS[key-1].exterior.coords)
    body=rect(-440,-626,-345,-559).union(rect(-346,-608,-343,-577))
    if index<4:
        body=body.union(rect(-468,-589,-436,-558)).union(rect(-457,-626,-436,-598))
    else:body=body.union(rect(-454,-623,-436,-600))
    if index<3:
        centre=Point(-399.5,-652.6).buffer(13.,quad_segs=10)
        wing=rect(-450,-660,-416,-631).union(rect(-419,-661,-399,-642))
        wing=wing.union(centre).union(rect(-427,-636,-416,-624))
        body=body.union(wing)
    return list(body.exterior.coords)

def floor_plate(level):
    return Polygon(ring(level)).intersection(rect(-500,-690,ENTRY[0],-540)).simplify(.015)

def cladding(o,plate,bottom,height,levels):
    from frontage5 import Skin
    from architecture import panes,parapet
    polygon=orient(plate,1)
    pitch=height/levels
    for ring0 in [polygon.exterior,*polygon.interiors]:
        points=list(ring0.coords)
        for j in range(len(points)-1):
            f=Skin(o,j,points)
            if f.length<.68:continue
            east=abs(points[j][0]+343)<.001 and abs(points[j+1][0]+343)<.001
            # The upper edge of the foundation is the outdoor walking plane.
            if bottom+height>o['base_y'] and bottom+height>LANDING-o['pos'][1]+1.:
                parapet(f,bottom+height,top=.23)
            if east and levels==1:continue
            if east:
                # Clear the middle pair of leaves at the east vestibule.
                for u,v in [(.21,f.c-1.23),(f.c+1.23,f.length-.21)]:
                    panes(f,u,v,bottom+.21,bottom+height-.14,8,3,q=.125)
                panes(f,f.c-1.23,f.c+1.23,bottom+2.6,bottom+height-.14,2,3,q=.125)
                continue
            count=max(1,round(f.length/3.96))
            spacing=f.length/count
            for row in range(levels):
                start=bottom+pitch*row
                f.slab(f.c,start+.25,f.length,.136,.248,'d2d5d1',.041,12)
                for bay in range(count):
                    centre=(bay+.5)*spacing
                    width=spacing-(.41 if f.length>4 else .137)
                    if width<.21:continue
                    panes(f,centre-width/2,centre+width/2,start+.849,start+pitch-.476,
                          3 if width>2.5 else 1,1,q=.105)
                    f.slab(centre,start+.791,width+.09,.127,.227,'bdc4c2',.107,12)
                    f.slab(centre,start+pitch-1.123,width,.049,.042,'596872',.133,12)

def frontage(o,cap,main,crown,annex):
    from architecture import parts
    from roofs import faces
    cladding(o,B[ID],cap-4.21,4.21,1)
    cladding(o,main,cap,13.65,3)
    cladding(o,crown,cap+13.65,4.11,1)
    for wing in parts(annex):cladding(o,wing,cap,8.88,2)
    x=ENTRY[0]-PIVOT[0]
    # Freestanding lintel and a true round skylight above the main steps.
    roof=rect(x-.033,-14.4,x+7.08,14.4).difference(Point(x+3.54,0).buffer(2.84,quad_segs=12))
    for pts in faces(roof):
        tri(*[(u,cap+13.374,v) for u,v in pts[::-1]],'e6e7e4',12)
        tri(*[(u,cap+12.841,v) for u,v in pts],'d8d8d5',12)
    for edge in (roof.exterior,*roof.interiors):
        for (a,b),(c,d) in zip(edge.coords,list(edge.coords)[1:]):
            quad((a,cap+12.841,b),(c,cap+12.841,d),(c,cap+13.374,d),(a,cap+13.374,b),'eeefeb',17)
    for s in [-1,1]:
        for j in range(3):
            z=s*(9.53+j*1.965)
            box(x+6.34,cap+6.42,z,.944,12.84,.873,'f4f3ee',17)
        box(x+3.043,cap+6.42,s*14.061,6.26,12.84,.478,'e7e8e6',17)
        box(x+.34,cap+4.48,s*1.289,.447,8.96,.18,'485968',12)
    box(x+.145,cap+2.596,0,.22,.103,2.44,'38484f',12)
    sign('宁学楼',x+.319,cap+2.907,-4.376,.416,'fff2cc',-pi/2)
    box(x+.22,cap+2.893,-4.376,.123,.824,1.81,'42342d',12)
    return o

def apply():
    B[ID]=orient(floor_plate(1),1.)
    names[ID]='N楼'

def build():
    from architecture import shell,parts
    apply()
    x,z=PIVOT
    o=node(ID,'宁学楼 · N 楼',x,z)
    y=o['pos'][1]
    shift=np.array([ENTRY[0]-x,LANDING-y,ENTRY[1]-z])
    low=min(ground(u,v) for u,v in B[ID].exterior.coords)-y-3.9
    wells=[Polygon(ring(2,i)) for i in [1,2]]
    clear=unary_union(wells)
    main=floor_plate(3).difference(clear)
    crown=floor_plate(4).difference(clear)
    annex=B[ID].difference(floor_plate(3))
    cap=round(float(shift[1]),4)
    # Collision-only closed prisms. The visible skin is the actual set of
    # slabs, mullions, returns and side bays, not a second solid wall.
    shell(o,B[ID],low,cap,base=True)
    shell(o,main,cap,cap+13.65)
    shell(o,crown,cap+13.65,cap+17.76)
    for wing in parts(annex):shell(o,wing,cap,cap+8.88)
    o['render_start']=len(o['verts']) if ART.exists() else 0
    o.update(levels=5,roofline=cap+17.76,circular_height=cap+8.88,
       fidelity='Entrance-local five-level layout supplied with HITWH-Campus',
       source='B19 · east entrance at 2F, lower south level, double court and N229',
       courts=[list(w.exterior.coords)[:-1] for w in wells],entry_level=1,
       entrance_xyz=[ENTRY[0],LANDING,ENTRY[1]],lecture_centre=[ENTRY[0]-56.468,CENTRE_Z-60.11])
    if not ART.exists():
        o['decor_end']=len(o['verts'])
        return frontage(o,cap,main,crown,annex)
    with np.load(ART) as src:
        visible=src['exterior'].copy()
        visible[:,:3]+=shift
        # Keep vertex storage in numpy for the large visual set. Stream it
        # at the same moment as the original collision envelope.
        o['lobby_glass']=(src['glass']+shift).reshape(-1,3).tolist()
    # Portal first, never a fictitious outdoor route through classrooms.
    # Collide with the projecting canopy, pillars and outer stair towers,
    # without filling the east doorway or adding a wall over the approach.
    groups=visible.reshape(-1,3,12)
    front=groups[:,:,0]-shift[0]
    zdist=np.abs(groups[:,:,2]-shift[2])
    low=groups[:,:,1].min(1)-cap
    high=groups[:,:,1].max(1)-cap
    outside=(front.max(1)>.26)&((zdist.min(1)>9.22)|(low>4.7))&(high>.38)
    o['decor_end']=o['render_start']
    o['contact_end']=o['decor_end']+int(outside.sum())*3
    visible=np.concatenate((groups[outside],groups[~outside])).reshape(-1,12)
    sign('宁学楼',shift[0]+.218,cap+2.883,-4.376,.411,'fff2cc',-pi/2)
    box(shift[0]+.135,cap+2.892,-4.376,.125,.824,1.803,'463528',12)
    o['verts']=np.vstack((np.asarray(o['verts'],dtype='<f4'),visible))
    return o
