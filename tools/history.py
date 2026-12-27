"""Museum elevations rebuilt in local XZ. The main door faces the path to H.
The open arcade and the tower are separate from the rectangular hall.
"""
from buildkit import *
from shapely.geometry import box as rect
from landmarks import _row,_pillar,_entrance,_ring,_cupola,GLASS
IVORY='f4e3be';WHITE='faf4df';WALL='ebd4a4';SLATE='596370';HAZE='b6b4aa'
def hipped(x,z,y,w,d,rise):
    p=[(x-w/2,y,z-d/2),(x+w/2,y,z-d/2),(x+w/2,y,z+d/2),(x-w/2,y,z+d/2)]
    h=max(0,(d-w)/2)
    a,b=(x,y+rise,z-h),(x,y+rise,z+h)
    tri(p[1],p[0],a,SLATE)
    tri(p[3],p[2],b,SLATE)
    quad(p[0],p[3],b,a,SLATE)
    quad(p[2],p[1],a,b,SLATE)
    for k,t in enumerate([a,a,b,b]):beam(p[k],t,.073,'798590',5)
    if h:beam(a,b,.098,'818c95',6)
    for side in (-1,1):
        for i in range(round(d*2)):
            v=(i+.5)/round(d*2)
            q=z-d/2+d*v
            limit=min(abs(q-(z-d/2)),abs(q-(z+d/2)),w/2)
            beam((x+side*w/2,y+.005,q),(x+side*(w/2-limit),y+rise*2*limit/w+.005,q),.025,'687481',4)
def build():
    obj=node('museum','哈尔滨工业大学博物馆（威海）',-19,-129)
    obj['entrances']=[dict(pos=[-6.35,-132.],normal=[1,0],family='road',confirmed=True)]
    # Long axis runs parallel to way 135176850. The long facade has the entry apron.
    box(5,4.67,0,14.73,10.14,42.4,WALL)
    solid(5,4.67,0,14.73,10.14,42.4)
    for y,h,inset,col in [(.25,.68,.29,'b1a793'),(4.69,.28,.3,IVORY),(9.35,.45,.61,WHITE),(9.7,.31,.95,SLATE)]:
        box(5,y,0,14.73+inset,h,42.4+inset,col)
    hipped(5,0,9.82,15.84,43.58,2.55)
    _row(5,-21.21,13,pi,.4,2,4.46,2.9)
    _row(-2.41,-.2,38.,pi/2,.66,2,4.25,3.54)
    _row(12.4,-15.23,10.4,-pi/2,.66,2,4.25,3.45)
    _row(12.4,11.14,18.54,-pi/2,.66,2,4.25,3.72)
    # Shallow front porch recognizable in the winter top-down image.
    box(12.67,4.4,-3,1.12,9.33,9.03,IVORY)
    for z in [-7,-5.97,-.03,1]:
        box(13.35,4.5,z,.52,9,.46,WHITE)
        box(13.48,.42,z,.82,.87,.76,HAZE)
        box(13.54,8.62,z,.87,.43,.85,WHITE)
    box(13.33,9,-3,1.21,.58,9.73,WHITE)
    # 2021 October entrance photos show a full-height paired order,
    # central arched fanlight, pediment and splayed granite cheek walls.
    box(14.53,8.49,-3,3.99,.64,10.63,IVORY)
    box(14.53,8.87,-3,4.19,.17,10.95,WHITE)
    box(14.53,8.13,-3,3.81,.18,10.49,WHITE)
    for c0 in [-7.3,-6.35,.35,1.30]:
        _pillar(15.95,c0,.39,7.83,.375,WHITE)
        box(15.95,.622,c0,.92,.47,.92,HAZE)
        box(15.95,7.899,c0,.86,.37,.86,WHITE)
        solid(15.95,3.91,c0,.76,8.1,.76)
    for x0 in [13.1,16.551]:
        tri((x0,8.9,-8.34),(x0,10.83,-3),(x0,8.9,2.34),IVORY)
    for side in [-1,1]:
        beam((16.579,8.87,-3+5.48*side),(16.579,10.93,-3),.103,WHITE)
        quad((12.9,8.9,-3+5.48*side),(12.9,10.94,-3),(16.52,10.94,-3),(16.52,8.9,-3+5.48*side),SLATE)
    box(16.588,8.43,-3,.167,.665,7.7,'eee2ba')
    sign('哈尔滨工业大学（威海）博物馆',16.701,8.43,-3,.404,'51462f',-pi*.5)
    for j in range(24):
        def arch(i,r0):return 13.623,5.21+r0*sin(i*pi/24),-3+r0*cos(i*pi/24)
        tri((13.62,5.21,-3),arch(j,1.98),arch(j+1,1.98),'31251e')
        beam(arch(j,2.1),arch(j+1,2.1),.17,WHITE,6)
        if j%3==0:beam((13.652,5.21,-3),arch(j,1.98),.034,'957650',5)
    box(13.55,3.03,-3,.167,4.59,4.14,'31251e')
    for j in range(-2,3):
        box(13.68,3.338,-3+j*.801,.095,3.84,.064,'7c6652')
    for z in [-7.72,1.72]:
        box(17.33,1.08,z,2.98,2.35,.84,'a8a196')
        box(17.34,2.305,z,3.21,.14,1.01,'d4c9b3')
        solid(17.33,1.05,z,3.12,2.34,.92)

    # Rotate door assembly around its hinge line to face +X.
    start=len(obj['verts'])
    _entrance(0,0,.835,3.59)
    for k in range(start,len(obj['verts'])):
        x,y,z,nx,ny,nz,*tail=obj['verts'][k]
        obj['verts'][k]=(13.747+z,y,-3-x,nz,ny,-nx,*tail)
    solid(13.,1.87,-3,1.26,4,7.46)
    for i in range(8):
        top=.826-.112*i
        box(14.7+i*.603,top-.65,-3,1.64,1.30,8.6,'b2b0a8')
        box(15.49+i*.603,top,-3,.092,.035,8.64,'857d74')
    # Actual courtyard: the two legs run from the hall to an arc, not a solid cylinder.
    cx,cz=-5.,-2.
    for j in range(9):
        a=pi+j*pi/8
        x,z=cx+10.09*sin(a),cz+10.09*cos(a)
        _pillar(x,z,-.35,6.48,.33)
        solid(x,3,z,.69,6.85,.69)
    _ring(cx,cz,5.4,11.6,5.78,3.46,IVORY,SLATE,pi,2*pi,56)
    for j in range(56):
        def p(k,r,y):return (cx+r*sin(pi+k*pi/56),y,cz+r*cos(pi+k*pi/56))
        quad(p(j,5.35,10.65),p(j,11.86,9.24),p(j+1,11.86,9.24),p(j+1,5.35,10.65),SLATE if j%2 else '535c65')
        beam(p(j,5.35,10.65),p(j,11.86,9.24),.032,'828993',4)
    for k in range(8):
        a,b=pi+k*pi/8,pi+(k+1)*pi/8
        def q(u,h):
            t=a+u*(b-a)
            return cx+10.14*sin(t),h,cz+10.14*cos(t)
        for m in range(10):
            def arc(i):return q(i/10,4.16+1.55*sqrt(max(0,1-((i-5)/5)**2)))
            quad(arc(m),arc(m+1),q((m+1)/10,5.86),q(m/10,5.86),IVORY)
            beam(arc(m),arc(m+1),.087,WHITE,5)
    _ring(cx,cz,5.19,5.51,9.18,1.59,WHITE,WHITE,pi,2*pi,56)
    for t in [-1,1]:
        box(-3,7.53,cz+t*8.65,5.55,3.51,6.37,IVORY)
        box(-3,9.43,cz+t*8.65,5.77,.65,6.41,SLATE)
        box(-3,9.95,cz+t*5.47,5.7,1.46,.38,WHITE)
    # Winter overhead view: a low cross-passage behind the inner court.
    for j in range(5):
        box(-9+j*.67,.21-j*.052,-6.8,1.46,.49-j*.085,2.57,HAZE)
    # Tower stands on the terrace side of the arcade, offset from the hall centre.
    X,Z=-.75,10.48
    box(X,7.94,Z,7.7,16.21,7.7,IVORY)
    solid(X,7.94,Z,7.7,16.21,7.7)
    for k in range(4):
        a=k*pi/2
        for j in [-1,0,1]:
            x,z=X+3.862*sin(a)+.76*j*cos(a),Z+3.862*cos(a)-.76*j*sin(a)
            box(x,13.81,z,.623,1.73,.145,WHITE,rot=-a)
            box(x+.086*sin(a),13.81,z+.086*cos(a),.427,1.53,.089,'47535d',1,-a)
    for y,w in [(15.83,8.23),(16.25,8.76),(16.66,9.08)]:box(X,y,Z,w,.37,w,WHITE)
    cyl(X,18.57,Z,3.45,3.79,WALL,32)
    for j in range(12):
        a=j*pi/6
        box(X+3.44*sin(a),18.62,Z+3.44*cos(a),.762,2.69,.16,'324657',1,-a)
        _pillar(X+3.84*sin(a+.26),Z+3.84*cos(a+.26),16.75,3.88,.229,WHITE)
    cyl(X,20.68,Z,4.21,.42,WHITE,32)
    _cupola(X,Z,20.88,3.97,'344b55')
    # Arched springings follow the outer columns. 
    for j in range(8):
        def vertex(k,yh):
            a=pi+(j+k/12)*pi/8
            return cx+10.65*sin(a),yh,cz+10.65*cos(a)
        for k in range(12):
            def spring(j1):return vertex(j1,4.3+1.56*sqrt(max(0,1-((j1-6)/6)**2)))
            quad(spring(k),spring(k+1),vertex(k+1,6.19),vertex(k,6.19),IVORY)
    # End balcony is open, and is not the main entrance.
    for x in (1.43,10.14):
        _pillar(x,24.22,-.32,5.09,.49)
        solid(x,2.5,24.22,1.,5.,1.)
        box(x,7.24,21.71,.56,5.43,.56,IVORY)
    box(5.76,4.75,23.31,10.53,.5,5.76,IVORY)
    box(5.76,5.07,23.31,10.66,.15,5.85,SLATE)
    box(5.76,5.44,26.09,10.66,.67,.28,WHITE)
    for x in (.55,10.96):box(x,5.44,23.61,.28,.67,5.18,WHITE)
    _row(5.68,21.25,9.97,0,.53,1,3.55,2.49,width=.54,arch=True)
    box(5.76,9.81,20.56,10.79,.55,5.65,WHITE)
    hipped(5.76,20.1,10.16,11.2,7.27,1.93)
    box(-4.62,1.89,11.97,.14,2.84,1.67,'354859',1)
    for j in range(6):box(-5.-.422*j,.265-j*.056,11.97,.609,.596-j*.063,2.03,HAZE)

def site(place,paint,path):
    paint(rect(-7,-138,11.6,-126),3)
    path([(12,-162),(11,-132),(10,-72)],4.45,3)
    path([(10,-72),(10,-51)],4.45,3)
    # Two narrow strips to the south-side terrace.
    for x in [-17,-11]:
        for j in range(13):
            paint(rect(x-1,-103.2+j*.69,x+1,-102.8+j*.69),3)
    for j in range(11):
        x=11.74-.0345*(6.7*j)
        z=-158+6.7*j
        paint(Polygon([(x-.82,z),(x,z+.82),(x+.82,z),(x,z-.82)]),12)
        if abs(z+132)>6:
            place('pine',x+4,z,.95+.11*sin(j),j)
            if j%3==0:place('lamp',x-2.7,z,.7,0)
    for z in [-142,-122]:
        for j in range(7):place('bush',-4+j*1.63,z,.86,j)
