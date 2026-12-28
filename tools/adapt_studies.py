"""Turn the supplied offline campus into local Godot study assets.

Read only the embedded data literals, never execute the HTML. Store indexed
meshes once, with independent placements in entrance-local metres. The source
is NOT distributed. To rebuild: python tools/adapt_studies.py path/to/file.html
(requires mapbox-earcut 1.0.3 in addition to the normal bake dependencies).
"""
import argparse, base64, collections, json, mmap, re, struct, tempfile, zlib, subprocess, shutil
from math import sin, cos, atan2, pi, hypot
from pathlib import Path
import numpy as np
import mapbox_earcut
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from interiors.model import Model,rot
from interiors import leaves,visits,study_walk,upper

ROOT=Path(__file__).resolve().parents[1]
# Lettered teaching blocks and the buildings with existing exterior entrances.
SELECT=['n','a','b','c','d','e','f','tanxue','h','t','yan','m','g',
        *['apt'+str(i) for i in range(1,12) if i!=6],'apt13a','apt14a']
def compact(v):
    if isinstance(v,(float,np.floating)):return round(float(v),5)
    if isinstance(v,np.integer):return int(v)
    if isinstance(v,(tuple,list,np.ndarray)):return [compact(t) for t in v]
    if isinstance(v,dict):return {k:compact(t) for k,t in v.items()}
    return v

def encode(data):
    return json.dumps(compact(data),allow_nan=False,ensure_ascii=False,separators=(',',':')).encode()

class Source:
    def __init__(self,html,cache):
        with html.open('rb') as f:
            tag=b'const PAYLOAD="'
            start=f.read(2000000).index(tag)+len(tag)
            f.seek(start)
            decoder=zlib.decompressobj(31)
            while not decoder.eof:
                part=f.read(1048576).split(b'"')[0]
                if not part:raise ValueError('incomplete GLB')
                cache.write(decoder.decompress(base64.b64decode(part,validate=True)))
            f.seek(start)
            with mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as buf:
                pos=buf.find(b'const DATA=',start)
                assert pos>0
                data=json.loads(buf[pos+11:buf.find(b'\n',pos)].strip().rstrip(b';'))
        cache.flush()
        self.raw=mmap.mmap(cache.fileno(),0,access=mmap.ACCESS_READ)
        assert self.raw[:4]==b'glTF'
        length=struct.unpack_from('<I',self.raw,12)[0]
        self.off=length+28
        self.doc=json.loads(self.raw[20:20+length])
        self.sites={s['id']:s for s in data['sites']}
        self.nodes=collections.defaultdict(list)
        for n in self.doc['nodes']:self.nodes[n['mesh']].append(n)
        self.meshes=self.doc['meshes']
        self.materials=self.doc['materials']
        self.chunks={}
        self.images={}

    def read(self,i):
        a=self.doc['accessors'][i]
        d=self.doc['bufferViews'][a['bufferView']]
        kind={5121:'u1',5126:'<f4',5125:'<u4'}[a['componentType']]
        count=a['count']*{'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        assert count*np.dtype(kind).itemsize==d['byteLength']
        return np.frombuffer(self.raw,kind,count,self.off+d['byteOffset']).reshape(a['count'],-1)

    def texture(self,p):
        idx=self.doc['textures'][p['index']]['source']
        if idx not in self.images:
            im=self.doc['images'][idx]
            view=self.doc['bufferViews'][im['bufferView']]
            at=view['byteOffset']+self.off
            self.images[idx]=self.raw[at:at+view['byteLength']]
        return idx

    def parts(self,out,i,textures):
        result=[]
        for transparent in (False,True):
            verts=[];indices=[];base=0
            for p in self.meshes[i]['primitives']:
                mat=self.materials[p['material']];name=mat['name']
                if (mat.get('alphaMode')=='BLEND')!=transparent:continue
                att=p['attributes']
                pos=self.read(att['POSITION'])
                norm=self.read(att['NORMAL'])
                col=self.read(att['COLOR_0']).astype('f')/255.
                uv=self.read(att['TEXCOORD_0']) if 'TEXCOORD_0' in att else np.zeros((len(col),2),'f')
                desc=mat['pbrMetallicRoughness']
                tex=-1
                if 'baseColorTexture' in desc:
                    tex=self.texture(desc['baseColorTexture'])
                    if tex not in textures:textures.append(tex)
                    tex=textures.index(tex)
                mode=0
                if transparent:
                    mode=5 if name=='shadow' else 6
                    col[:,3]=desc.get('baseColorFactor',[1]*4)[3]
                elif name in ('daylight','skywell','facadeGlass'):mode=4
                elif mat.get('emissiveFactor'):mode=1
                elif mat.get('alphaMode')=='MASK':mode=2
                elif name in ('steel','brass','chrome','panel','polished','veined'):mode=3
                extra=np.tile(np.array((tex,mode),'f'),(len(pos),1))
                verts.append(np.hstack([pos,norm,col,uv,extra]))
                indices.append(self.read(p['indices']).reshape(-1,3)[:,::-1]+base)
                base+=len(pos)
            if not verts:continue
            v=np.vstack(verts).astype('<f4')
            ind=np.vstack(indices).astype('<i4')
            raw=b''.join(v[:,i:j].tobytes() for i,j in ((0,3),(3,6),(6,10),(10,12),(12,14)))+ind.tobytes()
            result.append(dict(alpha=transparent,buf=[len(v),ind.size,*Model.packet(out,raw)]))
        return result

    @staticmethod
    def transform(s,n):
        ox,od,h=s['origin'];angle=s['angle']
        x,y,z=n['translation'];q=n['rotation']
        assert abs(q[0])+abs(q[2])<1e-5
        u,v=rot((x-ox,-z-od),0,0,-angle)
        a=atan2(q[1],q[3])*2-angle
        return [u,y-h,-v,a,*n['scale']]

    def outdoor(self,site,out):
        from interiors.ning_shell import prepare
        prepare(self,site,out)

    def convert(self,k,out):
        s=self.sites[k]
        levels=s['levels']
        floors=[(l['label'],l['z']) for l in levels]
        tower=upper.Tower(s) if k in ['apt13a','apt14a'] else None
        m=tower.model if tower else Model(k,s['name'],floors,s['door'],2.534)
        m.level=s['entryLevel']
        # Independent manual double door at the primary entrance. Close off
        # secondary exits where no transition has been calibrated in this map.
        for i,gate in enumerate(s['connections']):
            u,v,a=gate['offset']
            with m.frame(u,v,gate['origin'][2]-s['origin'][2],a):
                m.b(0,0,1.294,gate['door'],.118,2.59,'526674',3,hit=True)
                m.sign(0,.082,1.638,'请走主入口',1.246,.352,'2b5153',pi,.131)
        if not tower:m.pad(0,0,0,s['door']-.38,1.97)
        ground=plates(s)
        for j,z in enumerate(s['zones']):
            title,x,d,w,length,level,*angle=z
            if tower and not level:continue
            name=k+'.area.'+str(j)
            number=re.match(r'^([A-Z]\d{3})\b',title)
            if number and 'zone.'+number[1] not in m.ids:name=number[1]
            m.level=level
            with m.frame(x,d,0,angle[0] if angle else 0):
                m.zone(name,title,-w/2,-length/2,w/2,length/2,'hall' if any(c in title for c in ['长廊','走廊','内廊','门厅'])else 'room')
        for j,l in enumerate(levels):
            if tower and not j:continue
            for shape in l['shape']:
                m.land.append([j,shape[0]])
                m.land.extend([j,hole,'void'] for hole in shape[1:])
        for j,r in enumerate(s['ramps']):
            x,d,w,length,h0,h1,ix,along,*option=r
            if tower and ix==0:continue
            angle=option[0] if option else 0
            if not along:angle-=pi/2;w,length=length,w
            m.level=ix
            m.pad(x,d,(h0+h1)/2,w+.004,length+.004,(h1-h0)/length,angle)
            if abs(h0-h1)>1.4:
                with m.frame(x,d,0,angle):
                    m.zone('flight.'+str(j),'楼梯',-w/2,-length/2,w/2,length/2,'stair')
        panels=study_walk.classrooms(m,s,ground)
        files=[]
        occluders=[]
        textures=[]
        for i,mesh in enumerate(self.meshes):
            ext=mesh.get('extras',{})
            # These projects draw the outer side of the classroom wall in a
            # separate batch. Without it the desks appear open to the sky.
            shell={'m':'实景 / 明学楼 · M 楼','g':'实景 / 功学楼 · G 楼','a':'实景 / A楼',
                   'b':'实景 / B楼','c':'实景 / C楼','d':'实景 / 教学 D 楼','e':'实景 / E楼',
                   'tanxue':'实景 / 探学楼','n':'实景 / 宁学楼 · N 楼'}.get(k)
            if mesh['name']!=shell and ext.get('site')!=k and k not in ext.get('hosts',[]):continue
            if ext.get('door') or '门前平台' in mesh['name']:continue
            group=collections.defaultdict(list)
            for j,n in enumerate(self.nodes[i]):
                if 'hosts' in ext and ext['hosts'][j]!=k:continue
                t=self.transform(s,n)
                z=t[1]
                floor=ext.get('level',-1)
                if floor<0 and mesh['name'].startswith('陈设'):
                    floor=max([l for l,v in enumerate(levels) if v['z']<=z+.15] or [0])
                if tower:
                    if not tower.keep(mesh,floor):continue
                    t=tower.transform(t)
                group[floor].append(t)
            if not group:continue
            # Full-height panels for the follow camera and interaction rays.
            # Feet use the imported walk mesh, already inset around furniture.
            if not ext.get('lift') and mesh['name'].startswith('室内') and len(self.nodes[i])==1:
                u,h,v,a,sx,sy,sz=t
                basis=np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]])
                for primitive in mesh['primitives']:
                    vertices=self.read(primitive['attributes']['POSITION'])
                    index=self.read(primitive['indices']).reshape(-1,3)
                    tri=vertices[index]
                    sizes=np.ptp(tri,axis=1)
                    use=(sizes[:,1]>1.31)&(np.maximum(sizes[:,0],sizes[:,2])>.255)
                    if np.any(use):
                        panels3=np.einsum('ij,jk->ik',tri[use].reshape(-1,3)*[sx,sy,sz],basis)
                        occluders.append(panels3+[u,h,v])
            blocks=self.parts(out,i,textures)
            for block in blocks:
                block['groups']=group
                if 'lift' in ext:block['lift']=ext['lift']
                files.append(block)
        for v in s['views']:
            if v['key']=='entry' or (tower and not v['level']):continue
            z=floors[v['level']][1]+v.get('eye',1.62)+v.get('dz',0.)
            xyz=(v['x'],v['y'],z)
            target=(xyz[0]+sin(v['yaw']),xyz[1]+cos(v['yaw']),z+np.tan(v['pitch']))
            m.shot(v['key'],xyz,target,61.)
        leaves.make(m)
        body=m.meshes(out)
        nav=[triangulate(p,h['z'])for p,h in zip(ground,levels) if not tower or h['z']>0.]
        triangles=np.vstack(nav).astype('<f4')
        seats=[np.array([[a,b,l['z']+z,yaw,pitch] for a,b,z,yaw,pitch,*_ in l['seats']],'<f4').reshape(-1,5) for l in levels]
        record=dict(name=s['title'],entry=m.entry,floors=floors,entry_level=s['entryLevel'],titles=[l['title'] for l in levels],
            areas=m.sections,plan=m.land,views=m.preview,labels=m.labels,doors=m.doors,items=m.items,walls=m.hit,
            frame=m.entrance_template,faces=[],support=m.support,parts=body,studies=files,textures=textures,
            surface=Model.packet(out,triangles.tobytes()),lifts=s['lifts'],seats=[p.tolist() for p in seats],
            routes=tower.path if tower else study_walk.walk(s,ground,panels),panels=panels)
        if occluders:
            record['sight']=Model.packet(out,np.concatenate(occluders).astype('<f4').tobytes())
        if tower:
            record.update(bounds=tower.bounds,occlusion=Model.packet(out,tower.ao.tobytes()),lit_floors=1)
            record['titles'][0]='公寓门厅与首层生活区'
            # Check the actual 13F route from the landing to a furnished room.
            bank=s['lifts'][0]
            origin=rot((0,-1.79),bank['x'],bank['y'],bank['a'])
            room=next(a for a in s['zones'] if a[5]==12 and '四人' in a[0])
            record['upper_test']=study_walk.Deck(ground[12]).path(origin,room[1:3])
            assert record['upper_test']
            for j in range(1,len(floors)):
                if '寝室' in record['titles'][j]:record['titles'][j]='寝室与阳台'
        return record

def plates(s):
    result=[]
    for level in s['levels']:
        g=unary_union([Polygon(r[0],r[1:]).buffer(0)for r in level['walk']])
        for x,y,w,d,h in s['stageObstacles']:
            if abs(h-level['z'])<.16:g=g.difference(box(x-w/2-.17,y-d/2-.17,x+w/2+.17,y+d/2+.17))
        result.append(g)
    return result

def triangulate(g,h):
    floors=[]
    for poly in getattr(g,'geoms',[g]):
        rings=[np.asarray(loop.coords)[:-1]for loop in (poly.exterior,*poly.interiors)]
        v=np.concatenate(rings)
        index=mapbox_earcut.triangulate_float64(v,np.cumsum([len(r)for r in rings],dtype=np.uint32))
        tri=v[index].reshape(-1,3,2)
        a,b,c=tri.transpose(1,0,2)
        area=abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])).sum()*.5
        assert abs(area-poly.area)<.001,(area,poly.area)
        floors.append(np.column_stack((v[:,0],np.full(len(v),h),-v[:,1]))[index])
    return np.concatenate(floors)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('html',type=Path)
    p.add_argument('--sites',nargs='+',choices=SELECT,default=SELECT)
    p.add_argument('--north',action='store_true')
    p.add_argument('--godot',default=shutil.which('godot') or ROOT/'.engine/Godot.app/Contents/MacOS/Godot')
    args=p.parse_args()
    if not args.html.is_file():p.error('Supply your own local HTML file.')
    if not (ROOT/'game/data/interiors.bin').is_file():p.error('Run tools/rebuild.py first.')
    if not args.godot or not Path(args.godot).is_file():p.error('Supply --godot /path/to/godot')
    staging=ROOT/'dist'
    staging.mkdir(exist_ok=True)
    # All optional resources, including the copied project, remain outside the
    # default player. Never mix local adaptations into a later release build.
    target=Path(tempfile.mkdtemp(prefix='local-layout-',dir=staging))
    shutil.copytree(ROOT/'game',target/'game',ignore=shutil.ignore_patterns('.godot','*.uid','*.tmp'))
    outdir=target/'game/data'
    with tempfile.TemporaryFile() as cache:
        src=Source(args.html,cache)
        if args.north:
            import sys
            shutil.copytree(ROOT/'tools',target/'tools',ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copytree(ROOT/'sources',target/'sources')
            (target/'docs/v6').mkdir(parents=True)
            src.outdoor(src.sites['n'],target/'sources/ning-shell.npz')
            subprocess.run([sys.executable,'-Bu',str(target/'tools/bake.py')],cwd=target,check=True)
        info={}
        filename=outdir/'studies.bin'
        temp=filename.with_suffix('.tmp')
        with temp.open('wb') as out:
            for k in args.sites:
                start=out.tell()
                study=src.convert(k,out)
                info[k]=dict(name=study['name'],floors=study['floors'],titles=study['titles'],
                             entry=study['entry'],entry_level=study['entry_level'],chunk=Model.packet(out,encode(study)))
                print(k,len(study['studies']),len(study['textures']),len(study['doors']),out.tell()-start,flush=True)
            images={}
            for i,image in src.images.items():
                images[i]=[out.tell(),len(image)]
                out.write(image)
        print('Local campus adaptation',temp.stat().st_size,len(images),'textures')
        extras=visits.entrances(json.loads((outdir/'world.json').read_text()),outdir,info)
        manifest=filename.with_suffix('.json')
        index=outdir/'studies.index.tmp'
        index.write_bytes(encode(dict(version=1,sites=info,textures=images,entries=extras)))
        subprocess.run([str(args.godot),'--headless','--path',str(target/'game'),'--script',str(ROOT/'tools/study_textures.gd'),
                        '--',str(index),str(temp)],check=True)
        assert all(len(v)==3 for v in json.loads(index.read_bytes())['textures'].values())
        temp.replace(filename)
        index.replace(manifest)
        print('Baked',filename.stat().st_size,'bytes. Local project:',target/'game/project.godot')
if __name__=='__main__':main()
