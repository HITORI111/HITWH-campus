extends Node
## Optional layer over the baked city. Source meshes remain untouched.
var records: Dictionary = {}

func apply(world, path: String = "res://data/overrides.json"):
	if not FileAccess.file_exists(path): return
	var config = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not config is Dictionary:
		push_warning("忽略无法读取的场景覆盖表")
		return
	for id in config:
		var obj=world.registry.get(id)
		if not obj or not obj.is_in_group("building"):
			push_warning("找不到建筑 "+id)
			continue
		var rec = config[id]
		if not rec is Dictionary: continue
		if rec.has("scene"):
			var src: String=rec.scene
			if src.begins_with("res://") and ResourceLoader.exists(src,"PackedScene"):
				world.replace_visual(id,load(src))
			else: push_warning("无法加载自定义外观 "+src)
		var pos = rec.get("xz",[obj.position.x,obj.position.z])
		if pos is Array and pos.size()==2:
			world.set_building_pose(id,Vector2(pos[0],pos[1]),deg_to_rad(float(rec.get("yaw",0))))
		if rec.get("disabled",false):world.damage(id,100)
		records[id]=rec
