extends Node3D
## One skeleton per actor. Part keys are reusable across the entire scene.
var library
var rig:String
var armature:=Skeleton3D.new()
var joints:={}
var pieces:={}
var rest:Array[Vector3]=[]

func setup(book,key:String):
	library=book
	rig=key
	armature.name="Rig"
	add_child(armature)
	var bind:Array[Vector3]=[]
	for bone in book.rigs[key]:
		var index:=armature.get_bone_count()
		joints[bone.name]=index
		armature.add_bone(bone.name)
		var parent:int=bone.parent
		var q:Array=bone.position
		var p:=Vector3(q[0],q[1],q[2])
		bind.append(p)
		var local:=p
		if parent>=0:
			local-=bind[parent]
			armature.set_bone_parent(index,parent)
		rest.append(local)
		armature.set_bone_rest(index,Transform3D(Basis.IDENTITY,local))
	armature.reset_bone_poses()

func equip(slot:String,part:String,material:ShaderMaterial):
	if part.is_empty():
		if pieces.has(slot):
			pieces[slot].queue_free()
			pieces.erase(slot)
		return
	assert(library.data.parts[part].rig==rig)
	if not pieces.has(slot):
		var node:=MeshInstance3D.new()
		node.name=slot
		armature.add_child(node)
		node.skeleton=NodePath("..")
		node.skin=library.skin(rig)
		node.extra_cull_margin=1.32
		pieces[slot]=node
	var instance:MeshInstance3D=pieces[slot]
	instance.mesh=library.mesh(part)
	instance.material_override=material
	instance.set_meta("part",part)

func angle(key:String,x:float,y:=.0,z:=.0):
	armature.set_bone_pose_rotation(joints[key],Quaternion.from_euler(Vector3(x,y,z)))

func offset(key:String,position_delta:Vector3):
	var i:int=joints[key]
	armature.set_bone_pose_position(i,rest[i]+position_delta)

func point(key:String)->Vector3:
	return armature.global_transform*armature.get_bone_global_pose(joints[key]).origin
