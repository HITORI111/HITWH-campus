extends RefCounted
## Share the part meshes between actors. This file is independent of campus
## placement, story state and appearance presets. Position and rest axes
## match the metre-based Python authoring library and the Blender export.
var data:Dictionary
var resource_name:String
var cache:={}
var skins:={}
var rigs:={}
var stream:FileAccess

func open(library:String):
	resource_name=library
	var address:="res://data/"+library
	data=JSON.parse_string(FileAccess.get_file_as_string(address+".json"))
	assert(data.version==1)
	stream=FileAccess.open(address+".bin",FileAccess.READ)
	assert(stream!=null)
	rigs=data.rigs

func extract(raw:PackedByteArray,first:int,count:int,bytes:int,empty):
	var packet:=var_to_bytes(empty)
	packet.encode_u32(4,count)
	packet.append_array(raw.slice(first,first+bytes*count))
	return bytes_to_var(packet)

func mesh(key:String)->ArrayMesh:
	if cache.has(key):return cache[key]
	var info:Dictionary=data.parts[key]
	stream.seek(int(info.offset))
	var raw:=stream.get_buffer(int(info.size)).decompress(int(info.raw),FileAccess.COMPRESSION_DEFLATE)
	var n:=int(info.vertices)
	assert(raw.size()==n*80+int(info.indices)*4)
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=extract(raw,0,n,12,PackedVector3Array())
	a[Mesh.ARRAY_NORMAL]=extract(raw,n*12,n,12,PackedVector3Array())
	a[Mesh.ARRAY_COLOR]=extract(raw,n*24,n,16,PackedColorArray())
	a[Mesh.ARRAY_TEX_UV]=extract(raw,n*40,n,8,PackedVector2Array())
	if not info.get("still",false):
		a[Mesh.ARRAY_BONES]=raw.slice(48*n,64*n).to_int32_array()
		a[Mesh.ARRAY_WEIGHTS]=raw.slice(64*n,80*n).to_float32_array()
	a[Mesh.ARRAY_INDEX]=raw.slice(80*n).to_int32_array()
	var m:=ArrayMesh.new()
	m.resource_name=key
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	cache[key]=m
	return m

func skin(key:String)->Skin:
	if skins.has(key):return skins[key]
	var resource:=Skin.new()
	var bones:Array=rigs[key]
	for i in bones.size():
		var p:Array=bones[i].position
		resource.add_bind(i,Transform3D(Basis.IDENTITY,Vector3(-p[0],-p[1],-p[2])))
	skins[key]=resource
	return resource

func spawn(key:String):
	var actor=preload("res://scripts/figure.gd").new()
	actor.setup(self,key)
	return actor
