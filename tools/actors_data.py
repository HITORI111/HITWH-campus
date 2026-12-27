"""Read the same rest-space actor streams as game/scripts/figure_library.gd.
Only Python + NumPy. Used by the offline structure checks and Blender export.
"""
from pathlib import Path
import json,zlib
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'game/data'
def read(name):
    return json.loads((ASSETS/(name+'.json')).read_text())

class Kit:
    def __init__(self,key):
        self.source=ASSETS/(key+'.bin')
        self.meta=read(key)
        self.rigs=self.meta['rigs']
        self.parts=self.meta['parts']
    def mesh(self,name):
        desc=self.parts[name]
        n=desc['vertices']
        with self.source.open('rb')as src:
            src.seek(desc['offset'])
            b=zlib.decompress(src.read(desc['size']))
        assert len(b)==desc['raw']==80*n+4*desc['indices'],name
        def field(at,width,dtype='<f4'):
            return np.frombuffer(b,dtype,width*n,offset=at*n).reshape(n,width)
        return dict(points=field(0,3),normals=field(12,3),colors=field(24,4),
            uv=field(40,2),bones=field(48,4,'<i4'),weights=field(64,4),
            indices=np.frombuffer(b,'<i4',offset=80*n).reshape(-1,3))

def outfit(v):
    form=v['form']
    return [f"face_{form}_{v['face']}",'hands','hair_'+v['hair'],f"shirt_{form}_{v['shirt']}",
            f"lower_{form}_{v['lower']}",'shoe_'+v['shoe']]+[
        key+'_'+v[key]for key in ('frames','extra','bag','badge')if v[key]!='none']

def color(hex_value):
    a=np.asarray(list(bytes.fromhex(hex_value.strip('#'))),dtype='f')/255.
    return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)

def tint(mesh,v,palettes):
    # One neutral preview from the same fabric palette. Angular highlights
    # and wet cloth are evaluated by Godot at runtime and deliberately omitted.
    rgba=mesh['colors'].copy()
    tags=np.rint(rgba[:,3]*255).astype('i4')
    rgba[:,:3]**=2.19
    rgba[:,3]=1.
    def tone(k):return color(palettes[k][v[k]])
    for label,c in ((1,'complexion'),(2,'dye'),(9,'jacket'),(10,'bottom'),
                    (11,'accent'),(12,'shoes'),(19,'pack'),(20,'accent'),(25,'jacket')):
        rgba[tags==label,:3]*=tone(c)
    rgba[tags==7,:3]*=.59*tone('complexion')+.41*np.array([1.,.54,.52])
    rgba[np.isin(tags,[1,7]),:3]*=[1.,.968,.936]
    rgba[tags==8,:3]*=.247*tone('dye')+.753*np.array([.041,.025,.02])
    return rgba

def animal_tint(mesh,v):
    rgba=mesh['colors'].copy()
    tags=np.rint(rgba[:,3]*255).astype('i4')
    rgba[:,:3]**=2.17
    rgba[:,3]=1.
    if not v:return rgba
    base,mark=color(v['coat']),color(v['mark'])
    u,w=mesh['uv'].T
    rows=(tags>=6)&(tags<=9)
    s=.43*np.cos(u*27.3+w*13.11)+.257*np.sin(u*23.6-w*14.13)+.23*np.cos(40*w+u*16.53)
    patch=np.sin(50*w+3.8*np.sin(12.566*u)+1.44*s)
    face=tags==7
    patch[face]=np.cos(83.*abs(u[face]-.5)+np.sin(13.23*w[face])*.87+s[face])
    patch[tags==9]=np.cos(w[tags==9]*51.+s[tags==9]*.55)
    scale=np.clip((patch-.29)*1.096,0,.7)
    ivory=np.array([.874,.793,.647],dtype='f')
    if v['pattern']==1:scale=.35+s*.28
    if v['pattern']==2:scale=np.clip(10*s,0,1)
    if v['pattern']==4:scale[:]=.023
    tint=base+scale[:,None]*(mark-base)
    if v['pattern']==2:tint[(s<-.04)&(np.sin(u*21+w*18)>.28)]=[.693,.27,.058]
    if v['pattern']==1:tint[face&(abs(u-.5)<.033)]=ivory
    tint[(tags==8)&(w>.671)]=ivory
    tint[(tags==6)&(abs(u-.25)<.164)]=ivory
    if v['pattern']!=2:tint[face&(w>.75)]=ivory
    rgba[rows,:3]*=tint[rows]
    rgba[tags==12,:3]=[.418,.264,.039]if v['pattern']==1 else [.216,.389,.147]
    return np.clip(rgba,0.,1.)
