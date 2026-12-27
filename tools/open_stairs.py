"""Outdoor stairs and landings with two or more passable storeys at one XZ.

Wall-local u runs along a facade, d points away from it. The deck locator
uses the foot level. A character can take each flight and the switchbacks
without snapping to a landing overhead. These are visual fits, not stair plans.
"""
from architecture import *
from buildkit import frame

GREY='777973'
PALE='d2cebf'
HAND='817e72'
EDGE='aaa697'
class Landing:
    def __init__(self,owner,face):
        self.o=owner;self.f=face;self.angle=face.angle
        self.pos=owner['pos']
    def at(self,u,d,y):return self.f.pt(u,y,d)
    def world(self,u,d):
        x,_,z=self.at(u,d,0)
        return [x+self.pos[0],z+self.pos[2]]
    def grade(self,u,d):return ground(*self.world(u,d))-self.pos[1]
    def patch(self,u,d,w,l,y,slope=.0,turn=0):
        self.o.setdefault('walk_surfaces',[]).append(dict(center=self.world(u,d),
              span=[w+.012,l+.014],y=y+self.pos[1],slope=slope,yaw=self.angle+turn,elevated=True))
    def floor(self,u,d,w,l,y,tint=PALE,thickness=.116):
        # Upper face is supported analytically. A separate underside and
        # inset slab stop flyers and people walking under the lower landing.
        start=len(self.o['verts'])
        box(*self.at(u,d,y-thickness*.5),w,thickness,l,tint,12,self.angle)
        self.o.setdefault('tread_faces',[]).append([start,len(self.o['verts'])])
        solid(*self.at(u,d,y-thickness*.5-.02),w-.003,thickness-.017,l-.003,self.angle)
        self.patch(u,d,w,l,y)
    def rail(self,a,b,h=.946,supports=4,thin=True):
        u,d,y=a;v,e,t=b
        def pt(k,r):
            return self.at(u+(v-u)*k,d+(e-d)*k,y+(t-y)*k+r)
        for z,r,col in [(h,.034,HAND),(.473,.018,GREY),(.119,.023,GREY)]:
            beam(pt(0.,z),pt(1.,z),r,col,6)
        for j in range(supports+1):
            k=j/supports
            beam(pt(k,-.061),pt(k,h+.011),.028,EDGE,6)
            if j<supports and thin:
                for n in (1,2):
                    q=(n/3.+j)/supports
                    beam(pt(q,.119),pt(q,h),.011,EDGE,4)
    def tread(self,u,d,stepper,width,base,rise,run,n,tone=PALE,metal=True,rails=(-1,1),lips=True):
        # ux,dz in the local (u,outward) basis.
        du,dv=stepper
        assert abs(du*du+dv*dv-1.)<1.e-5
        offset=atan2(-du,-dv)
        angle=self.angle+offset
        def coord(dist,side=0.):return u+dist*du-side*dv,d+dist*dv+side*du
        def p(s,x,h):return self.at(*coord(s,x),h)
        start=len(self.o['verts'])
        for j in range(n):
            h=base+(j+1)*rise/n
            tread=run/n
            t=(j+.5)*tread
            box(*p(t,0,h-.031),width,.062,tread+.012,tone,12 if metal else 36,angle)
            if lips:
                box(*p(t-.45*tread,0,h-.003),width+.017,.026,.049,'e5e0cf',12,angle)
            if not metal:box(*p(t-.46*tread,0,h-rise/n*.53-.053),width,.18+rise/n,.059,'b7aa95',36,angle)
        self.o.setdefault('tread_faces',[]).append([start,len(self.o['verts'])])
        # No filled triangular side wall. Only the stringers and a thin
        # collision soffit remain below the flight.
        self.patch(*coord(run*.5),width,run,base+rise*.5,rise/run,offset)
        h0=base-.164;h1=h0+rise
        half=width*.495
        quad(p(0,-half,h0),p(0,half,h0),p(run,half,h1),p(run,-half,h1),GREY if metal else 'baac94',12)
        for j in (-1.,1.):
            low=base-.119;high=low+rise
            axis=j*half
            beam(p(0,axis,low),p(run,axis,high),.093 if metal else .124,GREY if metal else tone,6)
            if j in rails:self.rail((*coord(.0,axis),base+.024),(*coord(run,axis),base+rise+.024),supports=max(3,n//3),thin=metal)
        return coord(run)
    def access(self,u,d,a,b,h,col):
        start=self.grade(u,d)
        high=h-start
        for side in (-1.,1.):
            x=u+side*a*.5
            box(*self.at(x,d,start+high*.5),.084,high+.155,b,col,12,self.angle)

def fire_escape(o,f,first=False):
    a=Landing(o,f)
    count=o['levels']-1
    u=f.length*(.68 if first else .378)
    du=3.354 if first else 3.061
    width=1.125
    outer=2.61 if first else 2.58
    inner=.093
    flightA=inner+width*.5+.073
    flightB=outer-width*.5-.09
    depth=outer-inner
    centre=(inner+outer)/2
    landing=1.341
    start=u-du*.5
    end=start+du
    low=a.grade(start-.681,flightA)+.021
    pitch=3.201 if first else 3.217
    # The public plan at these short ends indicates stairs. Flight geometry
    # follows album 27. All numbers and exact access are provisional.
    o['exterior_stair']=dict(wall=f.j,flights=2*count,height=pitch*count,
        start=a.world(start-.654,flightA),end=a.world(start-.654,flightB),width=width,
        loop=[a.world(t,v) for t,v in [(start-.65,flightA),(end+.652,flightA),(end+.652,flightB),(start-.65,flightB)]])
    # Four posts and two intermediate metal outriggers.
    for t in [start-landing+.078,start-.013,end+.019,end+landing-.073]:
        for v in (inner+.106,outer-.104):
            ground0=a.grade(t,v)-.119
            cap=low+count*pitch+(1.002 if t<end else -pitch*.5+1.002)
            base=a.at(t,v,(cap+ground0)/2)
            box(*base,.096,cap-ground0,.096,GREY,12,f.angle)
            solid(*base,.091,cap-ground0,.091,f.angle)
            box(*a.at(t,v,ground0+.184),.224,.282,.203,'b7b3a5',12,f.angle)
    for floor in range(count+1):
        y=low+floor*pitch
        if floor>0:
            a.floor(start-landing*.5,centre,landing,depth,y)
            a.rail((start-landing+.068,inner+.11,y),(start-landing+.068,outer-.116,y),supports=3)
            a.rail((start-landing+.068,outer-.092,y),(start,outer-.092,y),supports=2)
            if floor==count:a.rail((start-.02,inner+.112,y),(start-.02,centre,y),supports=2)
            # Landing lights meet the gap; only one labelled main entrance.
            x=start-landing*.5
            f.slab(x,y+1.181,1.184,2.372,.152,STONE,.135,17)
            f.slab(x,y+1.121,.96,2.243,.061,'394b56',.239,12)
            f.pane(x,y+1.591,.763,1.081,.283,'2c4151',16)
            f.slab(x+.289,y+1.092,.057,.386,.074,WHITE,.335,12)
        if floor==count:break
        mid=y+pitch*.5
        a.floor(end+landing*.5,centre,landing,depth,mid)
        a.rail((end+landing-.041,inner+.072,mid),(end+landing-.041,outer-.077,mid),supports=3)
        a.rail((end,outer-.077,mid),(end+landing-.041,outer-.077,mid),supports=2)
        a.tread(start,flightA,(1.,0.),width,y,pitch*.5,du,10,tone=PALE,rails=(1,))
        a.tread(end,flightB,(-1.,0.),width,mid,pitch*.5,du,10,tone=PALE,rails=(-1,))
        for sign in (-1.,1.):
            t=start-.132 if sign<0 else end+.164
            h=y if sign<0 else mid
            if floor>0:
                beam(a.at(t,.123,h-.722),a.at(t,outer*.782,h-.124),.043,GREY,5)
