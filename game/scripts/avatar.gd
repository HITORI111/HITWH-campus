extends Node3D
## The playable character is a view on the existing swept capsule. Warping,
## swimming and jumping therefore use one collision implementation.
const BOOM:=2.82
var shore:=preload("res://scripts/shore_camera.gd").new()
var store
var world
var actor
var locomotion:=preload("res://scripts/locomotion.gd").new()
var third:=false
var facing:=.0
var camera_distance:=BOOM
var last_view_distance:=BOOM
var query:=PhysicsShapeQueryParameters3D.new()
var forced_hidden:=false
var moving:=false

func setup(closet,site):
	store=closet
	world=site
	actor=store.create(store.saved)
	actor.name="Playable"
	actor.set_meta("actor_id","player")
	add_child(actor)
	locomotion.setup(actor,site)
	var probe:=SphereShape3D.new()
	probe.radius=.173
	query.shape=probe
	query.margin=.029
	query.collision_mask=3
	actor.visible=false

func wear(style:Dictionary):
	store.apply(actor,style)

func gesture(dance:bool):
	locomotion.greeting=.0 if dance else 2.61
	locomotion.play_dance=dance and not locomotion.play_dance

func warp(p:Vector3,yaw:float,depth:float):
	shore.reset()
	facing=yaw
	camera_distance=BOOM
	last_view_distance=BOOM
	locomotion.reset()
	locomotion.play_dance=false
	locomotion.swim=locomotion.WATER.pose(depth)
	if depth>.0:shore.update(world,p,Vector3.ZERO,.0,depth,actor.scale.y,false,false)
	if third:
		locomotion.update(.0,p,yaw,0.,0.,depth)
	actor.visible=third and not forced_hidden

func tick(p:Vector3,change:Vector3,dt:float,rise:float,depth:float,flying:bool):
	if locomotion.terrain!=null:shore.update(world,p,change,dt,depth,actor.scale.y,flying,rise>.002)
	if not third or flying:
		actor.visible=false
		return
	var distance_xz:=Vector2(change.x,change.z)
	var v:=minf(6.3,distance_xz.length()/maxf(.0001,dt))
	moving=v>.085
	if moving or rise>.02 or depth>.46:
		locomotion.play_dance=false
		locomotion.greeting=.0
	if moving:
		var target:=atan2(-change.x,-change.z)
		facing=lerp_angle(facing,target,1.-exp(-dt*(6.83 if depth>1. else 13.28)))
	locomotion.update(dt,p,facing,v,rise,depth)
	actor.visible=not forced_hidden and camera_distance>.587

func toggle_view(m):
	third=not third
	if third:
		m.pitch=clampf(m.pitch-.112,-.279,-.081)
		warp(m.walker.position,m.yaw,m.immersion)
	else:actor.visible=false
	m.hud.notify("跟随视角    ·    C 换装    V 切回第一人称" if third else "第一人称    ·    V 查看角色")
	m._view()

func camera(m):
	var cam:Camera3D=m.cam
	var foot:Vector3=m.walker.position
	cam.rotation=Vector3(m.pitch,m.yaw,float(cam.get_meta("inspection_roll",.0)) if m.testing else .0)
	if not third or m.flying:
		cam.position=foot+Vector3.UP*1.68
		if not m.flying and shore.current(foot):cam.position.y=shore.first_y
		actor.visible=false
		return
	var base:=lerpf(1.131*actor.scale.y,1.618,locomotion.swim)
	var origin:=foot+Vector3.UP*base
	if shore.current(foot):origin.y=shore.follow_y
	var offset:=cam.basis.z*BOOM+cam.basis.x*.318
	if shore.current(foot):
		# Avoid collapsing the boom as it crosses the raised bank.
		# The ordinary collision test below still handles hard obstacles.
		for u in [.38,.676,1.]:
			var probe:Vector3=origin+offset*float(u)
			var bank:=maxf(world.lakes.level_at(probe.x,probe.z),world.terrain_y(probe.x,probe.z))+.259
			offset.y=maxf(offset.y,(bank-origin.y)/float(u))
	# Sphere sweep through any wall, tree, lamp, canopy and the real floor.
	# Pull in immediately. Ease back out only when the barrier disappears.
	query.transform=Transform3D(Basis.IDENTITY,origin)
	query.motion=offset
	var space:=get_world_3d().direct_space_state
	var hit:=space.cast_motion(query)
	var distance:=offset.length()
	if hit.size()>0 and hit[0]<1.:distance=maxf(.0,hit[0]*distance-.054)
	distance=minf(distance,m.indoor.camera_limit())
	last_view_distance=distance
	if distance<camera_distance:camera_distance=distance
	else:camera_distance=minf(distance,camera_distance+.087)
	var p:=origin+offset.normalized()*camera_distance
	if not m.indoor.inside:
		var floor_y:=maxf(world.terrain_y(p.x,p.z),world.lakes.level_at(p.x,p.z))
		p.y=maxf(p.y,floor_y+.207)
	if camera_distance<.66:
		# In confined spaces don't put the lens inside a jacket or backpack.
		var blend:=smoothstep(.21,.66,camera_distance)
		p=origin.lerp(p,blend)
		p.y=maxf(p.y,lerpf(foot.y+1.626,p.y,blend))
	actor.visible=not forced_hidden and camera_distance>.651
	cam.position=p
