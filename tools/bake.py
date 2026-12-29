"""GIS baking & assembly. Run from this repository with python tools/bake.py."""
from buildkit import *
from shapely.geometry import box as rect
from shapely.prepared import prep
import random, collections, zlib, math
from rasterio.features import rasterize
from rasterio.transform import Affine
import ridge_plan,ridge_halls,ridge_sites,liuyuan,dormsites,training,lighting,moon,academic,yanxue,south5,frontage5,avenue
import m_court
import blocks,life,landmarks,streets,gardens,courts,perimeter,stadium,services
import hydro,songhai,planting,tour,history,seagarden,north_sites,pavement,entries,gates,waterfront,squares,xuezi_garden

stream_bake()
rng=random.Random(1985)
lake=hydro.LAKES
widths={'path':2.5,'steps':3,'footway':3,'pedestrian':4,'service':7,'residential':6,'raceway':3,'secondary':14,'unclassified':8}
ways=[]
road_ids={}
def route(uid,width,geometry):
    # Preserve the public [width,points] map layout. Stable source keys
    # let route diagnostics survive the insertion of an unrelated path.
    if width>=6:
        road_ids[str(len(ways))]=str(uid)
    ways.append((width,geometry))
for i,path in roads.items():
    o=t(w[i])
    if o.get('area')=='yes':continue
    # Keep Huaiyun above the stair. The old internal service arc cuts
    # through the rebuilt portico; model the actual paved forecourt.
    if i==657768279:continue
    # One path width in the formal garden. The road mask of an earlier
    # traced centreline would widen the rebuilt path in photo 23.
    if i in (657768299,657768300,657768301,657768302,657768303):continue

    width={110496025:streets.MOTOR,142917707:streets.PROMENADE}.get(i,widths.get(o["highway"],5))
    path=path.intersection(boundary.buffer(28))
    for part,e in enumerate(getattr(path,'geoms',[path])):
        if e.length>0 and o.get("name")!="哈工大路":
            route(str(i) if part==0 else f'{i}.{part}',width,e)
for width,coords in [
 (20,[(0,470),(0,404)]),(11,[(0,404),(0,378)]),(20,[(0,378),(0,298)]),
 (5,[(0,288),(2,245),(3,120),(3,84),(5,29)]),

 (4,[(-313,-714),(-261,-714)]),
]:
    route("south_"+str(coords[0][1]),width,LineString(coords))
for label,(g,w0) in ridge_plan.ROAD_LINKS.items():
    route("ridge_"+label,w0,g)
# Semantic surface raster, one 25 cm cell per sample.
features=[]
def paint(geom,mat):features.append((geom,mat))
for i,p in B.items():
    paint(p.buffer(2.4,join_style=2),16 if '公寓' in names[i] else 17)
def path_between(coords,width,mat):
    paint(LineString(coords).buffer(width/2),mat)
for width,e in ways:
    paint(e.buffer(width*.5+(1.7 if 6<=width<18 else 0 if width>=18 else .24)),16 if width>=6 else 17)
for width,e in ways:
    if 6<=width<18:paint(e.buffer(width*.5),2)
paint(rect(-52,19,62,47),15)

paint(rect(-216,-639,-205,-578),3)
paint(songhai.PLAZA,15)
paint(rect(-33,40,39,88),15)
paint(rect(-308,-745,-255,-683),15)
for i in [657768316,657768317,657768320,657768321,657768314,657768315]:
    paint(roads[i].buffer(1.68),12)
# Two north garden axes from photos 22–24. OSM paths are retained.
for i,l in lake.items():
    paint(l.buffer(2.37),17);paint(l.buffer(.58),9);paint(l,4)
track=LineString([(-261,119),(-261,203)])
instances=collections.defaultdict(list)
def place(what,x,z,scale=1,yaw=0):
    instances[what].append([x,ground(x,z),z,scale,yaw])
moon.build(place,paint)
streets.street(ways,paint,path_between)
streets.street_props(place,paint)
moon.lake_walk(place,paint)
gardens.add(place,paint,path_between)
xuezi_garden.build(place,paint,path_between)
import lakeside
lakeside.paving(paint,path_between,place)
courts.build(place,paint,path_between)
training.build(place,paint,path_between)
stadium.build(place,paint,path_between)
services.paving(paint,path_between)
entries.paving(paint,path_between)
blocks.quarter.pavement(ways,paint)
import quarter_links
quarter_links.arrival(place,paint,ways)
quarter_links.garden(place,paint,path_between)
import residential
residential.arrivals(place,paint)
blocks.elevations.surroundings(place,paint,path_between)
import academy_dining
academy_dining.court(ways,paint,place)
import housing_relief
housing_relief.court(place,paint,ways)
import east_wings
east_wings.court(ways,paint,place)
import east_academic
east_academic.grounds(ways,paint,place)
import east_labs
east_labs.grounds(ways,paint,place)
import east_service
east_service.grounds(ways,paint,place)
dormsites.build(place,paint,path_between)
history.site(place,paint,path_between)
import rear_grade
rear_grade.pavers(paint,ways)
import rear_link
rear_link.site(place,paint)
import hall_courts
hall_courts.site(ways,paint,place)
north_sites.build(place,paint,path_between)
yanxue.build(place,paint,path_between)
import research_court
research_court.grounds(ways,paint,place)
academic.sites(place,paint)
m_court.build(place,paint)
import terrace_sites
terrace_sites.build(place,paint,ways)
blocks.west_school.grounds(ways,paint,place)
liuyuan.build(place,paint,path_between)
squares.build(place,paint,path_between)
gates.build(place,paint,path_between)
seagarden.build(place,paint,path_between)
# Join walking paths at the shoulder, including the Y below the training
# ground. A round footpath cap must not extend into an asphalt carriageway.
for rid in (657768291,657768308,657768307):
    paint(roads[rid].buffer(3.5),2)
ridge_halls.site(place,paint,path_between)
ridge_sites.plant(place,paint,path_between)
ridge_sites.paint_hope(paint,path_between)
waterfront.build(lake,place,paint,path_between,instances)
south5.build(place,paint,path_between)
mat=rasterize(features,out_shape=(6400,4800),transform=Affine(.25,0,-800,0,.25,-1100),fill=0,dtype='uint8')
ways.extend(gardens.ROUTES)
ways.extend(xuezi_garden.ROUTES)
for key,width,line in m_court.DRIVES:
    route(key,width,line)
pavement.bake(mat,ways,features)
(OUT/'land.bin').write_bytes(zlib.compress(mat.tobytes(),7))
height.astype('<f4').tofile(OUT/'height.bin')
# Keep the editor's overlays and the real navigation geometry separate.
mapinfo=dict(road_ids=road_ids,roads=[[width,list(e.coords)] for width,e in ways],
  buildings=[list(p.exterior.coords) for p in B.values()],lakes=[list(p.exterior.coords) for p in lake.values()],
  border=list(boundary.exterior.coords))
mapinfo['ids']=[{155225089:"main",657768295:"library",657768326:"museum",174335548:"gate"}.get(i,str(i)) for i in B]
mapinfo['withheld']=list(map(str,OMITTED))
# Map colour denotes the strongest visible evidence, not a claim that a
# detailed facade is geodetically registered. Unlabelled buildings whose
# style alone is inferred must remain in the massing category.
traced=blocks.hero|east_labs.IDS|{174337191,174337192,423328452,174337032,287735950,287735548,287735661,85001,174337608,174334433,657768297,174336170,174332835,
    174335473,636443696,425467441,425467442,424022301,425467438,657768305,657768306,
    1301,1302,1401,1402,1403}
mapinfo['survey']=[1 if i in (services.STATION,services.CAINIAO) else 2 if i in traced else 1 if names[i] else 0 for i in B]
mapinfo["track"]=[list(track.buffer(49).exterior.coords),list(rect(-296.6,108,-225.4,214).exterior.coords)]
mapinfo["poi"]=[["学子餐厅",-242,-389],["邮政 · 京东 · 饮品店",-184.8,-352.6],["菜鸟驿站",-176.5,-365.7],["学苑餐厅",-168,-232]]
mapinfo["service_views"]=[["学子餐厅",-311.26,-382.35,-1.58255,.205],["邮政 · 京东 · 饮品店",-188.9,-338.1,-.28,.042],["菜鸟驿站",-176.7,-355.7,-.04,.08]]
places=[dict(name=k,x=x,z=z,yaw=yaw) for k,x,z,yaw in [
 ('日月湖广场',5.32,106.75,-.042),('南校门',0,415,0),('主楼',9.,41.16,0),('图书馆',-312.8,-714,-pi/2),
 ('十四公寓',139.7,-513,-1.843),('运动场',-291,202,.27),('学子路',-304.5,-294,0.0),('工大时刻',-119,-345,-1.39),('校史馆',11,-132,pi/2)]]
zones=prep(boundary)
blocks0=prep(unary_union([p.buffer(2) for p in B.values()]+[songhai.ZONE.buffer(1.48),*relief.no_plants,rect(-332,50,-186,266),
 rect(-330,-367,-308,-300),Point(-98,-349).buffer(12),rect(-266,-674,-190,-630),rect(-227,-695,-211,-661),
 rect(-12,245,13,355),rect(-15,55,21,241),rect(82,-486,114,-454)]))
used=set()
def valid(x,z):
    if x<-795 or x>395 or z<-1095 or z>495:return False
    if mat[int((z+1100)*4),int((x+800)*4)]!=0:return False
    p=Point(x,z)
    return zones.contains(p) and not blocks0.contains(p)
def tree(x,z,spec,sz):
    cell=round(x/3.6),round(z/3.6)
    if -332<x<-291 and -534<z<51:return
    if -432<x<-303 and -850<z<-760:return
    if -390<x<-218 and -636<z<-552:return
    if -63<x<26 and -438<z<-247:return
    if -311<x<-255 and -756<z<-675:return
    if -42<x<12 and -163<z<-98:return
    if any(hypot(x-gx,z-gz)<15 for _,_,gx,gz,*rest in gates.SITES):return
    if -312<x<-268 and -400<z<-363:return
    if -203<x<-157 and -373<z<-332:return
    if -138<x<0 and -420<z<-284:return
    if x>26 and z>63 and z<254 and x<116 and spec=='blossom':spec='tree'
    if (-46<x<52 and 28<z<112):return
    if -300<x<-258 and -748<z<-682:return
    if x>95 and x<235 and -650<z<-485 and rng.random()<.9:return
    if valid(x,z) and cell not in used:
        used.add(cell);place(spec,x,z,sz,rng.random()*6.28)
for side in [-1,1]:
    for z in range(143,222,7):
        place('tree',3+side*9,z,rng.uniform(.87,1.05),rng.random()*6)
        if z%2==0:place('lamp',3+side*6.55,z,1)
    for z in range(144,222,2):
        if z%24 not in (0,2,4,6):place('bush',3+side*7,z,.8)
    for z in (59.35,79.,94.):place('plaza_light',side*41.34+3.,z)
    for z in range(150,222,24):place('bench',3+side*11,z,1,side*pi/2)
for z in range(77,243,6):
    for id0 in (657768327,657768285):
        x0=streets.at(id0,z)
        for dx0 in [-4.46,4.46]:
            place('tree',x0+dx0,z,1.1,rng.random()*6)
for width,e in ways:
    if e.length<30 or width==19 or width==9 or width>=11:continue
    for k in [-1,1]:
        for idx,d in enumerate(np.arange(5,e.length,9 if width>=6 else 16)):
            a0,b0=e.interpolate(d),e.interpolate(d+1)
            nx,nz=(b0.y-a0.y)*k,-(b0.x-a0.x)*k
            u,v=a0.x+nx*(width/2+3.55),a0.y+nz*(width/2+3.55)
            tree(u,v,'tree' if width>=6 else 'blossom',rng.uniform(.8,1.15))
# Canopy proxy: Sept Sentinel-2 true color, aligned to the local ground coordinates.
import rasterio
from rasterio.warp import reproject
from rasterio.enums import Resampling
from geo import c,s,gps
sat=np.zeros((3,320,240),dtype=np.uint8)
with rasterio.open(ROOT/'sources/20260929.tif') as src:
    lon,lat=gps(-800,-1100)
    transform=Affine(c*5/88400,-s*5/88400,lon,-s*5/111000,-c*5/111000,lat)
    reproject(src.read(),sat,src_transform=src.transform,src_crs=src.crs,dst_transform=transform,dst_crs='EPSG:4326',resampling=Resampling.bilinear)
for i in range(12800):
    x,z=rng.uniform(-675,320),rng.uniform(-1030,407)
    red,green,blue=[int(t) for t in sat[:,int((z+1100)/5),int((x+800)/5)]]
    if green-red<4 or green-blue<4:continue
    if z< -820 or x<-500:
        tree(x,z,'pine',rng.uniform(.8,1.55))
    elif rng.random()<.52:
        tree(x,z,rng.choice(['tree','blossom','pine','bush','bush']),rng.uniform(.66,1.18))
for x,z in [(3,134),(-220,-480),(-359,-480),(-25,-105)]:
    for k in range(130):
        u,v=x+rng.uniform(-86,86),z+rng.uniform(-80,80)
        tree(u,v,rng.choice(['bush','bush','blossom']),rng.uniform(.75,1.23))
for side in (-1,1):
    for z in range(113,239,8):
        for r in [24,43,64,81,95]:
            tree(3+side*(r+rng.uniform(-3,3)),z+rng.uniform(-2,2),rng.choice(['tree','tree','pine']),rng.uniform(.9,1.21))
planting.border_woods(mat,instances,place)
planting.thickets(mat,lake,instances,place,tour.catalog())
lighting.distribute(ways,mat,instances,place)
ridge_sites.front_corner(instances,place)
# Reject procedural plants that would clip a wall or the other ring's paths.
walls=prep(unary_union([p.buffer(.42) for p in B.values()]))
for k in list(instances):
    instances[k]=[v for v in instances[k] if not walls.contains(Point(v[0],v[2]))]
planting.prune(mat,lake,instances)
import parterres
parterres.plant_lines(mat)
parterres.place_gardens(mat,instances,place)
rear_link.prune(instances)
history.prune(instances)
lakeside.garden(instances)
moon.clear_lake_crossing(instances)
hall_courts.prune(instances)
research_court.prune(instances)
north_sites.prune(instances)
import north_boundary
_,_,gx,gz,gdx,gdz,*_=gates.SITES[0]
north_boundary.prune(gates.coords(gx,gz,gdx,gdz),instances)
housing_relief.prune(instances)
east_wings.prune(instances)
east_academic.prune(instances)
east_labs.prune(instances)
blocks.west_school.prune(instances)
import campus_gardens
campus_gardens.build(mat,place)
print('vegetation & props', {k:len(v) for k,v in instances.items()})
blocks.build()
for o in list(nodes):
    if o['kind']=='building' and o['id'].isdecimal():
        frontage5.enhance(o,int(o['id']))
        blocks.elevations.enhance(o,int(o['id']))
avenue.write(OUT)
import woodland
woodland.write(OUT)
landmarks.build()
life.build()
services.station()
services.road_signs()
perimeter.build(mapinfo,nodes,gates.SITES)
planting.contact(instances)
import vista,buildkit
vista.model(buildkit,OUT)
save(dict(map=mapinfo,vegetation=planting.tree_zones(mat,instances),fixtures=lighting.SOURCES,places=places,instances=instances,tour=tour.catalog()))
relief.write(OUT,height[::2,::2],fine,refined)
import pack_scene
pack_scene.write(OUT)
import evidence
evidence.build()
import visibility
visibility.save()
import field_play
field_play.save()
from interiors.compile import save as bake_interiors
bake_interiors(OUT)
