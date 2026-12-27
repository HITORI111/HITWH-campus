extends RefCounted
## Route checks against the shipped character controller, including reverse runs.
var m
var w
var q
func run(test,controller):
	q=test
	m=controller
	w=m.world
	var defs={}
	for o in w.data.nodes:defs[o.id]=o
	for id in ["174336170","174332835","6302554"]:
		q.check(int(defs[id].levels)==(4 if id=="174336170" else 2),"floor count "+id)
	q.check(int(defs["stadium_track"].lanes)==8,"wrong track count")
	q.check(w.flora.active_instances>11500 and w.trial_details.size()>=11,"missing trial meshes")
	var population:=0
	for k in w.flora.TYPES:population+=w.data.instances[k].size()
	q.check(w.flora.active_instances==population and w.flora.counts.min()>0,"missing full-map plants")
	var detail_count:=0
	var trunks:=0
	for k in w.data.vegetation:
		for flags in w.data.vegetation[k]:
			if int(flags)&2:detail_count+=1
			if int(flags)&1 and k not in ["goldleaf","bush"]:trunks+=1
	q.check(w.flora.solid_count==trunks and trunks>3000,"tree collision inventory")
	var level:=0
	for cells in [w.flora.near_batches,w.flora.far_batches]:
		var actual:=0
		for layer in cells:actual+=layer.multimesh.instance_count
		q.check(actual==[detail_count,population][level],"vegetation LOD inventory")
		level+=1
	for mode in [false,true]:
		w.set_trial(mode)
		q.check(w.flora.detailed==mode,"foliage detail range")
		for item in w.basic_layers:q.check(item.visible!=mode,"basic tree toggle")
		for item in w.trial_layers:
			if item.is_in_group("detail"):
				var limit:float=item.get_child(0).visibility_range_end
				q.check(item.visible and (limit>=160. if mode else limit>=88. and limit<160.),"detail distance "+item.name)
			else:q.check(item.visible==mode,"detail toggle")
		q.check(w.lakes.mirrored_enabled==mode and m.grass._dense==mode,"quality synchronization")
		traverse("service",Vector2(-305.,-85.51),Vector2(-209.8,-83.226),0.,"service.court")
		traverse("stone",Vector2(5.3,292.),Vector2(5.3,245.2),-.405,"stone.court")
		for sign_id in [-1,1]:
			var side:=float(sign_id)*12.
			path("Yanxue west",[Vector2(84.,348.68+side),Vector2(103.,348.68+side),Vector2(112.,348.68),Vector2(123.6,348.68)])
		path("Yanxue north",[Vector2(157.,288.),Vector2(157.,305.8)])
		m._place(-258.65,51.,0.,0.)
		advance(94)
		var p:Vector3=m.walker.position
		m.zones.tick(p)
		q.check(p.z<43.3 and p.z>33. and m.zones.dispatch("m.door","inspect"),"M entrance "+str(p))
		m._place(-166.98,52.,0.,0.)
		advance(105)
		p=m.walker.position
		m.zones.tick(p)
		q.check(p.z<38.7 and p.z>33. and m.zones.dispatch("g.door","inspect"),"G entrance "+str(p))
	q.check(w.data.map.voids["6302554"].size()==2,"passage and yard missing on chart")
	q.check(not w.inside_building(Vector3(-284.,10.4,-85.01)),"false underpass cover")
	q.check(w.inside_building(Vector3(-284.,16.,-85.01)),"service upper floor not registered")
	q.check(not w.inside_building(Vector3(-245.,15.,-84.3)),"open service courtyard sealed")
	q.check(w.inside_building(Vector3(-271.,10.4,-70.)),"service side wing missing")
	var base:Node3D=w.registry["425467442"]
	var layer:Node3D=w.registry["front5-425467442"]
	var prior:Transform3D=layer.global_transform
	w.set_building_pose("425467442",Vector2(-365,-384),.117)
	q.check(layer.get_parent()==base and layer.global_transform!=prior,"frontage not following moved dorm")
	w.damage("425467442",100.)
	q.check(not layer.is_visible_in_tree(),"detached front after damage")
	w.reset_building("425467442")
	q.check(layer.is_visible_in_tree() and layer.global_transform.is_equal_approx(prior),"frontage reset")
	m.travel(0)
	print("Trial geometry, 2 modes, dorm move/reset and passage checks completed")

func advance(n:int):
	for j in n:m._step(Vector3.FORWARD,true,1./60.)

func path(tag:String,stops:Array):
	m._place(stops[0].x,stops[0].y,0.,0.)
	var start:Vector3=m.walker.position
	for i in range(1,stops.size()):
		var dir:Vector2=stops[i]-stops[i-1]
		m.yaw=atan2(-dir.x,-dir.y)
		advance(roundi(dir.length()*5))
		var now:Vector3=m.walker.position
		q.check(Vector2(now.x,now.z).distance_to(stops[i])<.3,tag+" approach "+str(now))
	var top:Vector3=m.walker.position
	q.check(top.y-start.y>1.0,tag+" elevation")
	for i in range(stops.size()-1,0,-1):
		var dir:Vector2=stops[i-1]-stops[i]
		m.yaw=atan2(-dir.x,-dir.y)
		advance(roundi(dir.length()*5))
	print(tag," from ",start," to ",top," return ",m.walker.position)
	q.check(m.walker.position.distance_to(start)<.3,tag+" return")

func traverse(tag:String,first:Vector2,last:Vector2,delta:float,zone:String):
	var axis:=last-first
	m._place(first.x,first.y,atan2(-axis.x,-axis.y),0.)
	var start:Vector3=m.walker.position
	var hits:=0
	var active:=false
	for j in roundi(axis.length()*5):
		advance(1)
		var p:Vector3=m.walker.position
		if w.inside_building(p):hits+=1
		m.zones.tick(p)
		if m.zones.active.has(zone):active=true
	var end:Vector3=m.walker.position
	var error:=Vector2(end.x,end.z).distance_to(last)
	if tag=="stone":q.check(absf(end.y-start.y-delta)<.04,"motto landing drop")
	print("Passage ",tag," from ",start," to ",end," zone ",active," invalid steps ",hits)
	q.check(error<.2 and hits==0 and active,tag+" path")
	m.yaw+=PI
	advance(roundi(axis.length()*5))
	q.check(m.walker.position.distance_to(start)<.2,tag+" return")
