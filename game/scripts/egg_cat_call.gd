extends Node3D
## One short call per cat. The encounter owns this node and all its effects.
const DURATION:=1.12
const RATE:=16000
const CARD:='<svg xmlns="http://www.w3.org/2000/svg" width="416" height="180" viewBox="0 0 416 180"><path d="M75 7 H341 A68 68 0 0 1 341 143 H232 L195 173 L198 143 H75 A68 68 0 0 1 75 7Z" fill="#fff9e9" stroke="#322c27" stroke-width="7" stroke-linejoin="round"/></svg>'
static var voices:Dictionary={}
static var plate:Texture2D
var bubble:=Sprite3D.new()
var caption:=Label3D.new()
var voice:=AudioStreamPlayer3D.new()
var elapsed:=.0

func _ready():
	if not plate:
		var image:=Image.new()
		if image.load_svg_from_string(CARD)==OK:
			image.generate_mipmaps()
			plate=ImageTexture.create_from_image(image)
	bubble.texture=plate
	bubble.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	bubble.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(bubble)
	caption.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	caption.font=preload("res://scripts/campus_font.gd").get_face(850)
	caption.font_size=69
	caption.offset.y=15.
	caption.render_priority=2
	caption.outline_size=0
	add_child(caption)
	voice.position.y=.31
	voice.unit_size=3.5
	voice.max_distance=16.
	voice.volume_db=-8.
	voice.max_db=-7.
	add_child(voice)
	hide()
	set_process(false)

func play(reply:bool):
	caption.text="老吴？！" if reply else "老吴——！"
	caption.modulate=Color("245666") if reply else Color("98421c")
	if not voices.has(reply):voices[reply]=_yowl(reply)
	voice.stream=voices[reply]
	# Headless replays can exit before a mixer thread consumes the stream.
	if AudioServer.get_driver_name()!="Dummy":voice.play()
	elapsed=0.
	show()
	set_process(true)
	_process(0.)

func _process(dt:float):
	elapsed+=dt
	if elapsed>=DURATION:
		hide()
		set_process(false)
		return
	var cam:=get_viewport().get_camera_3d()
	var distance:=global_position.distance_to(cam.global_position) if cam else 3.
	var fade:=1.-smoothstep(.91,DURATION,elapsed)
	var grow:=.74+.32*smoothstep(0.,.10,elapsed)-.06*smoothstep(.10,.19,elapsed)
	var size:=clampf(.00048*distance,.00125,.004)*grow
	bubble.pixel_size=size
	caption.pixel_size=size
	bubble.modulate.a=fade
	caption.modulate.a=fade
	bubble.position.y=.64+90.*size+.04*(1.-fade)
	caption.position=bubble.position

# Pitch glide, a brief catch in the throat, then a rounded descending vowel.
static func _yowl(reply:bool)->AudioStreamWAV:
	var pcm:=PackedByteArray()
	var count:=roundi(.90*RATE)
	pcm.resize(count*2)
	var phase:=.0
	for i in count:
		var t:=float(i)/RATE
		var u:=smoothstep(.22,.42,t)
		var pitch:=308.+151.*smoothstep(.0,.17,t)-85.*u+96.*smoothstep(.36,.51,t)-210.*smoothstep(.54,.92,t)
		phase+=TAU*pitch*(1.16 if reply else 1.)*(1.+.028*sin(51.*t)+.007*sin(180.*t))/RATE
		var v:=phase+.2*sin(.5*phase)+.07*sin(209.*t)
		var wave:=.42*sin(v)+.26*sin(2.*v)+(.17-.12*u)*sin(3.*v)+(.084-.06*u)*sin(4.*v)
		var envelope:=smoothstep(0.,.04,t)*(1.-smoothstep(.61,.9,t))*(1.-.59*exp(-480.*(t-.295)*(t-.295)))
		pcm.encode_s16(2*i,roundi(wave*envelope*30000.))
	var stream:=AudioStreamWAV.new()
	stream.format=AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate=RATE
	stream.data=pcm
	return stream
