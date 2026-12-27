extends RefCounted
## Conservative, closed volumes only. Parenting is important: structure
## changes, move/reset and removal must apply to the occluders as well.
var count:=0
var enabled:=false

func setup(world):
	# The Air ABBA test reduced submissions but did not reduce frame
	# cost. Keep available for benchmarking other hardware, off by default.
	var flags:=OS.get_cmdline_user_args()
	if "--occlusion" not in flags and "--cover" not in flags:return
	var path:="res://data/visibility.json"
	if not FileAccess.file_exists(path):return
	var records:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(path))
	for id in records:
		var base:Node3D=world.registry[id]
		var raw:Array=records[id]
		var data:Array=raw[0]
		var points:=PackedVector3Array()
		points.resize(data.size()/3)
		for i in points.size():
			points[i]=Vector3(data[i*3],data[i*3+1],data[i*3+2])
		var mesh:=ArrayOccluder3D.new()
		mesh.set_arrays(points,PackedInt32Array(raw[1]))
		var node:=OccluderInstance3D.new()
		node.name="Occlusion"
		node.occluder=mesh
		base.add_child(node)
		count+=1
	if DisplayServer.get_name()!="headless":
		change(world,"--no-cover" not in OS.get_cmdline_user_args())
	print("Occlusion volumes ",count," active ",enabled)

func change(world,active:bool):
	enabled=active
	world.get_viewport().use_occlusion_culling=active
