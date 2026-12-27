"""Local terrain-aligned entrance sets. No assumptions of full-size arches at minor gates.
See docs/locations-v3.md for original map assets, photographs and uncertainty.
"""
from buildkit import *
from shapely.geometry import Point, box as rect
from entries import Local
# Gate centre, inward-facing unit normal from actual approach roads.
# The small west opening is the other path crossing on the residential boundary,
# *not* the iron foot gate at the take-away lockers.
SITES=[
 ('north_gate','北门',-489,-557.4,.945,.331,11.4,'north'),
 ('east_gate','东门',254.5,66.5,-.999,.022,8.1,'east'),
 ('southwest_gate','西南门',-597.3,147.3,.627,-.779,9.7,'west'),
 ('foot_gate','小铁门',-463.4,-25.69,.792,.611,3.55,'ped'),
 ('west_gate','小西门',-520.91,47.02,.78,.63,4.5,'small')]
SAND='ddd3c0'; CAP='a89c89';STEEL='293741';WARM='d7b373'
def coords(x,z,u,v):
    return Local(x,z,atan2(-u,v),x,ground(x,z),z)
def build(place,paint,path):
    for ID,label,x,z,u,v,w,mode in SITES:
        obj=node(ID,label,x,z,'landmark')
        obj['category']='gate'
        f=coords(x,z,u,v)
        def dy(a,b):
            return ground(*f.plan(a,b))-f.Y
        def slab(a,h,b,ww,hh,dd,color,kind=0,block=False):
            f.slab(a,h+dy(a,b),b,ww,hh,dd,color,kind,block)
        def post(a,depth,tall,wide):
            slab(a,tall*.45,depth,wide,tall+1.32,wide,SAND,block=True)
            slab(a,.19,depth,wide+.16,.90,wide+.16,CAP)
            for i in range(5):
                slab(a,.68+i*.43,depth,wide+.015,.027,wide+.015,'b0a795')
            slab(a,tall+.25,depth,wide+.23,.17,wide+.23,'8f877d')
            slab(a,tall+.41,depth,wide+.31,.16,wide+.31,SAND)
            slab(a,tall+.52,depth,wide+.07,.11,wide+.07,CAP)
        def baluster(left,right,t,h):
            for i in range(2):
                slab((left+right)/2,.20+i*(h-.21),t,right-left,.081,.064,STEEL)
            for i in range(int((right-left)/.14)+1):
                slab(left+i*.14,h/2,t,.031,h+.08,.035,STEEL)
        def plaque(a,b):
            slab(a,1.75,b,.72,1.19,.09,'3b4247')
            f.label(label,a,1.79+dy(a,b),b+.061,.195 if len(label)==3 else .245,'f2cb78')
        # Clear opening and approach. The passage is never occupied by the sign.
        path([f.plan(0,-3),f.plan(0,5),f.plan(0,13)],w-.24,11 if mode in ('ped','small') else 2)
        for side in (-1,1):
            a=(w/2+.38)*side
            post(a,0,2.63 if mode in ['small','ped'] else 3.34,.67 if mode in ['small','ped'] else 1.02)
            # Open iron leaf running along the inside edge with brass trim.
            length=min(3.1,w*.42)
            rail=side*(w/2-.14)
            for k in range(int(length/.162)+1):
                slab(rail,1.16,.16+.162*k,.041,2.09,.033,STEEL)
            for high,thick in [(.23,.099),(.48,.046),(1.1,.08),(2.12,.10)]:
                slab(rail,high,length*.5+.15,.085,thick,length+.16,STEEL)
            for e in (.11,length+.17):
                slab(rail,1.136,e,.112,2.13,.11,WARM)
            slab(rail,.66,.15+length*.5,.09,.18,length,STEEL)
            solid(*f.p(rail,1.16+dy(rail,length*.5),length*.5),.17,2.38,length+.42,f.rot)
        plaque(w/2+.38,.388 if mode in ('ped','small') else .56)
        if mode=='ped':
            # Banks of insulated pickup lockers on the indoor approach, not a parcel office.
            a=-2.87
            slab(a,1.04,6.0,.82,2.23,5.68,'455a64',block=True)
            for col in range(11):
                for row in range(4):
                    t=3.43+col*.51
                    clr=('d4dcd4','dbc276','e3e9ea','d6dedc')[(col//3+row)%4]
                    slab(a+.439,.36+.435*row,t,.076,.413,.49,clr)
                    slab(a+.487,.36+.435*row,t-.16,.03,.043,.073,STEEL)
            slab(a+.48,2.027,6,.13,.368,5.67,'425968')
            slab(a,2.268,6,1.36,.1,5.96,SAND)
            sign('外 卖 自 提 柜',*f.p(a+.569,2.017+dy(a,6),6),.242,'f7efe3',f.rot-pi/2)
            path([f.plan(-2.45,3),f.plan(-2.45,9.3)],2.46,11)
            continue
        if mode=='small':
            for side in (-1,1):
                for j in range(2):
                    slab(side*(w*.5+.97),1.03,.9+j,.076,2.02,.081,STEEL)
            continue
        # Inbound shelter and boom, open, to maintain continuous pedestrian access.
        a=-(w/2-.95)
        slab(a,1.23,1.76,1.48,2.57,2.4,'65706d',block=True)
        for s in [-1,1]:
            slab(a+.745*s,1.665,1.74,.056,1.19,2.19,'30475a',1)
            slab(a,1.655,1.76+1.224*s,1.36,1.19,.06,'425c67',1)
            slab(a,1.637,1.76+1.28*s,.06,1.25,.08,SAND)
        slab(a,2.61,1.76,2.02,.16,2.89,SAND)
        slab(a,2.711,1.76,2.12,.11,2.97,STEEL)
        for side in [-1,1]:
            p=(w/2-2.15)*side
            slab(p,.68,.58,.38,1.3,.4,'d6bb73',block=True)
            for j in range(7):slab(p,1.47+j*.315,.58,.08,.313,.088,'d45034' if j%2 else 'fff6e0')
        if mode=='north':
            # Connect the span to the flanking slopes rather than leave a freestanding arch.
            for side in [-1,1]:
                for j in range(3):
                    off=side*(7.14+3.43*j)
                    slab(off,1.23,0,.59,3.64,.58,SAND,block=True)
                    slab(off,2.91,0,.73,.174,.7,CAP)
                    slab(off,2.99,0,.84,.108,.89,SAND)
                    slab(off+side*1.72,.16,0,3.52,.89,.36,CAP,block=True)
                    baluster(off+side*1.72-1.57,off+side*1.72+1.57,0,2.08)
                    solid(*f.p(off+side*1.72,dy(off+side*1.72,0)+1.16,0),3.5,2.66,.25,f.rot)
            
            # Full span over two clear lanes; low, stepped off-white lintels as in the 2022 image.
            for s in (-1,1):
                post(s*(w/2+.38),3.17,4.91,1.14)
                post(s*(w/2+.38),0,4.91,1.14)
                slab(s*(w*.5+.38),4.76,1.585,1.15,1.17,4.45,SAND)
            slab(0,5.23,1.57,w+3.35,.98,5.17,SAND,block=True)
            slab(0,5.78,1.57,w+3.95,.14,5.65,'eeeadc')
            slab(0,5.99,1.57,w+.13,.29,4.38,'c6ba9e')
            f.label('哈 尔 滨 工 业 大 学',0,5.23+dy(0,1.57),4.19,.48,'77512b')
            for j in range(-4,5):slab(j*1.09,4.722,1.56,.38,.062,.166,'ffdf8d',2)
        if mode=='east':
            for s in (-1,1):
                a=s*(w/2+2.15)
                baluster(a-1.55,a+1.55,0,1.63)
def views():
    q=[]
    for id,label,x,z,u,v,w,mode in SITES:
        d={'north':21,'ped':10,'west':14,'east':13,'small':11}[mode]
        q.append([label,x+u*d,z+v*d,atan2(u,v),.052 if mode=='north' else -.026])
    return q
