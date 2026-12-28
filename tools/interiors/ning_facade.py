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
from buildkit import B,names,node,sign,ground,box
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
        from .ning_elevations import frontage
        o['decor_end']=len(o['verts'])
        return frontage(o,cap,B[ID],main,crown,annex)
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
