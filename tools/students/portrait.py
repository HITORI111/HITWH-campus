"""Adult campus portraits. HM08 CC0 head surfaces on our 31-joint game rig.
No biometric input and no photo of a student or staff member. Everything
needed for local generation lives in core/. See prepare_faces.py.
"""
from students.common import *
from .prepare_faces import STYLES,OUTPUT
from functools import lru_cache
import zlib

FACE_DETAIL=27
CORNEA=28
BROWS=29
STRANDS=30
@lru_cache(None)
def library():
    with np.load(OUTPUT/'heads.npz')as data:
        return {k:data[k] for k in data.files}
@lru_cache(None)
def atlas():
    return np.frombuffer(zlib.decompress((OUTPUT/'portrait.bin').read_bytes()),'u1').reshape(2048,2048,4)

def emit(m,key,points,color,tag,bind,coords=None):
    data=library()
    ids=data[key+'_i'].astype('i').ravel()
    quads=data[key+'_q'].astype('i')
    if key=='eye':
        # The outer corneal surface uses a clear texel. Keep the iris and
        # sclera, let the game shader supply the corneal reflection. An
        # opaque rendering of both shells masks the actual eye entirely.
        clear=(data['eye_t']>.864).all(axis=1)
        quads=quads[~clear[quads].all(axis=1)]
    faces=quads[:,[0,1,2,0,2,3]].reshape(-1,3)
    xyz=points[ids[faces]]
    normal=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    total=np.zeros_like(points)
    for j in range(3):np.add.at(total,ids[faces[:,j]],normal)
    total=unit(total)
    bad=np.linalg.norm(total,axis=1)<.5
    if np.any(bad):total[bad]=unit(points[bad]-np.array([0.,1.61,.01]))
    if coords is None:coords=data[key+'_t']
    m.emit(points[ids],total[ids],coords,color,tag,bind,faces)

def ease(x):
    q=np.clip(x,.0,1.)
    return q*q*(3.-2.*q)

def prepare_head(form,age,face):
    p=library()[f'head_{form}_{age}_{face}'].astype(float)
    x,y,z=p.T
    # The clothing generator owns the shoulders, shirt collar and sleeves.
    # Taper the cut-off tail of the source neck *inside* the collar.
    w=ease((1.528-y)/.062)
    cent=.001+ease((y-1.451)/.111)*.013
    rw=.0445+(1-form)*.004+(.003 if age==2 else 0.)+.006*ease((1.489-y)/.041)
    radius=np.hypot(x/rw,(z-cent)/.055)
    factor=1.+w*(np.minimum(1.,1./np.maximum(.01,radius))-.9981)
    p[:,0]*=factor
    p[:,2]=cent+(z-cent)*factor
    p[:,1]=np.maximum(1.383,y)
    return p

def portrait(m,form,age,variant):
    lib=library()
    tag=f'_{form}_{age}_{variant}'
    p=prepare_head(form,age,variant)
    xy=lib['head_t']*2048
    texture=(xy-[1490,802])/512
    primary=lib['tone_'+str(form)]
    older=lib['tone_'+str(2+form)]
    color=(primary/255.+(older.astype(float)-primary)/255.*[.0,.667,1.][age])
    x,y,z=p[lib['head_i']].T
    # The eyelids keep the eyeballs in place when blinking. Suppress
    # tiny seam changes at the neck and soften the head/neck turn.
    neck=ease((1.559-y)/.092)
    chest=ease((1.466-y)/.061)
    eye=ease((.0266-np.hypot((np.abs(x)-.03187)*1.26,(y-1.627)*1.86))/.0135)*ease((-.076-z)/.017)
    eyelids=np.where(x<0,m.rig.ids['eye_l'],m.rig.ids['eye_r'])
    bones=np.column_stack([np.full(len(x),m.rig.ids[k])for k in ('head','neck','chest')]+[eyelids])
    weights=np.column_stack([(1-neck)*(1-eye),neck*(1-chest),neck*chest,eye])
    emit(m,'head',p,color,FACE_DETAIL,(bones,weights),texture)
    eyes=lib['eye'+tag].astype(float)
    eyes[:,2]-=.00054
    emit(m,'eye',eyes,WHITE,CORNEA,'head')
    brows=lib['brow'+tag].astype(float)
    brows[:,1]+=.0021
    brows[:,2]-=.00039
    emit(m,'brow',brows,'e2d6cd',BROWS,'head')
    # A dark, closed plane immediately behind the mouth prevents a
    # pinhole of sky where the lips part during a turn.
    m.ellipsoid((0.,1.563,-.088),(.021,.009,.005),'321919','head',BASE,10,6)

def locks(m,style):
    data=library()
    pos=data[style].astype(float)
    x,y,z=pos.T
    # Inset roots and a small, symmetric allowance for all four jaw lines.
    shawl=ease((1.53-y)/.182)
    pos[:,0]*=1.035+.074*shawl
    pos[:,2]=(z-.009)*1.054+.009
    pos[:,1]+=.00267*ease((y-1.61)/.10)
    if style in ('braid01','long01','ponytail01'):
        # Sweep hanging locks away from shirt and collar. The ends follow
        # chest / pony joints and cannot lag far behind the spine.
        back=ease((z+.012)/.08)
        p=ease((1.554-y)/.184)
        pos[:,2]+=p*(.076*back-.033*(1.-back))
    ids=data[style+'_i']
    p=pos[ids]
    x,y,z=p.T
    blend=ease((1.582-y)/.218)
    near=ease((1.669-y)/.112)*(1.-blend)*.371
    root=np.where(x<0,m.rig.ids['lock_l'],m.rig.ids['lock_r'])
    if style=='ponytail01':
        root=np.where(z>.067,m.rig.ids['pony'],root)
    joints=np.column_stack([np.full(len(x),m.rig.ids['head']),root,
            np.full(len(x),m.rig.ids['chest']),np.zeros(len(x))])
    weights=np.column_stack([1.-blend-near,near,blend,np.zeros(len(x))])
    emit(m,style,pos,WHITE,STRANDS+STYLES.index(style),(joints.astype('i'),weights))

def build(book,r):
    for form in [0,1]:
        for age in range(3):
            for variant in range(4):
                part=Mesh(r)
                portrait(part,form,age,variant)
                book.add(f'face_{form}_{age}_{variant}',part,group='face',form=form,maturity=age)
    for style in STYLES:
        part=Mesh(r)
        locks(part,style)
        book.add('hair_'+style,part,group='hair')

