extends RefCounted
## Use the same offline font in a loose Mac project and an exported Windows
## pack. One file backs all weights, including signs, indoor labels and HUD.
const WEIGHT_TAG := 0x77676874 # OpenType 'wght'
static var file:FontFile
static var weights:Dictionary={}

static func get_face(weight:int=400)->Font:
	if not file:
		file=FontFile.new()
		file.allow_system_fallback=false
		file.antialiasing=TextServer.FONT_ANTIALIASING_GRAY
		file.data=FileAccess.get_file_as_bytes("res://data/NotoSansSC.ttf.bin")
	if not weights.has(weight):
		var face:=FontVariation.new()
		face.base_font=file
		face.variation_opentype={WEIGHT_TAG:float(weight)}
		weights[weight]=face
	return weights[weight]
