extends RefCounted
## Tests exercise the live Godot physics server after integration, not just polygons.
var qa
var m
var w
var state:PhysicsDirectSpaceState3D
func touches(pos:Vector3,expect:String) -> bool:
	var probe:=PhysicsShapeQueryParameters3D.new()
	var s:=SphereShape3D.new()
	s.radius=.031
	probe.shape=s
	probe.transform=Transform3D(Basis.IDENTITY,pos)
	probe.collision_mask=1
	for hit in state.intersect_shape(probe,64):
		if hit.collider.get_parent().get_meta("id","")==expect:return true
	return false

# A triangle prism seals the wall under every external edge. Explicit
# collision boxes are optional; test the actual perimeter of each tier
# and cut-out as well to cover buildings that no longer create duplicate boxes.
func rim(rec,base:Node3D,faces,lower:float,upper:float)->int:
	var ring:={}
	for face in faces:
		for j in 3:
			var a:=Vector2(face[j][0],face[j][1])
			var b:=Vector2(face[j-1][0],face[j-1][1])
			var reverse:=Vector4(b.x,b.y,a.x,a.y)
			if ring.has(reverse):ring.erase(reverse)
			else:ring[Vector4(a.x,a.y,b.x,b.y)]=true
	var samples:=0
	qa.check(ring.size()>=3,"no prism perimeter "+rec.id)
	for edge:Vector4 in ring:
		var a:=Vector2(edge.x,edge.y)
		var b:=Vector2(edge.z,edge.w)
		var count:=maxi(1,ceili(a.distance_to(b)/8.))
		for k in count:
			var v:=a.lerp(b,(k+.5)/count)
			var p:=base.to_global(Vector3(v.x,(upper+lower)*.5,v.y))
			var walk:float=w.terrain_y(p.x,p.z)+1.36
			if walk>base.position.y+lower+.04 and walk<base.position.y+upper-.05:p.y=walk
			qa.check(touches(p,rec.id),"unsealed rim "+rec.id+" at "+str(p))
			samples+=1
	return samples

func run(test,main):
	qa=test
	m=main
	w=m.world
	state=m.get_world_3d().direct_space_state
	var cap_checks:=0
	var volumes:=0
	var walls:=0
	var rims:=0
	var buildings:=0
	var upper_blocks:=0
	# Verify coverage per wing. A missing dorm wing must not go
	# unnoticed when a different building gains a higher roof.
	var upper_expected:={"287735950":1,"174337032":1,"174335474":2,"85001":1,"174337191":1,"252143266":1,"252143256":1,"252143267":1,"174335476":1,"174337608":2,"424022301":2,"425467438":2,"425467441":2,
		"425467442":2,"636443696":3,"657768296":1,"657768297":4,
		"657768305":4,"657768306":2,"1226893268":2}
	for rec in w.data.nodes:
		if not rec.has("roof_triangles"):continue
		var base:Node3D=w.registry[rec.id]
		buildings+=1
		rims+=rim(rec,base,rec.roof_triangles,rec.base_y,rec.cap_y)
		for piece in rec.get("ground_sections",[]):rims+=rim(rec,base,piece,rec.ground_base,rec.base_y)
		for face in rec.roof_triangles:
			var p:=Vector3.ZERO
			for point in face:
				p+=Vector3(point[0],0,point[1])/3.
			p.y=rec.cap_y-.02
			qa.check(touches(base.to_global(p),rec.id),"no solid roof "+rec.id)
			cap_checks+=1
			p.y=maxf(rec.cap_y*.4,rec.base_y+.4)
			qa.check(touches(base.to_global(p),rec.id),"empty prism "+rec.id)
			volumes+=1
		if rec.id=="174337608" and rec.has("entrance_xyz"):
			upper_expected[rec.id]=3
			qa.check(rec.levels==5 and rec.courts.size()==2 and rec.entry_level==1,"B19 five levels, two courts, east landing")
		if upper_expected.has(rec.id):
			qa.check(rec.get("upper_tiers",[]).size()==upper_expected[rec.id],"wing count "+rec.id)
			upper_expected.erase(rec.id)
		for section in rec.get("upper_tiers",[]):
			upper_blocks+=1
			rims+=rim(rec,base,section.roof_triangles,section.base_y,section.cap_y)
			for face in section.roof_triangles:
				var center:=Vector3.ZERO
				for vertex in face:
					center+=Vector3(vertex[0],0,vertex[1])/3.
				center.y=section.cap_y-.027
				qa.check(touches(base.to_global(center),rec.id),"unsealed high wing "+rec.id)
				center.y=(section.base_y+section.cap_y)*.5
				qa.check(touches(base.to_global(center),rec.id),"missing high wing prism "+rec.id)
		var lintels:=PackedInt32Array(rec.get("overhead_solids",[]))
		for idx in rec.solids.size():
			var b:Array=rec.solids[idx]
			if idx in lintels:
				var middle:=base.to_global(Vector3(b[0],b[1],b[2]))
				var clear:=middle
				clear.y=w.terrain_y(middle.x,middle.z)+1.4
				qa.check(touches(middle,rec.id) and not touches(clear,rec.id),"invalid overhead passage "+rec.id)
				continue
			if b[4]<rec.cap_y:continue
			var pt:=base.to_global(Vector3(b[0],0,b[2]))
			pt.y=w.terrain_y(pt.x,pt.z)+1.4
			qa.check(touches(pt,rec.id),"terrain goes over wall "+rec.id+" at "+str(pt))
			walls+=1
	print("Physics overlap checks: ",buildings," envelopes / ",cap_checks," cap faces / ",volumes," interior volumes / ",walls," explicit wall centres / ",rims," perimeter probes")
	print("Additional upper wing solids: ",upper_blocks)
	qa.check(upper_expected.is_empty(),"missing tiered buildings "+str(upper_expected))
	var old_site:bool=w.data.map.withheld.has("1262432756")
	qa.check(buildings==(78 if old_site else 79) and rims>1500,"unexpected envelope count")
	qa.check(w.registry.has("1262432756")!=old_site and w.data.map.ids.has("1262432756")!=old_site,"stale footprint in chart")
	# Force paths that previously skipped collision, including a 70m single-frame sweep.
	m._place(9.,44.,0.,0.)
	m.flying=true
	m.walker.position.y+=9.
	m._step(Vector3.FORWARD,true,1.)
	qa.check(m.walker.position.z>19 and m.walker.position.z<35,"flew through main facade")
	print("Flight head-on: ",m.walker.position)
	m.walker.position=Vector3(9,113,11.48)
	m._step(Vector3.DOWN,true,1.28)
	qa.check(m.walker.position.y>=64.,"descended into main tower")
	m._try_ground()
	qa.check(m.flying,"landed through roof")
	var tested:=0
	for id in ["174337032","174337608","657768297","657768305","174334433","1401"]:
		var rec:Dictionary
		for q in w.data.nodes:
			if q.id==id:rec=q
		var center:=Vector3.ZERO
		var biggest:=0.
		for t in rec.roof_triangles:
			var a:=Vector3(t[0][0],0,t[0][1])
			var b:=Vector3(t[1][0],0,t[1][1])
			var c:=Vector3(t[2][0],0,t[2][1])
			var area:float=(b-a).cross(c-a).length()
			if area>biggest:
				biggest=area
				center=(a+b+c)/3.
		center=w.registry[id].to_global(center)
		var top:float=center.y+rec.cap_y
		m.walker.position=Vector3(center.x,top+12.,center.z)
		m.flying=true
		m._step(Vector3.DOWN,true,.5)
		qa.check(m.walker.position.y>top-.14,"dropped through roof "+id)
		tested+=1
	print("Vertical sweeps on repaired roofs, canteen and 14A: ",tested)
	# Ground movement, high-altitude bounds and invisible stop at the southern perimeter.
	m._place(66,407,PI,0)
	m._step(Vector3.FORWARD,true,1.4)
	qa.check(m.walker.position.z>415 and m.walker.position.z<418.2,"southern limit failed")
	print("Boundary contact: ",m.walker.position)
	m.walker.position=Vector3(66,100,407)
	m.flying=true
	m._step(Vector3.FORWARD,true,.45)
	qa.check(m._inside_boundary(m.walker.position),"flight escaped campus")
	# Check every invisible span and every join, including at steep corners.
	var limit:StaticBody3D=w.get_node("CampusLimit")
	qa.check(not w.data.instances.has("rail"),"invented perimeter rail")
	qa.check(not w.data.nodes.any(func(n):return n.get("category","")=="perimeter"),"visible campus perimeter")
	var observed:=0
	var iron_checks:=0
	for rec in w.data.nodes:
		if not rec.has("rail_path"):continue
		qa.check(rec.id=="north-ning-fence" and rec.building_gap>2.2 and rec.road_gap>1.,"gate fence intersects building or road")
		qa.check(w.data.map.perimeter.has(rec.rail_path),"fence missing from map")
		observed+=1
		var line:Array=rec.rail_path
		for j in range(1,line.size()):
			var a:=Vector2(line[j-1][0],line[j-1][1])
			var b:=Vector2(line[j][0],line[j][1])
			var n:=ceili(a.distance_to(b)*2.)
			for k in range(n+1):
				var xz:=a.lerp(b,float(k)/n)
				var point:=Vector3(xz.x,w.terrain_y(xz.x,xz.y)+1.05,xz.y)
				qa.check(touches(point,rec.id),"gap in north fence "+str(xz))
				iron_checks+=1
	qa.check(observed==1 and w.data.map.perimeter.size()==observed,"north enclosure only")
	print("N west fence ",observed," run, ",iron_checks," contacts")
	var points:Array=w.data.map.walkable
	var spans:=0
	var edge_probe:=PhysicsShapeQueryParameters3D.new()
	var toe:=SphereShape3D.new()
	toe.radius=.024
	edge_probe.shape=toe
	edge_probe.collision_mask=1
	for i in range(1,points.size()):
		var a:=Vector2(points[i-1][0],points[i-1][1])
		var b:=Vector2(points[i][0],points[i][1])
		if a.distance_to(b)<.001:continue
		for p in [a,(a+b)*.5]:
			var at:=Vector3(p.x,w.land_height(p.x,p.y)+.85,p.y)
			edge_probe.transform=Transform3D(Basis.IDENTITY,at)
			qa.check(state.intersect_shape(edge_probe,32).any(func(h):return h.collider==limit),"open campus limit "+str(at))
		spans+=1
	qa.check(spans>0 and limit.get_child_count()==spans,"campus edge count")
	qa.check(points[0]==points[-1] and limit.find_children("*","MeshInstance3D").is_empty(),"limit must be closed and invisible")
	for pin in w.data.map.gates:
		var found:=false
		for rec in w.data.nodes:
			if rec.id!="gate" and rec.get("category","")!="gate":continue
			var p:Vector3=w.registry[rec.id].position
			if Vector2(p.x,p.z).distance_to(Vector2(pin[1],pin[2]))<.01:found=true
		qa.check(found,"gate marker not on a portal: "+str(pin))
	print("Invisible limits: ",spans," spans + joins, gate markers ",w.data.map.gates.size())
	for p in w.data.map.service_views:
		m._place(p[1],p[2],p[3],p[4])
		qa.check(m._allowed(m.walker.position) and not w.inside_building(m.walker.position),"service spawn "+p[0])
		var o:Dictionary=m.world.inspect_at(m.cam,80.)
		print(p[0]," sees ",o.get("name","-"))
		qa.check(o.get("name","")==p[0],"service interaction "+p[0])
	m._place(-176.7,-355.7,-.04,0)
	for j in range(45):m._step(Vector3.FORWARD,true,1./60.)
	print("Cainiao aisle: ",m.walker.position)
	qa.check(m.walker.position.z < -364., "central aisle obstructed")
	m._place(-311.26,-382.35,PI-1.58255,.08)
	m._view()
	qa.check(w.inspect_at(m.cam).get("id","")=="425467442","entrance does not face Dorm 9")
	m._place(-311.26,-382.35,-1.58255,0.)
	for j in range(190):m._step(Vector3.FORWARD,true,1./60.)
	qa.check(not w.inside_building(m.walker.position),"walked through canteen")
	m._place(-311.26,-382.35,PI-1.58255,0.)
	for j in range(170):m._step(Vector3.FORWARD,true,1./60.)
	qa.check(m.walker.position.x>-331.35 and m.walker.position.x< -328,"Dorm 9 entrance contact")
	for west in [false,true]:
		for side in [-1,1]:
			var a:float=(5.5 if west else 32.5)*PI/38
			var n:=Vector3(-cos(a),0,side*sin(a))
			var u:=Vector3(sin(a),0,side*cos(a))
			for lane in [-2.4,2.6]:
				var center:Vector3=Vector3(-261,0,161+side*42)+n*54.05+u*lane
				var start:Vector3=center+n*3.45
				m._place(start.x,start.z,atan2(n.x,n.z),0)
				for step in range(48):m._step(Vector3.FORWARD,true,1./60.)
				qa.check((m.walker.position-center).dot(n)<-4.5,"blocked stadium entry: "+str(center))
	m._place(-261,161,-PI/2,0)
	for j in range(344):m._step(Vector3.FORWARD,true,1./60.)
	print("East stadium wall contact: ",m.walker.position)
	qa.check(m.walker.position.x< -206.4 and m.walker.position.x> -218,"stadium wall failed")
	m.travel(0)
