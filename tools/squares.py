"""Activity centre court, planting and the circular café within its recessed front."""
from buildkit import *
from shapely.geometry import box as rect
from facades import Wall
from entries import Local

def build(place,paint,path):
    # Transverse granite bands aligned to the frontage, not a lawn inside the frame.
    paint(rect(-307,-622,-218.5,-559),11)
    paint(rect(-294,-604,-250,-576),15)
    for x in range(-304,-252,6):
        paint(rect(x,-619,x+.44,-562),9)
    for z in [-609,-603,-597,-591,-585,-579,-573]:
        paint(rect(-306,z,-249,z+.38),9)
    paint(rect(-290,-599,-259,-580),11)
    for z in [-599,-580,-576,-603]:path([(-295,z),(-250,z)],.52,3)
    # Keep the open arcade frame flush and mark both front doorways.
    # Walk through the roof-frame posts without hitting invisible walls.
    node('activity_yard','大学生活动中心 · 石砖广场',-280,-590,'landmark')
    Y=ground(-280,-590)
    for z in [-614,-566]:
        for x in [-302,-294]:
            y=ground(x,z)-Y
            paint(rect(x-2,z-4,x+2,z+4),0)
            box(x+280,y+.12,z+590,4.3,.58,8.5,'a39889')
            box(x+280,y+.42,z+590,4.44,.131,8.64,'d9d0bc')
            box(x+280,y+.51,z+590,3.81,.055,7.96,'62533f')
            solid(x+280,y+.2,z+590,4.42,.65,8.66)
            place('tree',x,z,1.09,.2)
            for j in range(-3,4):
                for off in [-1.14,1.14]:place('bush',x+off,z+j,.81,j*.86)
        for x in [-299,-287]:
            place('plaza_light',x,z+(-6 if z>-590 else 6),.925,0)
    # Upper deck, lamps and planters are part of the movable hall.
    # Keep the two narrow green edges and south access lane in 232.4 s
    # free of procedural woodland.
    paint(rect(-281.42,-561.3,-211.,-550.739),11)
    paint(rect(-278.,-559.82,-219.,-558.45),0)
    for i in range(58):
        place('bush',-277.68+i,-559.175,.775,i*.416)
    path([(-247.,-550.),(-246.12,-536.67),(-236.,-531.8)],5.094,17)
    # The path in photo 27 runs outside the red western screen.
    paint(rect(-212.,-578.,-121.,-564.),11)
    paint(rect(-200.,-575.91,-160.,-571.3),0)
    for i in range(35):
        place('bush',-198.+i*1.01,-573.22,1.162,i*.45)
    paint(rect(-158.4,-576.83,-144.5,-560.723),12)
    paint(rect(-143.,-576.,-122.,-566.),0)
    for i in range(10):place('bush',-142.+1.429*i,-573.182,1.312,i)
    # Shallow ground-level granite apron and its planted corner returns (ref 28).
    for z in [-614,-566]:
        for j in range(4):
            top=.36-.108*j
            box(-3.05-.385*j,top-.722,z+590,.446,1.444,7.62,'b2ae9e')
            box(-3.22-.385*j,top,z+590,.119,.028,7.59,'e5ddc9')
    import foodfront
    foodfront.build(place,paint)
