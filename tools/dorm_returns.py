"""Gable walls in the left ('before') photographs of dorm-lifts.jpg.

The glass stair tower, shallow external fire landings and closed stair
windows are three different forms. The proposed lifts are not present.
Offsets within a gable are estimated from the visible floor modules.
"""
from math import pi,ceil
from buildkit import ground,solid,beam
from facades import Wall
from residential import WHITE,BASE,TINT,SEVEN,EIGHT,NINE,TEN,ELEVEN
import entries,seven

class End:
    """Measure along the short wall, starting on the courtyard side."""
    def __init__(self,o,i,w,flip,front):
        self.o,self.i,self.w=o,i,w
        self.flip,self.front=flip,front
        self.L=w.length
        self.H=o['roofline']
        self.P=self.H/6
        self.tint=TINT[i]
        self.finish=WHITE if i==TEN and not front else self.tint
        self.glass=front
        self.loggia=i!=ELEVEN and (front or i in (NINE,TEN))
        self.low=min(self.grade(x) for x in (0.,self.L*.5,self.L))-.46
        self.axis=7.39 if front else self.L*.48
        self.width=2.31 if self.loggia else 2.01

    def at(self,t):
        return self.L-t if self.flip else t

    def grade(self,t,d=.6):
        x,y,z=self.o['pos']
        u,_,v=self.w.pt(self.at(t),0,d)
        return ground(x+u,z+v)-y

    def slab(self,t,y,w,h,inner,outer,col,k=17,contact=False):
        self.w.slab(self.at(t),y,w,h,outer-inner,col,(inner+outer)*.5,k)
        if contact:
            solid(*self.w.pt(self.at(t),y,(inner+outer)*.5),w,h,outer-inner,self.w.angle)

    def panel(self,t,y,w,h,d,col,k=17):
        self.w.face(self.at(t),y,w,h,col,d,k)

    def shell(self):
        h,p,L=self.H,self.P,self.L
        # Return to the solid gable on each side of a real reveal. The
        # daylight slot behind the rails is narrower than the proposed lift.
        a,b=self.axis-self.width*.5,self.axis+self.width*.5
        for lo,hi in ((0,a),(b,L)):
            x=(lo+hi)*.5
            self.slab(x,(h+self.low)/2,hi-lo+.029,h-self.low+.025,-1.59,.315,self.finish,17,True)
            self.slab(x,(self.low+.48)*.5,hi-lo+.026,.48-self.low,-.21,.39,BASE,12)
            if self.front or self.i==ELEVEN:
                for row in range(1,7):
                    self.slab(x,row*p-.048,hi-lo+.038,.189,.284,.412,WHITE)
        self.slab(self.axis,(h+self.low)*.5,self.width,h-self.low,-1.47,.048,self.tint)
        self.slab(L*.5,h+.217,L+.061,.47,-.36,.424,self.finish)
        self.slab(L*.5,h+.463,L+.123,.079,-.39,.497,WHITE,12)
        # A flat stair enclosure passes the open roof edge. Keep the short
        # roof return open above the larger end panel, as on the photo.
        span=a-.14 if self.front or self.i!=EIGHT else L-b
        x=span*.5 if self.front or self.i!=EIGHT else L-span*.5
        self.slab(x,h+.966,span,1.956,-2.93,.316,self.tint)
        self.slab(x,h+1.954,span+.129,.121,-3.047,.389,WHITE,12)
        if not self.front and self.i==TEN:
            # Ten's two east walls are white with a coral return to the stair.
            self.slab(a-.518,h*.514,1.063,h*1.048,-.23,.468,self.tint)
            self.slab(L-.095,h*.5,.193,h,-.094,.423,self.tint)
        if not self.front and self.i==EIGHT:
            self.slab(self.axis,h*.5,2.861,h+.21,.211,.322,WHITE)
        if self.i==ELEVEN:
            for row in range(1,7):
                self.slab(self.axis,p*row-.048,self.width+.077,.189,.028,.392,WHITE)
        if self.front:
            self.stair_wall()
        if self.loggia:
            self.landings()
        else:
            self.windows()
        if self.front or self.i==ELEVEN:
            self.colonnade()
        if self.i==ELEVEN and not self.front:
            self.rear_steps()
        self.o.setdefault('stair_ends',[]).append(dict(
            side='bow' if self.front else 'rear',
            form='open-landings' if self.loggia else 'windows',
            glazing=self.front,rows=5))

    def stair_wall(self):
        # A dark full-height glass return, with a tall solid fin separating
        # the stair from the narrow outside landing or square window stack.
        h,p=self.H,self.P
        lo,hi=.126,5.097
        a=(lo+hi)*.5
        width=hi-lo
        bottom=self.grade(a)-.49
        self.slab(a,(bottom+h)*.5,width,h-bottom,-1.05,1.111,self.tint,17,True)
        self.slab(a,(bottom+.79)*.5,width+.063,.79-bottom,.254,1.171,BASE,12)
        self.slab(a,h+.233,width+.146,.601,-1.679,1.136,self.tint)
        self.slab(a,h+.551,width+.183,.117,-1.705,1.192,WHITE,12)
        for row in range(6):
            y0=max(.756,row*p)
            y1=(row+1)*p-.053
            self.panel(a,(y0+y1)*.5,width-.24,y1-y0,1.119,'253e4b',19)
            self.panel(a,y0+(y1-y0)*.68,width-.234,.052,1.162,'536573',12)
            self.slab(a,y1,width+.045,.142,1.028,1.217,WHITE)
        for n in range(5):
            u=lo+.112+n*(width-.224)/4
            self.slab(u,h*.5+.339,.053,h-.713,1.097,1.162,'52616a',12)
        x=hi+.37
        self.slab(x,(h+1.823+bottom)*.5,.671,h+1.823-bottom,-1.028,1.298,self.tint,17,True)
        self.slab(x,h+1.836,.775,.114,-1.083,1.382,WHITE,12)

    def landings(self):
        # Five external stair landings with thin metal guards wrapping back
        # to the gable. There is no shaft, cage or separate structure below.
        a,s=self.axis,self.width
        plate=self.tint if self.i==TEN else WHITE
        rail='4c5251' if self.i==TEN else '9c9c90'
        for row in range(1,6):
            y=row*self.P+.014
            self.panel(a,y+1.187,s*.783,2.351,.053,'483f37')
            self.panel(a,y+1.155,s*.685,2.281,.077,'253e4b',19)
            self.panel(a,y+1.123,.056,2.239,.091,'737672',12)
            self.slab(a,y,s+.08,.184,.028,1.439,plate)
            self.slab(a,y+.104,s+.106,.068,.318,1.468,'adaba3',12)
            for side in (-1,1):
                t=a+side*(s*.5-.063)
                self.slab(t,y+.538,.057,.864,1.297,1.357,rail,12)
                self.slab(t,y+.945,.056,.066,.314,1.37,rail,12)
                self.panel(t,y+.563,.052,.744,.397,rail,12)
            for lift in (.304,.522,.731,.944):
                self.slab(a,y+lift,s-.047,.057,1.307,1.361,rail,12)
        self.slab(a,self.H-.114,s+.249,.197,.029,1.496,plate)
        self.slab(a,self.H+.017,s+.347,.073,.121,1.579,'adaba3',12)

    def windows(self):
        a,s=self.axis,self.width
        tint=WHITE if self.i==EIGHT else self.tint
        for row in range(1,6):
            h,w=1.674,s-.398
            y=(row+.502)*self.P
            self.slab(a,y,w+.153,h+.147,.082,.373,'494842',12)
            self.panel(a,y,w,h,.384,'253e4b',19)
            self.panel(a,y,.064,h,.426,'626a69',12)
            self.panel(a,y+.341,w,.052,.423,'626a69',12)
            self.slab(a,y-h*.5-.095,w+.219,.119,.241,.53,tint,12)
        self.slab(a,self.P-.342,2.819,.166,.218,1.403,'9c9c90',12)
        self.panel(a,1.273,1.914,2.524,.398,'344248',19)

    def colonnade(self):
        p,L=self.P,self.L
        a=5.481 if self.front else .135
        b=L-.117
        c=(a+b)*.5
        h=max(p+.046,self.grade(c,1.64)+2.761)
        self.slab(c,h,b-a+.409,.419,1.462,1.925,self.tint)
        self.slab(c,h+.248,b-a+.46,.092,1.431,1.979,'e4dcc8' if self.i not in (TEN,ELEVEN) else self.tint,12)
        if self.front:
            positions=(self.axis+self.width*.5+.192,(b+self.axis+1.47)*.5,b)
        else:
            positions=(a,a+3.49,self.axis-1.793,self.axis+1.793,b-3.49,b)
        for t in positions:
            bottom=self.grade(t,1.68)-.231
            self.slab(t,(bottom+h)*.5,.432,h-bottom,1.463,1.918,self.tint,17,True)
            self.slab(t,bottom+.36,.583,.771,1.389,2.008,'ada798',12)
            self.slab(t,h,.377,.411,.06,1.978,self.tint)
        # Recessed centre below the landings. Keep the circulation window
        # without adding a second dormitory address on the same frontage.
        if self.loggia:
            self.panel(self.axis,1.612,self.width*.75,2.075,.175,'37535b',19)
            self.panel(self.axis,1.612,.054,2.076,.19,'778684',12)

    def rear_steps(self):
        # Both west gables of Eleven show a short exterior flight under
        # the canopy. Heights are tied to the local terrain, not measured.
        x,y,z=self.o['pos']
        u,_,v=self.w.pt(self.at(self.axis),0,0.)
        f=entries.Local(x+u,z+v,self.w.angle+pi,x,y,z)
        rise=.279-f.y
        count=max(4,ceil(rise/.157))
        w=2.545
        toe=1.322+.324*count
        low=ground(*f.plan(0,toe))-y-f.y
        first=len(self.o['verts'])
        f.slab(0,rise-.612,.757,w,1.224,1.18,'ada798',12)
        for n in range(count):
            h=rise+(low-rise)*n/count
            f.slab(0,h-.642,1.484+n*.324,w,1.284,.326,'b7b0a0',12)
        entries.top_planes(f,w,first,rise,1.322,toe,rise-low)
        for side in (-1,1):
            a,w0=side*(w*.5-.059),.75
            beam(f.p(a,rise+w0,1.321),f.p(a,low+w0,toe),.042,'69767b',6)
            for d,h in ((1.321,rise),(toe,low)):
                f.slab(a,h+.319,d,.074,.879,.074,'69767b',12,True)

def build(o,i,p):
    x,_,z=o['pos']
    if i==SEVEN:
        # The four exposed ends differ in depth. Use the outer face of
        # each upper wing, rather than fitting across a recessed landing.
        for u,v0,v1,reverse in [(780,342,447,True),(785,626,729,False),
                               (280,733,625,True),(270,456,346,False)]:
            w=Wall(seven.local(u,v0),seven.local(u,v1),x,z)
            End(o,i,w,reverse,True).shell()
        corners=list(p.exterior.coords)
        for j in (2,6):
            w=Wall(corners[j],corners[j+1],x,z)
            for k in range(1,6):
                w.face(w.length*.5,(k+.521)*o['roofline']/6,1.669,1.857,'253e4b',.038,19)
                w.slab(w.length*.5,(k+.521)*o['roofline']/6-.961,1.827,.093,.311,WHITE,.099,12)
    else:
        corners=list(p.exterior.coords)
        for j in (1,3,7,9):
            w=Wall(corners[j],corners[j+1],x,z)
            End(o,i,w,j in (3,9),j in (3,7)).shell()
    assert len(o['stair_ends'])==4
