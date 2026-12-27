"""Building envelopes. Individual IDs stay stable when appearance is changed."""
from buildkit import *
import facades
import roofs
import addresses
from shapely.affinity import rotate

def rect(x,z,w,d,deg):
    return rotate(box2(x-w/2,z-d/2,x+w/2,z+d/2),deg)
from shapely.geometry import box as box2
# Use the public repair drawing for the two wings and their east core.
import seven
seven.apply()
import quarter
quarter.apply()
# Southern portal, H, museum, library are bespoke models, with their own solids.
addresses.apply()
import north_hall
north_hall.apply()
import lakeside
lakeside.apply()
hero={addresses.CAINIAO,lakeside.ID,155225089,657768295,657768326,174335548,1226893270}
import ridge_plan,residential,elevations
ridge_plan.apply()
residential.fit()
import liuyuan,teaching,hope_halls
liuyuan.apply()
teaching.apply()
import east_plan
east_plan.apply()
import museum_plan
museum_plan.apply(B)
import west_school
west_school.apply()
import research_halls
research_halls.apply()
# Leave the full service road intact. Only trim the two east gables
# whose reveals would otherwise project into the nominal asphalt.
for key in (287735368,287735763):
    shell=list(Polygon(pts(key)).exterior.coords)[:-1]
    e=max(u for u,v in shell)
    B[key]=Polygon([(u-.834 if u>e-1 else u,v) for u,v in shell])
names.update({174334433:'学子餐厅',174335476:'学苑餐厅',6302554:'大学生服务区'})
def building(i,p):
    import quarters_detail,terraces
    if terraces.main_id(i):return terraces.build(i)
    import east_wings
    if i in east_wings.SITES:return east_wings.build(i)
    import east_academic
    if i in east_academic.TYPES:return east_academic.build(i)
    import east_labs
    if i in east_labs.IDS:return east_labs.build(i)
    import east_service
    if i in east_service.IDS:return east_service.build(i)
    if i in west_school.IDS:return west_school.build(i)
    if i in research_halls.IDS:return research_halls.build(i)
    if i==174335476:
        import academy_dining
        return academy_dining.build()
    if i in quarters_detail.TYPES:return quarters_detail.build(i)
    if i==addresses.DINING:
        import dining_hall
        return dining_hall.build()
    if i==1226934978:
        import quarter_links
        return quarter_links.cover()
    if i==6302554:
        import academic
        return academic.service(p)
    if i==174336462:
        from dormsites import building_six
        obj=building_six(p)
        import quarter_links
        quarter_links.six(obj)
        quarter_links.drum(obj)
        return obj
    if i==north_hall.ID:return north_hall.build()
    if i==657768297:
        import activity_hall
        return activity_hall.build()
    if i==657768296:
        import ball_hall
        return ball_hall.build()
    if i==17344858:
        import ocean_hall
        return ocean_hall.build()
    name=names[i]
    x,z=p.centroid.coords[0]
    y=ground(x,z)
    levels=int(t(w.get(i,{})).get('building:levels') or (6 if '公寓' in name else 5 if name else 3 if p.area>500 else 2))
    col='e8e2d7' if name else 'd5d4cc'
    trim='fff2d8';base='9c7364';roof='938c7f';facade=6
    if i in (657768296,657768297):
        levels=4;col='b96b57';roof='d6dfdd';base='613f38'
    if i in (174335473,174335474): levels=9;col='f7ebd8';base='d0ab88'
    if i in (657768305,657768306):levels=6;col='f1dcc1'
    if 1300<i<1500:
        levels=13;col='c2c4be';facade=17;base='5c6672';roof='999eaa'
    if i in (1226934978,1262432756):levels=1
    if i==174336460:levels=5
    if i==174332835:levels=2;col='f4e7cd';roof='71869a'
    if i==174336170:levels=4;col='f6ecdc'
    if i==174337608:levels=4;col='f0ebe2'
    if i==174337191:levels=4
    if i in (425467442,424022301,425467438):base='b2514a';col='eee5da'
    if i==657768296:roof='76aaca'
    if i in [657768305,657768306]:base='8c5348';roof='635e59'
    if i in facades.RED_HIPS:
        levels=3 if i>288000000 else 5
        col='eddfce'; roof='bd5d43'; base='af8468'; facade=6
    if i==1226893268:
        levels=8; col='f4f3e8'; roof='c9ccce'; base='7a7878'
    if i==174334433: levels=4
    if i==174335476: levels=2
    if i in liuyuan.LEVELS:levels=liuyuan.LEVELS[i]
    h=levels*(3.18 if '公寓' in name else 3.75)
    if i in hope_halls.IDS:h=hope_halls.base_height(i);facade=0
    if i in ridge_plan.FOOT:h=ridge_plan.DATUM[i][1];facade=0
    o=node(i,name or '楼宇 '+str(i),x,z)
    o['levels']=levels
    o['evidence']='S2 + site plan / approximate' if i<1500 else 'OSM outline'
    if 'height' in t(w.get(i,{})) and i not in (174335473,174335474):h=float(t(w[i])['height'])
    if i in liuyuan.LEVELS:h=levels*3.0
    if i in teaching.HEIGHT:
        h=teaching.HEIGHT[i]
        facade=0
    levels,h,base,col,roof,facade=elevations.shape(i,levels,h,base,col,roof,facade)
    o['levels']=levels
    o['height_source']='OSM'  if 'height' in t(w.get(i,{})) and i not in (174335473,174335474) else 'estimate'
    o['fidelity']='mass' if not name else ('plan+photo' if 1400<i<1500 else 'outline+typology')
    if not name and not elevations.active(i):facade=0
    p=orient(p.simplify(.35),1)
    if i in residential.LINKED:return residential.build(o,i,p,x,z,h)
    if i==elevations.INNOVATION:return elevations.innovation(o,p,x,z,h)
    # The closed structural envelope occupies the first shell_count vertices.
    # Keep caps and all boundary edges in the same local basis and precision.
    try:
        caps=roofs.faces(p)
    except ValueError as exc:
        raise ValueError(f'{i} {name}: {exc}') from exc
    m=min(ground(a,b) for ring in [p.exterior,*p.interiors] for a,b in ring.coords)-y-4
    o['base_y']=m
    o['cap_y']=h
    o['roof_triangles']=[[(a-x,b-z) for a,b in face] for face in caps]
    for face in o['roof_triangles']:
        tri(*[(u,h,v) for u,v in reversed(face)],roof)
    for face in o['roof_triangles']:
        tri(*[(u,m,v) for u,v in face],base)
    edges=[]
    for ring in [p.exterior,*p.interiors]:
        corners=list(ring.coords)
        for (a,b),(e,f) in zip(corners,corners[1:]):
            l=hypot(e-a,f-b)
            if l<1e-7:raise ValueError(f"Repeated corner at {i}")
            ang=atan2(f-b,e-a)
            u,v=(a+e)/2-x,(b+f)/2-z
            # Face left in map space when walking counterclockwise along the exterior.
            vert0=lambda h:(a-x,h,b-z)
            vert1=lambda h:(e-x,h,f-z)
            nx,nz=sin(ang),-cos(ang)
            cells=max(1,round(l/(2.05 if facade==7 else 3.4)))
            for low,high,clr,k in [(m,0,base,0),(0,h, col,facade if l>2.7 and not (1400<i<1500 and l<23) else 0)]:
                a0,b0,c0,d0=vert1(low),vert0(low),vert0(high),vert1(high)
                triangle(a0,b0,c0,clr,k,(0,0),(cells,0),(cells,levels))
                triangle(a0,c0,d0,clr,k,(0,0),(cells,levels),(0,levels))
            solid(u,(m+h)*.5,v,l+.05,h-m,.4,ang)
            edges.append((a,b,e,f,l,ang,u,v,nx,nz,cells))
    o['shell_count']=len(o['verts'])
    if i in hope_halls.IDS:
        hope_halls.upper(o,i,p,x,z,h)
        return o
    if i in ridge_plan.FOOT:
        import ridge_halls
        ridge_halls.tower(o,i,p,x,z,h)
        return o
    if i in teaching.HEIGHT:
        teaching.build(o,i,p,x,z,h)
        return o
    for a,b,e,f,l,ang,u,v,nx,nz,cells in edges:
        for yy,hh,dep,color in [(h,.44,.64,trim),(h-.5,.26,.32,roof),(.56,1.18,.23,base)]:
            box(u,yy,v,l+.21,hh,dep,color,0,ang)
        if l>8:
            box(u,h/levels,v,l,.3,.5,trim,0,ang)
    facades.enhance(i,p,x,z,h)
    if i==addresses.DINING:
        import foodfront
        foodfront.approach(o)
    if i==657768297:
        import squares
        squares.cafe(o,p,x,z,h)
    facades.details(i,p,x,z,h,levels,trim,0 if elevations.active(i) else facade)
    elevations.roof(o,i,p,x,z,h)
    if i in liuyuan.LEVELS:liuyuan.front(o,i,p,x,z,h)
    if i==174335473:
        import yanxue
        yanxue.fronts(o,p,x,z,h)
    import entries
    entries.decorate(o,i,p,x,z,h,levels)
    if i in (174336460,174336461):
        import quarter_links
        quarter_links.returns34(o,i)
    elevations.portal(o,i)

def build():
    for i,p in B.items():
        if i not in hero:building(i,p)
