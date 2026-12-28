"""Small, exterior-only window sets. No floors, collision or player areas.
Read the final outward glazing, not a second approximation of the wall grid.
"""
import json
import zlib
from math import atan2, cos, sin, pi
import numpy as np
from pack_scene import unpack
from .model import Model, ALU, WOOD, LAMP, LINEN, TEXTILE, STONE, DARK, IVORY, STEEL, TRIM, WHITE

# The renovation skins supplant the original wall. Ignore end-wall stair
# glazing, the through lobby, narrow service windows and the fitted first floor.
RESIDENCES = {
    'front6-155225091', 'front6-174336463', 'front5-174336460', 'front5-174336461',
    'front6-155225090', 'front6-174336462', 'front5-636443696', 'front5-425467441',
    'front5-425467442', 'front5-424022301', 'front5-425467438', '657768306',
    '1301', '1302', '1401', '1402', '1403'
}
SPAN = (2.08, 1.84)
KINDS = ('writing', 'balcony', 'green', 'loft', 'drying', 'books')

def frames(rows, host):
    # buildkit.triangle stores a,c,b. Check the full two-triangle aperture
    # rather than recognizing a single wall corner or a tiled shell.
    kind = [19,41] if host in ('1401','1402','1403') else [16]
    pos = np.where(np.isin(np.rint(rows[:,9]*255),kind) & (np.abs(rows[:,4])<.001)
                   & (rows[:,10]==0) & (rows[:,11]==0))[0]
    expected = ((0,0),(1,1),(1,0),(0,0),(0,1),(1,1))
    for j in pos:
        quad=rows[j:j+6]
        if len(quad)!=6 or not np.array_equal(quad[:,10:],expected):continue
        a,c,b,aa,d,cc=quad[:,:3]
        if not (np.array_equal(a,aa) and np.array_equal(c,cc)):continue
        centre=(a+c)*.5
        w,h=float(np.linalg.norm(b-a)),float(d[1]-a[1])
        if not (1.55<w<3.05 and 1.47<h<2.26 and centre[1]>3.75):continue
        nx,_,nz=quad[0,3:6]
        if not np.allclose((b-a)/w,(nz,0,-nx),atol=.001):continue
        if not np.allclose(d-a,(0,h,0),atol=.001):continue
        yield [*map(float,centre),atan2(nx,nz),w,h]

def placements(out):
    draws=json.loads((out/'render.json').read_text())['draws']
    sites={}
    with (out/'render.bin').open('rb') as stream:
        for host in sorted(RESIDENCES):
            record=draws[host]
            stream.seek(record['at'])
            rows=unpack(zlib.decompress(stream.read(record['size'])),record)
            slots={}
            for x,y,z,a,w,h in frames(rows,host):
                # Repeatable even when unrelated meshes or window order change.
                key=f'{host}/{x:.2f}/{y:.2f}/{z:.2f}'
                seed=zlib.crc32(key.encode('ascii'))
                if (seed & 255) >= (107 if y<18. else 67):continue
                style=KINDS[(seed>>8)%len(KINDS)]
                slots.setdefault(style,[]).append([x,y,z,a,w/SPAN[0],h/SPAN[1],(seed>>16)/65535.])
            if slots:sites[host]=slots
    return sites

from .belongings import books, plant, laptop, curtain, drying_rail, tumbler, CLOTH

def furnish(m,index):
    # A real shallow room behind a 2.08 x 1.84 m opening centred on the origin.
    # Positive depth is inward. No object closer than the glazing plane.
    home=KINDS[index]
    blue='526f8a'
    wall='e7dec8' if index%2 else 'd7dcd8'
    m.b(0,3.237,-.15,3.94,.048,3.134,wall)
    for s in (-1,1):
        m.b(s*1.943,1.628,-.151,.057,3.25,3.128,wall)
        m.b(s*1.486,.105,-.013,.892,.205,3.158,'b9b9af')
    m.b(0,1.63,1.413,3.93,3.25,.085,'e3e1d8')
    m.b(0,1.63,-1.676,3.93,3.25,.085,'b8b8aa',STONE)
    for h in [-.947,.947]:m.b(0,.114,h,2.086,.224,.057,TRIM,STONE)
    m.b(0,1.471,1.336,.344,1.183,.058,'fff2db',LAMP)
    m.b(.23,3.165,-.453,.976,.056,2.347,STEEL,ALU)
    m.b(.23,3.126,-.469,.887,.042,2.266,blue if index%2 else 'a37957',LINEN)
    m.b(.23,3.096,.234,.514,.025,.39,'8a9b96',LINEN)
    m.b(-.064,3.057,-.511,.171,.049,.057,TRIM,ALU)
    for s in (-1,1):
        x=s*1.294
        m.b(x,1.873,.18,1.048,2.039,.108,'e7e3d7',ALU)
        m.b(x,1.885,.318,.97,1.935,.151,CLOTH[(index+int(s))%6],TEXTILE)
        m.b(x,1.211,.448,.915,.549,.136,'efedde',TEXTILE)
        for u in (-.475,.475):m.b(x+u,.894,-.451,.053,.061,2.356,TRIM,ALU)
        m.b(x,.895,.693,1.017,.049,.058,TRIM,ALU)
        m.b(x,2.31,-.69,.974,1.124,1.707,blue if s==1 else 'ad8861',LINEN)
        m.b(x,1.388,-.748,.925,.876,.063,'d5a16e',WOOD)
    # Each fold is a separate plane. Keep the central view partly unobstructed.
    for s in (-1,1):
        w=(.28,.44,.295,.88,.225,.42)[index if s>0 else 5-index]
        curtain(m,s*(1.103-w/2),.29,-1.19,w,2.344,CLOTH[(index+2)%6])
    if home in ('balcony','drying'):
        drying_rail(m,.0,.528,.846,1.842,index)
        m.b(0,1.412,.842,3.6,.063,.062,STEEL,ALU)
        for s in (-1.,1.):m.b(s*.508,1.412,-.344,.046,.072,2.41,STEEL,ALU)
        if home=='balcony':plant(m,-.565,.31,-.912,1.27,index)
    elif home in ('writing','books','green'):
        m.b(0,.654,-.756,2.022,.793,.072,'c99258',WOOD)
        with m.frame(.164,.72,-.718,pi):
            if home!='green':laptop(m,0,0,0,False)
            tumbler(m,.398,.04,0)
        if home!='writing':plant(m,.55,.435,-.718,1.47,index)
        books(m,-.722,.485,-.716,6+index,2*index)
        if home=='books':
            m.b(-.412,.908,-.202,1.068,.279,.048,'d5aa7e',WOOD)
            books(m,-.84,.893,-.177,11,4)
        else:
            m.b(-.414,.693,-.441,.03,.041,.617,STEEL,ALU)
            m.b(-.297,.693,-.128,.265,.041,.041,IVORY,ALU)
            m.cyl(-.162,.693,-.213,.147,.169,'e6ac60',LINEN,9,r2=.053)
            m.cyl(-.162,.693,-.299,.121,.016,'ffe8b2',LAMP,9)
    else:
        m.b(.05,1.02,.166,2.09,.927,.116,TRIM,ALU)
        m.b(.07,1.013,.298,2.,.887,.146,'809e98',TEXTILE)
        m.b(.074,.562,.62,2.015,.055,.048,TRIM,ALU)
        for t in range(6):m.b(-.919+.391*t,.562,.422,.029,.037,.422,TRIM,ALU)
        plant(m,.628,.25,-.909,1.011,1)

def compile_sets(out,stream):
    sites=placements(out)
    assert set(sites)==RESIDENCES
    model=Model('bays','窗景',[])
    for i,name in enumerate(KINDS):
        with model.group(name):furnish(model,i)
    parts=model.meshes(stream)
    assert len(parts)==len(KINDS)
    print('Dormitory windows',sum(len(v) for q in sites.values() for v in q.values()),'panes,',len(parts),'shared sets')
    return dict(sites=sites,parts=parts)
