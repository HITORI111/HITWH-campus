extends SceneTree
## Build a fixed-size mip chain once instead of decoding large JPEGs on entry.
## Only texture buffers from the supplied document are used. No network or UI.
func _initialize():
	var options:=OS.get_cmdline_user_args()
	var info=JSON.parse_string(FileAccess.get_file_as_string(options[0]))
	var file:=FileAccess.open(options[1],FileAccess.READ_WRITE)
	var locations:Dictionary=info.textures
	var buffer:Dictionary={}
	var first:=file.get_length()
	for k in locations:
		var source:Array=locations[k]
		first=mini(first,int(source[0]))
		file.seek(int(source[0]))
		buffer[k]=file.get_buffer(int(source[1]))
	file.resize(first)
	file.seek(first)
	for k in locations:
		var pixels:PackedByteArray=buffer[k]
		var layer:=Image.new()
		var result:=layer.load_jpg_from_buffer(pixels) if pixels[0]==255 else layer.load_png_from_buffer(pixels)
		if result!=OK:
			push_error("Texture "+k+" cannot be decoded")
			quit(1)
			return
		layer.convert(Image.FORMAT_RGBA8)
		if layer.get_size()!=Vector2i(512,512):layer.resize(512,512,Image.INTERPOLATE_LANCZOS)
		layer.generate_mipmaps()
		var bytes:=layer.get_data()
		var compressed:=bytes.compress(FileAccess.COMPRESSION_ZSTD)
		locations[k]=[file.get_position(),compressed.size(),bytes.size()]
		file.store_buffer(compressed)
	file.close()
	var index:=FileAccess.open(options[0],FileAccess.WRITE)
	index.store_string(JSON.stringify(info,"",false,true))
	index.close()
	quit()
