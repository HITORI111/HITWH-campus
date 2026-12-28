"""Record walkable test routes as metres and stable target names.
No transforms are applied to the player by the route player.
"""
from .model import *
from . import stack

class Route:
    def __init__(self,m):
        self.m=m
        self.steps=[]
        self.by_id={v['id']:v for v in m.doors}
        self.zones={v['id']:v for v in m.sections}
    def walk(self,*points):
        self.steps.extend(points)
    def door(self,id,distance=1.435,leave=False):
        d=self.by_id[id]
        p=d['p'];a=d['angle']
        self.walk(rot((0,distance if leave else -distance),*p[:2],a),['door',id],
                  rot((0,-distance if leave else distance),*p[:2],a),['door',id])
    def stairs(self,code,up=True):
        a=self.zones[code]
        p,q,r,s=a['poly']
        def f(u,t):
            return [p[i]+u*(q[i]-p[i])+t*(s[i]-p[i]) for i in range(2)]
        seq=[f(.25,-.162),f(.25,.921),f(.75,.921),f(.75,-.162)]
        self.walk(*(seq if up else seq[::-1]),['floor',a['level']+int(up)])
    def classroom(self,name):
        a=self.zones[name]
        p,q,r,s=a['poly']
        w=hypot(p[0]-q[0],p[1]-q[1])
        l=hypot(p[0]-s[0],p[1]-s[1])
        angle=atan2(q[1]-p[1],q[0]-p[0])
        def f(x,d):
            return rot((x+w*.5,d),*p,angle)
        self.door(name+'.1',1.475)
        self.walk(['zone',name],f(-w*.389,l-2.952),f(a['aisle'],l-2.952),f(a['aisle'],.94))
        it=next(it for it in self.m.items if it['id']==name+'.screen')
        u=(it['p'][0]-p[0])*cos(angle)+(it['p'][1]-p[1])*sin(angle)-w*.5
        self.walk(f(a['aisle'],l-2.897),f(u,l-2.896),['use',it['id']],['use',it['id']])
        two=name+'.2' in self.by_id
        self.walk(f((1 if two else -1)*w*.389,l-2.896))
        self.door(name+('.2' if two else '.1'),1.43,True)
    def part(self,key,x,d):
        r=self.by_id[key]
        return rot((x,d),*r['p'][:2],r['angle'])
    def dormvisit(self,key,kind='bed'):
        def p(x,d):return self.part(key,x,d)
        zone=self.zones[key]
        width=hypot(*(b-a for a,b in zip(zone['poly'][0],zone['poly'][1])))
        length=hypot(*(b-a for a,b in zip(zone['poly'][0],zone['poly'][3])))
        self.door(key,1.108)
        self.walk(['zone',key])
        if kind=='bed':
            self.walk(p(0,1.23),['use',key+'.light'],['use',key+'.light'],p(0,min(length-1.546,3.918)))
            if key+'.balcony' in self.by_id:
                self.door(key+'.balcony',.668)
                self.door(key+'.balcony',.668,True)
            if key+'.bath' in self.by_id:
                self.door(key+'.bath',.896)
                self.walk(['use',key+'.tap'],['use',key+'.tap'])
                self.door(key+'.bath',.896,True)
        if kind=='study':
            self.walk(p(0,1.618),['use',key+'.study'],p(0,3.77))
        if kind in ('wash','laundry'):
            taps=[v for v in self.m.items if v['id'].startswith(key+'.tap.l')]
            tap=taps[len(taps)//2]
            angle=self.by_id[key]['angle']
            u,v=self.by_id[key]['p'][:2]
            dist=-(tap['p'][0]-u)*sin(angle)+(tap['p'][1]-v)*cos(angle)
            self.walk(p(-min(width*.187,width/2-1.447),dist),['use',tap['id']],['use',tap['id']],p(.0,dist))
            if kind=='laundry':
                self.walk(p(.54,length-2.189),['use',key+'.washer.r'],['use',key+'.washer.r'])
        if kind in ('wc','showers'):
            self.door(key+'.stall.1',.848)
            self.door(key+'.stall.1',.848,True)
            self.walk(p(.0,length-2.75))
        if kind=='gym':self.walk(p(0,2.35),['use',key+'.bench'])
        self.walk(p(0,1.306))
        self.door(key,1.115,True)
    def six(self):
        for name,kind in [('bath1','wash'),('study','study'),('wc1','wc'),('A0.0','bed'),('B0.0','bed')]:
            self.dormvisit(name,kind)
        end=self.by_id['stairs']['p'][1]
        self.walk((0,end))
        stack.travel(self,'stairs')
        self.walk((2.438,end),['use','water'],(0,end))
        if self.m.key=='d6w':
            self.dormvisit('bath2','wash')
            self.dormvisit('wc2','wc')
        for ident in sorted((q for q in self.by_id if q[0] in 'AB' and q not in ['A0.0','B0.0']),key=lambda k:self.by_id[k]['p'][1]):
            self.dormvisit(ident)
        self.walk((.0,(53.36 if self.m.key=='d6w' else 58.87)),(0,1.946))
        return self.steps
    def twelve(self):
        self.walk((0,5.613))
        self.door('reading',1.327)
        self.walk(['zone','reading'],(0,13.46))
        self.door('reading',1.327,True)
        self.walk((0,5.681))
        for side,x,end,n,kind in [('L',-21.29,60.83,6,'wash'),('R',22.344,54.117,5,'laundry')]:
            self.walk((x,5.682),(x,11.147))
            self.dormvisit(side+'a0',kind)
            self.dormvisit(side+'b0','wc')
            for ident in sorted((q for q in self.by_id if q.startswith(side) and q.endswith(tuple('0123456789')) and '.' not in q and q[2:]!='0' and q!=side+'b'+str(n) and not self.by_id[q]['locked']),key=lambda k:self.by_id[k]['p'][1]):
                self.dormvisit(ident,'laundry' if ident=='La10' else 'wash' if ident=='Ra9' else 'bed')
            self.walk((x,self.by_id[side+'b'+str(n)]['p'][1]))
            stack.travel(self,side+'b'+str(n))
            self.walk((x,end),(x,5.66))
        self.walk((0,5.66))
        return self.steps
    def tower(self):
        low=self.m.key=='d13'
        x=8.062 if low else -6.658
        z=10.722 if low else 11.582
        end=19.99 if low else 21.912
        sign=-1 if low else 1
        self.walk((0,z),(x+sign*1.731,z+.452),['use','lifts'],
                  (x+sign*1.798,end-4.847),['use','water'],(.0,end-1.482),['locked','stairs'],
                  (.0,z),(sign*4.625,z))
        if low:
            self.dormvisit('R0','laundry')
            self.dormvisit('L0','showers')
            self.dormvisit('R1','wc')
            self.dormvisit('L1','wash')
        else:
            self.dormvisit('L0','laundry')
            self.dormvisit('R0','gym')
            self.dormvisit('L1','wash')
        for ident in sorted((q for q in self.by_id if '.bath' not in q and q[0] in 'LR' and q+'.light' in {i['id']for i in self.m.items}),key=lambda k:abs(self.by_id[k]['p'][0])):
            self.dormvisit(ident)
        self.walk((34.26*sign,z),(0,z))
        return self.steps
    def trace(self):
        m=self.m
        if m.key=='d12':return self.twelve()
        if m.key in ('d13','d14'):return self.tower()
        if m.key in ('d6e','d6w'):return self.six()
        if m.key=='m':
            self.walk((0.,18.654))
            for i in range(4):
                for a in m.sections:
                    if a['kind']!='room' or a['level']!=i:continue
                    y=18.72 if a['poly'][0][1]<15 else 22.08
                    self.walk((0,y))
                    self.classroom(a['id'])
                    self.walk((0,y))
                if i!=3:
                    self.walk((-31.46,22.14))
                    self.stairs('stairs%d-1'%i)
                    self.walk((0,22.14))
            for i in [2,1,0]:
                self.walk((31.46,22.14))
                self.stairs('stairs%d1'%i,False)
            self.walk((0,22.14))
        elif m.key=='g':
            def wing(s):
                return rot((-s*5.29,12.255),s*13.495,2.329,-s*.448)
            def centre():self.walk((0,15.419))
            centre()
            for i in range(2):
                for j in [2,3,1]:
                    if j!=2:self.walk(wing(j-2))
                    self.classroom('G%d0%d'%(i+1,j))
                    if j!=2:self.walk(wing(j-2))
                    centre()
                if i==0:
                    self.walk(wing(-1))
                    self.stairs('end.0')
                    self.walk(wing(-1))
                    centre()
            self.walk(wing(1))
            self.stairs('end.1',False)
            self.walk(wing(1))
            centre()
        elif m.key=='n':
            self.walk((0.,2.34),(7.28,2.34))
            for k in ['N114','N116']:self.classroom(k)
            self.walk((7.28,35.41))
            self.stairs('stair.0')
            self.walk((7.28,23.8),['locked','limit'],(7.28,35.4))
            self.stairs('stair.1')
            for k in ['N337','N335']:self.classroom(k)
            self.walk((7.28,35.41))
            self.stairs('stair.1',False)
            self.stairs('stair.0',False)
            self.walk((7.28,2.325),(0,2.325))
        elif m.key=='lib':
            # From the outdoor steps to the hall, a show in C, then north
            # for a catalogue lookup, reading upstairs and a book return.
            self.walk((0,6.67),(8.792,7.632),['use','service'],(5.2,6.37),
                      (1.,11.226),(-.25,25.937),['use','exhibit'],(.0,18.062),
                      (6.97,16.225),(12.08,17.115),(16.69,20.807))
            self.door('audience')
            self.walk(['zone','auditorium'],(26.624,20.81),(26.624,37.141),(30.216,37.079),
                      ['use','hall.screen'],['use','hall.screen'],(26.624,37.124),(26.624,20.78))
            self.door('audience',leave=True)
            self.walk((12.164,17.227),(6.94,16.244),(-7.,16.251),(-18.,16.251),
                      (-18.734,27.456),['use','all-books'],(-18.226,19.347),
                      (-13.613,19.347),(-13.613,29.519),(-13.613,38.848),['floor',1],(-8.16,40.96),(.0,43.08),['barrier',.0,37.226],(.0,43.08),(-8.16,40.96),(-13.613,38.848),
                      (-16.991,39.209),(-16.991,28.88),(-29.71,29.227),
                      (-35.174,29.552),(-35.174,16.695),(-36.57,16.765),
                      ['use','S1'],['state','book',True],(-35.131,16.658),
                      (-35.121,29.592),(-16.998,29.32),(-16.998,42.193),(-9.008,45.553),
                      ['use','desks'],(-16.998,42.365),(-16.998,29.225),(-18.831,28.823),
                      ['use','machine'],['state','book',False],(-16.917,29.217),(-16.922,39.497),
                      (-13.623,38.602),(-13.623,29.35),(-13.623,20.603),['floor',0],
                      (-13.452,17.116),(.0,15.131))
        elif m.key=='food':
            self.walk((0,4.56),(1.92,4.56),(1.964,9.178),['use','window.1'],['state','meal',True],
                      (1.91,10.973),(-1.608,10.973),(-3.25,10.973),(-3.25,11.199),
                      ['use','seat.01.6'],['state','table',True],['use','seat.01.6'],['state','empty',True],
                      (-3.25,10.996),(-15.907,10.996),(-15.915,12.303))
            self.door('side0',1.11)
            self.walk(['zone','side'],(-21.914,12.342),(-21.927,49.221))
            self.door('side1',1.1,True)
            self.walk((-15.745,51.916),(-6.88,52.387),['locked','closed'],(1.73,51.982),
                      (1.726,4.154),(2.793,3.591),['use','return2'],['state','empty',False],(0,3.542))
        return self.steps
