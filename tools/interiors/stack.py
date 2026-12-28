"""Shared structural floor for the low-rise halls, with real stair openings.

Only offsets and semantic IDs repeat in the manifest. The geometry of each
desk, wall and bed is packed once. Level zero retains the 0.7 target IDs.
"""
from .fixtures import *

DECK=3.39
COUNT=6

def plates(m,w,l,lo,hi,side,h,tone):
    cut=2.759
    end=w-.141
    pieces=[(-w,0,w,lo),( -w,hi,w,l)]
    for a,b in ((-w,cut),(end,w)):
        pieces.append((min(side*a,side*b),lo,max(side*a,side*b),hi))
    for x1,d1,x2,d2 in pieces:
        m.floor(x1,d1,x2,d2,tone=tone,k=STONE)
        m.ceiling(x1,d1,x2,d2,h)

def stairwell(m,key,w,l):
    # The first 1.29 metres form the flat cross-landing by the door.
    width=w-.228
    length=l-1.431
    run=length-1.389
    u=width*.25
    if not hasattr(m,'flights'):
        m.flights={};m.deck_walls={}
    m.flights[key]=(u,run)
    with m.frame(0.,1.29):
        first=len(m.hit)
        with m.group('flight.'+key):
            n=11
            for s in [-1.,1.]:
                y=DECK*(.25 if s<0 else .75)
                slope=-s*.5*DECK/run
                m.pad(s*u,run/2,y,2*u+.007,run+.022,slope)
                for i in range(n):
                    d=(i+.5)*run/n
                    top=y+slope*(d-run/2)
                    m.b(s*u,d,top-.11,2*u-.018,run/n+.004,.22,'b1a999',STONE)
                    m.b(s*u,d+s*run/n*.381,top+.004,2*u-.135,.043,.009,'635d52',LINEN)
                y0,y1=(0.,DECK*.5) if s<0 else (DECK,DECK*.5)
                rail(m,(s*.059,.034),(s*.059,run),y0,y1,'435456')
                rail(m,(s*(2*u-.035),.034),(s*(2*u-.035),run),y0,y1,'435456',block=False)
            m.floor(-2*u,run,2*u,length,DECK*.5,'adab9f',STONE)
            window(m,0,length-.032,1.95,DECK*.5+.727,1.714,heat=False)
        for i in range(first,len(m.hit)):m.deck_walls[i]=range(COUNT-1)
        with m.group('ground.'+key):
            m.deck_walls[len(m.hit)]=[0]
            m.b(u,.06,.664,2*u,.122,1.308,'b4ad99',WALL,hit=True)
        with m.group('top.'+key):
            m.deck_walls[len(m.hit)]=[COUNT-1]
            rail(m,(-2*u,.054),(-.04,.054),.0,tint='48656a')
            m.ceiling(-2*u,0,2*u,length,3.207)
        m.shot('climb.'+key,(-u,-.687,1.57),(-u,run+.581,3.064),65.)
    # Each landing gets a physical number and one continuous handrail.
    with m.group('once.numbers'):
        for j in range(COUNT):
            with m.frame(y=j*DECK):
                m.sign(w*.356,.136,1.643,str(j+1)+' F',.757,.408,NAVY,pi,.187)

def tag(i,key):return (f'f{i+1}.' if i else '')+key

def expand(m,rec):
    if not getattr(m,'flights',{}):return
    rec['repeat']=DECK
    rec['lit_floors']=1
    rec['floors']=[(f'{i+1}F',i*DECK) for i in range(COUNT)]
    rec['titles']=['首层门厅与寝室']+['寝室与公共区']*(COUNT-1)
    def coords(i,p):return [*p[:2],p[2]+i*DECK,*p[3:]]
    def spec(i,v):
        q=dict(v,id=tag(i,v['id']),level=i)
        if 'p' in q:q['p']=coords(i,q['p'])
        if q.get('data',{}).get('bulb'):q['data']=dict(q['data'],bulb=coords(i,q['data']['bulb']))
        return q
    for k in ['doors','items','areas']:
        rec[k]=[spec(i,item)for i in range(COUNT)for item in rec[k]]
    rec['plan']=[[i,*p[1:]] for i in range(COUNT)for p in rec['plan']]
    rec['labels']=[coords(i,v)for v in rec['labels']for i in (range(1) if v[8].startswith('once.')or 'EXIT' in v[4] else range(COUNT))]
    rec['support']=[[*coords(i,v)[:7],i]for v in rec['support']for i in range(COUNT-int(v[5]!=0. or v[2]>.4))]
    rec['walls']=[coords(i,v) for j,v in enumerate(rec['walls']) for i in m.deck_walls.get(j,range(COUNT))]
    # The closed end on upper floors is not another campus entrance.
    for i in range(1,COUNT):rec['walls'].append([0,0,1.45+i*DECK,m.entry[0],.187,2.9,0.])
    def alias(i,key):
        for prefix in ['fx.','class.']:
            if key.startswith(prefix):return prefix+tag(i,key[len(prefix):])
        return 'storey.'+str(i)
    for part in rec['parts']:
        k=part['name']
        if k.startswith(('leaf.','once.','ground.')):continue
        # One shared reference per deck, split by rooms to allow culling.
        sections=part['sections'] or {k:[[0.,0.,0.,0.]]}
        use=range(1,COUNT) if k=='upper.rim' else range(COUNT-1) if k.startswith('flight.') else [COUNT-1] if k.startswith('top.') else range(COUNT)
        part['sections']={alias(i,key):[coords(i,p)for p in items]for key,items in sections.items()for i in use}

def travel(route,key):
    """From the corridor, climb all five flights, visit a top room and descend."""
    def p(x,d):return route.part(key,x,d)
    u,run=route.m.flights[key]
    def cross(i,inward):
        gap=1 if inward else -1
        route.walk(p(0,-gap*.769),['door',tag(i,key)],p(0,gap*.716),['door',tag(i,key)])
    cross(0,True)
    points=[p(-u,.72),p(-u,1.29+run+.643),p(u,1.29+run+.643),p(u,.72)]
    for i in range(1,COUNT):
        route.walk(*points,['floor',i])
    cross(COUNT-1,False)
    bed='A0.0' if key=='stairs' else key[0]+'b1'
    def q(x,d):return route.part(bed,x,d)
    room=tag(COUNT-1,bed)
    route.walk(p(0,-1.284),q(0,-1.232),['door',room],q(0,1.209),['zone',room],
        ['use',room+'.light'],['use',room+'.light'],q(0,-1.232),['door',room],p(0,-1.284))
    cross(COUNT-1,True)
    for i in range(COUNT-2,-1,-1):
        route.walk(*points[::-1],['floor',i])
    cross(0,False)
