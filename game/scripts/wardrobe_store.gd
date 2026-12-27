extends RefCounted
## Character ids refer to style presets only. There are no exclusive clothing
## slots, activities or accessories associated with the two body templates.
const ORDER:=["form","face","age","build","height","hair","shirt","lower","shoe","frames","extra","bag","badge"]
const DESIGNER:="user://campus-look-06.json"
var book:=preload("res://scripts/figure_library.gd").new()
var options:Dictionary
var palettes:Dictionary
var presets:Array
var shader=preload("res://scripts/student.gdshader")
var saved:Dictionary
var write_enabled:=true
var portrait_map:ImageTexture

func setup(persistent:bool):
	write_enabled=persistent
	book.open("people")
	if FileAccess.file_exists("res://data/portrait.bin"):
		var pixels:=FileAccess.get_file_as_bytes("res://data/portrait.bin").decompress(2048*2048*4,FileAccess.COMPRESSION_DEFLATE)
		var image:=Image.create_from_data(2048,2048,false,Image.FORMAT_RGBA8,pixels)
		image.generate_mipmaps()
		portrait_map=ImageTexture.create_from_image(image)
	var catalog:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/wardrobe.json"))
	options=catalog.options
	palettes=catalog.palettes
	presets=catalog.outfits
	saved=presets[0].duplicate()
	if persistent and FileAccess.file_exists(DESIGNER):
		var parser:=JSON.new()
		if parser.parse(FileAccess.get_file_as_string(DESIGNER))==OK and parser.data is Dictionary:
			saved=validated(parser.data)

func preset_index(id:String)->int:
	for j in presets.size():
		if presets[j].id==id:return j
	return 0

func duration(key:String)->int:
	if palettes.has(key):return palettes[key].size()
	return options[key].size()

func choice(key:String,idx:int):
	if palettes.has(key) or key in ["form","height","face","age","build"]:return idx
	return options[key][idx][0]

func index_of(key:String,v)->int:
	if palettes.has(key) or key in ["form","height","face","age","build"]:return clampi(int(v),0,duration(key)-1)
	for k in duration(key):
		if choice(key,k)==v:return k
	return 0

func caption(key:String,v)->String:
	var j:=index_of(key,v)
	if palettes.has(key):return "#"+palettes[key][j]
	if key in ["form","height","face","age","build"]:return options[key][j]
	return options[key][j][1]

func validated(data:Dictionary)->Dictionary:
	var base:Dictionary=presets[preset_index(str(data.get("id","")))].duplicate()
	for k in ORDER+palettes.keys():
		if not data.has(k) or not (options.has(k) or palettes.has(k)):continue
		var v=data[k]
		if k in ["form","height","face","age","build"] or palettes.has(k):
			if v is float or v is int:
				base[k]=clampi(roundi(float(v)),0,duration(k)-1)
		elif v is String and choice(k,index_of(k,v))==v:base[k]=v
	return base

func set_saved(look:Dictionary)->bool:
	saved=validated(look)
	if not write_enabled:return true
	var f:=FileAccess.open(DESIGNER+".tmp",FileAccess.WRITE)
	if f==null:return false
	var payload:={"id":saved.id}
	for k in ORDER+palettes.keys():payload[k]=saved[k]
	f.store_string(JSON.stringify(payload))
	f.flush()
	var valid:=f.get_error()==OK
	f.close()
	if not valid:return false
	return DirAccess.rename_absolute(ProjectSettings.globalize_path(DESIGNER+".tmp"),ProjectSettings.globalize_path(DESIGNER))==OK

func create(look:Dictionary,full:=true):
	var actor=book.spawn("student")
	var material:=ShaderMaterial.new()
	material.shader=shader
	actor.set_meta("material",material)
	apply(actor,look,full)
	return actor

func outfit(v:Dictionary)->Dictionary:
	var keys:={"face":("face_%d_%d_%d"%[v.form,v.get("age",0),v.face] if book.data.parts.has("face_0_0_0") else "face_%d_%d"%[v.form,v.face]),"hands":"hands",
		"hair":"hair_"+v.hair,"shirt":"shirt_%d_%s"%[v.form,v.shirt],
		"lower":"lower_%d_%s"%[v.form,v.lower],"footwear":"shoe_"+v.shoe}
	for k in ["frames","extra","bag","badge"]:keys[k]="" if v[k]=="none" else k+"_"+v[k]
	return keys

func apply(actor,look:Dictionary,full:=true):
	var v:=validated(look)
	var material:ShaderMaterial=actor.get_meta("material")
	if full:
		var items:=outfit(v)
		for k in items:actor.equip(k,items[k],material)
	for k in palettes:material.set_shader_parameter(k,Color(palettes[k][int(v[k])]))
	material.set_shader_parameter("portrait_map",portrait_map)
	material.set_shader_parameter("portrait_base",float(v.form))
	material.set_shader_parameter("adult",[.0,.667,1.][int(v.get("age",0))])
	actor.scale=Vector3.ONE*((1.60+.06*float(v.height))/1.7475)
	actor.set_meta("style",v)
