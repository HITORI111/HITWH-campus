extends MultiMeshInstance3D
## A single draw for receiver shading on terrain under people and cats.
## The real directional and night lighting remain separate. This is skipped
## in water and does not span discontinuous decks, retaining walls or ice.
var w
var used:=0
const Sighting=preload("res://scripts/egg_sighting.gd")
const LIMIT:=112
func setup(terrain):
	w=terrain
	var mat:=ShaderMaterial.new()
	mat.shader=preload("res://scripts/soft_contact.gdshader")
	var patch:=PlaneMesh.new()
	patch.size=Vector2.ONE
	patch.material=mat
	multimesh=MultiMesh.new()
	multimesh.transform_format=MultiMesh.TRANSFORM_3D
	multimesh.use_custom_data=true
	multimesh.mesh=patch
	multimesh.instance_count=LIMIT
	multimesh.visible_instance_count=0
	layers=2
	cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	custom_aabb=AABB(Vector3(-844.,-20.,-1170.),Vector3(1300.,165.,1800.))

func stamp(pos:Vector3,yaw:float,a:float,b:float,power:float,high:=.028):
	if power<.005 or used>=LIMIT or w.water(pos.x,pos.z):return
	var h:float=w.terrain_y(pos.x,pos.z)
	var x:=Vector3(cos(yaw),.0,-sin(yaw))*a
	var z:=Vector3(sin(yaw),.0,cos(yaw))*b
	for j in 2:
		var r:=x if j==0 else z
		var left:float=w.terrain_y(pos.x-r.x*.36,pos.z-r.z*.36)
		var right:float=w.terrain_y(pos.x+r.x*.36,pos.z+r.z*.36)
		if absf(left-right)>.41 or absf(h-(left+right)*.5)>.13:return
		r.y=(right-left)/.72
		if j==0:x=r
		else:z=r
	multimesh.set_instance_transform(used,Transform3D(Basis(x,Vector3.UP,z),Vector3(pos.x,h+high,pos.z)))
	multimesh.set_instance_custom_data(used,Color(power,0.,0.,1.))
	used+=1

func student(actor,feet:Vector3,eye:Vector3):
	if not actor.visible:return
	var here:float=eye.distance_to(feet)
	var fade:=1.-smoothstep(11.,25. if w.trial_on else 15.,here)
	if fade<.015:return
	var gap:float=maxf(.0,feet.y-w.terrain_y(feet.x,feet.z))
	var yaw:float=actor.rotation.y
	var amt:float=actor.scale.x*(1.+gap*.32)
	stamp(feet,yaw,.89*amt,.784*amt,fade*(.224-.158*smoothstep(.0,.812,gap)))
	if here>12.1 or gap>.41:return
	for suffix in ["l","r"]:
		var foot:Vector3=actor.point("ankle_"+suffix)-Vector3(sin(yaw),0,cos(yaw))*.063
		var floor_y:float=w.terrain_y(foot.x,foot.z)
		var distance:=maxf(.0,foot.y-floor_y-.09*amt)
		var size:=amt+distance*2.4
		stamp(foot,yaw,.237*size,.472*size,.392*(1.-smoothstep(.0,.32,distance)),.031)

func tick(m):
	used=0
	var here:Vector3=m.cam.position
	if not m.flying and m.avatar.third and m.immersion<.001:student(m.avatar.actor,m.walker.position,here)
	if m.students.live:
		for npc in m.students.people.values():
			if npc.enabled and npc.level in [0,1]:student(npc.model,npc.position,here)
	for cat in m.wildlife.cats:
		var opacity:=.341*(1.-smoothstep(7.,15.,here.distance_to(cat.position)))
		stamp(cat.position,cat.rotation.y,.36,.693,opacity)
	for session in m.eggs.sessions.values():
		if session is Sighting and session.animal:
			stamp(session.position,session.rotation.y,.33,.46-.14*session.curl,.55,.014)
	multimesh.visible_instance_count=used
	visible=used>0
