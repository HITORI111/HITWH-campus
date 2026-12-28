"""Fit the supplied upper storeys to the playable 0.7 tower ground floors.
Only a rigid transform about the common elevator bank is applied. The upper
set is shared across blocks. No separate resident or inventory is created.
"""
from math import pi
import numpy as np
from .model import rot
from . import dorm,acceptance

class Tower:
    def __init__(self,s):
        self.number=13 if s['id']=='apt13a' else 14
        self.a=0. if self.number==13 else pi
        self.x,self.y=(-11.434,4.39) if self.number==13 else (12.838,19.259)
        self.lifts=[]
        for j,r in enumerate(s['lifts']):
            x,d=self.pt(r['x'],r['y'])
            self.lifts.append(dict(r,x=x,y=d,a=r['a']+self.a,title=f'{j+1} 号客梯'))
        self.model=dorm.tower(self.number,self.lifts)
        self.path=acceptance.Route(self.model).tower()
        self.ao,self.bounds=self.model.lighting()
        # The fire stair to 1F is outside this fitted section. The 2F to
        # 13F flights are accessible, and either lift can return to 1F.
        for u,v,w,h in [(-7.269,5.62,1.15,3.646)]:
            x,d=self.pt(u,v)
            self.model.b(x,d,3.187,w,h,.097,'bfc1b7',9,self.a)
        s['lifts']=self.lifts
        s['connections']=[]
        for row in s['ramps']:
            row[:2]=self.pt(*row[:2])
            if len(row)==8:row.append(0)
            row[8]+=self.a
        for box in s['zones']:
            box[1:3]=self.pt(*box[1:3])
            if len(box)==6:box.append(0.)
            box[6]+=self.a
        for l in s['levels']:
            for area in (l['walk'],l['shape']):
                for part in area:
                    for ring in part:ring[:]=[self.pt(x,d)for x,d in ring]
            for seat in l['seats']:
                seat[:2]=self.pt(*seat[:2])
                seat[3]-=self.a
        s['levels'][0]['seats']=[]
        for v in s['views']:
            v['x'],v['y']=self.pt(v['x'],v['y'])
            v['yaw']-=self.a
        for j,r in enumerate(self.lifts):
            # Ensure one independent trigger for each door in the bank.
            self.model.shot('bank.'+str(j+1),(*rot((0,-2.51),r['x'],r['y'],r['a']),1.6),
                            (r['x'],r['y'],1.43),66.)

    def pt(self,x,d):
        return rot((x,d),self.x,self.y,self.a)

    def transform(self,t):
        x,d=self.pt(t[0],-t[2])
        return [x,t[1],-d,t[3]+self.a,*t[4:]]

    def keep(self,mesh,floor):
        if floor==0 and not 'lift' in mesh['extras']:return False
        return not any(tok in mesh['name'] for tok in ('门套与地垫','折返梯 1F–2F'))
