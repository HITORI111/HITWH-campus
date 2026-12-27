"""Offline building-by-building evidence and rephotography register.
Stable numerical labels. Proposed viewpoints are directions of observation
derived from the current model, not claims about access on the ground.
"""
from pathlib import Path
from collections import Counter
import csv,json,math,zlib,re,sys
import numpy as np
from shapely import contains_xy,prepare
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
from geo import ROOT,c,s,boundary,roads,t,w

REF=ROOT/'references'
DATA=ROOT/'game/data'
INPUT=ROOT/'tools/field_sites.tsv'
A=Path('hitwh-aerial/photos')
D='campus-fieldwork/'
B=D+'358853967/'
C=D+'39456868193/'
G=D+'814528380/'
S=D+'snow-mov/'
BASE={
 'h16':G+'016.jpg','h21':G+'021.jpg','g081':G+'081.jpg','g000':G+'000.jpg',
 'g225':B+'g-225p52.jpg','m222':B+'m-222p38.jpg',
 'j255':B+'255p533.jpg','j258':B+'258.jpg','j259':B+'259p533.jpg',
 'y338':B+'yanxue-338p5.jpg','y340':B+'yanxue-340p5.jpg','y230':B+'yanxue-230.jpg',
 'ly217':B+'liuyuan-217p25.jpg','ly222':B+'liuyuan-222p75.jpg',
 'n233':B+'233p9.jpg','n236':B+'236p9.jpg','a230':B+'230p9.jpg','a232':B+'232p4.jpg',
 'lib151':B+'library-151.jpg','lib156':B+'156.jpg','b138':B+'138.jpg',
 'tao':C+'007p5.jpg','front14':D+'dorm14.png','14done':'survey/14-review.jpg','13done':'survey/13-asbuilt.jpg',
 'repair':'survey/dorm-repair.jpg','before':'survey/dorm-before.jpg','lifts':'survey/dorm-lifts.jpg'}
DIRECTIONS={'E':(1.,0.),'W':(-1.,0.),'S':(0.,1.),'N':(0.,-1.)}
def src(key):
    if key in BASE:return BASE[key]
    if key.isdigit():return (A/key).as_posix()
    if key.startswith('snow'):return D+'snow/'+key[4:]+'.webp'
    if key.startswith('v'):return C+key[1:].zfill(3)+'.jpg'
    if key.startswith('s'):return S+key[1:]+'.jpg'
    raise KeyError(key)
LEVELS=['外围参照','缺实拍','看不清','缺角度','核细节']
ORDER=['暂不拍','最需要','优先拍','补缺面','顺路拍']
ASPECTS=['楼体','入口','侧背面','楼前地面']
CLARITY=['未见','模糊','可辨','较清']
def coverage():
    rows={}
    for line in (ROOT/'tools/field_coverage.tsv').read_text().splitlines():
        if not line or line.startswith('#'):continue
        key,g,ratings,why=line.split('|')
        assert key not in rows and len(ratings)==4 and set(ratings)<=set('0123') and why
        assert g in ('0','1','2','3','4') and (g=='1')==(ratings=='0000')
        rows[key]=dict(grade=int(g),coverage=list(map(int,ratings)),why=why)
    assert len(rows)==84
    return rows
def read_table():
    rows=[]
    grades=coverage()
    for line in INPUT.read_text().splitlines():
        if line and not line.startswith('#'):
            n,uid,area,name,tier,kind,sources,axis,known,lack=line.split('|')
            assert int(n)==1+len(rows),n
            rows.append(dict(num=n,id=uid,area=area,label=name,tier=int(tier),kind=kind,
                         src=[src(v)for v in sources.split()],axis=axis,known=known,need=lack,**grades[n]))
            assert (int(tier)==0)==(grades[n]['grade']==0)
    return rows
