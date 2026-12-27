"""A symmetrical rest skeleton shared by the two adult silhouettes.
The local axes match the engine and the editable Blender file.
"""
from figurekit import Mesh,Rig,vec,rgb,miter,rot,unit,X,Y,Z,accessory_strip
from math import pi,tau,cos,sin,hypot,sqrt
from random import Random
import numpy as np
# Vertex pigment IDs, decoded by student.gdshader. Most wearable colours are
# controlled by the wardrobe, not baked into a particular body or profession.
BASE,SKIN,HAIR,IRIS,EYEWHITE,PUPIL,LIGHT,LIP,BROW=range(9)
TOP,LOWER,POP,SHOE,SOLE,BRIGHT,PANEL,THREAD,METAL,FIT,PACK,CREST,GLOW,TOE,PRINT,TINT,DENIM,SOCK=range(9,27)
WHITE='ffffff'
EGGSHELL='ede9da'
WARM='ead1bf'
LEATHER='654f4c'
INK='293141'
LINE='3c424e'
CREAM='f7f3e8'
GLINT='d6dad7'
SIDE=[(-1.,'l'),(1.,'r')]
def skeleton():
    r=Rig('student')
    r.joint('hips',None,(0,.928,.016))
    r.joint('spine','hips',(0,1.054,.007))
    r.joint('chest','spine',(0,1.23,-.001))
    r.joint('neck','chest',(0,1.442,-.005))
    r.joint('head','neck',(0,1.536,-.018))
    for s,key in SIDE:
        r.joint('clavicle_'+key,'chest',(s*.057,1.389,-.002))
        r.joint('arm_'+key,'clavicle_'+key,(s*.174,1.384,-.003))
        r.joint('elbow_'+key,'arm_'+key,(s*.215,1.116,.026))
        r.joint('hand_'+key,'elbow_'+key,(s*.243,.871,-.026))
        r.joint('grip_'+key,'hand_'+key,(s*.245,.797,-.037))
        r.joint('thigh_'+key,'hips',(s*.088,.908,.012))
        r.joint('knee_'+key,'thigh_'+key,(s*.097,.51,-.016))
        r.joint('ankle_'+key,'knee_'+key,(s*.098,.092,.019))
        r.joint('toe_'+key,'ankle_'+key,(s*.098,.042,-.111))
        r.joint('eye_'+key,'head',(s*.032,1.627,-.103))
        r.joint('lock_'+key,'head',(s*.079,1.676,.016))
    r.joint('hem_front','hips',(0,.904,.013))
    r.joint('hem_back','hips',(0,.904,.013))
    r.joint('pony','head',(0,1.69,.082))
    r.joint('tuft','pony',(0,1.526,.135))
    return r
def scale_width(form):
    return [1.,.905][form]
def patch(m,pts,n,tone,tag,bone):
    vertices=np.asarray(pts,float)
    if vertices.ndim==2:
        m.plane(pts,tone,bone,tag);return
    v,h=vertices.shape[:2]
    normal=np.broadcast_to(unit(np.array(n)),vertices.shape)
    tex=np.stack(np.meshgrid(np.linspace(0.,1.,h),np.linspace(0.,1.,v)),axis=-1)
    m.grid(vertices,normal,tex,tone,tag,bone)
def binding(rig,heights):
    rows=np.zeros((len(heights),1,4),int);weights=np.zeros((len(heights),1,4))
    for j,b in enumerate(heights):
        row=rig.influence(b)
        rows[j,0]=row[0];weights[j,0]=row[1]
    return rows,weights
def stem_curve(m,points,r,tone,bone,tag=BASE,n=6,steps=2,side=None):
    if side is None:
        axis=unit(np.asarray(points[-1])-points[0])
        side=X if abs(axis[0])<.9 else Z
    radii=[r]*len(points) if np.ndim(r)==0 else r
    m.tube([(*q,a)for q,a in zip(points,radii)],tone,bone,tag,n,steps,side=side)
def stud(m,point,r,height,tone,bone,tag=METAL,n=9):
    m.ellipsoid(point,(r,r,height),tone,bone,tag,n,5)
def boxlet(m,x,y,z,w,h,d,tone,bone,tag=BASE):
    m.ellipsoid((x,y,z),(w*.5,h*.5,d*.5),tone,bone,tag,12,6,flat=.284)
def side_arm(m,bone,p0,p1,r1,r2,col,tag,n=10):
    m.tube([(*p0,r1),(*p1,r2)],col,bone,tag,n,1)
