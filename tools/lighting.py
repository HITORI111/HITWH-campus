"""Architectural light families and low-power night light sockets.
Camera references: 358853967 04:06–04:18, user snow video and photo 20.
"""
from math import pi,tau,sin,cos,atan2,hypot
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.prepared import prep
from buildkit import B,ground,box,quad,cyl,beam,node,solid,relief

SOURCES={'portal_light':[2.118,12.186],'avenue_light':[2.21,6.54],'lamp':[0.,4.12],
         'plaza_light':[0.,6.02],'gardenlamp':[0.,3.08]}
INK='293d4b'
BLUE='265585'
ZINC='cdd5d7'
SLATE='627786'
def _foot(tone):
    box(0,-.032,0,.395,.225,.395,'a6a298')
    cyl(0,.101,0,.194,.054,SLATE,8)
    for x in (-.125,.125):
        for z in (-.125,.125):cyl(x,.13,z,.021,.069,INK,6)
    cyl(0,.516,0,.139,.801,tone,10,.112)
    cyl(0,.935,0,.121,.048,SLATE,10,.106)
    cyl(0,.97,0,.103,.056,tone,10,.078)
    box(.13,.54,0,.017,.476,.099,SLATE)
    box(.142,.543,0,.014,.429,.076,tone)
    for h in (.35,.737):box(.152,h,0,.015,.015,.02,'b6bec2')

def _glass(x,y,z,r):
    # Staggered opal globe and socket, the emitters use the seasonal glass ID.
    for i in range(6):
        a,b=pi*(i/6-.5),pi*((i+1)/6-.5)
        for k in range(9):
            def ring(phi,j):
                return x+r*cos(phi)*cos(tau*j/9),y+1.035*r*sin(phi),z+r*cos(phi)*sin(tau*j/9)
            quad(ring(a,k),ring(b,k),ring(b,k+1),ring(a,k+1),'fff8e6' if i>1 else 'e7ded1',2)

def _arm(chain,r,tone):
    for a,b in zip(chain,chain[1:]):beam(a,b,r,tone,6)

def models():
    # The two taller, silver dual heads in aerial 07, outside the south gate.
    node('portal_light','南门外 · 高低双臂路灯',0,0,'prototype')
    _foot(ZINC)
    cyl(0.,6.43,0,.101,11.06,'dbe0df',12,.056)
    for j,(side,y) in enumerate([(1.,11.875),(-1.,8.911)]):
        chain=[(0,y-.669,0),(.317*side,y-.133,0),(.754*side,y+.166,0),(1.793*side,y+.386,0)]
        _arm(chain,.065,'e8e9e1')
        _arm([(0,y-.136,0),(.316*side,y+.044,0),(.749*side,y+.166,0)],.046,ZINC)
        for h in (y-.74,y+.061):cyl(.0,h,.0,.118,.127,'e3e4de',9)
        cyl(2.095*side,y+.397,0,.542,.101,'d1d6d3',12,.413,rz=.178)
        cyl(2.111*side,y+.316,0,.418,.083,'ffefca',12,.446,2,.148)
    node('avenue_light','道路灯 · 蓝白单臂',0,0,'prototype')
    _foot(BLUE)
    cyl(0,1.41,0,.084,.896,BLUE,10,.078)
    cyl(0,1.816,0,.084,.065,'dedfce',10)
    cyl(0,4.023,0,.083,4.39,ZINC,10,.048)
    pts=[(1.14-1.14*cos(i*pi/16),6.211+.821*sin(i*pi/16),0) for i in range(9)]+[(2.2,7.032,0)]
    _arm(pts,.048,ZINC)
    _arm([(0,5.86,0),(.52,6.66,0),(1.42,7.028,0)],.033,SLATE)
    for y in (5.89,6.2):cyl(0,y,0,.075,.074,SLATE,8)
    # Shallow elliptical LED housing and prismatic diffuser.
    cyl(2.216,7.022,0,.502,.113,SLATE,12,.328,rz=.18)
    cyl(2.216,6.951,0,.522,.044,ZINC,12,rz=.207)
    cyl(2.216,6.892,0,.358,.078,'fff9e9',12,.465,2,.139)
    for j in range(5):
        box(2.059+j*.077,7.104,0,.028,.069,.18,'7e8686')
    node('lamp','步道灯 · 双臂吊球',0,0,'prototype')
    _foot(INK)
    cyl(0,2.706,0,.074,3.479,INK,9,.054)
    for h in (1.22,3.96,4.34,4.456):cyl(0,h,0,.082,.061,SLATE,8)
    cyl(0,4.54,0,.094,.193,INK,9,.017)
    for side in (-1,1):
        def curve(t):return (.653*side*t,4.33+.211*t+.149*sin(t*pi),0)
        _arm([curve(j/6) for j in range(7)],.039,INK)
        _arm([(0,3.963,0),(.117*side,4.265,0),curve(.679)],.027,SLATE)
        x=.653*side
        cyl(x,4.44,0,.198,.214,INK,9,.043)
        cyl(x,4.334,0,.222,.036,SLATE,9)
        _glass(x,4.156,0,.199)
    node('plaza_light','广场灯 · 环枝球灯',0,0,'prototype')
    _foot(SLATE)
    cyl(0,3.01,0,.112,4.098,SLATE,10,.076)
    cyl(0,5.718,0,.089,1.51,ZINC,10,.074)
    for y in (1.23,4.616,4.99,6.43):cyl(0,y,0,.179,.16,SLATE,10,.128)
    for j in range(8):
        t=tau*j/8
        x,z=1.04*cos(t),1.04*sin(t)
        _arm([(0,4.976,0),(.319*x,5.1,.319*z),(.851*x,5.583,.851*z),(x,5.846,z)],.043,ZINC)
        cyl(x,5.856,z,.073,.143,SLATE,7,.124)
        _glass(x,6.046,z,.189)
    _glass(0,6.716,0,.289)

def distribute(ways,mat,instances,place):
    # Only fit to classified road shoulders. Remove sleeves at crossings, on
    # training areas and in front of the new approach to Seven.
    clear=prep(unary_union([p.buffer(2.6) for p in B.values()]+relief.no_plants))
    keep=[(x,z) for key in SOURCES for x,y,z,*_ in instances.get(key,[])]
    trees=[(x,z) for key in ('tree','pine','willow','bench') for x,y,z,*_ in instances.get(key,[]) if -790<x<390 and -1090<z<490]
    from scipy.spatial import cKDTree
    foliage=cKDTree(trees)
    for width,line in ways:
        if not 6<=width<18 or line.length<36:continue
        for j in range(int(line.length/26)):
            s=16+26*j
            a=line.interpolate(s)
            b=line.interpolate(s+1)
            theta=atan2(b.y-a.y,b.x-a.x)
            if not (-705<a.x<300 and -1020<a.y<409):continue
            if -339<a.x<-297 and -526<a.y<43:continue
            def k(x,z):return mat[int(4*(z+1100)),int(4*(x+800))]
            if k(a.x,a.y)!=2:continue
            for side in ([1,-1] if j%2 else [-1,1]):
                rot=theta+side*pi*.5
                x=a.x-(width*.5+1.11)*cos(rot)
                z=a.y-(width*.5+1.11)*sin(rot)
                if k(x,z) not in (3,11,12,15,16,17):continue
                if abs(abs(x+261)-49)<10 and abs(abs(z-161)-66)<7:continue
                if -305<x<-206 and abs(z+84.29-.024*(x+254))<4.2:continue
                if clear.contains(Point(x,z)) or foliage.query((x,z))[0]<1.7:continue
                if any((x-u)**2+(z-v)**2<17**2 for u,v in keep):continue
                place('avenue_light',x,z,.96,rot)
                keep.append((x,z))
                break
